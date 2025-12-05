"""Routes package"""
from app.routes.plant_routes import plant_bp
from app.routes.cluster_routes import cluster_bp
from app.routes.health_routes import health_bp

__all__ = ['plant_bp', 'cluster_bp', 'health_bp']
