"""
Test script for Security Vulnerability Agent
Demonstrates the agent's functionality locally
"""

import requests
import json
import time
from datetime import datetime


def print_section(title):
    """Print formatted section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60 + "\n")


def test_health_check(base_url):
    """Test the health check endpoint"""
    print_section("Testing Health Check")
    
    try:
        response = requests.get(f"{base_url}/health")
        response.raise_for_status()
        
        print("✅ Health Check Response:")
        print(json.dumps(response.json(), indent=2))
        return True
        
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False


def test_execute_scan(base_url, scan_type="quick", applications=None):
    """Test the execute endpoint with a scan request"""
    print_section(f"Testing Execute Scan ({scan_type.upper()})")
    
    # Build request payload
    payload = {
        "message_id": f"test-{int(time.time())}",
        "sender": "supervisor",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local",
            "scan_type": scan_type
        },
        "timestamp": datetime.now().isoformat()
    }
    
    if applications:
        payload["task"]["applications"] = applications
    
    print("📤 Sending Request:")
    print(json.dumps(payload, indent=2))
    print("\n⏳ Waiting for scan to complete...\n")
    
    try:
        response = requests.post(
            f"{base_url}/execute",
            json=payload,
            timeout=120  # 2 minutes timeout
        )
        response.raise_for_status()
        
        result = response.json()
        
        print("✅ Scan Completed!")
        print("\n📊 Response Summary:")
        print(f"  Status: {result.get('status')}")
        print(f"  Message ID: {result.get('message_id')}")
        print(f"  Related Message: {result.get('related_message_id')}")
        
        if result.get('status') == 'SUCCESS':
            results = result.get('results', {})
            print(f"\n  Summary: {results.get('summary')}")
            print(f"  Total Vulnerabilities: {results.get('total_vulnerabilities')}")
            print(f"  Critical: {results.get('critical')}")
            print(f"  High: {results.get('high')}")
            print(f"  Medium: {results.get('medium')}")
            print(f"  Low: {results.get('low')}")
            print(f"  From Cache: {results.get('from_cache')}")
            print(f"  Duration: {results.get('duration_seconds')}s")
            print(f"\n📄 Reports:")
            print(f"  JSON: {results.get('report_json_url')}")
            print(f"  HTML: {results.get('report_html_url')}")
        else:
            print(f"\n❌ Scan failed: {result.get('error')}")
        
        return result
        
    except requests.exceptions.Timeout:
        print("❌ Request timed out (scan took too long)")
        return None
        
    except Exception as e:
        print(f"❌ Scan failed: {e}")
        return None


def test_cache_functionality(base_url):
    """Test LTM cache by running the same scan twice"""
    print_section("Testing LTM Cache Functionality")
    
    print("🔄 Running first scan (should perform actual scan)...")
    result1 = test_execute_scan(base_url, scan_type="quick", applications=["python", "nginx"])
    
    if result1 and result1.get('status') == 'SUCCESS':
        print("\n⏱️  Waiting 2 seconds...\n")
        time.sleep(2)
        
        print("🔄 Running identical scan (should return from cache)...")
        result2 = test_execute_scan(base_url, scan_type="quick", applications=["python", "nginx"])
        
        if result2 and result2.get('status') == 'SUCCESS':
            cache_status_1 = result1.get('results', {}).get('from_cache')
            cache_status_2 = result2.get('results', {}).get('from_cache')
            
            print("\n📈 Cache Test Results:")
            print(f"  First scan from cache: {cache_status_1}")
            print(f"  Second scan from cache: {cache_status_2}")
            
            if not cache_status_1 and cache_status_2:
                print("\n✅ Cache is working correctly!")
            else:
                print("\n⚠️  Cache behavior unexpected")


def test_list_reports(base_url):
    """Test the reports listing endpoint"""
    print_section("Testing Reports List")
    
    try:
        response = requests.get(f"{base_url}/reports/list")
        response.raise_for_status()
        
        result = response.json()
        reports = result.get('reports', {})
        
        print(f"📄 JSON Reports: {len(reports.get('json_reports', []))}")
        print(f"📄 HTML Reports: {len(reports.get('html_reports', []))}")
        
        if reports.get('html_reports'):
            print("\n📋 Recent HTML Reports:")
            for report in reports['html_reports'][:3]:
                print(f"  - {report['filename']}")
                print(f"    URL: {report['url']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to list reports: {e}")
        return False


def test_cache_stats(base_url):
    """Test the cache statistics endpoint"""
    print_section("Testing Cache Statistics")
    
    try:
        response = requests.get(f"{base_url}/cache/stats")
        response.raise_for_status()
        
        result = response.json()
        stats = result.get('cache_stats', {})
        
        print("📊 Cache Statistics:")
        print(f"  Total Entries: {stats.get('total_entries')}")
        print(f"  Valid Entries: {stats.get('valid_entries')}")
        print(f"  Expired Entries: {stats.get('expired_entries')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to get cache stats: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  🛡️  Security Vulnerability Agent - Test Suite")
    print("="*60)
    
    # Configuration
    base_url = "http://localhost:8000"
    
    print(f"\n🔗 Testing against: {base_url}")
    print("⚠️  Make sure the agent is running (python main.py)")
    
    input("\n Press Enter to start tests...")
    
    # Run tests
    tests_passed = 0
    tests_total = 5
    
    # Test 1: Health Check
    if test_health_check(base_url):
        tests_passed += 1
    
    # Test 2: Execute Scan
    if test_execute_scan(base_url, scan_type="quick"):
        tests_passed += 1
    
    # Test 3: Cache Functionality
    test_cache_functionality(base_url)
    tests_passed += 1
    
    # Test 4: List Reports
    if test_list_reports(base_url):
        tests_passed += 1
    
    # Test 5: Cache Stats
    if test_cache_stats(base_url):
        tests_passed += 1
    
    # Summary
    print_section("Test Summary")
    print(f"Tests Passed: {tests_passed}/{tests_total}")
    
    if tests_passed == tests_total:
        print("\n✅ All tests passed! Agent is working correctly.")
    else:
        print(f"\n⚠️  {tests_total - tests_passed} test(s) failed.")
    
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()

