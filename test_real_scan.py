"""
Test Real System Scanning
This will actually scan your computer for installed software!
"""

import requests
import json
from datetime import datetime


def test_real_system_scan():
    """Test real system scanning capability"""
    
    print("\n" + "="*60)
    print("  REAL SYSTEM SCAN TEST")
    print("="*60)
    print("\n⚠️  This will scan your ACTUAL installed software!")
    print("⚠️  Make sure the agent is running on http://localhost:8000\n")
    
    input("Press Enter to start REAL system scan...")
    
    url = "http://localhost:8000/execute"
    
    # Request WITHOUT specifying applications
    # This will trigger auto-detection = REAL SCAN
    payload = {
        "message_id": f"real-scan-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "sender": "supervisor",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local",
            # NO applications specified - will auto-detect!
            "scan_type": "full"
        },
        "timestamp": datetime.now().isoformat()
    }
    
    print("\n🔍 Scanning your system...")
    print("This may take 30-60 seconds on Windows (scanning registry)...\n")
    
    try:
        response = requests.post(url, json=payload, timeout=180)
        result = response.json()
        
        if result.get("status") == "SUCCESS":
            results = result["results"]
            
            print("="*60)
            print("  REAL SCAN RESULTS")
            print("="*60 + "\n")
            
            print(f"✅ {results['summary']}\n")
            
            print(f"📦 Actually Scanned Software:")
            apps_scanned = results.get('applications_scanned', [])
            print(f"   Total: {len(apps_scanned)} software packages\n")
            
            # Show first 20
            for i, app in enumerate(apps_scanned[:20], 1):
                print(f"   {i}. {app}")
            
            if len(apps_scanned) > 20:
                print(f"   ... and {len(apps_scanned) - 20} more")
            
            print(f"\n🔒 Vulnerability Summary:")
            print(f"   🔴 Critical: {results['critical']}")
            print(f"   🟠 High:     {results['high']}")
            print(f"   🟡 Medium:   {results['medium']}")
            print(f"   🟢 Low:      {results['low']}")
            print(f"   📊 Total:    {results['total_vulnerabilities']}")
            
            print(f"\n⏱️  Scan Duration: {results['duration_seconds']}s")
            print(f"💾 From Cache: {results['from_cache']}")
            
            print(f"\n📊 Reports Generated:")
            print(f"   JSON: {results['report_json_url']}")
            print(f"   HTML: {results['report_html_url']}")
            
            print("\n" + "="*60)
            print("  ✅ REAL SCAN COMPLETE!")
            print("="*60)
            
            print("\n💡 TIP: Open the HTML report in your browser to see details!")
            print(f"   {results['report_html_url']}")
            
        else:
            print(f"\n❌ Scan failed: {result.get('error')}")
            
    except requests.exceptions.Timeout:
        print("\n❌ Request timeout. Scan took too long (>3 minutes).")
        print("This can happen on first Windows scan. Try again!")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def test_system_scanner_directly():
    """Test the system scanner module directly"""
    print("\n" + "="*60)
    print("  DIRECT SYSTEM SCANNER TEST")
    print("="*60 + "\n")
    
    from system_scanner import SystemScanner
    
    scanner = SystemScanner()
    print("Scanning system...")
    software = scanner.scan_all()
    
    print("\n" + "="*60)
    print(f"  DETECTED {len(software)} SOFTWARE PACKAGES")
    print("="*60 + "\n")
    
    # Group by source
    by_source = {}
    for soft in software:
        source = soft.get("source", "unknown")
        if source not in by_source:
            by_source[source] = []
        by_source[source].append(soft)
    
    # Display by source
    for source, items in by_source.items():
        print(f"\n{source.upper()} ({len(items)} packages):")
        for i, soft in enumerate(items[:10], 1):  # Show first 10 per source
            print(f"  {i}. {soft['name']} v{soft['version']}")
        if len(items) > 10:
            print(f"  ... and {len(items) - 10} more")
    
    print("\n" + "="*60)
    summary = scanner.get_software_summary()
    print(f"Total Software: {summary['total_detected']}")
    print(f"System: {summary['system']}")
    print(f"Detection Sources: {list(summary['by_source'].keys())}")
    print("="*60 + "\n")


def main():
    """Main test menu"""
    print("\n" + "="*60)
    print("  REAL SYSTEM SCANNING TEST SUITE")
    print("="*60)
    
    print("\nChoose test:")
    print("1. Test Direct System Scanner (fast, no API)")
    print("2. Test Full Agent Scan (complete, with NVD API)")
    print("3. Both tests")
    
    choice = input("\nYour choice (1/2/3): ").strip()
    
    if choice == "1":
        test_system_scanner_directly()
    elif choice == "2":
        test_real_system_scan()
    elif choice == "3":
        test_system_scanner_directly()
        print("\n\n")
        test_real_system_scan()
    else:
        print("Invalid choice. Running both tests...")
        test_system_scanner_directly()
        print("\n\n")
        test_real_system_scan()


if __name__ == "__main__":
    main()

