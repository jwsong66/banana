"""Map `knowledge_graph_primate.csv` fields to ontology and produce TTL sample triples.

Usage:
  python backend/map_csv_to_ontology.py --input ../knowledge_graph_primate.csv --out ../ontology/sample_triples.ttl --limit 200
"""
import csv
import argparse
import re
import os


PREFIX = {
    'ex': 'http://example.org/primate-kg#',
}


def slug(s):
    s = s.strip()
    s = s.replace(' ', '_')
    s = re.sub(r'[^\w\-\.:]', '', s)
    return s


def map_predicate(p):
    # map CSV predicate -> ontology property (prefixed)
    m = {
        'scientific_name': 'ex:scientificName',
        'image': 'ex:image',
        'gbif_key': 'ex:gbifKey',
        'gbifKey': 'ex:gbifKey',
        'diet': 'ex:hasDiet',
        'diet_primary': 'ex:dietPrimary',
        'isKindOf': 'ex:isKindOf',
        'parent_taxon': 'ex:isKindOf',
        'parent_taxon_qid': 'ex:isKindOf',
        'livesIn': 'ex:livesIn',
        'scientificName': 'ex:scientificName',
        'source': 'ex:source',
    }
    return m.get(p, None)


def node_uri(subject):
    # simple URI for species or entity
    sid = slug(subject)
    return f"ex:species_{sid}"


def literal_obj(obj):
    # try to detect numeric
    if obj is None:
        return None
    obj = obj.strip()
    if obj == '':
        return None
    if re.match(r'^\d+$', obj):
        return obj
    # escape quotes
    obj = obj.replace('"', '\\"')
    return f'"{obj}"'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', '-i', required=True)
    parser.add_argument('--out', '-o', required=True)
    parser.add_argument('--limit', '-n', type=int, default=500)
    args = parser.parse_args()

    triples = []
    with open(args.input, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(reader):
            if len(triples) >= args.limit:
                break
            s = r.get('subject','').strip()
            p = r.get('predicate','').strip()
            o = r.get('object','').strip()
            src = r.get('source','').strip()

            prop = map_predicate(p)
            if prop:
                subj_uri = node_uri(s)
                # object handling: if diet or known object types map to resource or literal
                if prop in ('ex:hasDiet','ex:dietPrimary'):
                    # diet nodes as ex:diet_<slug>
                    diet_id = slug(o)
                    obj_uri = f'ex:diet_{diet_id}'
                    triples.append((subj_uri, prop, obj_uri))
                    # also add label for diet
                    triples.append((obj_uri, 'rdfs:label', literal_obj(o)))
                elif prop in ('ex:isKindOf',):
                    # map parent taxon qid or name into species URI if looks like name
                    if o.startswith('Q'):
                        # use qid literal for now
                        triples.append((subj_uri, prop, literal_obj(o)))
                    else:
                        obj_uri = node_uri(o)
                        triples.append((subj_uri, prop, obj_uri))
                elif prop in ('ex:scientificName','ex:image','ex:gbifKey'):
                    val = literal_obj(o)
                    if val:
                        triples.append((subj_uri, prop, val))
                else:
                    val = literal_obj(o)
                    if val:
                        triples.append((subj_uri, prop, val))
            else:
                # fallback: generic relation to Entity with literal
                subj_uri = node_uri(s)
                val = literal_obj(o)
                if val:
                    triples.append((subj_uri, 'ex:relatedTo', val))

    # write TTL
    out_dir = os.path.dirname(args.out)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    with open(args.out, 'w', encoding='utf-8') as w:
        w.write('@prefix ex: <http://example.org/primate-kg#> .\n')
        w.write('@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n')
        w.write('\n')
        for t in triples:
            s,p,o = t
            if o is None:
                continue
            # if object is literal without datatype, it's already quoted
            w.write(f'{s} {p} {o} .\n')

    print('Wrote', len(triples), 'triples to', args.out)


if __name__ == '__main__':
    main()
