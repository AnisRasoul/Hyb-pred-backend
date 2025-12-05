"""
Flask application factory
"""
from flask import Flask
from flask_cors import CORS
import logging
import os

from app.config.config import config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app(config_name='default'):
    """
    Application factory function
    
    Args:
        config_name: Configuration name (development, production, testing)
    
    Returns:
        Flask application instance
    """
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": app.config['CORS_ORIGINS']}})
    
    # Register blueprints
    from app.routes.plant_routes import plant_bp
    from app.routes.cluster_routes import cluster_bp
    from app.routes.health_routes import health_bp
    
    app.register_blueprint(health_bp, url_prefix='/api')
    app.register_blueprint(plant_bp, url_prefix='/api')
    app.register_blueprint(cluster_bp, url_prefix='/api')
    
    # Load models on startup
    with app.app_context():
        from app.models.ml_model import MLModel
        MLModel.load_models()
    
    logger.info(f"Flask app created with config: {config_name}")
    
    return app
