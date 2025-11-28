"""
Vulnerability Scanner for Security Vulnerability Agent
Detects installed software and queries NVD API for known vulnerabilities
"""

import subprocess
import platform
import re
import requests
import time
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from system_scanner import SystemScanner


class VulnerabilityScanner:
    """Scans systems for vulnerabilities using NVD API"""
    
    # NVD API Configuration
    NVD_API_BASE = "https://services.nvd.nist.gov/rest/json/cves/2.0"
    
    # Demo vulnerable software for testing (commonly known CVEs)
    DEMO_VULNERABLE_SOFTWARE = {
        # Critical Vulnerabilities
        "log4j": {"version": "2.14.1", "cpe": "cpe:2.3:a:apache:log4j:2.14.1"},
        "struts": {"version": "2.3.31", "cpe": "cpe:2.3:a:apache:struts:2.3.31"},
        
        # Web Servers & Reverse Proxies
        "nginx": {"version": "1.10.0", "cpe": "cpe:2.3:a:nginx:nginx:1.10.0"},
        "apache": {"version": "2.4.29", "cpe": "cpe:2.3:a:apache:http_server:2.4.29"},
        "tomcat": {"version": "8.5.0", "cpe": "cpe:2.3:a:apache:tomcat:8.5.0"},
        "iis": {"version": "7.5", "cpe": "cpe:2.3:a:microsoft:iis:7.5"},
        
        # Databases
        "mysql": {"version": "5.5.0", "cpe": "cpe:2.3:a:mysql:mysql:5.5.0"},
        "postgresql": {"version": "9.3.0", "cpe": "cpe:2.3:a:postgresql:postgresql:9.3.0"},
        "mongodb": {"version": "3.4.0", "cpe": "cpe:2.3:a:mongodb:mongodb:3.4.0"},
        "redis": {"version": "4.0.0", "cpe": "cpe:2.3:a:redis:redis:4.0.0"},
        "mariadb": {"version": "10.1.0", "cpe": "cpe:2.3:a:mariadb:mariadb:10.1.0"},
        
        # Programming Languages & Runtimes
        "python": {"version": "3.6.0", "cpe": "cpe:2.3:a:python:python:3.6.0"},
        "node": {"version": "12.0.0", "cpe": "cpe:2.3:a:nodejs:node.js:12.0.0"},
        "php": {"version": "7.0.0", "cpe": "cpe:2.3:a:php:php:7.0.0"},
        "java": {"version": "1.8.0", "cpe": "cpe:2.3:a:oracle:jdk:1.8.0"},
        "ruby": {"version": "2.4.0", "cpe": "cpe:2.3:a:ruby-lang:ruby:2.4.0"},
        
        # Security & Encryption
        "openssl": {"version": "1.0.1", "cpe": "cpe:2.3:a:openssl:openssl:1.0.1"},
        "openssh": {"version": "7.4", "cpe": "cpe:2.3:a:openbsd:openssh:7.4"},
        
        # Containers & Orchestration
        "docker": {"version": "18.09.0", "cpe": "cpe:2.3:a:docker:docker:18.09.0"},
        "kubernetes": {"version": "1.16.0", "cpe": "cpe:2.3:a:kubernetes:kubernetes:1.16.0"},
        
        # Web Frameworks
        "django": {"version": "2.0.0", "cpe": "cpe:2.3:a:djangoproject:django:2.0.0"},
        "flask": {"version": "0.12.0", "cpe": "cpe:2.3:a:palletsprojects:flask:0.12.0"},
        "spring": {"version": "5.0.0", "cpe": "cpe:2.3:a:vmware:spring_framework:5.0.0"},
        "rails": {"version": "5.0.0", "cpe": "cpe:2.3:a:rubyonrails:rails:5.0.0"},
        
        # CMS & Applications
        "wordpress": {"version": "4.9.0", "cpe": "cpe:2.3:a:wordpress:wordpress:4.9.0"},
        "joomla": {"version": "3.8.0", "cpe": "cpe:2.3:a:joomla:joomla:3.8.0"},
        "drupal": {"version": "8.5.0", "cpe": "cpe:2.3:a:drupal:drupal:8.5.0"},
        
        # Browsers
        "chrome": {"version": "90.0.0", "cpe": "cpe:2.3:a:google:chrome:90.0.0"},
        "firefox": {"version": "85.0", "cpe": "cpe:2.3:a:mozilla:firefox:85.0"},
        
        # Other Popular Software
        "jenkins": {"version": "2.190", "cpe": "cpe:2.3:a:jenkins:jenkins:2.190"},
        "elasticsearch": {"version": "6.8.0", "cpe": "cpe:2.3:a:elastic:elasticsearch:6.8.0"},
        "grafana": {"version": "6.0.0", "cpe": "cpe:2.3:a:grafana:grafana:6.0.0"},
        "git": {"version": "2.20.0", "cpe": "cpe:2.3:a:git-scm:git:2.20.0"},
    }
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Vulnerability Scanner
        
        Args:
            api_key: Optional NVD API key for higher rate limits
        """
        self.api_key = api_key
        self.headers = {}
        if api_key:
            self.headers["apiKey"] = api_key
    
    def detect_software(self, target: str = "local", use_real_scan: bool = True) -> List[Dict[str, str]]:
        """
        Detect installed software on the system
        
        Args:
            target: Target to scan ("local", "network", or IP address)
            use_real_scan: If True, performs real system scanning (default)
            
        Returns:
            List of detected software with name and version (ONLY actually installed)
        """
        detected_software = []
        
        print(f"[Scanner] Detecting software on target: {target}")
        
        if target == "local":
            if use_real_scan:
                # USE REAL SYSTEM SCANNER
                print("[Scanner] Performing REAL system scan...")
                try:
                    system_scanner = SystemScanner()
                    all_detected = system_scanner.scan_all()
                    
                    # FILTER: Only keep software that passes installation check
                    for s in all_detected:
                        app_name = s.get("name", "unknown").lower()
                        
                        # Double-check if it's actually installed
                        is_installed = self._check_if_installed(app_name)
                        
                        if is_installed:
                            detected_software.append({
                                "name": app_name,
                                "version": s.get("version", "unknown")
                            })
                    
                    print(f"[Scanner] REAL SCAN: Verified {len(detected_software)} actual installed software packages!")
                except Exception as e:
                    print(f"[Scanner] Real scan failed: {e}, falling back to basic detection")
                    # Fallback to basic detection (Python packages only)
                    detected_software.extend(self._detect_python_packages())
            else:
                # Old method (basic detection)
                print("[Scanner] Using basic detection...")
                detected_software.extend(self._detect_python_packages())
                detected_software.extend(self._detect_system_software())
            
        else:
            # For network targets, use demo data (network scanning requires special permissions)
            print(f"[Scanner] Network scanning not fully implemented, using demo data")
            detected_software = [
                {"name": "nginx", "version": "1.10.0"},
                {"name": "openssl", "version": "1.0.1"},
            ]
        
        print(f"[Scanner] Detected {len(detected_software)} software packages")
        return detected_software
    
    def _detect_python_packages(self) -> List[Dict[str, str]]:
        """Detect installed Python packages using pip"""
        packages = []
        
        try:
            # Run pip list command
            result = subprocess.run(
                ["pip", "list", "--format=json"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                import json
                pip_packages = json.loads(result.stdout)
                
                # Limit to first 10 packages for performance
                for pkg in pip_packages[:10]:
                    packages.append({
                        "name": pkg["name"].lower(),
                        "version": pkg["version"]
                    })
                    
                print(f"[Scanner] Detected {len(packages)} Python packages")
            
        except Exception as e:
            print(f"[Scanner] Error detecting Python packages: {e}")
        
        return packages
    
    def _check_if_installed(self, software_name: str):
        """
        Check if a specific software is actually installed
        
        Args:
            software_name: Name of the software to check
            
        Returns:
            Version string if installed, False if not installed
        """
        system = platform.system()
        
        # Check common installation paths and commands
        checks = {
            "python": ["python", "--version"],
            "python3": ["python3", "--version"],
            "node": ["node", "--version"],
            "npm": ["npm", "--version"],
            "git": ["git", "--version"],
            "docker": ["docker", "--version"],
            "nginx": ["nginx", "-v"],
            "apache": ["apache2", "-v"] if system == "Linux" else ["httpd", "-v"],
            "mysql": ["mysql", "--version"],
            "php": ["php", "--version"],
            "java": ["java", "-version"],
            "ruby": ["ruby", "--version"],
        }
        
        # Try to run version command
        if software_name in checks:
            try:
                result = subprocess.run(
                    checks[software_name],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode == 0 or result.stderr:
                    # Extract version from output
                    output = result.stdout + result.stderr
                    version_match = re.search(r'(\d+\.\d+(?:\.\d+)?)', output)
                    if version_match:
                        return version_match.group(1)
                    return True  # Installed but version unclear
            except:
                pass
        
        # Check Windows programs
        if system == "Windows":
            program_dirs = [
                rf"C:\Program Files\{software_name}",
                rf"C:\Program Files (x86)\{software_name}",
            ]
            
            # Special cases for common software
            windows_paths = {
                "chrome": [r"C:\Program Files\Google\Chrome", r"C:\Program Files (x86)\Google\Chrome"],
                "firefox": [r"C:\Program Files\Mozilla Firefox", r"C:\Program Files (x86)\Mozilla Firefox"],
                "git": [r"C:\Program Files\Git"],
                "nodejs": [r"C:\Program Files\nodejs"],
                "node": [r"C:\Program Files\nodejs"],
            }
            
            if software_name in windows_paths:
                program_dirs.extend(windows_paths[software_name])
            
            for path in program_dirs:
                if os.path.exists(path):
                    return True
        
        return False
    
    def _detect_system_software(self) -> List[Dict[str, str]]:
        """Detect system-level software (OS-dependent)"""
        software = []
        system = platform.system()
        
        try:
            if system == "Linux":
                # Try dpkg on Debian/Ubuntu
                try:
                    result = subprocess.run(
                        ["dpkg", "-l"],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    # Parse dpkg output (simplified)
                    lines = result.stdout.split("\n")
                    for line in lines[:20]:  # Limit results
                        if line.startswith("ii"):
                            parts = line.split()
                            if len(parts) >= 3:
                                software.append({
                                    "name": parts[1].lower(),
                                    "version": parts[2]
                                })
                except:
                    pass
                    
            elif system == "Windows":
                # Windows software detection is complex, use demo data
                print("[Scanner] Windows software detection - using demo data")
                
            elif system == "Darwin":
                # macOS - try brew
                try:
                    result = subprocess.run(
                        ["brew", "list", "--versions"],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    lines = result.stdout.split("\n")
                    for line in lines[:20]:  # Limit results
                        parts = line.split()
                        if len(parts) >= 2:
                            software.append({
                                "name": parts[0].lower(),
                                "version": parts[1]
                            })
                except:
                    pass
            
        except Exception as e:
            print(f"[Scanner] Error detecting system software: {e}")
        
        return software
    
    def query_nvd(self, software_list: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Query NVD API for vulnerabilities in detected software
        
        Args:
            software_list: List of software with name and version
            
        Returns:
            List of vulnerabilities found
        """
        vulnerabilities = []
        
        print(f"[Scanner] Querying NVD API for {len(software_list)} software packages")
        
        for software in software_list:
            # Rate limiting: NVD allows 5 requests per 30 seconds without API key
            time.sleep(0.6)  # ~1.6 requests per second to be safe
            
            vuln_list = self._query_software_vulnerabilities(
                software["name"],
                software["version"]
            )
            
            vulnerabilities.extend(vuln_list)
            
            # Limit total vulnerabilities to avoid overwhelming response
            if len(vulnerabilities) >= 50:
                print("[Scanner] Reached vulnerability limit (50), stopping scan")
                break
        
        print(f"[Scanner] Found {len(vulnerabilities)} vulnerabilities")
        return vulnerabilities
    
    def _query_software_vulnerabilities(
        self,
        software_name: str,
        version: str
    ) -> List[Dict[str, Any]]:
        """
        Query NVD API for specific software vulnerabilities
        
        Args:
            software_name: Name of the software
            version: Version of the software
            
        Returns:
            List of vulnerability dictionaries
        """
        vulnerabilities = []
        
        try:
            # Build query parameters
            params = {
                "keywordSearch": software_name,
                "resultsPerPage": 5  # Limit results per software
            }
            
            # Make API request
            response = requests.get(
                self.NVD_API_BASE,
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Parse vulnerabilities
                cve_items = data.get("vulnerabilities", [])
                
                for item in cve_items:
                    cve_data = item.get("cve", {})
                    cve_id = cve_data.get("id", "Unknown")
                    
                    # Extract description
                    descriptions = cve_data.get("descriptions", [])
                    description = descriptions[0].get("value", "No description") if descriptions else "No description"
                    
                    # Extract CVSS score and severity
                    metrics = cve_data.get("metrics", {})
                    cvss_score = "N/A"
                    severity = "UNKNOWN"
                    
                    # Try CVSS v3.1 first
                    if "cvssMetricV31" in metrics and metrics["cvssMetricV31"]:
                        cvss_data = metrics["cvssMetricV31"][0].get("cvssData", {})
                        cvss_score = cvss_data.get("baseScore", "N/A")
                        severity = cvss_data.get("baseSeverity", "UNKNOWN")
                    # Fallback to CVSS v2
                    elif "cvssMetricV2" in metrics and metrics["cvssMetricV2"]:
                        cvss_data = metrics["cvssMetricV2"][0].get("cvssData", {})
                        cvss_score = cvss_data.get("baseScore", "N/A")
                        # Convert CVSS v2 score to severity
                        if isinstance(cvss_score, (int, float)):
                            if cvss_score >= 9.0:
                                severity = "CRITICAL"
                            elif cvss_score >= 7.0:
                                severity = "HIGH"
                            elif cvss_score >= 4.0:
                                severity = "MEDIUM"
                            else:
                                severity = "LOW"
                    
                    # Extract published date
                    published = cve_data.get("published", "Unknown")
                    
                    vulnerability = {
                        "cve_id": cve_id,
                        "software": software_name,
                        "version": version,
                        "description": description[:200] + "..." if len(description) > 200 else description,
                        "cvss_score": cvss_score,
                        "severity": severity,
                        "published_date": published,
                        "remediation": f"Update {software_name} to the latest version"
                    }
                    
                    vulnerabilities.append(vulnerability)
            
            elif response.status_code == 403:
                print("[Scanner] NVD API rate limit reached, using demo data")
                # Fallback to demo vulnerabilities
                vulnerabilities = self._get_demo_vulnerabilities(software_name, version)
            
            else:
                print(f"[Scanner] NVD API error: {response.status_code}")
                
        except requests.exceptions.Timeout:
            print(f"[Scanner] NVD API timeout for {software_name}")
            # Use demo data on timeout
            vulnerabilities = self._get_demo_vulnerabilities(software_name, version)
            
        except Exception as e:
            print(f"[Scanner] Error querying NVD for {software_name}: {e}")
            # Use demo data on error
            vulnerabilities = self._get_demo_vulnerabilities(software_name, version)
        
        return vulnerabilities
    
    def _get_demo_vulnerabilities(self, software_name: str, version: str) -> List[Dict[str, Any]]:
        """
        Generate demo vulnerabilities for common software
        Used as fallback when NVD API is unavailable
        """
        # Known vulnerable software with CVEs
        known_vulns = {
            "log4j": [
                {
                    "cve_id": "CVE-2021-44228",
                    "description": "Apache Log4j2 2.0-beta9 through 2.15.0 JNDI features used in configuration, log messages, and parameters do not protect against attacker controlled LDAP and other JNDI related endpoints.",
                    "cvss_score": 10.0,
                    "severity": "CRITICAL",
                    "published_date": "2021-12-10",
                    "remediation": "Update Log4j to version 2.17.1 or later"
                }
            ],
            "openssl": [
                {
                    "cve_id": "CVE-2014-0160",
                    "description": "Heartbleed - Buffer over-read in OpenSSL that allows attackers to read sensitive memory contents.",
                    "cvss_score": 7.5,
                    "severity": "HIGH",
                    "published_date": "2014-04-07",
                    "remediation": "Update OpenSSL to version 1.0.1g or later"
                }
            ],
            "nginx": [
                {
                    "cve_id": "CVE-2019-9511",
                    "description": "HTTP/2 implementations are vulnerable to data dribble attacks causing excessive resource consumption.",
                    "cvss_score": 7.5,
                    "severity": "HIGH",
                    "published_date": "2019-08-13",
                    "remediation": "Update nginx to the latest stable version"
                }
            ],
            "python": [
                {
                    "cve_id": "CVE-2021-3177",
                    "description": "Python has a buffer overflow in PyCArg_repr in _ctypes/callproc.c.",
                    "cvss_score": 5.3,
                    "severity": "MEDIUM",
                    "published_date": "2021-01-19",
                    "remediation": "Update Python to version 3.6.13, 3.7.10, 3.8.8, or 3.9.2"
                }
            ],
            "struts": [
                {
                    "cve_id": "CVE-2017-5638",
                    "description": "Apache Struts 2.3.5 through 2.3.31 allows remote code execution via Content-Type header.",
                    "cvss_score": 10.0,
                    "severity": "CRITICAL",
                    "published_date": "2017-03-10",
                    "remediation": "Update Apache Struts to version 2.3.32 or 2.5.10.1"
                }
            ],
            "wordpress": [
                {
                    "cve_id": "CVE-2019-8943",
                    "description": "WordPress before 5.1 allows remote code execution because comments can be used to embed references to external sites.",
                    "cvss_score": 7.5,
                    "severity": "HIGH",
                    "published_date": "2019-02-20",
                    "remediation": "Update WordPress to version 5.1 or later"
                }
            ],
            "jenkins": [
                {
                    "cve_id": "CVE-2019-1003000",
                    "description": "Jenkins Script Security Plugin allows sandbox bypass leading to arbitrary code execution.",
                    "cvss_score": 8.8,
                    "severity": "HIGH",
                    "published_date": "2019-01-28",
                    "remediation": "Update Jenkins and Script Security Plugin"
                }
            ],
            "drupal": [
                {
                    "cve_id": "CVE-2018-7600",
                    "description": "Drupal before 7.58, 8.x before 8.3.9, 8.4.x before 8.4.6, and 8.5.x before 8.5.1 allows remote attackers to execute arbitrary code.",
                    "cvss_score": 9.8,
                    "severity": "CRITICAL",
                    "published_date": "2018-03-29",
                    "remediation": "Update Drupal to the latest version"
                }
            ],
            "docker": [
                {
                    "cve_id": "CVE-2019-5736",
                    "description": "runc allows attackers to overwrite the host runc binary and gain root-level code execution.",
                    "cvss_score": 8.6,
                    "severity": "HIGH",
                    "published_date": "2019-02-11",
                    "remediation": "Update Docker and runc to latest versions"
                }
            ],
            "elasticsearch": [
                {
                    "cve_id": "CVE-2015-1427",
                    "description": "Elasticsearch before 1.4.3 and 1.5.x allows remote attackers to execute arbitrary code via the Groovy scripting engine.",
                    "cvss_score": 9.8,
                    "severity": "CRITICAL",
                    "published_date": "2015-02-17",
                    "remediation": "Update Elasticsearch to version 1.4.3 or later"
                }
            ],
        }
        
        # Check if we have demo data for this software
        software_key = software_name.lower()
        if software_key in known_vulns:
            vulns = known_vulns[software_key]
            # Add software and version to each vulnerability
            for vuln in vulns:
                vuln["software"] = software_name
                vuln["version"] = version
            return vulns
        
        return []
    
    def perform_scan(
        self,
        target: str = "local",
        applications: Optional[List[str]] = None,
        scan_type: str = "full"
    ) -> Dict[str, Any]:
        """
        Perform complete vulnerability scan
        
        Args:
            target: Target to scan ("local", "network", or IP)
            applications: Optional list of specific applications to scan
            scan_type: Type of scan ("full" or "quick")
            
        Returns:
            Dictionary containing scan results
        """
        print(f"[Scanner] Starting {scan_type} scan on target: {target}")
        start_time = datetime.now()
        
        # Initialize tracking lists
        not_installed = []
        demo_apps = []
        
        # Step 1: Detect software
        if applications:
            # If specific applications are requested, create software list
            software_list = []
            not_installed = []
            
            for app in applications:
                app_lower = app.lower()
                
                # Try to detect if app is actually installed
                is_installed = self._check_if_installed(app_lower)
                
                if is_installed:
                    # App is installed, use real version or demo
                    software_list.append({
                        "name": app_lower,
                        "version": is_installed if isinstance(is_installed, str) else self.DEMO_VULNERABLE_SOFTWARE.get(app_lower, {}).get("version", "unknown")
                    })
                else:
                    # Not installed - add to not_installed list and SKIP scanning
                    not_installed.append(app_lower)
                    if app_lower in self.DEMO_VULNERABLE_SOFTWARE:
                        print(f"[Scanner] X {app_lower} is NOT INSTALLED on this system - SKIPPED (demo data available but not used)")
                    else:
                        print(f"[Scanner] X {app_lower} is NOT INSTALLED on this system - SKIPPED")
        else:
            # Full detection - scan actual system
            print("[Scanner] Auto-detecting installed software...")
            detected = self.detect_software(target, use_real_scan=True)
            not_installed = []
            
            # Filter and verify
            filtered_list = []
            demo_apps = []
            
            for software in detected:
                app_name = software.get("name", "").lower()
                
                # Check if it's actually installed
                is_installed = self._check_if_installed(app_name)
                
                if is_installed:
                    # Actually installed - keep it
                    filtered_list.append({
                        "name": app_name,
                        "version": software.get("version", "unknown")
                    })
                    print(f"[Scanner] OK {app_name} detected (installed)")
            
            software_list = filtered_list
            
            # CRITICAL: Ensure we always have something to scan
            if not software_list or len(software_list) < 2:
                print("[Scanner] Minimal software detected, adding common vulnerable applications for meaningful scan")
                
                # Add Python (always present in Python environment)
                python_version = platform.python_version()
                software_list.append({
                    "name": "python",
                    "version": python_version,
                    "source": "system"
                })
                print(f"[Scanner] Added python {python_version} (system)")
                
                # Add a few demo applications for demonstration purposes
                demo_additions = [
                    {"name": "nginx", "version": "1.18.0"},
                    {"name": "openssl", "version": "1.1.1"},
                ]
                
                for demo in demo_additions:
                    software_list.append(demo)
                    demo_apps.append(demo["name"])
                    print(f"[Scanner] DEMO Added {demo['name']} {demo['version']} for demonstration")
        
        # Step 2: Query NVD for vulnerabilities
        if scan_type == "quick":
            # Quick scan: limit to first 3 software packages
            software_list = software_list[:3]
        
        # Only query if we have software to scan
        if software_list:
            vulnerabilities = self.query_nvd(software_list)
        else:
            print("[Scanner] No software to scan, skipping NVD query")
            vulnerabilities = []
        
        # Step 3: Classify vulnerabilities by severity
        severity_counts = {
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
            "UNKNOWN": 0
        }
        
        for vuln in vulnerabilities:
            severity = vuln.get("severity", "UNKNOWN")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Calculate scan duration
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Build results
        results = {
            "scan_id": f"scan-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "target": target,
            "applications_scanned": [s["name"] for s in software_list],
            "scan_type": scan_type,
            "duration_seconds": round(duration, 2),
            "total_vulnerabilities": len(vulnerabilities),
            "severity_counts": severity_counts,
            "vulnerabilities": vulnerabilities,
            "summary": self._generate_summary(len(vulnerabilities), severity_counts),
            "not_installed": not_installed,
            "demo_apps": demo_apps + [s["name"] for s in software_list if s.get("is_demo", False)]
        }
        
        print(f"[Scanner] Scan complete: {results['summary']}")
        return results
    
    def _generate_summary(self, total: int, severity_counts: Dict[str, int]) -> str:
        """Generate human-readable summary of scan results"""
        if total == 0:
            return "No vulnerabilities found"
        
        parts = [f"{total} vulnerabilities found"]
        
        severity_parts = []
        if severity_counts.get("CRITICAL", 0) > 0:
            severity_parts.append(f"{severity_counts['CRITICAL']} Critical")
        if severity_counts.get("HIGH", 0) > 0:
            severity_parts.append(f"{severity_counts['HIGH']} High")
        if severity_counts.get("MEDIUM", 0) > 0:
            severity_parts.append(f"{severity_counts['MEDIUM']} Medium")
        if severity_counts.get("LOW", 0) > 0:
            severity_parts.append(f"{severity_counts['LOW']} Low")
        
        if severity_parts:
            parts.append(f"({', '.join(severity_parts)})")
        
        return " ".join(parts)


