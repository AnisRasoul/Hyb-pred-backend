"""
Health and Status Routes
API endpoints for health checks and system status
"""
from flask import Blueprint, jsonify
import logging

from app.controllers.cluster_controller import ClusterController

logger = logging.getLogger(__name__)

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    
    Returns basic system status and statistics
    """
    try:
        stats = ClusterController.get_global_stats()
        
        return jsonify({
            'status': 'healthy',
            'total_plants': stats['total_plants'],
            'num_clusters': stats['num_clusters']
        }), 200
        
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@health_bp.route('/stats', methods=['GET'])
def get_statistics():
    """
    Get global statistics about the dataset
    
    Returns comprehensive statistics including cluster sizes,
    climate zones, and average hybridization scores
    """
    try:
        stats = ClusterController.get_global_stats()
        return jsonify(stats), 200
        
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return jsonify({'error': str(e)}), 500
