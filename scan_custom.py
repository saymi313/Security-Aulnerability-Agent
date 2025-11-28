"""
Custom Vulnerability Scan - Choose your own applications
"""

import requests
import json
from datetime import datetime


# All available applications
AVAILABLE_APPS = {
    "Critical Vulnerabilities": ["log4j", "struts"],
    "Web Servers": ["nginx", "apache", "tomcat", "iis"],
    "Databases": ["mysql", "postgresql", "mongodb", "redis", "mariadb"],
    "Languages": ["python", "node", "php", "java", "ruby"],
    "Security": ["openssl", "openssh"],
    "DevOps": ["docker", "kubernetes", "jenkins", "git"],
    "Frameworks": ["django", "flask", "spring", "rails"],
    "CMS": ["wordpress", "joomla", "drupal"],
    "Monitoring": ["elasticsearch", "grafana"],
    "Browsers": ["chrome", "firefox"],
}


def display_menu():
    """Display available applications"""
    print("\n" + "="*60)
    print("  Available Applications for Scanning")
    print("="*60 + "\n")
    
    for category, apps in AVAILABLE_APPS.items():
        print(f"\n{category}:")
        for app in apps:
            print(f"  - {app}")
    
    print("\n" + "="*60)


def run_scan(applications):
    """Run vulnerability scan for specified applications"""
    url = "http://localhost:8000/execute"
    payload = {
        "message_id": f"custom-{datetime.now().strftime('%Y%m%d%H%M%S')}",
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
    
    print(f"\n🔍 Scanning {len(applications)} applications...")
    print(f"Applications: {', '.join(applications)}")
    print("\n⏳ Please wait (15-30 seconds)...\n")
    
    try:
        response = requests.post(url, json=payload, timeout=120)
        result = response.json()
        
        if result.get("status") == "SUCCESS":
            results = result["results"]
            
            print("="*60)
            print(f"  Scan Results")
            print("="*60 + "\n")
            
            print(f"✅ {results['summary']}\n")
            
            print("Severity Breakdown:")
            print(f"  🔴 Critical: {results['critical']}")
            print(f"  🟠 High:     {results['high']}")
            print(f"  🟡 Medium:   {results['medium']}")
            print(f"  🟢 Low:      {results['low']}")
            
            print(f"\n⏱️  Scan Duration: {results['duration_seconds']}s")
            print(f"💾 From Cache: {results['from_cache']}")
            
            print(f"\n📊 Reports Generated:")
            print(f"  JSON: {results['report_json_url']}")
            print(f"  HTML: {results['report_html_url']}")
            
            print("\n" + "="*60)
            
            # Ask if user wants to see detailed vulnerabilities
            if results['total_vulnerabilities'] > 0:
                show_details = input("\nShow detailed vulnerability list? (y/n): ")
                if show_details.lower() == 'y':
                    # Get the full report
                    report_response = requests.get(results['report_json_url'])
                    report = report_response.json()
                    
                    print("\n" + "="*60)
                    print("  Detailed Vulnerabilities")
                    print("="*60 + "\n")
                    
                    for i, vuln in enumerate(report.get('vulnerabilities', []), 1):
                        print(f"{i}. {vuln['cve_id']} - {vuln['software']} v{vuln['version']}")
                        print(f"   Severity: {vuln['severity']} (CVSS: {vuln['cvss_score']})")
                        print(f"   {vuln['description'][:100]}...")
                        print(f"   Remediation: {vuln['remediation']}")
                        print()
            
        else:
            print(f"\n❌ Scan failed: {result.get('error')}")
            
    except requests.exceptions.Timeout:
        print("\n❌ Request timeout. Scan took too long.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def main():
    """Main interactive scan program"""
    print("\n" + "="*60)
    print("  Custom Vulnerability Scanner")
    print("="*60)
    print("\n⚠️  Make sure the agent is running on http://localhost:8000")
    
    # Display available applications
    display_menu()
    
    # Get user input
    print("\nEnter applications to scan (comma-separated):")
    print("Example: log4j,nginx,mysql,python,docker\n")
    
    user_input = input("Applications: ").strip()
    
    if not user_input:
        print("\n❌ No applications specified. Using default critical apps.")
        applications = ["log4j", "struts", "openssl", "wordpress"]
    else:
        applications = [app.strip().lower() for app in user_input.split(',')]
    
    # Validate applications
    all_apps = [app for apps in AVAILABLE_APPS.values() for app in apps]
    invalid_apps = [app for app in applications if app not in all_apps]
    
    if invalid_apps:
        print(f"\n⚠️  Warning: Unknown applications: {', '.join(invalid_apps)}")
        print("These will be skipped.\n")
        applications = [app for app in applications if app in all_apps]
    
    if not applications:
        print("\n❌ No valid applications to scan.")
        return
    
    # Run the scan
    run_scan(applications)
    
    print("\n✅ Scan complete! Check the HTML report in your browser.")


if __name__ == "__main__":
    main()

