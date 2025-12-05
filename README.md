# Plant Hybridization Prediction API

A Flask-based REST API for predicting plant hybridization compatibility using machine learning. The system uses KMeans clustering with 18 clusters and analyzes plants across 43 features to provide hybridization predictions, compatibility scores, and nearest neighbor analysis.

## Features

- **Plant Search & Analysis**: Search and analyze individual plants with cluster assignments and hybridization scores
- **Compatibility Prediction**: Compare two plants to determine hybridization compatibility
- **Cluster Analysis**: Explore plant groupings and their characteristics
- **Batch Processing**: Analyze multiple plants simultaneously
- **Statistical Insights**: Global dataset statistics and distributions

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. **Clone or navigate to the project directory**:
```bash
cd /Users/tayeb/Desktop/AgroX/Backend/ai-model
```

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Verify model files exist**:
Ensure the following `.pkl` files are in the `ai-model` directory:
- `kmeans_model.pkl` (KMeans model with 18 clusters)
- `X_features.pkl` (43-dimensional feature matrix)
- `df_reduced.pkl` (plant dataset)
- `cluster_labels.pkl` (cluster assignments)
- `numeric_cols.pkl` (numeric column names)

## Running the Server

Start the Flask development server:

```bash
python app.py
```

The API will be available at `http://localhost:5000` or `http://0.0.0.0:5000`

You should see output like:
```
Loading models and data...
Successfully loaded models. Plants: 1774, Clusters: 18
Starting Flask server on 0.0.0.0:5000
```

## API Endpoints

### 1. Health Check

**GET** `/api/health`

Check if the API is running and get basic statistics.

**Response**:
```json
{
  "status": "healthy",
  "total_plants": 1774,
  "num_clusters": 18
}
```

**Example**:
```bash
curl http://localhost:5000/api/health
```

---

### 2. Get All Plants

**GET** `/api/plants`

Retrieve a sorted list of all plant genus names.

**Response**:
```json
{
  "plants": ["Abies", "Abronia", "Abutilon", ...],
  "count": 1774
}
```

**Example**:
```bash
curl http://localhost:5000/api/plants
```

---

### 3. Search Plants

**GET** `/api/plants/search?q={query}`

Search for plants by partial name match (case-insensitive).

**Query Parameters**:
- `q` (required): Search query string

**Response**:
```json
{
  "plants": ["Acer", "Acacia", "Acanthus"],
  "count": 3
}
```

**Examples**:
```bash
# Search for plants containing "ace"
curl "http://localhost:5000/api/plants/search?q=ace"

# Search for plants starting with "rosa"
curl "http://localhost:5000/api/plants/search?q=rosa"
```

---

### 4. Analyze Single Plant

**GET** `/api/analyze/{plant_name}?top_k=3`

Get detailed analysis of a single plant including cluster assignment, hybridization score, and nearest neighbors.

**Path Parameters**:
- `plant_name` (required): The genus name of the plant

**Query Parameters**:
- `top_k` (optional, default=3): Number of nearest neighbors to return

**Response**:
```json
{
  "plant": "Abies",
  "cluster": 12,
  "hybridization_score": 0.362,
  "climate_zone": "Temperate",
  "features": [0.362, 0.041, 1.0, ...],
  "closest_plants": [
    {
      "plant": "Picea",
      "distance": 1.234,
      "cluster": 12,
      "climate_zone": "Temperate"
    },
    ...
  ]
}
```

**Examples**:
```bash
# Analyze a plant with default 3 neighbors
curl http://localhost:5000/api/analyze/Abies

# Get 5 nearest neighbors
curl "http://localhost:5000/api/analyze/Rosa?top_k=5"
```

---

### 5. Compare Two Plants

**POST** `/api/compare`

Calculate the Euclidean distance and compatibility between two plants.

**Request Body**:
```json
{
  "plant_a": "Rosa",
  "plant_b": "Prunus"
}
```

**Response**:
```json
{
  "plant_a": "Rosa",
  "plant_b": "Prunus",
  "distance": 2.456,
  "cluster_a": 5,
  "cluster_b": 5,
  "same_cluster": true,
  "compatibility": "Medium"
}
```

**Compatibility Levels**:
- **High**: Distance < 2.0 (same cluster) OR < 3.0 (different clusters)
- **Medium**: Distance < 4.0 (same cluster)
- **Low**: All other cases

**Example**:
```bash
curl -X POST http://localhost:5000/api/compare \
  -H "Content-Type: application/json" \
  -d '{"plant_a": "Rosa", "plant_b": "Prunus"}'
```

---

### 6. Get Cluster Information

**GET** `/api/cluster/{cluster_id}`

Retrieve all plants in a specific cluster with statistics.

**Path Parameters**:
- `cluster_id` (required): Cluster ID (0-17)

**Response**:
```json
{
  "cluster_id": 5,
  "plant_count": 142,
  "plants": ["Rosa", "Prunus", "Fragaria", ...],
  "avg_hybridization_score": 0.234,
  "climate_zones": {
    "Temperate": 89,
    "Subtropical": 42,
    "Tropical": 11
  }
}
```

**Example**:
```bash
curl http://localhost:5000/api/cluster/5
```

---

### 7. Batch Analyze Plants

**POST** `/api/batch/analyze`

Analyze multiple plants in a single request.

**Request Body**:
```json
{
  "plants": ["Rosa", "Abies", "Quercus"]
}
```

**Response**:
```json
{
  "results": [
    {
      "plant": "Rosa",
      "cluster": 5,
      "hybridization_score": 0.456,
      "climate_zone": "Temperate",
      "features": [...],
      "closest_plants": [...]
    },
    ...
  ]
}
```

**Example**:
```bash
curl -X POST http://localhost:5000/api/batch/analyze \
  -H "Content-Type: application/json" \
  -d '{"plants": ["Rosa", "Abies", "Quercus"]}'
```

---

### 8. Global Statistics

**GET** `/api/stats`

Get comprehensive statistics about the entire dataset.

**Response**:
```json
{
  "total_plants": 1774,
  "num_clusters": 18,
  "cluster_sizes": {
    "0": 156,
    "1": 98,
    "2": 142,
    ...
  },
  "climate_zones": {
    "Temperate": 567,
    "Tropical": 432,
    "Subtropical": 289,
    ...
  },
  "avg_hybridization_score": 0.189
}
```

**Example**:
```bash
curl http://localhost:5000/api/stats
```

---

## Error Responses

The API returns appropriate HTTP status codes and error messages:

**404 - Not Found**:
```json
{
  "error": "Plant \"InvalidPlant\" not found"
}
```

**400 - Bad Request**:
```json
{
  "error": "Both \"plant_a\" and \"plant_b\" are required"
}
```

**500 - Internal Server Error**:
```json
{
  "error": "Internal server error"
}
```

---

## Data Model

### Plant Features (43 dimensions)

The system analyzes plants based on the following categories:
- **Taxonomic**: Genus, Family, Order
- **Hybridization**: HybProp, Hyb_Ratio
- **Morphological**: perc_per, perc_wood, perc_ag
- **Reproductive**: floral_symm, mating_system, repro_syndrome, pollination_syndrome
- **Conservation**: RedList status
- **Environmental**: tavg (temperature), ClimateZone
- **Genomic**: C_value, CV_C_value

### Cluster Assignments

Plants are grouped into 18 clusters (0-17) based on similarity across all features using KMeans clustering.

---

## Development

### Project Structure

```
ai-model/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── kmeans_model.pkl       # Pre-trained KMeans model
├── X_features.pkl         # Feature matrix
├── df_reduced.pkl         # Plant dataset
├── cluster_labels.pkl     # Cluster assignments
└── numeric_cols.pkl       # Numeric column names
```

### Adding New Endpoints

To add new endpoints, follow this pattern in `app.py`:

```python
@app.route('/api/your-endpoint', methods=['GET', 'POST'])
def your_endpoint():
    try:
        # Your logic here
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500
```

### Logging

The application uses Python's built-in logging module. Check console output for:
- Model loading status
- Request processing
- Error messages

---

## Troubleshooting

### Port Already in Use

If port 5000 is already in use, change the port in `app.py`:
```python
app.run(host='0.0.0.0', port=8080, debug=True)
```

### Model Loading Errors

Ensure all `.pkl` files are in the correct directory and were created with compatible versions of scikit-learn and pandas.

### CORS Issues

CORS is enabled for all origins. To restrict, modify in `app.py`:
```python
CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}})
```

---

## Production Deployment

For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Or use uWSGI, nginx, or deploy to platforms like:
- Heroku
- AWS Elastic Beanstalk
- Google Cloud Run
- DigitalOcean App Platform

---

## License

This project is part of the AgroX Backend system.

## Support

For issues or questions, please contact the development team.
# Hyb-pred-backend
