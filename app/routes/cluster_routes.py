"""
Cluster Routes
API endpoints for cluster analysis
"""
from flask import Blueprint, jsonify
import logging

from app.controllers.cluster_controller import ClusterController

logger = logging.getLogger(__name__)

cluster_bp = Blueprint('cluster', __name__)


@cluster_bp.route('/cluster/<int:cluster_id>', methods=['GET'])
def get_cluster_info(cluster_id):
    """
    Get all plants in a cluster with statistics
    
    Path Parameters:
        cluster_id: ID of the cluster (0-17)
    
    Returns:
        JSON response with cluster information
    """
    try:
        result = ClusterController.get_cluster_info(cluster_id)
        
        if result is None:
            return jsonify({
                'error': f'Cluster ID must be between 0 and 17'
            }), 400
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting cluster info: {str(e)}")
        return jsonify({'error': str(e)}), 500
