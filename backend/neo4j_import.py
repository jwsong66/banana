"""
Neo4j import helper for primate KG.

Usage:
  - Set environment variables: NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
  - Run: python backend/neo4j_import.py

Behavior:
  - Reads `knowledge_graph_primate.csv` in repo root
  - Creates `:Species`, `:Diet`, and generic `:Entity` nodes as needed
  - Creates relationships for predicates (e.g., `:hasDiet`, `:isKindOf`, generic `:RELATED_TO`)
  - For common predicates like `scientific_name`, `image`, `gbif_key` it sets node properties

The script is defensive: if NEO4J_* env vars are missing, it prints instructions and exits.
"""
import os
import csv
from neo4j import GraphDatabase
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(__file__))
KG_CSV = os.path.join(REPO_ROOT, 'knowledge_graph_primate.csv')

NEO4J_URI = os.environ.get('NEO4J_URI')
NEO4J_USER = os.environ.get('NEO4J_USER')
NEO4J_PASSWORD = os.environ.get('NEO4J_PASSWORD')


def ensure_env():
    if not (NEO4J_URI and NEO4J_USER and NEO4J_PASSWORD):
        print('NEO4J connection info not found in environment.')
        print('Set NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD and re-run.')
        print('Example:')
        print('  set NEO4J_URI=bolt://localhost:7687')
        print('  set NEO4J_USER=neo4j')
        print('  set NEO4J_PASSWORD=secret')
        sys.exit(0)


def predicate_to_rel(pred):
    # map known predicates to relationship names
    mapping = {
        'hasDiet': 'HAS_DIET',
        'diet': 'HAS_DIET',
        'diet_primary': 'HAS_PRIMARY_DIET',
        'isKindOf': 'IS_KIND_OF',
        'parent_taxon_qid': 'PARENT_TAXON',
        'parent_taxon': 'PARENT_TAXON',
        'scientific_name': 'HAS_NAME',
        'image': 'HAS_IMAGE',
        'gbif_key': 'HAS_GBIF',
    }
    return mapping.get(pred, None)


def import_triples(driver, triples):
    with driver.session() as session:
        def tx_func(tx, batch):
            for t in batch:
                s = t.get('subject') or ''
                p = t.get('predicate') or ''
                o = t.get('object') or ''
                src = t.get('source') or ''

                # common properties
                if p in ('scientific_name', 'image', 'gbif_key'):
                    # set as property on subject node (label Species if appears like species)
                    cy = (
                        'MERGE (a:Species {name: $s}) '
                        'SET a.`%s` = $o, a.updated = timestamp()'
                    ) % p
                    tx.run(cy, s=s, o=o)
                    continue

                # diet handling
                if p in ('diet','diet_primary'):
                    rel = 'HAS_DIET'
                    # create species node and diet node, then relationship
                    cy = (
                        'MERGE (sp:Species {name: $s}) '
                        'MERGE (d:Diet {name: $o}) '
                        'MERGE (sp)-[r:%s]->(d) '
                        'SET r.source = $src, r.updated = timestamp()'
                    ) % rel
                    tx.run(cy, s=s, o=o, src=src)
                    # if diet_primary, mark property on relationship
                    if p == 'diet_primary':
                        tx.run(
                            'MATCH (sp:Species {name:$s})-[r:HAS_DIET]->(d:Diet {name:$o}) SET r.primary = true',
                            s=s, o=o)
                    continue

                # generic object as node and relation
                rel = predicate_to_rel(p)
                if rel:
                    cy = (
                        'MERGE (sp:Species {name: $s}) '
                        'MERGE (oNode:Entity {name: $o}) '
                        'MERGE (sp)-[r:%s]->(oNode) '
                        'SET r.source = $src, r.predicate = $p, r.updated = timestamp()'
                    ) % rel
                    tx.run(cy, s=s, o=o, src=src, p=p)
                    continue

                # fallback: create generic relationship
                tx.run(
                    'MERGE (a:Entity {name:$s}) MERGE (b:Entity {name:$o}) ' 
                    'MERGE (a)-[r:RELATED_TO {predicate:$p}]->(b) SET r.source=$src',
                    s=s, o=o, p=p, src=src)

        # batch in groups
        batch = []
        for t in triples:
            batch.append(t)
            if len(batch) >= 50:
                session.write_transaction(tx_func, batch)
                batch = []
        if batch:
            session.write_transaction(tx_func, batch)


def read_triples_from_csv(path):
    triples = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            triples.append({'subject': r.get('subject',''), 'predicate': r.get('predicate',''), 'object': r.get('object',''), 'source': r.get('source','')})
    return triples


def main():
    ensure_env()
    triples = read_triples_from_csv(KG_CSV)
    print('Read', len(triples), 'triples from', KG_CSV)
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    try:
        import_triples(driver, triples)
        print('Import complete.')
    finally:
        driver.close()


if __name__ == '__main__':
    main()
