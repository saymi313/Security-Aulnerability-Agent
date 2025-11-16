"""
Flask API for Security Vulnerability Detection
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from services.vulnerability_service import VulnerabilityService
from config import API_CONFIG
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize vulnerability service
vulnerability_service = VulnerabilityService()


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Security Vulnerability Analyzer"
    }), 200


@app.route('/api/v1/analyze', methods=['POST'])
def analyze_code():
    """
    Analyze code for security vulnerabilities
    
    Request body:
    {
        "code": "string of code to analyze",
        "file_type": "optional file type (python, javascript, etc.)"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        code = data.get('code')
        if not code:
            return jsonify({"error": "No code provided"}), 400
        
        file_type = data.get('file_type', 'unknown')
        
        # Analyze code
        result = vulnerability_service.analyze_code(code, file_type)
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Error analyzing code: {str(e)}", exc_info=True)
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


@app.route('/api/v1/batch-analyze', methods=['POST'])
def batch_analyze():
    """
    Analyze multiple code snippets
    
    Request body:
    {
        "snippets": [
            {"code": "code string", "file_type": "optional"},
            ...
        ]
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        snippets = data.get('snippets', [])
        if not snippets:
            return jsonify({"error": "No snippets provided"}), 400
        
        # Analyze all snippets
        results = vulnerability_service.batch_analyze(snippets)
        
        return jsonify({
            "results": results,
            "total": len(results)
        }), 200
    
    except Exception as e:
        logger.error(f"Error in batch analysis: {str(e)}", exc_info=True)
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


@app.route('/api/v1/model/info', methods=['GET'])
def model_info():
    """Get information about the current model"""
    try:
        return jsonify({
            "model_type": "Vulnerability Classifier",
            "status": "loaded" if vulnerability_service.model else "not loaded",
            "device": str(vulnerability_service.model.model.device) if vulnerability_service.model else None
        }), 200
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}", exc_info=True)
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


if __name__ == "__main__":
    logger.info(f"Starting Security Vulnerability Analyzer API on {API_CONFIG['host']}:{API_CONFIG['port']}")
    app.run(
        host=API_CONFIG['host'],
        port=API_CONFIG['port'],
        debug=API_CONFIG['debug']
    )
