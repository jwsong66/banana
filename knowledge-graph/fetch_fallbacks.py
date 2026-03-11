import requests
import json
import csv
import networkx as nx
from time import sleep
from urllib.parse import quote
import re
from bs4 import BeautifulSoup

seeds = [
    'Pan_troglodytes',
    'Pan_paniscus',
    'Gorilla_gorilla',
    'Pongo_pygmaeus',
    'Pongo_abelii',
    'Macaca_mulatta',
    'Macaca_fascicularis',
    'Papio_anubis',
    'Papio_hamadryas',
    'Hylobates_lar',
    'Callithrix_jacchus',
    'Saimiri_sciureus',
    'Lemur_catta'
]

# Additional seeds: focus on primates found in China / greater China region
CHINA_PRIMATES = [
    'Rhinopithecus_roxellana',     # golden snub-nosed monkey
    'Rhinopithecus_bieti',         # black snub-nosed monkey
    'Rhinopithecus_strykeri',      # Myanmar/China snub-nosed (border species)
    'Macaca_thibetana',            # Tibetan macaque
    'Macaca_arctoides',            # stump-tailed macaque
    'Macaca_assamensis',           # Assam macaque
    'Nomascus_hainanus',           # Hainan gibbon
    'Nomascus_leucogenys',         # northern white-cheeked gibbon
    'Hoolock_tianxing',            # Skywalker hoolock gibbon
    'Trachypithecus_francoisi',    # François' langur (ranges into China)
    'Pygathrix_nemaeus'            # red-shanked douc (SE Asia, recorded near China border)
]

# merge seeds lists (avoid duplicates)
for s in CHINA_PRIMATES:
    if s not in seeds:
        seeds.append(s)

triples = []

session = requests.Session()
session.headers.update({'User-Agent': 'banana-adventure-kg-bot/1.0 (mailto:dev@example.com)'})

def get_wikidata_q(title):
    params = {'action':'query','format':'json','prop':'pageprops','titles':title}
    r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    pages = data.get('query', {}).get('pages', {})
    for pid, p in pages.items():
        pp = p.get('pageprops', {})
        q = pp.get('wikibase_item')
        if q:
            return q
    return None


def search_wikidata_by_label(name):
    params = {
        'action': 'wbsearchentities',
        'format': 'json',
        'language': 'en',
        'search': name,
        'type': 'item',
        'limit': 1
    }
    try:
        r = session.get('https://www.wikidata.org/w/api.php', params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        results = data.get('search', [])
        if results:
            return results[0].get('id')
    except Exception:
        return None
    return None


def fetch_wikidata_entity(qid):
    url = f'https://www.wikidata.org/wiki/Special:EntityData/{qid}.json'
    r = session.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    ent = data.get('entities', {}).get(qid)
    return ent


def get_wikipedia_extract(title):
    params = {'action':'query','format':'json','prop':'extracts','exintro':'1','explaintext':'1','titles':title}
    try:
        r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        pages = data.get('query', {}).get('pages', {})
        for pid,p in pages.items():
            if 'extract' in p:
                return p['extract']
    except Exception:
        return None
    return None


def get_wikipedia_full_extract(title):
    params = {'action':'query','format':'json','prop':'extracts','explaintext':'1','titles':title,'redirects':1}
    try:
        r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=20)
        r.raise_for_status()
        data = r.json()
        pages = data.get('query', {}).get('pages', {})
        for pid, p in pages.items():
            if 'extract' in p and p.get('extract'):
                return p['extract']
    except Exception:
        return None
    return None


def get_wikipedia_infobox_html(title):
    params = {'action':'parse','format':'json','page':title,'prop':'text','redirects':1}
    try:
        r = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=20)
        r.raise_for_status()
        data = r.json()
        html = data.get('parse', {}).get('text', {}).get('*')
        return html
    except Exception:
        return None


def extract_infobox_diet(title):
    html = get_wikipedia_infobox_html(title)
    if not html:
        return None
    try:
        soup = BeautifulSoup(html, 'html.parser')
        infobox = soup.find(class_='infobox') or soup.find('table', {'class':'infobox'})
        if not infobox:
            return None
        # look for rows where header contains 'Diet' or similar
        for row in infobox.find_all('tr'):
            th = row.find('th')
            if th and 'diet' in th.get_text(separator=' ').lower():
                td = row.find('td')
                if td:
                    text = td.get_text(separator=' ', strip=True)
                    return text
    except Exception:
        return None
    return None


def extract_diet_sentences(text, max_snippets=3):
    if not text:
        return []
    # split into sentences conservatively
    s = text.replace('\n', ' ')
    sentences = [seg.strip() for seg in re.split(r'[\.!?]+', s) if seg.strip()]
    keywords = ['diet','feeds on','feeds mainly on','primarily','mainly','eat','eats','omnivor','herb','fruit','insect','leaves','foliage']
    snippets = []
    for sent in sentences:
        low = sent.lower()
        for kw in keywords:
            if kw in low:
                # keep small context window
                snippet = sent.strip()
                if snippet not in snippets:
                    snippets.append(snippet)
                break
        if len(snippets) >= max_snippets:
            break
    return snippets


def normalize_diet(snippet):
    if not snippet:
        return []
    s = snippet.lower()
    # scoring-based matching: base weights for categories (specialists higher)
    mapping = [
        (r'nectar|nectarivor|nectar-feeding', 'nectarivore', 10),
        (r'fish|piscivor|piscivore', 'piscivore', 10),
        (r'insectivor|feeds? on insects|insects?', 'insectivore', 9),
        (r'folivor|leaves|foliage', 'folivore', 9),
        (r'frug[iy]|feeds? on fruit|fruit', 'frugivore', 8),
        (r'seeds?|granivor', 'granivore', 8),
        (r'fungi|fungivor|fungivore|mushroom', 'fungivore', 8),
        (r'gumm?ivor|gumivor|gum feeding|feeds on gum|tree sap', 'gumivore', 7),
        (r'carnivor|eats? (?:meat|small mammals|birds|fish)', 'carnivore', 5),
        (r'scavenge|scaveng|scavenger', 'scavenger', 4),
        (r'herb|feeds? on plants|graze|browse|plant', 'herbivore', 3),
        (r'omnivor|omnivore|omnivorous|eats? (?:both|also)', 'omnivore', 1)
    ]

    scores = {}
    # emphasis patterns that increase confidence
    emphasis = [r'primaril', r'mainl', r'mostly', r'feeds? mainly', r'predominant']
    for pat, label, base in mapping:
        matches = re.findall(pat, s)
        if matches:
            # base score plus number of matches
            scores[label] = scores.get(label, 0) + base + len(matches) * 1
            # increase if emphasis words present near match
            for e in emphasis:
                if re.search(e, s):
                    scores[label] += 5

    # fallback keyword simple scan
    keywords = {
        'fruit': ('frugivore', 2),
        'leaf': ('folivore', 2),
        'insect': ('insectivore', 2),
        'meat': ('carnivore', 2),
        'plant': ('herbivore', 2),
        'omnivore': ('omnivore', 2),
        'nectar': ('nectarivore', 3),
        'fish': ('piscivore', 3),
        'gum': ('gumivore', 3),
        'fungi': ('fungivore', 3),
        'scaven': ('scavenger', 2)
    }
    for k, (lab, w) in keywords.items():
        if k in s:
            scores[lab] = scores.get(lab, 0) + w

    if not scores:
        return []

    # define priority order for tie-breaking (specialists first)
    priority = [
        'nectarivore','piscivore','insectivore','folivore','frugivore','granivore','fungivore','gumivore','carnivore','scavenger','herbivore','omnivore'
    ]

    sorted_labels = sorted(scores.items(), key=lambda kv: (-kv[1], priority.index(kv[0]) if kv[0] in priority else len(priority)))
    return [lab for lab, score in sorted_labels]


def query_gbif(name):
    params = {'name': name}
    r = session.get('https://api.gbif.org/v1/species/match', params=params, timeout=15)
    r.raise_for_status()
    return r.json()


if __name__ == '__main__':
    for title in seeds:
        display = title.replace('_', ' ')
        subj = display
        # aggressively fetch full wiki extract for diet/snippet extraction
        full_extract = get_wikipedia_full_extract(display)
        # attempt to parse infobox Diet field (higher-confidence)
        infobox_diet = extract_infobox_diet(display)
        if infobox_diet:
            try:
                triples.append({'subject': display, 'predicate':'diet_snippet', 'object': infobox_diet, 'source':'wikipedia_infobox'})
                norms = normalize_diet(infobox_diet)
                if norms:
                    triples.append({'subject': display, 'predicate':'diet_primary', 'object': norms[0], 'source':'infobox_normalized'})
                    for d in norms:
                        triples.append({'subject': display, 'predicate':'diet', 'object': d, 'source':'infobox_normalized'})
            except Exception:
                pass
        # try wikidata
        try:
            qid = get_wikidata_q(title)
        except Exception:
            qid = None
        if qid:
            try:
                ent = fetch_wikidata_entity(qid)
                label = ent.get('labels', {}).get('en', {}).get('value') if ent else None
                if label:
                    triples.append({'subject': label, 'predicate':'source', 'object': f'Wikidata:{qid}', 'source': 'wikidata'})
                claims = ent.get('claims', {}) if ent else {}
                # P225 canonical name
                if 'P225' in claims:
                    try:
                        val = claims['P225'][0]['mainsnak']['datavalue']['value']
                        triples.append({'subject': label or subj, 'predicate':'scientific_name', 'object': val, 'source':'wikidata'})
                    except Exception:
                        pass
                # taxon rank P105
                if 'P105' in claims:
                    try:
                        rank = claims['P105'][0]['mainsnak']['datavalue']['value'].get('id')
                        triples.append({'subject': label or subj, 'predicate':'taxon_rank_qid', 'object': rank, 'source':'wikidata'})
                    except Exception:
                        pass
                # parent taxon P171 (may be multiple)
                if 'P171' in claims:
                    for item in claims['P171']:
                        try:
                            pid = item['mainsnak']['datavalue']['value'].get('id')
                            triples.append({'subject': label or subj, 'predicate':'parent_taxon_qid', 'object': pid, 'source':'wikidata'})
                        except Exception:
                            pass
                # conservation status P141 (IUCN)
                if 'P141' in claims:
                    try:
                        st = claims['P141'][0]['mainsnak']['datavalue']['value'].get('id')
                        triples.append({'subject': label or subj, 'predicate':'conservation_status_qid', 'object': st, 'source':'wikidata'})
                    except Exception:
                        pass
                # image (P18)
                if 'P18' in claims:
                    try:
                        fname = claims['P18'][0]['mainsnak']['datavalue']['value']
                        url = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + quote(fname)
                        triples.append({'subject': label or subj, 'predicate':'image', 'object': url, 'source':'wikidata'})
                    except Exception:
                        pass
                # endemic to / distribution (P183)
                if 'P183' in claims:
                    for item in claims['P183']:
                        try:
                            val = item['mainsnak']['datavalue']['value']
                            if isinstance(val, dict) and val.get('id'):
                                triples.append({'subject': label or subj, 'predicate':'endemic_to_qid', 'object': val.get('id'), 'source':'wikidata'})
                            else:
                                triples.append({'subject': label or subj, 'predicate':'endemic_to', 'object': str(val), 'source':'wikidata'})
                        except Exception:
                            pass
                # try to get wiki intro to extract diet keywords
                try:
                    extract = get_wikipedia_extract(title.replace(' ', '_'))
                    if extract:
                        low = extract.lower()
                        for kw in ('diet','feeds on','feeds mainly on','herbivor','frugivor','omnivor','insectivor','folivor'):
                            if kw in low:
                                idx = low.find(kw)
                                snippet = extract[max(0, idx-60): idx+120].strip()
                                triples.append({'subject': label or subj, 'predicate':'diet_snippet', 'object': snippet, 'source':'wikipedia'})
                                diets = normalize_diet(snippet)
                                if diets:
                                    # add primary diet first
                                    triples.append({'subject': label or subj, 'predicate':'diet_primary', 'object': diets[0], 'source':'normalized'})
                                for d in diets:
                                    triples.append({'subject': label or subj, 'predicate':'diet', 'object': d, 'source':'normalized'})
                                break
                except Exception:
                    pass
            except Exception:
                pass
        else:
            # try to find a Wikidata entity by searching the label (fallback when Wikipedia API inaccessible)
            try:
                qid2 = search_wikidata_by_label(display)
            except Exception:
                qid2 = None
            if qid2:
                try:
                    ent = fetch_wikidata_entity(qid2)
                    label = ent.get('labels', {}).get('en', {}).get('value') if ent else None
                    if label:
                        triples.append({'subject': label, 'predicate':'source', 'object': f'Wikidata:{qid2}', 'source': 'wikidata'})
                    claims = ent.get('claims', {}) if ent else {}
                    if 'P225' in claims:
                        try:
                            val = claims['P225'][0]['mainsnak']['datavalue']['value']
                            triples.append({'subject': label or subj, 'predicate':'scientific_name', 'object': val, 'source':'wikidata'})
                        except Exception:
                            pass
                    if 'P105' in claims:
                        try:
                            rank = claims['P105'][0]['mainsnak']['datavalue']['value'].get('id')
                            triples.append({'subject': label or subj, 'predicate':'taxon_rank_qid', 'object': rank, 'source':'wikidata'})
                        except Exception:
                            pass
                    if 'P171' in claims:
                        for item in claims['P171']:
                            try:
                                pid = item['mainsnak']['datavalue']['value'].get('id')
                                triples.append({'subject': label or subj, 'predicate':'parent_taxon_qid', 'object': pid, 'source':'wikidata'})
                            except Exception:
                                pass
                    if 'P141' in claims:
                        try:
                            st = claims['P141'][0]['mainsnak']['datavalue']['value'].get('id')
                            triples.append({'subject': label or subj, 'predicate':'conservation_status_qid', 'object': st, 'source':'wikidata'})
                        except Exception:
                            pass
                    # image (P18)
                    if 'P18' in claims:
                        try:
                            fname = claims['P18'][0]['mainsnak']['datavalue']['value']
                            url = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + quote(fname)
                            triples.append({'subject': label or subj, 'predicate':'image', 'object': url, 'source':'wikidata'})
                        except Exception:
                            pass
                    if 'P183' in claims:
                        for item in claims['P183']:
                            try:
                                val = item['mainsnak']['datavalue']['value']
                                if isinstance(val, dict) and val.get('id'):
                                    triples.append({'subject': label or subj, 'predicate':'endemic_to_qid', 'object': val.get('id'), 'source':'wikidata'})
                                else:
                                    triples.append({'subject': label or subj, 'predicate':'endemic_to', 'object': str(val), 'source':'wikidata'})
                            except Exception:
                                pass
                    try:
                        extract = get_wikipedia_extract(title.replace(' ', '_'))
                        if extract:
                            low = extract.lower()
                            for kw in ('diet','feeds on','feeds mainly on','herbivor','frugivor','omnivor','insectivor','folivor'):
                                if kw in low:
                                    idx = low.find(kw)
                                    snippet = extract[max(0, idx-60): idx+120].strip()
                                    triples.append({'subject': label or subj, 'predicate':'diet_snippet', 'object': snippet, 'source':'wikipedia'})
                                    diets = normalize_diet(snippet)
                                    if diets:
                                        triples.append({'subject': label or subj, 'predicate':'diet_primary', 'object': diets[0], 'source':'normalized'})
                                    for d in diets:
                                        triples.append({'subject': label or subj, 'predicate':'diet', 'object': d, 'source':'normalized'})
                                    break
                    except Exception:
                        pass
                except Exception:
                    pass
            else:
                # fallback to GBIF
                try:
                    gb = query_gbif(display)
                    if gb:
                        if gb.get('canonicalName'):
                            triples.append({'subject': display, 'predicate':'gbif_canonicalName', 'object': gb.get('canonicalName'), 'source':'gbif'})
                        for k in ('kingdom','phylum','class','order','family','genus','species'):
                            if gb.get(k):
                                triples.append({'subject': gb.get('canonicalName') or display, 'predicate':k, 'object': gb.get(k), 'source':'gbif'})
                        if gb.get('usageKey'):
                            triples.append({'subject': gb.get('canonicalName') or display, 'predicate':'gbif_key', 'object': str(gb.get('usageKey')), 'source':'gbif'})
                except Exception:
                    pass
        # After collecting claims/images, force-extract diet snippets from full wiki text
        try:
            snippets = extract_diet_sentences(full_extract, max_snippets=4)
            # dedupe existing diet entries for this subject
            existing_diets = {t['object'] for t in triples if t['subject'] in (display,)}
            for sn in snippets:
                triples.append({'subject': label or subj, 'predicate':'diet_snippet', 'object': sn, 'source':'wikipedia_aggressive'})
                norms = normalize_diet(sn)
                if norms:
                    # add primary if not present
                    if not any(t for t in triples if t['subject'] in (display,) and t['predicate']=='diet_primary'):
                        triples.append({'subject': label or subj, 'predicate':'diet_primary', 'object': norms[0], 'source':'normalized'})
                    for d in norms:
                        triples.append({'subject': label or subj, 'predicate':'diet', 'object': d, 'source':'normalized'})
        except Exception:
            pass

        # small delay to be polite
        sleep(0.5)

    # merge diet_primary: choose single primary per subject
    # Strategy:
    # 1) Prefer sources by explicit priority (infobox-normalized highest)
    # 2) Prefer more specialist diet labels (nectarivore, piscivore, insectivore, etc.) over generalists
    # 3) Prefer an existing `diet_primary` predicate over plain `diet` when source/rank tie
    SOURCE_PRIORITY = [
        'infobox_normalized',
        'wikipedia_infobox',
        'infobox',
        'normalized',
        'wikidata',
        'gbif',
        'wikipedia_aggressive',
        'wikipedia'
    ]

    specialist_priority = [
        'nectarivore','piscivore','insectivore','folivore','frugivore','granivore','fungivore','gumivore','carnivore','scavenger','herbivore','omnivore'
    ]

    subjects = {}
    for t in triples:
        s = t.get('subject')
        subjects.setdefault(s, []).append((t.get('predicate'), t.get('object'), t.get('source','')))

    merged_triples = [t for t in triples if t.get('predicate') != 'diet_primary']

    def pick_primary(items):
        candidates = [c for c in items if c[0] in ('diet_primary','diet')]
        if not candidates:
            return None

        def score_candidate(c):
            p, o, src = c
            # normalize object for matching
            o_low = (o or '').lower()
            # specialist rank (lower is more specialist) - prefer specialist first
            spec_rank = len(specialist_priority)
            for idx, lab in enumerate(specialist_priority):
                if lab in o_low:
                    spec_rank = idx
                    break
            # source rank (lower is better)
            src_rank = SOURCE_PRIORITY.index(src) if src in SOURCE_PRIORITY else len(SOURCE_PRIORITY)
            # predicate preference: existing diet_primary preferred (lower better)
            pred_pref = 0 if p == 'diet_primary' else 1
            # final sort tuple: specialist first, then source, then predicate
            return (spec_rank, src_rank, pred_pref)

        chosen = sorted(candidates, key=score_candidate)[0]
        return chosen[1]

    for subj, items in subjects.items():
        primary = pick_primary(items)
        if primary:
            merged_triples.append({'subject': subj, 'predicate': 'diet_primary', 'object': primary, 'source': 'merged'})

    triples = merged_triples

    # write CSV
    csv_path = 'knowledge_graph_primate.csv'
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['subject','predicate','object','source'])
        for t in triples:
            writer.writerow([t['subject'], t['predicate'], t['object'], t.get('source','')])

    # write JSON
    json_path = 'knowledge_graph_primate.json'
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(triples, f, ensure_ascii=False, indent=2)

    # build GraphML
    G = nx.DiGraph()
    for t in triples:
        s = t['subject']
        o = t['object']
        pred = t['predicate']
        G.add_node(s)
        G.add_node(o)
        G.add_edge(s, o, predicate=pred, source=t.get('source',''))

    graphml_path = 'knowledge_graph_primate.graphml'
    nx.write_graphml(G, graphml_path)

    print('Wrote:', csv_path, json_path, graphml_path)
    print('Triples count:', len(triples))
