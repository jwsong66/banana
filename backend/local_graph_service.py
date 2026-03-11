from flask import Flask, jsonify, request
from flask_cors import CORS
import rdflib
import os

app = Flask(__name__)
CORS(app)

GRAPH = rdflib.Graph()

@app.route('/load-ttl', methods=['POST'])
def load_ttl():
    data = request.json or {}
    path = data.get('path', '../ontology/sample_triples.ttl')
    full = os.path.join(os.getcwd(), path)
    if not os.path.exists(full):
        return jsonify({'error': 'file not found', 'path': full}), 400
    GRAPH.parse(full, format='turtle')
    return jsonify({'status': 'loaded', 'triples': len(GRAPH)})

@app.route('/count')
def count():
    return jsonify({'triples': len(GRAPH)})

@app.route('/query', methods=['GET'])
def query():
    # simple sparql query pass-through (GET param 'q')
    q = request.args.get('q')
    if not q:
        return jsonify({'error': 'missing q parameter'}), 400
    res = []
    try:
        for row in GRAPH.query(q):
            res.append([str(x) for x in row])
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    return jsonify({'rows': res})

@app.route('/species/<name>')
def species(name):
    # return triples where subject matches species node (by local name)
    subj = rdflib.URIRef(f'http://example.org/primate-kg#species_{name.replace(" ","_")}')
    out = []
    for p,o in GRAPH.predicate_objects(subj):
        out.append({'predicate': str(p), 'object': str(o)})
    return jsonify({'subject': str(subj), 'triples': out})

def run(port=5001):
    app.run(host='127.0.0.1', port=port)

if __name__ == '__main__':
    run()
