"""
Example usage of the Security Vulnerability Analyzer
"""
import requests
import json

# API base URL
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print("Health Check:", response.json())
    print()

def test_analyze_code():
    """Test code analysis endpoint"""
    # Example vulnerable code (SQL Injection)
    vulnerable_code = """
    $user_id = $_GET['id'];
    $query = "SELECT * FROM users WHERE id = " . $user_id;
    $result = mysql_query($query);
    """
    
    payload = {
        "code": vulnerable_code,
        "file_type": "php"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/analyze",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print("Analysis Result:")
    print(json.dumps(response.json(), indent=2))
    print()

def test_batch_analyze():
    """Test batch analysis endpoint"""
    snippets = [
        {
            "code": "eval($_GET['code']);",
            "file_type": "php"
        },
        {
            "code": "def safe_function(x):\n    return x * 2",
            "file_type": "python"
        },
        {
            "code": "system($_POST['command']);",
            "file_type": "php"
        }
    ]
    
    payload = {"snippets": snippets}
    
    response = requests.post(
        f"{BASE_URL}/api/v1/batch-analyze",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print("Batch Analysis Results:")
    print(json.dumps(response.json(), indent=2))
    print()

def test_model_info():
    """Test model info endpoint"""
    response = requests.get(f"{BASE_URL}/api/v1/model/info")
    print("Model Info:")
    print(json.dumps(response.json(), indent=2))
    print()

if __name__ == "__main__":
    print("=" * 50)
    print("Security Vulnerability Analyzer - Example Usage")
    print("=" * 50)
    print()
    
    try:
        test_health_check()
        test_analyze_code()
        test_batch_analyze()
        test_model_info()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API.")
        print("Make sure the server is running: python app.py")
    except Exception as e:
        print(f"Error: {e}")

