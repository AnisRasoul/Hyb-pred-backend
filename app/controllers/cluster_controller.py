"""
Cluster Controller
Business logic for cluster-related operations
"""
import numpy as np
import pandas as pd

from app.models.ml_model import MLModel
from app.utils.helpers import (
    get_climate_zone_distribution, get_hybridization_score,
    convert_to_json_serializable
)


class ClusterController:
    """Controller for cluster operations"""
    
    @staticmethod
    def get_cluster_info(cluster_id):
        """
        Get information about a specific cluster
        
        Args:
            cluster_id: ID of the cluster (0-17)
        
        Returns:
            dict: Cluster information or None if invalid
        """
        df = MLModel.get_dataframe()
        cluster_labels = MLModel.get_cluster_labels()
        
        # Validate cluster ID
        num_clusters = len(np.unique(cluster_labels))
        if cluster_id < 0 or cluster_id >= num_clusters:
            return None
        
        # Get plants in cluster
        cluster_mask = cluster_labels == cluster_id
        cluster_df = df[cluster_mask]
        
        plants = sorted(cluster_df['Genus'].tolist())
        
        # Calculate statistics
        avg_hyb_score = float(cluster_df['HybProp'].mean()) if 'HybProp' in cluster_df.columns else 0.0
        
        # Climate zone distribution
        climate_zones = get_climate_zone_distribution(cluster_df)
        
        return {
            'cluster_id': cluster_id,
            'plant_count': len(plants),
            'plants': plants,
            'avg_hybridization_score': avg_hyb_score,
            'climate_zones': climate_zones
        }
    
    @staticmethod
    def get_global_stats():
        """
        Get global statistics about the dataset
        
        Returns:
            dict: Global statistics
        """
        df = MLModel.get_dataframe()
        cluster_labels = MLModel.get_cluster_labels()
        
        # Cluster sizes
        unique_clusters, counts = np.unique(cluster_labels, return_counts=True)
        cluster_sizes = {int(c): int(count) for c, count in zip(unique_clusters, counts)}
        
        # Climate zones
        climate_zones = get_climate_zone_distribution(df)
        
        # Average hybridization score
        avg_hyb_score = float(df['HybProp'].mean()) if 'HybProp' in df.columns else 0.0
        
        return {
            'total_plants': int(len(df)),
            'num_clusters': int(len(unique_clusters)),
            'cluster_sizes': cluster_sizes,
            'climate_zones': climate_zones,
            'avg_hybridization_score': avg_hyb_score
        }
