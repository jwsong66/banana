from flask import Flask, jsonify
from flask_cors import CORS
import time

app = Flask(__name__)
CORS(app)

# Mock Neo4j data
def get_neo4j_simulation():
    return {
        "nodes": [
            {"id": "1", "label": "Chimpanzee", "type": "species", "family": "Hominidae", "description": "Closest relative to humans"},
            {"id": "2", "label": "Gorilla", "type": "species", "family": "Hominidae", "description": "Largest primate"},
            {"id": "3", "label": "Orangutan", "type": "species", "family": "Hominidae", "description": "Lives in Southeast Asia"},
            {"id": "4", "label": "Human", "type": "species", "family": "Hominidae", "description": "Homo sapiens"},
            {"id": "5", "label": "Lemur", "type": "species", "family": "Lemuridae", "description": "Endemic to Madagascar"}
        ],
        "edges": [
            {"source": "1", "target": "4", "type": "closest_relative", "label": "Closest Relative"},
            {"source": "2", "target": "4", "type": "distant_relative", "label": "Distant Relative"},
            {"source": "3", "target": "1", "type": "same_family", "label": "Same Family"},
            {"source": "5", "target": "1", "type": "different_family", "label": "Different Family"}
        ]
    }

@app.route('/')
def home():
    return jsonify({
        "message": "🍌 Banana Adventure Backend (Development Mode)",
        "status": "running",
        "mode": "simulation",
        "neo4j": "not_required",
        "endpoints": {
            "health": "/api/health",
            "graph": "/api/graph",
            "species": "/api/species",
            "auth": "/api/auth/login"
        }
    })

@app.route('/api/health')
def health():
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "mode": "development_simulation"
    })

@app.route('/api/graph')
def graph():
    return jsonify(get_neo4j_simulation())

@app.route('/api/species')
def species():
    return jsonify([
        {
            "id": 1,
            "name": "Chimpanzee",
            "scientific_name": "Pan troglodytes",
            "habitat": "African rainforests",
            "conservation_status": "Endangered",
            "intelligence": "High"
        },
        {
            "id": 2,
            "name": "Gorilla",
            "scientific_name": "Gorilla gorilla",
            "habitat": "African mountain forests",
            "conservation_status": "Endangered",
            "intelligence": "High"
        },
        {
            "id": 3,
            "name": "Orangutan",
            "scientific_name": "Pongo pygmaeus",
            "habitat": "Borneo and Sumatra",
            "conservation_status": "Critically Endangered",
            "intelligence": "High"
        }
    ])

@app.route('/api/auth/login', methods=['POST'])
def login():
    return jsonify({
        "message": "Login successful (simulation)",
        "token": "dev-jwt-token-simulation",
        "user": {
            "id": "dev-user-001",
            "username": "developer",
            "avatar": "monkey.png",
            "banana_coins": 100
        }
    })

if __name__ == '__main__':
    print("=" * 50)
    print("🍌 Banana Adventure - Development Server")
    print("=" * 50)
    print("Mode: Simulation (No Neo4j required)")
    print("URL: http://localhost:5000")
    print("API: http://localhost:5000/api/health")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)