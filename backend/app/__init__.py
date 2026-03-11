from flask import Flask
from flask_cors import CORS
from flask_restx import Api

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    api = Api(
        app,
        version='1.0',
        title='Banana Adventure API',
        description='API for Banana Adventure Game',
        doc='/api/docs'
    )
    
    return app