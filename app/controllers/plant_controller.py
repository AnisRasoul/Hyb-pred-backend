"""
Plant Controller
Business logic for plant-related operations
"""
import numpy as np
import pandas as pd
from flask import current_app

from app.models.ml_model import MLModel
from app.utils.helpers import (
    search_plants, get_plant_index, calculate_euclidean_distance,
    determine_compatibility, get_climate_zone, get_hybridization_score,
    convert_to_json_serializable
)


class PlantController:
    """Controller for plant operations"""
    
    @staticmethod
    def get_all_plants():
        """
        Get all plant names sorted alphabetically
        
        Returns:
            dict: Plants list and count
        """
        df = MLModel.get_dataframe()
        plants = sorted(df['Genus'].tolist())
        
        return {
            'plants': plants,
            'count': len(plants)
        }
    
    @staticmethod
    def search_plants_by_query(query):
        """
        Search plants by partial name match
        
        Args:
            query: Search query string
        
        Returns:
            dict: Matching plants list and count
        """
        df = MLModel.get_dataframe()
        plants = search_plants(query, df)
        
        return {
            'plants': plants,
            'count': len(plants)
        }
    
    @staticmethod
    def analyze_plant(plant_name, top_k=3):
        """
        Analyze a single plant with cluster info and nearest neighbors
        
        Args:
            plant_name: Name of the plant to analyze
            top_k: Number of nearest neighbors to return
        
        Returns:
            dict: Plant analysis data or None if not found
        """
        df = MLModel.get_dataframe()
        X_features = MLModel.get_features()
        cluster_labels = MLModel.get_cluster_labels()
        
        # Get plant index
        plant_idx = get_plant_index(plant_name, df)
        if plant_idx is None:
            return None
        
        # Get plant data
        plant_row = df.iloc[plant_idx]
        cluster = int(cluster_labels[plant_idx])
        hyb_score = get_hybridization_score(plant_row)
        climate_zone = get_climate_zone(plant_row)
        
        # Get features
        features = X_features.iloc[plant_idx].values.tolist()
        features = [float(f) for f in features]
        
        # Find nearest neighbors
        plant_features = X_features.iloc[plant_idx].values
        distances = []
        
        for idx in range(len(X_features)):
            if idx != plant_idx:
                dist = calculate_euclidean_distance(plant_features, X_features.iloc[idx].values)
                distances.append({
                    'idx': idx,
                    'plant': df.iloc[idx]['Genus'],
                    'distance': dist,
                    'cluster': int(cluster_labels[idx]),
                    'climate_zone': get_climate_zone(df.iloc[idx])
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
    
    @staticmethod
    def compare_plants(plant_a, plant_b):
        """
        Compare two plants and calculate compatibility
        
        Args:
            plant_a: Name of first plant
            plant_b: Name of second plant
        
        Returns:
            dict: Comparison data or None if plants not found
        """
        df = MLModel.get_dataframe()
        X_features = MLModel.get_features()
        cluster_labels = MLModel.get_cluster_labels()
        
        # Get plant indices
        idx_a = get_plant_index(plant_a, df)
        idx_b = get_plant_index(plant_b, df)
        
        if idx_a is None or idx_b is None:
            return None
        
        # Get features and calculate distance
        vec_a = X_features.iloc[idx_a].values
        vec_b = X_features.iloc[idx_b].values
        distance = calculate_euclidean_distance(vec_a, vec_b)
        
        # Get clusters
        cluster_a = int(cluster_labels[idx_a])
        cluster_b = int(cluster_labels[idx_b])
        same_cluster = cluster_a == cluster_b
        
        # Determine compatibility
        compatibility = determine_compatibility(distance, same_cluster)
        
        return {
            'plant_a': df.iloc[idx_a]['Genus'],
            'plant_b': df.iloc[idx_b]['Genus'],
            'distance': distance,
            'cluster_a': cluster_a,
            'cluster_b': cluster_b,
            'same_cluster': same_cluster,
            'compatibility': compatibility
        }
    
    @staticmethod
    def batch_analyze_plants(plant_names):
        """
        Analyze multiple plants at once
        
        Args:
            plant_names: List of plant names
        
        Returns:
            dict: List of analysis results
        """
        top_k = current_app.config['DEFAULT_TOP_K']
        results = []
        
        for plant_name in plant_names:
            result = PlantController.analyze_plant(plant_name, top_k)
            if result:
                results.append(result)
            else:
                results.append({
                    'plant': plant_name,
                    'error': 'Plant not found'
                })
        
        return {'results': results}
