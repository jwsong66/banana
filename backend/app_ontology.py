from flask import Flask, jsonify, send_file
from backend.ontology_loader import load_ontology

app = Flask(__name__)

@app.route('/api/ontology')
def get_ontology():
    ont = load_ontology()
    return jsonify(ont)

@app.route('/api/ontology/file')
def get_ontology_file():
    # serve the JSON file directly
    return send_file('knowledge-graph/ontology.json', mimetype='application/json')

if __name__ == '__main__':
    app.run(port=5001, debug=True)
