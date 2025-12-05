# Plant Hybridization Prediction API - MVC Architecture

A Flask-based REST API for predicting plant hybridization compatibility using machine learning, built with clean MVC (Model-View-Controller) architecture.

## 🏗️ Project Structure

```
ai-model/
│
├── app/                          # Main application package
│   ├── __init__.py              # Application factory
│   │
│   ├── config/                  # Configuration
│   │   ├── __init__.py
│   │   └── config.py            # Environment-based configurations
│   │
│   ├── models/                  # Data Models Layer
│   │   ├── __init__.py
│   │   └── ml_model.py          # ML model loader and accessor
│   │
│   ├── controllers/             # Business Logic Layer
│   │   ├── __init__.py
│   │   ├── plant_controller.py  # Plant operations logic
│   │   └── cluster_controller.py # Cluster operations logic
│   │
│   ├── routes/                  # API Routes Layer (Views)
│   │   ├── __init__.py
│   │   ├── health_routes.py     # Health & stats endpoints
│   │   ├── plant_routes.py      # Plant endpoints
│   │   └── cluster_routes.py    # Cluster endpoints
│   │
│   └── utils/                   # Utility Functions
│       ├── __init__.py
│       └── helpers.py           # Helper functions
│
├── data/                        # ML Models & Data
│   ├── kmeans_model.pkl         # KMeans clustering model
│   ├── X_features.pkl           # Feature matrix (43D)
│   ├── df_reduced.pkl           # Plant dataset
│   ├── cluster_labels.pkl       # Cluster assignments
│   └── numeric_cols.pkl         # Numeric column names
│
├── run.py                       # Application entry point
├── app.py                       # Legacy monolithic app (deprecated)
├── requirements.txt             # Python dependencies
├── README.md                    # This file
└── AgroX_Plant_Hybridization_API.postman_collection.json
```

## 🎯 MVC Architecture Overview

### **Model Layer** (`app/models/`)
- `ml_model.py`: Singleton class that loads and provides access to ML models and datasets
- Handles all data persistence and retrieval operations
- Ensures models are loaded once and shared across the application

### **Controller Layer** (`app/controllers/`)
- `plant_controller.py`: Business logic for plant search, analysis, and comparison
- `cluster_controller.py`: Business logic for cluster analysis and statistics
- Processes data from models and prepares responses for routes
- Contains all computational logic (distance calculations, compatibility determination)

### **Routes Layer** (`app/routes/`) - Views
- `health_routes.py`: `/api/health`, `/api/stats`
- `plant_routes.py`: `/api/plants/*`, `/api/analyze/*`, `/api/compare`, `/api/batch/analyze`
- `cluster_routes.py`: `/api/cluster/<id>`
- Uses Flask Blueprints for modular organization
- Handles HTTP requests/responses and input validation

### **Configuration** (`app/config/`)
- `config.py`: Environment-based configuration (development, production, testing)
- Centralizes all application settings and constants

### **Utilities** (`app/utils/`)
- `helpers.py`: Reusable helper functions for data processing and calculations

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step 1: Navigate to Project Directory
```bash
cd /Users/tayeb/Desktop/AgroX/Backend/ai-model
```

### Step 2: Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate   # Windows
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Verify Data Files
Ensure the following files exist in the `data/` directory:
- `kmeans_model.pkl`
- `X_features.pkl`
- `df_reduced.pkl`
- `cluster_labels.pkl`
- `numeric_cols.pkl`

### Step 5: Run the Application

**Development Mode:**
```bash
python run.py
```

**Production Mode:**
```bash
export FLASK_ENV=production
python run.py
```

**Or using Gunicorn (Production):**
```bash
gunicorn -w 4 -b 0.0.0.0:5001 run:app
```

The API will be available at `http://localhost:5001`

## 📡 API Endpoints

### Health & Status
- `GET /api/health` - System health check
- `GET /api/stats` - Global statistics

### Plant Operations
- `GET /api/plants` - List all plants
- `GET /api/plants/search?q={query}` - Search plants
- `GET /api/analyze/{plant_name}?top_k=3` - Analyze single plant
- `POST /api/compare` - Compare two plants
- `POST /api/batch/analyze` - Batch analyze plants

### Cluster Operations
- `GET /api/cluster/{cluster_id}` - Get cluster information

For detailed API documentation with examples, see the Postman collection or refer to the original README.

## 🧪 Testing with Postman

Import the collection file:
```
AgroX_Plant_Hybridization_API.postman_collection.json
```

The base URL is pre-configured to `http://localhost:5001`

## ⚙️ Configuration

Edit `app/config/config.py` to customize:

```python
# Server settings
HOST = '0.0.0.0'
PORT = 5001

# Compatibility thresholds
HIGH_COMPATIBILITY_SAME_CLUSTER = 2.0
HIGH_COMPATIBILITY_DIFF_CLUSTER = 3.0
MEDIUM_COMPATIBILITY_SAME_CLUSTER = 4.0

# Default number of nearest neighbors
DEFAULT_TOP_K = 3
```

### Environment Variables

```bash
export FLASK_ENV=development  # or production, testing
export SECRET_KEY=your-secret-key
```

## 🔧 Development

### Adding New Features

1. **Add a Model** - Create in `app/models/`
2. **Add Business Logic** - Create controller in `app/controllers/`
3. **Add Routes** - Create blueprint in `app/routes/`
4. **Register Blueprint** - Add to `app/__init__.py`

### Example: Adding a New Endpoint

**Step 1: Controller** (`app/controllers/plant_controller.py`)
```python
@staticmethod
def get_plant_details(plant_name):
    # Business logic here
    return result
```

**Step 2: Route** (`app/routes/plant_routes.py`)
```python
@plant_bp.route('/plants/<plant_name>/details', methods=['GET'])
def get_plant_details(plant_name):
    result = PlantController.get_plant_details(plant_name)
    return jsonify(result), 200
```

### Running Tests

```bash
# Set test environment
export FLASK_ENV=testing

# Run tests (when implemented)
pytest tests/
```

## 📊 Benefits of MVC Architecture

✅ **Separation of Concerns**: Clear separation between data, business logic, and presentation  
✅ **Maintainability**: Easier to locate and fix bugs  
✅ **Scalability**: Add new features without affecting existing code  
✅ **Testability**: Each layer can be tested independently  
✅ **Reusability**: Controllers and models can be reused across different routes  
✅ **Team Collaboration**: Multiple developers can work on different layers simultaneously  

## 🐛 Troubleshooting

### Port Already in Use
Change port in `app/config/config.py`:
```python
PORT = 8080
```

### Models Not Loading
- Check that all `.pkl` files are in the `data/` directory
- Verify scikit-learn version compatibility
- Check file paths in configuration

### Import Errors
Make sure you're running from the project root and virtual environment is activated:
```bash
source venv/bin/activate
cd /Users/tayeb/Desktop/AgroX/Backend/ai-model
python run.py
```

## 📝 Code Style & Best Practices

- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Document all functions with docstrings
- Keep controllers focused on business logic
- Routes should only handle HTTP concerns
- Models should only handle data access

## 🚀 Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 run:app
```

### Using Docker (Future)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5001", "run:app"]
```

### Cloud Platforms
- **Heroku**: Add `Procfile` with `web: gunicorn run:app`
- **AWS Elastic Beanstalk**: Use `application.py` as entry point
- **Google Cloud Run**: Containerize and deploy
- **DigitalOcean App Platform**: Connect GitHub repository

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Flask Blueprints](https://flask.palletsprojects.com/en/latest/blueprints/)
- [MVC Architecture Pattern](https://en.wikipedia.org/wiki/Model%E2%80%93view%E2%80%93controller)
- [RESTful API Design](https://restfulapi.net/)

## 🤝 Contributing

1. Create a feature branch
2. Follow MVC structure
3. Add tests for new features
4. Update documentation
5. Submit pull request

## 📄 License

Part of the AgroX Backend system.

---

**Note**: The old monolithic `app.py` is deprecated. Use `run.py` as the application entry point.
