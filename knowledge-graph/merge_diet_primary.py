import os
import json
import csv
import networkx as nx
from collections import defaultdict

# priority of sources (higher first)
SOURCE_PRIORITY = [
    'infobox_normalized',
    'infobox',
    'infobox_normalized',
    'normalized',
    'wikipedia_infobox',
    'wikipedia_aggressive',
    'wikipedia',
    'gbif',
]

JPATH = '../knowledge_graph_primate.json'
CSV_PATH = '../knowledge_graph_primate.csv'
GRAPHML_PATH = '../knowledge_graph_primate.graphml'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
JPATH = os.path.join(ROOT, 'knowledge_graph_primate.json')
CSV_PATH = os.path.join(ROOT, 'knowledge_graph_primate.csv')
GRAPHML_PATH = os.path.join(ROOT, 'knowledge_graph_primate.graphml')


def load_triples(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def choose_primary(triples_for_subject):
    # triples_for_subject: list of (predicate, object, source)
    # prefer existing diet_primary if its source high-priority
    candidates = []
    for p, o, s in triples_for_subject:
        if p in ('diet_primary', 'diet'):
            candidates.append((p, o, s))
    if not candidates:
        return None
    # sort candidates by source priority and whether predicate is diet_primary (prefer existing diet_primary)
    def score(c):
        p, o, s = c
        src_idx = SOURCE_PRIORITY.index(s) if s in SOURCE_PRIORITY else len(SOURCE_PRIORITY)
        prim_bonus = 0 if p == 'diet_primary' else 1
        return (src_idx, prim_bonus)
    chosen = sorted(candidates, key=score)[0]
    return chosen[1]


def main():
    data = load_triples(JPATH)
    subjects = defaultdict(list)
    others = []
    for t in data:
        s = t.get('subject')
        p = t.get('predicate')
        o = t.get('object')
        src = t.get('source','')
        subjects[s].append((p,o,src))

    # build new triples: remove existing diet_primary, then add merged diet_primary
    new_triples = []
    for s, items in subjects.items():
        # keep non-diet_primary triples
        for p,o,src in items:
            if p == 'diet_primary':
                continue
            new_triples.append({'subject':s,'predicate':p,'object':o,'source':src})
        primary = choose_primary(items)
        if primary:
            new_triples.append({'subject':s,'predicate':'diet_primary','object':primary,'source':'merged'})

    # write JSON
    with open(JPATH, 'w', encoding='utf-8') as f:
        json.dump(new_triples, f, ensure_ascii=False, indent=2)

    # write CSV
    with open(CSV_PATH, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['subject','predicate','object','source'])
        for t in new_triples:
            writer.writerow([t['subject'], t['predicate'], t['object'], t.get('source','')])

    # write GraphML
    G = nx.DiGraph()
    for t in new_triples:
        s = t['subject']
        o = t['object']
        pred = t['predicate']
        G.add_node(s)
        G.add_node(o)
        G.add_edge(s, o, predicate=pred, source=t.get('source',''))
    nx.write_graphml(G, GRAPHML_PATH)

    print('Merged and wrote', CSV_PATH, JPATH, GRAPHML_PATH)


if __name__ == '__main__':
    main()
