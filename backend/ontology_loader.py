"""Simple ontology loader and TTL exporter for the primate ontology.

Usage:
  python backend/ontology_loader.py --input ../ontology/primate_ontology.json --out ../ontology/primate_ontology.ttl

This script is intentionally lightweight (no external dependencies) and produces a Turtle stub that can
be reviewed or used as a starting point for RDF/OWL tooling.
"""
import json
import argparse
import os


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def to_ttl(data):
    ont_iri = data.get('ontology', {}).get('iri', 'http://example.org/primate-kg')
    lines = []
    lines.append('@prefix ex: <{}#> .'.format(ont_iri))
    lines.append('@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .')
    lines.append('@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .')
    lines.append('')
    # classes
    for c in data.get('classes', []):
        cid = c.get('id')
        label = c.get('label', cid)
        desc = c.get('description', '')
        lines.append('ex:{} a rdfs:Class ;'.format(cid))
        lines.append('  rdfs:label "{}" ;'.format(label))
        if desc:
            lines.append('  rdfs:comment "{}" ;'.format(desc.replace('"', '\"')))
        lines.append('  .')
        lines.append('')
    # properties
    for p in data.get('properties', []):
        pid = p.get('id')
        dom = p.get('domain')
        ran = p.get('range')
        label = p.get('label', pid)
        desc = p.get('description', '')
        lines.append('ex:{} a rdf:Property ;'.format(pid))
        lines.append('  rdfs:label "{}" ;'.format(label))
        if dom:
            lines.append('  rdfs:domain ex:{} ;'.format(dom))
        if ran:
            # if range looks like xsd: prefix, keep as-is, else ex:Class
            if ':' in ran and ran.split(':')[0] == 'xsd':
                lines.append('  rdfs:range {} ;'.format(ran))
            else:
                lines.append('  rdfs:range ex:{} ;'.format(ran))
        if desc:
            lines.append('  rdfs:comment "{}" ;'.format(desc.replace('"', '\"')))
        lines.append('  .')
        lines.append('')

    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', '-i', required=True)
    parser.add_argument('--out', '-o', required=False)
    args = parser.parse_args()

    data = load_json(args.input)
    ttl = to_ttl(data)
    if args.out:
        out_path = args.out
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(ttl)
        print('Wrote TTL to', out_path)
    else:
        print(ttl)


if __name__ == '__main__':
    main()
import json
import os

ROOT = os.path.dirname(os.path.dirname(__file__))
ONTO_PATH = os.path.join(ROOT, 'knowledge-graph', 'ontology.json')


def load_ontology():
    """Load ontology JSON and return as dictionary."""
    with open(ONTO_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


if __name__ == '__main__':
    o = load_ontology()
    print('Loaded ontology:', o.get('ontology', {}).get('name'), 'version', o.get('ontology', {}).get('version'))
