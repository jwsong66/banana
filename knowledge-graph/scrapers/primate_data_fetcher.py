"""
Primate data fetcher: fetch from Wikidata, GBIF, IUCN (optional token), and ADW (simple scraping).
Outputs CSV/JSON triples compatible with project format.

Notes:
- IUCN API requires an API token; set env var IUCN_TOKEN if available.
- ADW scraping is best-effort; subject to site structure changes and robots.txt.
"""
import os
import csv
import json
import time
import requests
from urllib.parse import quote
from bs4 import BeautifulSoup

SESSION = requests.Session()
SESSION.headers.update({
    'User-Agent': 'banana-adventure-kg-bot/1.0 (mailto:dev@example.com)'
})

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
OUT_CSV = os.path.join(REPO_ROOT, 'knowledge_graph_primate.csv')
OUT_JSON = os.path.join(REPO_ROOT, 'knowledge_graph_primate.json')

SEEDS = [
    'Pan_troglodytes', 'Pongo_pygmaeus', 'Macaca_mulatta', 'Gorilla_gorilla'
]


def get_wikidata_q(title):
    params = {'action':'query','format':'json','prop':'pageprops','titles':title}
    r = SESSION.get('https://en.wikipedia.org/w/api.php', params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    pages = data.get('query', {}).get('pages', {})
    for pid, p in pages.items():
        pp = p.get('pageprops', {})
        q = pp.get('wikibase_item')
        if q:
            return q
    return None


def fetch_wikidata_entity(qid):
    url = f'https://www.wikidata.org/wiki/Special:EntityData/{qid}.json'
    r = SESSION.get(url, timeout=20)
    r.raise_for_status()
    data = r.json()
    return data.get('entities', {}).get(qid)


def query_gbif(name):
    params = {'name': name}
    try:
        r = SESSION.get('https://api.gbif.org/v1/species/match', params=params, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def fetch_iucn_by_name(name):
    """Query IUCN species by name. Requires env var IUCN_TOKEN. Returns JSON or None."""
    token = os.environ.get('IUCN_TOKEN')
    if not token:
        return None
    headers = {'Authorization': f'Token {token}'}
    params = {'query': name}
    try:
        r = SESSION.get('https://apiv3.iucnredlist.org/api/v3/species', params=params, headers=headers, timeout=20)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def fetch_adw_common_name(name):
    """Simple ADW page fetch by common name (best-effort)."""
    base = 'https://animaldiversity.org'
    # ADW URLs vary; try search endpoint
    try:
        r = SESSION.get(f'https://animaldiversity.org/site/search/?q={quote(name)}', timeout=15)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, 'html.parser')
        # find first search result link
        a = soup.select_one('.search-result a')
        if a and a.get('href'):
            href = a['href']
            full = base + href
            rr = SESSION.get(full, timeout=15)
            rr.raise_for_status()
            return rr.text
    except Exception:
        return None
    return None


def extract_infobox_from_wikipedia(title):
    params = {'action':'parse','format':'json','page': title, 'prop':'text'}
    try:
        r = SESSION.get('https://en.wikipedia.org/w/api.php', params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        html = data.get('parse', {}).get('text', {}).get('*')
        return html
    except Exception:
        return None


def extract_simple_diet_from_text(text):
    if not text:
        return None
    low = text.lower()
    # simple heuristics
    keywords = ['frug', 'foli', 'insect', 'nectar', 'fish', 'omnivor', 'herb', 'granivor', 'gum', 'fungi']
    found = []
    for k in keywords:
        if k in low:
            if k.startswith('frug'):
                found.append('frugivore')
            elif k.startswith('foli'):
                found.append('folivore')
            elif k.startswith('insect'):
                found.append('insectivore')
            elif k.startswith('nectar'):
                found.append('nectarivore')
            elif k.startswith('fish') or 'pisc' in low:
                found.append('piscivore')
            elif k.startswith('omnivor'):
                found.append('omnivore')
            elif k.startswith('herb'):
                found.append('herbivore')
            elif k.startswith('gran'):
                found.append('granivore')
            elif k.startswith('gum'):
                found.append('gumivore')
            elif k.startswith('fung'):
                found.append('fungivore')
    return list(dict.fromkeys(found))


def build_triples_for_seed(title):
    triples = []
    display = title.replace('_',' ')
    subj = display

    # wikidata
    qid = None
    try:
        qid = get_wikidata_q(title)
    except Exception:
        qid = None
    if qid:
        ent = fetch_wikidata_entity(qid)
        label = ent.get('labels', {}).get('en', {}).get('value') if ent else None
        triples.append({'subject': label or subj, 'predicate':'source', 'object': f'Wikidata:{qid}', 'source':'wikidata'})
        claims = ent.get('claims', {}) if ent else {}
        if 'P225' in claims:
            try:
                val = claims['P225'][0]['mainsnak']['datavalue']['value']
                triples.append({'subject': label or subj, 'predicate':'scientific_name', 'object': val, 'source':'wikidata'})
            except Exception:
                pass
        if 'P18' in claims:
            try:
                fname = claims['P18'][0]['mainsnak']['datavalue']['value']
                url = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + quote(fname)
                triples.append({'subject': label or subj, 'predicate':'image', 'object': url, 'source':'wikidata'})
            except Exception:
                pass

    # gbif
    try:
        gb = query_gbif(display)
        if gb:
            if gb.get('canonicalName'):
                triples.append({'subject': display, 'predicate':'gbif_canonicalName', 'object': gb.get('canonicalName'), 'source':'gbif'})
            if gb.get('usageKey'):
                triples.append({'subject': display, 'predicate':'gbif_key', 'object': str(gb.get('usageKey')), 'source':'gbif'})
    except Exception:
        pass

    # iucn
    try:
        iucn = fetch_iucn_by_name(display)
        if iucn and isinstance(iucn, dict) and iucn.get('result'):
            # basic mapping: take category if provided
            res = iucn.get('result')[0]
            cat = res.get('category')
            if cat:
                triples.append({'subject': display, 'predicate':'conservation_status', 'object': cat, 'source':'iucn'})
    except Exception:
        pass

    # adw
    try:
        adw_html = fetch_adw_common_name(display)
        if adw_html:
            # store as snippet
            triples.append({'subject': display, 'predicate':'source', 'object':'ADW', 'source':'adw'})
    except Exception:
        pass

    # wikipedia infobox / extract for diet
    try:
        html = extract_infobox_from_wikipedia(display)
        if html:
            soup = BeautifulSoup(html, 'html.parser')
            # find diet row
            infobox = soup.find(class_='infobox') or soup.find('table', {'class':'infobox'})
            if infobox:
                for row in infobox.find_all('tr'):
                    th = row.find('th')
                    if th and 'diet' in th.get_text(separator=' ').lower():
                        td = row.find('td')
                        if td:
                            text = td.get_text(separator=' ', strip=True)
                            triples.append({'subject': display, 'predicate':'diet_snippet', 'object': text, 'source':'wikipedia_infobox'})
                            norms = extract_simple_diet_from_text(text)
                            for n in norms:
                                triples.append({'subject': display, 'predicate':'diet', 'object': n, 'source':'wikipedia_infobox'})
            # also try intro extract
            params = {'action':'query','format':'json','prop':'extracts','exintro':'1','explaintext':'1','titles':display}
            r = SESSION.get('https://en.wikipedia.org/w/api.php', params=params, timeout=15)
            r.raise_for_status()
            data = r.json()
            pages = data.get('query', {}).get('pages', {})
            for pid,p in pages.items():
                if 'extract' in p and p.get('extract'):
                    ex = p.get('extract')
                    triples.append({'subject': display, 'predicate':'diet_snippet', 'object': ex[:400], 'source':'wikipedia_intro'})
                    norms = extract_simple_diet_from_text(ex)
                    for n in norms:
                        triples.append({'subject': display, 'predicate':'diet', 'object': n, 'source':'wikipedia_intro'})
                    break
    except Exception:
        pass

    return triples


if __name__ == '__main__':
    all_triples = []
    for s in SEEDS:
        t = build_triples_for_seed(s)
        all_triples.extend(t)
        time.sleep(0.5)

    # merge with existing KG file if present, then dedupe
    existing = []
    if os.path.exists(OUT_CSV):
        try:
            with open(OUT_CSV, newline='', encoding='utf-8') as ef:
                reader = csv.DictReader(ef)
                for r in reader:
                    existing.append({
                        'subject': r.get('subject',''),
                        'predicate': r.get('predicate',''),
                        'object': r.get('object',''),
                        'source': r.get('source','')
                    })
        except Exception:
            existing = []

    combined = existing + all_triples
    # dedupe simple by tuple key
    seen = set()
    dedup = []
    for t in combined:
        key = (t.get('subject'), t.get('predicate'), t.get('object'), t.get('source',''))
        if key in seen:
            continue
        seen.add(key)
        dedup.append(t)

    # write csv (same format as knowledge_graph_primate.csv)
    with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['subject','predicate','object','source'])
        for t in dedup:
            w.writerow([t.get('subject',''), t.get('predicate',''), t.get('object',''), t.get('source','')])

    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(dedup, f, ensure_ascii=False, indent=2)

    print('Wrote:', OUT_CSV, OUT_JSON)
