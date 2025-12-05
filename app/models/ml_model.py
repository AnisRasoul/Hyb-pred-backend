"""
Machine Learning Model handler
Manages loading and accessing ML models and plant data
"""
import joblib
import logging
from flask import current_app

logger = logging.getLogger(__name__)


class MLModel:
    """Singleton class for ML models and data"""
    
    # Class variables to store loaded models
    kmeans_model = None
    X_features = None
    df_reduced = None
    cluster_labels = None
    numeric_cols = None
    
    @classmethod
    def load_models(cls):
        """Load all pre-trained models and data"""
        try:
            logger.info("Loading models and data...")
            
            cls.kmeans_model = joblib.load(current_app.config['KMEANS_MODEL_PATH'])
            cls.X_features = joblib.load(current_app.config['X_FEATURES_PATH'])
            cls.df_reduced = joblib.load(current_app.config['DF_REDUCED_PATH'])
            cls.cluster_labels = joblib.load(current_app.config['CLUSTER_LABELS_PATH'])
            cls.numeric_cols = joblib.load(current_app.config['NUMERIC_COLS_PATH'])
            
            logger.info(f"Successfully loaded models. Plants: {len(cls.df_reduced)}, Clusters: {len(set(cls.cluster_labels))}")
            logger.info(f"Feature dimensions: {cls.X_features.shape}")
            logger.info(f"Numeric columns: {cls.numeric_cols}")
            
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            raise
    
    @classmethod
    def get_kmeans_model(cls):
        """Get KMeans model"""
        if cls.kmeans_model is None:
            raise RuntimeError("Models not loaded. Call load_models() first.")
        return cls.kmeans_model
    
    @classmethod
    def get_features(cls):
        """Get feature matrix"""
        if cls.X_features is None:
            raise RuntimeError("Models not loaded. Call load_models() first.")
        return cls.X_features
    
    @classmethod
    def get_dataframe(cls):
        """Get plant dataframe"""
        if cls.df_reduced is None:
            raise RuntimeError("Models not loaded. Call load_models() first.")
        return cls.df_reduced
    
    @classmethod
    def get_cluster_labels(cls):
        """Get cluster labels"""
        if cls.cluster_labels is None:
            raise RuntimeError("Models not loaded. Call load_models() first.")
        return cls.cluster_labels
    
    @classmethod
    def get_numeric_cols(cls):
        """Get numeric column names"""
        if cls.numeric_cols is None:
            raise RuntimeError("Models not loaded. Call load_models() first.")
        return cls.numeric_cols
    
    @classmethod
    def is_loaded(cls):
        """Check if models are loaded"""
        return all([
            cls.kmeans_model is not None,
            cls.X_features is not None,
            cls.df_reduced is not None,
            cls.cluster_labels is not None,
            cls.numeric_cols is not None
        ])
