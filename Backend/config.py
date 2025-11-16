"""
Configuration file for Security Vulnerability Model
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Data paths
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Model configuration
MODEL_CONFIG = {
    "model_type": "transformer",  # Options: "transformer", "lstm", "cnn", "ensemble"
    "max_sequence_length": 512,
    "batch_size": 16,
    "epochs": 10,
    "learning_rate": 2e-5,
    "dropout_rate": 0.3,
    "num_classes": 5,  # Number of vulnerability severity levels
}

# API configuration
API_CONFIG = {
    "host": "0.0.0.0",
    "port": 5000,
    "debug": os.getenv("FLASK_DEBUG", "False").lower() == "true",
}

# Vulnerability classification labels
VULNERABILITY_TYPES = [
    "SQL Injection",
    "Cross-Site Scripting (XSS)",
    "Cross-Site Request Forgery (CSRF)",
    "Authentication Bypass",
    "Path Traversal",
    "Command Injection",
    "Insecure Deserialization",
    "Security Misconfiguration",
    "Sensitive Data Exposure",
    "Other"
]

SEVERITY_LEVELS = {
    0: "Informational",
    1: "Low",
    2: "Medium",
    3: "High",
    4: "Critical"
}

