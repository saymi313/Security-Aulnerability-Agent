# Quick Start Guide

## Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Run the API server**:
```bash
python app.py
```

The server will start on `http://localhost:5000`

## Testing the API

### Using curl

**Health Check**:
```bash
curl http://localhost:5000/health
```

**Analyze Code**:
```bash
curl -X POST http://localhost:5000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"code": "SELECT * FROM users WHERE id = $_GET[\"id\"]", "file_type": "php"}'
```

**Batch Analyze**:
```bash
curl -X POST http://localhost:5000/api/v1/batch-analyze \
  -H "Content-Type: application/json" \
  -d '{"snippets": [{"code": "eval($_GET[\"code\"]);", "file_type": "php"}]}'
```

### Using Python

Run the example script:
```bash
python example_usage.py
```

## Training a Model

1. **Prepare your dataset** in CSV or JSON format:
   - Column `code`: Code snippets
   - Column `label`: Vulnerability severity (0-4)

2. **Train the model**:
```bash
python train_model.py --train-data data/train.csv --epochs 10
```

## Project Structure

```
Backend/
├── app.py                      # Main Flask application
├── config.py                   # Configuration
├── train_model.py              # Training script
├── example_usage.py            # Example API usage
├── models/                     # Model definitions
│   └── vulnerability_model.py
├── services/                   # Business logic
│   └── vulnerability_service.py
├── utils/                      # Utilities
│   └── data_preprocessing.py
├── data/                       # Training data (create this)
├── models/                     # Saved models (auto-created)
└── logs/                       # Logs (auto-created)
```

## Next Steps

1. Collect or prepare training data
2. Train the model with your dataset
3. Fine-tune hyperparameters in `config.py`
4. Deploy the API using gunicorn or similar

