"""
Plant Routes
API endpoints for plant search, analysis, and comparison
"""
from flask import Blueprint, request, jsonify
import logging

from app.controllers.plant_controller import PlantController

logger = logging.getLogger(__name__)

plant_bp = Blueprint('plant', __name__)


@plant_bp.route('/plants', methods=['GET'])
def get_all_plants():
    """
    Get all plant genus names (sorted alphabetically)
    
    Returns:
        JSON response with plant list and count
    """
    try:
        result = PlantController.get_all_plants()
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting plants: {str(e)}")
        return jsonify({'error': str(e)}), 500


@plant_bp.route('/plants/search', methods=['GET'])
def search_plants():
    """
    Search plants by partial name match (case-insensitive)
    
    Query Parameters:
        q (required): Search query string
    
    Returns:
        JSON response with matching plants
    """
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({'error': 'Query parameter "q" is required'}), 400
        
        result = PlantController.search_plants_by_query(query)
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error searching plants: {str(e)}")
        return jsonify({'error': str(e)}), 500


@plant_bp.route('/analyze/<plant_name>', methods=['GET'])
def analyze_plant(plant_name):
    """
    Analyze single plant with cluster info and nearest neighbors
    
    Path Parameters:
        plant_name: Name of the plant to analyze
    
    Query Parameters:
        top_k (optional): Number of nearest neighbors (default: 3)
    
    Returns:
        JSON response with plant analysis
    """
    try:
        top_k = int(request.args.get('top_k', 3))
        
        result = PlantController.analyze_plant(plant_name, top_k)
        
        if result is None:
            return jsonify({'error': f'Plant "{plant_name}" not found'}), 404
        
        return jsonify(result), 200
        
    except ValueError:
        return jsonify({'error': 'Invalid value for top_k parameter'}), 400
    except Exception as e:
        logger.error(f"Error analyzing plant: {str(e)}")
        return jsonify({'error': str(e)}), 500


@plant_bp.route('/compare', methods=['POST'])
def compare_plants():
    """
    Compare two plants and calculate compatibility
    
    Request Body:
        {
            "plant_a": "string",
            "plant_b": "string"
        }
    
    Returns:
        JSON response with comparison results
    """
    try:
        data = request.get_json()
        
        if not data or 'plant_a' not in data or 'plant_b' not in data:
            return jsonify({'error': 'Both "plant_a" and "plant_b" are required'}), 400
        
        plant_a = data['plant_a']
        plant_b = data['plant_b']
        
        result = PlantController.compare_plants(plant_a, plant_b)
        
        if result is None:
            return jsonify({'error': 'One or both plants not found'}), 404
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error comparing plants: {str(e)}")
        return jsonify({'error': str(e)}), 500


@plant_bp.route('/batch/analyze', methods=['POST'])
def batch_analyze():
    """
    Analyze multiple plants at once
    
    Request Body:
        {
            "plants": ["plant1", "plant2", ...]
        }
    
    Returns:
        JSON response with analysis results for each plant
    """
    try:
        data = request.get_json()
        
        if not data or 'plants' not in data:
            return jsonify({'error': '"plants" array is required'}), 400
        
        plants = data['plants']
        
        if not isinstance(plants, list):
            return jsonify({'error': '"plants" must be an array'}), 400
        
        result = PlantController.batch_analyze_plants(plants)
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error in batch analyze: {str(e)}")
        return jsonify({'error': str(e)}), 500
