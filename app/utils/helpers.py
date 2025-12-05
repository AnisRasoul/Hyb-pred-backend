"""
Utility helper functions for data processing and calculations
"""
import numpy as np
import pandas as pd
from flask import current_app


def search_plants(query, df):
    """
    Search plants by partial name match (case-insensitive)
    
    Args:
        query: Search string
        df: Plant dataframe
    
    Returns:
        Sorted list of matching plant names
    """
    query_lower = query.lower()
    matching_plants = df[df['Genus'].str.lower().str.contains(query_lower, na=False)]['Genus'].tolist()
    return sorted(matching_plants)


def calculate_euclidean_distance(vec_a, vec_b):
    """
    Calculate Euclidean distance between two vectors
    
    Args:
        vec_a: First feature vector
        vec_b: Second feature vector
    
    Returns:
        Float distance value
    """
    return float(np.linalg.norm(vec_a - vec_b))


def get_plant_index(plant_name, df):
    """
    Get plant index by name (case-insensitive)
    
    Args:
        plant_name: Name of the plant
        df: Plant dataframe
    
    Returns:
        Index or None if not found
    """
    idx = df[df['Genus'].str.lower() == plant_name.lower()].index
    return idx[0] if len(idx) > 0 else None


def determine_compatibility(distance, same_cluster):
    """
    Determine hybridization compatibility based on distance and cluster
    
    Args:
        distance: Euclidean distance between plants
        same_cluster: Boolean indicating if plants are in same cluster
    
    Returns:
        Compatibility level: "High", "Medium", or "Low"
    """
    high_same = current_app.config['HIGH_COMPATIBILITY_SAME_CLUSTER']
    high_diff = current_app.config['HIGH_COMPATIBILITY_DIFF_CLUSTER']
    medium_same = current_app.config['MEDIUM_COMPATIBILITY_SAME_CLUSTER']
    
    if same_cluster and distance < high_same:
        return "High"
    elif not same_cluster and distance < high_diff:
        return "High"
    elif same_cluster and distance < medium_same:
        return "Medium"
    else:
        return "Low"


def convert_to_json_serializable(obj):
    """
    Convert numpy types to Python native types for JSON serialization
    
    Args:
        obj: Object to convert
    
    Returns:
        JSON-serializable object
    """
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, pd.Series):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_to_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_json_serializable(item) for item in obj]
    return obj


def get_climate_zone_distribution(df):
    """
    Get climate zone distribution from dataframe
    
    Args:
        df: Plant dataframe
    
    Returns:
        Dictionary with climate zones and counts
    """
    climate_zones = {}
    if 'ClimateZone' in df.columns:
        climate_counts = df['ClimateZone'].value_counts()
        climate_zones = {str(k): int(v) for k, v in climate_counts.items()}
    return climate_zones


def get_climate_zone(row):
    """
    Get climate zone from a dataframe row
    
    Args:
        row: Dataframe row
    
    Returns:
        Climate zone string or "Unknown"
    """
    if 'ClimateZone' in row.index and pd.notna(row['ClimateZone']):
        return str(row['ClimateZone'])
    return 'Unknown'


def get_hybridization_score(row):
    """
    Get hybridization score from a dataframe row
    
    Args:
        row: Dataframe row
    
    Returns:
        Float hybridization score or 0.0
    """
    if 'HybProp' in row.index and pd.notna(row['HybProp']):
        return float(row['HybProp'])
    return 0.0
