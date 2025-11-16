# Security Vulnerability Analyzer (SVA)

A machine learning-based system for detecting security vulnerabilities in source code.

## Features

- **Automated Vulnerability Detection**: Analyze code for common security vulnerabilities
- **Multiple Vulnerability Types**: Detects SQL Injection, XSS, Command Injection, Path Traversal, and more
- **Severity Classification**: Classifies vulnerabilities by severity (Informational, Low, Medium, High, Critical)
- **RESTful API**: Easy-to-use API endpoints for integration
- **Batch Processing**: Analyze multiple code snippets at once
- **Flexible Model Architecture**: Supports transformer-based and feature-based models

## Project Structure

```
SVA/
├── Backend/
│   ├── app.py                 # Flask API application
│   ├── config.py              # Configuration settings
│   ├── requirements.txt       # Python dependencies
│   ├── train_model.py         # Model training script
│   ├── models/                # Model definitions
│   │   ├── __init__.py
│   │   └── vulnerability_model.py
│   ├── services/              # Business logic services
│   │   ├── __init__.py
│   │   └── vulnerability_service.py
│   ├── utils/                 # Utility functions
│   │   ├── __init__.py
│   │   └── data_preprocessing.py
│   ├── data/                  # Training data (not in repo)
│   ├── models/                # Saved models (not in repo)
│   └── logs/                  # Application logs
└── README.md
```

## Installation

1. **Clone the repository** (if applicable)

2. **Create a virtual environment**:
```bash
cd Backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables** (optional):
```bash
cp .env.example .env
# Edit .env with your configuration
```

## Usage

### Running the API Server

```bash
python app.py
```

The API will be available at `http://localhost:5000`

### API Endpoints

#### 1. Health Check
```bash
GET /health
```

#### 2. Analyze Code
```bash
POST /api/v1/analyze
Content-Type: application/json

{
    "code": "SELECT * FROM users WHERE id = $_GET['id']",
    "file_type": "php"
}
```

Response:
```json
{
    "vulnerable": true,
    "severity": "High",
    "severity_score": 3,
    "confidence": 0.85,
    "potential_vulnerabilities": ["SQL Injection"],
    "features": {...},
    "file_type": "php"
}
```

#### 3. Batch Analyze
```bash
POST /api/v1/batch-analyze
Content-Type: application/json

{
    "snippets": [
        {"code": "code snippet 1", "file_type": "python"},
        {"code": "code snippet 2", "file_type": "javascript"}
    ]
}
```

#### 4. Model Info
```bash
GET /api/v1/model/info
```

### Training a Model

To train a new model, prepare your dataset in CSV or JSON format with columns:
- `code`: The code snippet to analyze
- `label`: The vulnerability severity label (0-4)

Then run:
```bash
python train_model.py --train-data data/train.csv --epochs 10 --batch-size 16
```

## Configuration

Edit `config.py` to customize:
- Model architecture (transformer, LSTM, CNN, ensemble)
- Training hyperparameters
- API settings
- Vulnerability types and severity levels

## Model Architecture

The system supports multiple model architectures:

1. **Transformer-based**: Uses CodeBERT for code understanding
2. **Feature-based**: Uses extracted code features (SQL keywords, eval functions, etc.)

## Vulnerability Types Detected

- SQL Injection
- Cross-Site Scripting (XSS)
- Cross-Site Request Forgery (CSRF)
- Authentication Bypass
- Path Traversal
- Command Injection
- Insecure Deserialization
- Security Misconfiguration
- Sensitive Data Exposure

## Development

### Adding New Vulnerability Types

1. Update `VULNERABILITY_TYPES` in `config.py`
2. Add detection logic in `services/vulnerability_service.py`
3. Update feature extraction in `utils/data_preprocessing.py` if needed

### Extending the Model

1. Modify `models/vulnerability_model.py` to add new architectures
2. Update `config.py` with new model configuration options
3. Retrain the model with your dataset

## Requirements

- Python 3.8+
- PyTorch 2.0+
- Flask 3.0+
- Transformers 4.33+
- See `requirements.txt` for full list

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

