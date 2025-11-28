"""
Extended Vulnerability Scan - Tests all available applications
"""

import requests
import json
from datetime import datetime
import time


def scan_category(category_name, applications):
    """Scan a specific category of applications"""
    print(f"\n{'='*60}")
    print(f"  Scanning: {category_name}")
    print(f"{'='*60}\n")
    
    url = "http://localhost:8000/execute"
    payload = {
        "message_id": f"scan-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "sender": "supervisor",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local",
            "applications": applications,
            "scan_type": "full"
        },
        "timestamp": datetime.now().isoformat()
    }
    
    print(f"Applications to scan: {', '.join(applications)}")
    print("Scanning... (this may take 15-30 seconds)\n")
    
    try:
        response = requests.post(url, json=payload, timeout=120)
        result = response.json()
        
        if result.get("status") == "SUCCESS":
            results = result["results"]
            print(f"✅ Scan Complete!")
            print(f"   Total Vulnerabilities: {results['total_vulnerabilities']}")
            print(f"   Critical: {results['critical']}")
            print(f"   High: {results['high']}")
            print(f"   Medium: {results['medium']}")
            print(f"   Low: {results['low']}")
            print(f"   From Cache: {results['from_cache']}")
            print(f"   Duration: {results['duration_seconds']}s")
            print(f"\n📄 HTML Report: {results['report_html_url']}")
            return results
        else:
            print(f"❌ Scan failed: {result.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def main():
    """Run comprehensive vulnerability scans across different categories"""
    
    print("\n" + "="*60)
    print("  Extended Security Vulnerability Scan")
    print("="*60)
    print("\nScanning multiple application categories...")
    print("⚠️  Make sure the agent is running on http://localhost:8000\n")
    
    input("Press Enter to start comprehensive scan...")
    
    # Category 1: Critical Vulnerabilities
    scan_category(
        "Critical Vulnerabilities",
        ["log4j", "struts", "drupal", "elasticsearch"]
    )
    
    time.sleep(2)
    
    # Category 2: Web Servers
    scan_category(
        "Web Servers & Reverse Proxies",
        ["nginx", "apache", "tomcat", "iis"]
    )
    
    time.sleep(2)
    
    # Category 3: Databases
    scan_category(
        "Databases",
        ["mysql", "postgresql", "mongodb", "redis", "mariadb"]
    )
    
    time.sleep(2)
    
    # Category 4: Programming Languages
    scan_category(
        "Programming Languages & Runtimes",
        ["python", "node", "php", "java", "ruby"]
    )
    
    time.sleep(2)
    
    # Category 5: Security Tools
    scan_category(
        "Security & Encryption",
        ["openssl", "openssh"]
    )
    
    time.sleep(2)
    
    # Category 6: DevOps Tools
    scan_category(
        "Containers & DevOps",
        ["docker", "kubernetes", "jenkins", "git"]
    )
    
    time.sleep(2)
    
    # Category 7: Web Frameworks
    scan_category(
        "Web Frameworks",
        ["django", "flask", "spring", "rails"]
    )
    
    time.sleep(2)
    
    # Category 8: CMS & Applications
    scan_category(
        "Content Management Systems",
        ["wordpress", "joomla", "drupal"]
    )
    
    time.sleep(2)
    
    # Category 9: Monitoring & Analytics
    scan_category(
        "Monitoring & Analytics",
        ["elasticsearch", "grafana"]
    )
    
    time.sleep(2)
    
    # Category 10: Browsers
    scan_category(
        "Web Browsers",
        ["chrome", "firefox"]
    )
    
    print("\n" + "="*60)
    print("  All Scans Complete!")
    print("="*60)
    print("\n✅ Check http://localhost:8000/reports/ for all generated reports\n")


if __name__ == "__main__":
    main()

