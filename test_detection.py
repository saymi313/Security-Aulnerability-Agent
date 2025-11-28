"""
Test Software Detection - Verify only installed software is scanned
"""

import requests
import json
from datetime import datetime


def test_auto_detection():
    """Test auto-detection (no apps specified)"""
    print("\n" + "="*60)
    print("  Testing Auto-Detection (Real Scan)")
    print("="*60 + "\n")
    
    print("This will scan ONLY actually installed software on your system.")
    print("It should NOT show demo data for apps you don't have!\n")
    
    input("Press Enter to start...")
    
    url = "http://localhost:8000/execute"
    
    # NO applications specified - triggers auto-detection
    payload = {
        "message_id": f"autodetect-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "sender": "test_detection",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local",
            # NO applications field!
            "scan_type": "full"
        },
        "timestamp": datetime.now().isoformat()
    }
    
    print("🔍 Scanning your system for installed software...")
    print("(This will take 30-60 seconds on Windows)\n")
    
    try:
        response = requests.post(url, json=payload, timeout=180)
        result = response.json()
        
        if result.get("status") == "SUCCESS":
            results = result["results"]
            
            print("="*60)
            print("  SCAN RESULTS")
            print("="*60 + "\n")
            
            print(f"✅ {results['summary']}\n")
            
            print(f"📦 Actually Scanned Software ({len(results.get('applications_scanned', []))}):")
            for i, app in enumerate(results.get('applications_scanned', []), 1):
                print(f"   {i}. {app}")
            
            if results.get('demo_apps'):
                print(f"\n🎭 Using Demo Data ({len(results['demo_apps'])}):")
                for app in results['demo_apps']:
                    print(f"   ⚠️  {app}")
            
            if results.get('not_installed'):
                print(f"\n❌ Not Installed ({len(results['not_installed'])}):")
                for app in results['not_installed']:
                    print(f"   ❌ {app}")
            
            print(f"\n🔒 Vulnerability Summary:")
            print(f"   Critical: {results['critical']}")
            print(f"   High: {results['high']}")
            print(f"   Medium: {results['medium']}")
            print(f"   Low: {results['low']}")
            print(f"   Total: {results['total_vulnerabilities']}")
            
            print(f"\n⏱️  Duration: {results['duration_seconds']}s")
            print(f"📄 HTML Report: {results['report_html_url']}")
            
            print("\n" + "="*60)
            
            # Analysis
            print("\n🔍 ANALYSIS:")
            if results.get('demo_apps'):
                print(f"⚠️  WARNING: Found {len(results['demo_apps'])} apps using demo data")
                print("   These apps were NOT detected on your system:")
                for app in results['demo_apps']:
                    print(f"   - {app}")
                print("\n   This is WRONG if you don't have these apps!")
            else:
                print("✅ GOOD: All scanned apps are actually installed on your system!")
            
        else:
            print(f"\n❌ Scan failed: {result.get('error')}")
            
    except requests.exceptions.Timeout:
        print("\n❌ Timeout: Scan took too long (>3 minutes)")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def test_specific_apps():
    """Test with specific apps (some installed, some not)"""
    print("\n" + "="*60)
    print("  Testing Specific Apps Detection")
    print("="*60 + "\n")
    
    # Mix of apps you likely have and don't have
    apps_to_test = ["python", "php", "ruby", "nodejs", "git"]
    
    print(f"Testing with: {', '.join(apps_to_test)}")
    print("(Some you have, some you don't)\n")
    
    input("Press Enter to start...")
    
    url = "http://localhost:8000/execute"
    payload = {
        "message_id": f"specific-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "sender": "test_detection",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local",
            "applications": apps_to_test,
            "scan_type": "full"
        },
        "timestamp": datetime.now().isoformat()
    }
    
    print("🔍 Checking which apps are installed...\n")
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        result = response.json()
        
        if result.get("status") == "SUCCESS":
            results = result["results"]
            
            print("="*60)
            print("  DETECTION RESULTS")
            print("="*60 + "\n")
            
            installed = [app for app in results.get('applications_scanned', []) 
                        if app not in results.get('demo_apps', [])]
            demo = results.get('demo_apps', [])
            not_inst = results.get('not_installed', [])
            
            if installed:
                print(f"✅ INSTALLED ({len(installed)}):")
                for app in installed:
                    print(f"   ✅ {app}")
            
            if demo:
                print(f"\n🎭 DEMO DATA ({len(demo)}) - Not detected:")
                for app in demo:
                    print(f"   🎭 {app}")
            
            if not_inst:
                print(f"\n❌ NOT INSTALLED ({len(not_inst)}):")
                for app in not_inst:
                    print(f"   ❌ {app}")
            
            print("\n" + "="*60)
            
        else:
            print(f"\n❌ Scan failed: {result.get('error')}")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")


def main():
    """Run tests"""
    print("\n" + "="*60)
    print("  SOFTWARE DETECTION TEST SUITE")
    print("="*60)
    print("\nThis tests if the agent correctly detects:")
    print("  ✅ Installed software")
    print("  ❌ Not installed software")
    print("  🎭 Demo data (should be minimal or none!)")
    
    print("\n⚠️  Make sure the agent is running on http://localhost:8000")
    
    print("\nChoose test:")
    print("1. Auto-Detection Test (scans your system)")
    print("2. Specific Apps Test (python, php, ruby, etc.)")
    print("3. Both tests")
    
    choice = input("\nYour choice (1/2/3): ").strip()
    
    if choice == "1":
        test_auto_detection()
    elif choice == "2":
        test_specific_apps()
    elif choice == "3":
        test_auto_detection()
        print("\n\n")
        test_specific_apps()
    else:
        print("Invalid choice. Running both tests...")
        test_auto_detection()
        print("\n\n")
        test_specific_apps()
    
    print("\n\n✅ Tests complete!")


if __name__ == "__main__":
    main()

