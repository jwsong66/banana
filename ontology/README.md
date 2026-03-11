# Primate Ontology

This folder contains a minimal primate ontology used by the project.

- `primate_ontology.json`: JSON description of core classes and properties.
- `primate_ontology.ttl`: OWL/Turtle representation (generated from the JSON schema).

Use these files as the canonical schema when mapping extracted triples into the graph database.

Generating/validating TTL:

```bash
python backend/ontology_loader.py --input ontology/primate_ontology.json --out ontology/primate_ontology.ttl
# Or validate with an RDF tool like rapper (RDFLib, Jena) if installed
```

