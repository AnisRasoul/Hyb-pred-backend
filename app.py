from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Global variables for models and data
kmeans_model = None
X_features = None
df_reduced = None
cluster_labels = None
numeric_cols = None

def load_models():
    """Load all pre-trained models and data at startup"""
    global kmeans_model, X_features, df_reduced, cluster_labels, numeric_cols
    
    try:
        model_path = os.path.dirname(__file__) if os.path.dirname(__file__) else '.'
        
        logger.info("Loading models and data...")
        kmeans_model = joblib.load(os.path.join(model_path, 'kmeans_model.pkl'))
        X_features = joblib.load(os.path.join(model_path, 'X_features.pkl'))
        df_reduced = joblib.load(os.path.join(model_path, 'df_reduced.pkl'))
        cluster_labels = joblib.load(os.path.join(model_path, 'cluster_labels.pkl'))
        numeric_cols = joblib.load(os.path.join(model_path, 'numeric_cols.pkl'))
        
        logger.info(f"Successfully loaded models. Plants: {len(df_reduced)}, Clusters: {len(np.unique(cluster_labels))}")
        logger.info(f"Feature dimensions: {X_features.shape}")
        logger.info(f"Numeric columns: {numeric_cols}")
        
    except Exception as e:
        logger.error(f"Error loading models: {str(e)}")
        raise

def search_plants(query, df):
    """Search plants by partial name match (case-insensitive)"""
    query_lower = query.lower()
    matching_plants = df[df['Genus'].str.lower().str.contains(query_lower, na=False)]['Genus'].tolist()
    return sorted(matching_plants)

def get_plant_hybridization(plant_name, df, labels, numeric_cols, X_combined, top_k=3):
    """Get hybridization info and nearest neighbors for a plant"""
    # Case-insensitive search
    plant_idx = df[df['Genus'].str.lower() == plant_name.lower()].index
    
    if len(plant_idx) == 0:
        return None
    
    plant_idx = plant_idx[0]
    
    # Get plant data
    plant_row = df.iloc[plant_idx]
    cluster = int(labels[plant_idx])
    hyb_score = float(plant_row['HybProp']) if pd.notna(plant_row['HybProp']) else 0.0
    climate_zone = str(plant_row.get('ClimateZone', 'Unknown')) if 'ClimateZone' in df.columns else 'Unknown'
    
    # Get features
    features = X_combined.iloc[plant_idx].values.tolist()
    features = [float(f) for f in features]
    
    # Find nearest neighbors by Euclidean distance
    plant_features = X_combined.iloc[plant_idx].values
    distances = []
    
    for idx in range(len(X_combined)):
        if idx != plant_idx:
            dist = float(np.linalg.norm(plant_features - X_combined.iloc[idx].values))
            distances.append({
                'idx': idx,
                'plant': df.iloc[idx]['Genus'],
                'distance': dist,
                'cluster': int(labels[idx]),
                'climate_zone': str(df.iloc[idx].get('ClimateZone', 'Unknown')) if 'ClimateZone' in df.columns else 'Unknown'
            })
    
    # Sort by distance and get top k
    distances.sort(key=lambda x: x['distance'])
    closest_plants = [
        {
            'plant': d['plant'],
            'distance': d['distance'],
            'cluster': d['cluster'],
            'climate_zone': d['climate_zone']
        }
        for d in distances[:top_k]
    ]
    
    return {
        'plant': plant_row['Genus'],
        'cluster': cluster,
        'hybridization_score': hyb_score,
        'climate_zone': climate_zone,
        'features': features,
        'closest_plants': closest_plants
    }

def hybridization_distance(plantA, plantB, df, X, labels):
    """Calculate distance and compatibility between two plants"""
    # Case-insensitive search
    idx_a = df[df['Genus'].str.lower() == plantA.lower()].index
    idx_b = df[df['Genus'].str.lower() == plantB.lower()].index
    
    if len(idx_a) == 0 or len(idx_b) == 0:
        return None
    
    idx_a = idx_a[0]
    idx_b = idx_b[0]
    
    # Get features and calculate distance
    vec_a = X.iloc[idx_a].values
    vec_b = X.iloc[idx_b].values
    distance = float(np.linalg.norm(vec_a - vec_b))
    
    # Get clusters
    cluster_a = int(labels[idx_a])
    cluster_b = int(labels[idx_b])
    same_cluster = cluster_a == cluster_b
    
    # Determine compatibility
    if same_cluster and distance < 2.0:
        compatibility = "High"
    elif not same_cluster and distance < 3.0:
        compatibility = "High"
    elif same_cluster and distance < 4.0:
        compatibility = "Medium"
    else:
        compatibility = "Low"
    
    return {
        'plant_a': df.iloc[idx_a]['Genus'],
        'plant_b': df.iloc[idx_b]['Genus'],
        'distance': distance,
        'cluster_a': cluster_a,
        'cluster_b': cluster_b,
        'same_cluster': same_cluster,
        'compatibility': compatibility
    }

# ============ API ENDPOINTS ============

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        return jsonify({
            'status': 'healthy',
            'total_plants': int(len(df_reduced)),
            'num_clusters': int(len(np.unique(cluster_labels)))
        })
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/plants', methods=['GET'])
def get_all_plants():
    """Get list of all plant genus names (sorted alphabetically)"""
    try:
        plants = sorted(df_reduced['Genus'].tolist())
        return jsonify({
            'plants': plants,
            'count': len(plants)
        })
    except Exception as e:
        logger.error(f"Error getting plants: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/plants/search', methods=['GET'])
def search_plants_endpoint():
    """Search plants by partial name match (case-insensitive)"""
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({'error': 'Query parameter "q" is required'}), 400
        
        plants = search_plants(query, df_reduced)
        return jsonify({
            'plants': plants,
            'count': len(plants)
        })
    except Exception as e:
        logger.error(f"Error searching plants: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze/<plant_name>', methods=['GET'])
def analyze_plant(plant_name):
    """Analyze single plant, return cluster, hybridization score, and nearest neighbors"""
    try:
        top_k = int(request.args.get('top_k', 3))
        
        result = get_plant_hybridization(
            plant_name, df_reduced, cluster_labels, numeric_cols, X_features, top_k
        )
        
        if result is None:
            return jsonify({'error': f'Plant "{plant_name}" not found'}), 404
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error analyzing plant: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/compare', methods=['POST'])
def compare_plants():
    """Compare two plants and calculate compatibility"""
    try:
        data = request.get_json()
        
        if not data or 'plant_a' not in data or 'plant_b' not in data:
            return jsonify({'error': 'Both "plant_a" and "plant_b" are required'}), 400
        
        plant_a = data['plant_a']
        plant_b = data['plant_b']
        
        result = hybridization_distance(plant_a, plant_b, df_reduced, X_features, cluster_labels)
        
        if result is None:
            return jsonify({'error': 'One or both plants not found'}), 404
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error comparing plants: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/cluster/<int:cluster_id>', methods=['GET'])
def get_cluster_info(cluster_id):
    """Get all plants in a cluster with statistics"""
    try:
        if cluster_id < 0 or cluster_id >= len(np.unique(cluster_labels)):
            return jsonify({'error': f'Cluster ID must be between 0 and {len(np.unique(cluster_labels))-1}'}), 400
        
        # Get plants in cluster
        cluster_mask = cluster_labels == cluster_id
        cluster_df = df_reduced[cluster_mask]
        
        plants = sorted(cluster_df['Genus'].tolist())
        
        # Calculate statistics
        avg_hyb_score = float(cluster_df['HybProp'].mean()) if 'HybProp' in cluster_df.columns else 0.0
        
        # Climate zone distribution
        climate_zones = {}
        if 'ClimateZone' in cluster_df.columns:
            climate_counts = cluster_df['ClimateZone'].value_counts()
            climate_zones = {str(k): int(v) for k, v in climate_counts.items()}
        
        return jsonify({
            'cluster_id': cluster_id,
            'plant_count': len(plants),
            'plants': plants,
            'avg_hybridization_score': avg_hyb_score,
            'climate_zones': climate_zones
        })
    except Exception as e:
        logger.error(f"Error getting cluster info: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/batch/analyze', methods=['POST'])
def batch_analyze():
    """Analyze multiple plants at once"""
    try:
        data = request.get_json()
        
        if not data or 'plants' not in data:
            return jsonify({'error': '"plants" array is required'}), 400
        
        plants = data['plants']
        
        if not isinstance(plants, list):
            return jsonify({'error': '"plants" must be an array'}), 400
        
        results = []
        for plant_name in plants:
            result = get_plant_hybridization(
                plant_name, df_reduced, cluster_labels, numeric_cols, X_features, top_k=3
            )
            if result:
                results.append(result)
            else:
                results.append({
                    'plant': plant_name,
                    'error': 'Plant not found'
                })
        
        return jsonify({'results': results})
    except Exception as e:
        logger.error(f"Error in batch analyze: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Return global statistics about the dataset"""
    try:
        # Cluster sizes
        unique_clusters, counts = np.unique(cluster_labels, return_counts=True)
        cluster_sizes = {int(c): int(count) for c, count in zip(unique_clusters, counts)}
        
        # Climate zones
        climate_zones = {}
        if 'ClimateZone' in df_reduced.columns:
            climate_counts = df_reduced['ClimateZone'].value_counts()
            climate_zones = {str(k): int(v) for k, v in climate_counts.items()}
        
        # Average hybridization score
        avg_hyb_score = float(df_reduced['HybProp'].mean()) if 'HybProp' in df_reduced.columns else 0.0
        
        return jsonify({
            'total_plants': int(len(df_reduced)),
            'num_clusters': int(len(unique_clusters)),
            'cluster_sizes': cluster_sizes,
            'climate_zones': climate_zones,
            'avg_hybridization_score': avg_hyb_score
        })
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Load models at startup
    load_models()
    
    # Run the Flask app
    logger.info("Starting Flask server on 0.0.0.0:5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
