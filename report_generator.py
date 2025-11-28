"""
Report Generator for Security Vulnerability Agent
Generates JSON and HTML reports from scan results
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape


class ReportGenerator:
    """Generates vulnerability scan reports in multiple formats"""
    
    def __init__(
        self,
        reports_dir: str = "reports",
        templates_dir: str = "templates",
        base_url: Optional[str] = None
    ):
        """
        Initialize Report Generator
        
        Args:
            reports_dir: Directory to save reports
            templates_dir: Directory containing Jinja2 templates
            base_url: Base URL for generating report URLs (e.g., https://your-app.onrender.com)
        """
        self.reports_dir = reports_dir
        self.templates_dir = templates_dir
        self.base_url = base_url or "http://localhost:8000"
        
        # Ensure reports directory exists
        os.makedirs(self.reports_dir, exist_ok=True)
        
        # Setup Jinja2 environment
        self.jinja_env = Environment(
            loader=FileSystemLoader(self.templates_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
    
    def generate_reports(
        self,
        scan_results: Dict[str, Any],
        from_cache: bool = False,
        base_url: str = None
    ) -> Dict[str, str]:
        """
        Generate both JSON and HTML reports
        
        Args:
            scan_results: Dictionary containing scan results
            from_cache: Whether results came from cache
            base_url: Dynamic base URL for report links (overrides self.base_url)
            
        Returns:
            Dictionary with report URLs
        """
        print("[Report Generator] Generating reports...")
        
        # Use provided base_url or fallback to instance base_url
        if base_url is None:
            base_url = self.base_url if self.base_url else "http://localhost:8000"
        
        # Add cache flag to results
        scan_results["from_cache"] = from_cache
        
        # Generate filenames based on scan_id
        scan_id = scan_results.get("scan_id", f"scan-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
        json_filename = f"{scan_id}.json"
        html_filename = f"{scan_id}.html"
        
        # Generate JSON report
        json_path = self.generate_json_report(scan_results, json_filename)
        json_url = f"{base_url}/reports/{json_filename}"
        
        # Generate HTML report
        html_path = self.generate_html_report(scan_results, html_filename)
        html_url = f"{self.base_url}/reports/{html_filename}"
        
        print(f"[Report Generator] Reports generated successfully")
        print(f"  - JSON: {json_path}")
        print(f"  - HTML: {html_path}")
        
        return {
            "json_url": json_url,
            "html_url": html_url,
            "json_path": json_path,
            "html_path": html_path
        }
    
    def generate_json_report(
        self,
        scan_results: Dict[str, Any],
        filename: str
    ) -> str:
        """
        Generate JSON report
        
        Args:
            scan_results: Dictionary containing scan results
            filename: Filename for the report
            
        Returns:
            Full path to the generated report
        """
        file_path = os.path.join(self.reports_dir, filename)
        
        try:
            with open(file_path, 'w') as f:
                json.dump(scan_results, f, indent=2, default=str)
            
            print(f"[Report Generator] JSON report saved: {file_path}")
            return file_path
            
        except Exception as e:
            print(f"[Report Generator] Error generating JSON report: {e}")
            raise
    
    def generate_html_report(
        self,
        scan_results: Dict[str, Any],
        filename: str
    ) -> str:
        """
        Generate HTML report using Jinja2 template
        
        Args:
            scan_results: Dictionary containing scan results
            filename: Filename for the report
            
        Returns:
            Full path to the generated report
        """
        file_path = os.path.join(self.reports_dir, filename)
        
        try:
            # Load template
            template = self.jinja_env.get_template('report.html')
            
            # Prepare template context
            context = {
                "scan_id": scan_results.get("scan_id", "Unknown"),
                "timestamp": self._format_timestamp(scan_results.get("timestamp")),
                "target": scan_results.get("target", "Unknown"),
                "scan_type": scan_results.get("scan_type", "full"),
                "duration_seconds": scan_results.get("duration_seconds", 0),
                "applications_scanned": scan_results.get("applications_scanned", []),
                "total_vulnerabilities": scan_results.get("total_vulnerabilities", 0),
                "severity_counts": scan_results.get("severity_counts", {}),
                "vulnerabilities": scan_results.get("vulnerabilities", []),
                "summary": scan_results.get("summary", "No summary available"),
                "from_cache": scan_results.get("from_cache", False),
                "not_installed": scan_results.get("not_installed", []),
                "demo_apps": scan_results.get("demo_apps", [])
            }
            
            # Render template
            html_content = template.render(**context)
            
            # Save to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"[Report Generator] HTML report saved: {file_path}")
            return file_path
            
        except Exception as e:
            print(f"[Report Generator] Error generating HTML report: {e}")
            raise
    
    def _format_timestamp(self, timestamp: Optional[str]) -> str:
        """
        Format ISO timestamp to human-readable format
        
        Args:
            timestamp: ISO format timestamp string
            
        Returns:
            Formatted timestamp string
        """
        if not timestamp:
            return "Unknown"
        
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            return dt.strftime("%B %d, %Y at %I:%M:%S %p")
        except:
            return timestamp
    
    def list_reports(self) -> Dict[str, list]:
        """
        List all available reports
        
        Returns:
            Dictionary with lists of JSON and HTML reports
        """
        json_reports = []
        html_reports = []
        
        try:
            if os.path.exists(self.reports_dir):
                for filename in os.listdir(self.reports_dir):
                    if filename.endswith('.json') and filename != '.gitkeep':
                        json_reports.append({
                            "filename": filename,
                            "url": f"{self.base_url}/reports/{filename}",
                            "created": self._get_file_creation_time(
                                os.path.join(self.reports_dir, filename)
                            )
                        })
                    elif filename.endswith('.html'):
                        html_reports.append({
                            "filename": filename,
                            "url": f"{self.base_url}/reports/{filename}",
                            "created": self._get_file_creation_time(
                                os.path.join(self.reports_dir, filename)
                            )
                        })
            
            # Sort by creation time (newest first)
            json_reports.sort(key=lambda x: x['created'], reverse=True)
            html_reports.sort(key=lambda x: x['created'], reverse=True)
            
        except Exception as e:
            print(f"[Report Generator] Error listing reports: {e}")
        
        return {
            "json_reports": json_reports,
            "html_reports": html_reports
        }
    
    def _get_file_creation_time(self, file_path: str) -> str:
        """Get file creation time as ISO string"""
        try:
            timestamp = os.path.getmtime(file_path)
            return datetime.fromtimestamp(timestamp).isoformat()
        except:
            return datetime.now().isoformat()
    
    def cleanup_old_reports(self, max_age_days: int = 30):
        """
        Remove reports older than specified days
        
        Args:
            max_age_days: Maximum age of reports in days
        """
        try:
            if not os.path.exists(self.reports_dir):
                return
            
            from datetime import timedelta
            cutoff_time = datetime.now() - timedelta(days=max_age_days)
            removed_count = 0
            
            for filename in os.listdir(self.reports_dir):
                if filename == '.gitkeep':
                    continue
                
                file_path = os.path.join(self.reports_dir, filename)
                
                if os.path.isfile(file_path):
                    file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                    
                    if file_time < cutoff_time:
                        os.remove(file_path)
                        removed_count += 1
                        print(f"[Report Generator] Removed old report: {filename}")
            
            print(f"[Report Generator] Cleanup complete: removed {removed_count} old reports")
            
        except Exception as e:
            print(f"[Report Generator] Error during cleanup: {e}")

