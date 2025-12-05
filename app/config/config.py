"""
Configuration settings for the Flask application
"""
import os

class Config:
    """Base configuration"""
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = False
    TESTING = False
    
    # Server settings
    HOST = '0.0.0.0'
    PORT = 5001
    
    # Model paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    
    # Model files
    KMEANS_MODEL_PATH = os.path.join(DATA_DIR, 'kmeans_model.pkl')
    X_FEATURES_PATH = os.path.join(DATA_DIR, 'X_features.pkl')
    DF_REDUCED_PATH = os.path.join(DATA_DIR, 'df_reduced.pkl')
    CLUSTER_LABELS_PATH = os.path.join(DATA_DIR, 'cluster_labels.pkl')
    NUMERIC_COLS_PATH = os.path.join(DATA_DIR, 'numeric_cols.pkl')
    
    # API settings
    CORS_ORIGINS = '*'
    DEFAULT_TOP_K = 3
    
    # Cluster settings
    NUM_CLUSTERS = 18
    
    # Compatibility thresholds
    HIGH_COMPATIBILITY_SAME_CLUSTER = 2.0
    HIGH_COMPATIBILITY_DIFF_CLUSTER = 3.0
    MEDIUM_COMPATIBILITY_SAME_CLUSTER = 4.0


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
