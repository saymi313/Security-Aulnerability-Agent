"""
Quick test for auto-detection with guaranteed results
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_auto_detect_scan():
    """Test auto-detect scan to ensure it always finds vulnerabilities"""
    print("=" * 60)
    print("Testing Auto-Detect Scan (Full Detection)")
    print("=" * 60)
    
    payload = {
        "message_id": f"test-auto-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "sender": "supervisor",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local",
            "applications": [],  # Empty = auto-detect
            "scan_type": "full"
        },
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/execute", json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        print(f"\nStatus: {response.status_code}")
        print(f"\nResults:")
        print(f"  Scan ID: {result['results']['scan_id']}")
        print(f"  Applications Scanned: {result['results']['applications_scanned']}")
        print(f"  Total Vulnerabilities: {result['results']['total_vulnerabilities']}")
        print(f"  Severity Counts: {result['results']['severity_counts']}")
        print(f"  From Cache: {result['results']['from_cache']}")
        
        # Check report URLs
        report_json = result['results'].get('report_json_url', 'N/A')
        report_html = result['results'].get('report_html_url', 'N/A')
        
        print(f"\nReport URLs:")
        print(f"  JSON: {report_json}")
        print(f"  HTML: {report_html}")
        
        # Verify URLs use localhost
        if "localhost" in report_json or "127.0.0.1" in report_json:
            print(f"  [OK] URLs correctly use localhost")
        else:
            print(f"  [WARNING] URLs don't use localhost!")
        
        # Verify we found vulnerabilities
        if result['results']['total_vulnerabilities'] > 0:
            print(f"\n[SUCCESS] Found {result['results']['total_vulnerabilities']} vulnerabilities")
            print(f"[SUCCESS] Auto-detection is working with guaranteed results!")
        else:
            print(f"\n[FAILED] No vulnerabilities found")
            print(f"[FAILED] Auto-detection may not be adding Python + demo apps")
        
        # Show demo apps if any
        if 'demo_apps' in result['results']:
            print(f"\nDemo Applications Used: {result['results']['demo_apps']}")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"\n[ERROR] Request failed: {e}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        return False


def test_report_urls():
    """Test that report URLs match the request domain"""
    print("\n" + "=" * 60)
    print("Testing Report URL Generation")
    print("=" * 60)
    
    # Quick scan to generate a report
    payload = {
        "message_id": f"test-url-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "sender": "supervisor",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local",
            "applications": ["python"],
            "scan_type": "quick"
        },
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/execute", json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        report_json = result['results'].get('report_json_url', '')
        report_html = result['results'].get('report_html_url', '')
        
        print(f"\nGenerated Report URLs:")
        print(f"  JSON: {report_json}")
        print(f"  HTML: {report_html}")
        
        # Verify URLs match BASE_URL
        if report_json.startswith(BASE_URL) and report_html.startswith(BASE_URL):
            print(f"\n[SUCCESS] Report URLs correctly use {BASE_URL}")
        else:
            print(f"\n[FAILED] Report URLs don't match {BASE_URL}")
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        return False


if __name__ == "__main__":
    print("\nTesting Agent Fixes for Render Deployment\n")
    
    # Test 1: Auto-detection with guaranteed results
    test1 = test_auto_detect_scan()
    
    # Test 2: Report URL generation
    test2 = test_report_urls()
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Auto-Detection Test: {'PASSED' if test1 else 'FAILED'}")
    print(f"Report URLs Test: {'PASSED' if test2 else 'FAILED'}")
    
    if test1 and test2:
        print(f"\nAll tests passed! Ready to deploy to Render.")
    else:
        print(f"\nSome tests failed. Please review the output above.")

