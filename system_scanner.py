"""
Real System Scanner - Detects actually installed software on the system
Works on Windows, Linux, and macOS
"""

import subprocess
import platform
import re
import json
from typing import List, Dict, Any


class SystemScanner:
    """Real system scanner that detects installed software"""
    
    def __init__(self):
        self.system = platform.system()
        self.detected_software = []
    
    def scan_all(self) -> List[Dict[str, str]]:
        """
        Scan system for all installed software
        
        Returns:
            List of detected software with name and version
        """
        print(f"[SystemScanner] Scanning {self.system} system...")
        
        # Python packages (works on all platforms)
        self.detected_software.extend(self._scan_python_packages())
        
        # System-specific scanning
        if self.system == "Windows":
            self.detected_software.extend(self._scan_windows_software())
            self.detected_software.extend(self._scan_windows_registry())
        elif self.system == "Linux":
            self.detected_software.extend(self._scan_linux_software())
        elif self.system == "Darwin":  # macOS
            self.detected_software.extend(self._scan_macos_software())
        
        # Remove duplicates
        self.detected_software = self._remove_duplicates(self.detected_software)
        
        print(f"[SystemScanner] Found {len(self.detected_software)} installed software packages")
        return self.detected_software
    
    def _scan_python_packages(self) -> List[Dict[str, str]]:
        """Scan Python packages using pip"""
        packages = []
        
        try:
            result = subprocess.run(
                ["pip", "list", "--format=json"],
                capture_output=True,
                text=True,
                timeout=15
            )
            
            if result.returncode == 0:
                pip_packages = json.loads(result.stdout)
                for pkg in pip_packages[:20]:  # Limit to 20
                    packages.append({
                        "name": pkg["name"].lower(),
                        "version": pkg["version"],
                        "source": "pip"
                    })
                print(f"[SystemScanner] Found {len(packages)} Python packages")
        except Exception as e:
            print(f"[SystemScanner] Error scanning Python packages: {e}")
        
        return packages
    
    def _scan_windows_software(self) -> List[Dict[str, str]]:
        """
        Scan Windows installed programs using multiple methods
        """
        software = []
        
        print("[SystemScanner] Scanning Windows installed programs...")
        
        # Method 1: PowerShell Get-WmiObject
        try:
            ps_command = """
            Get-WmiObject -Class Win32_Product | 
            Select-Object Name, Version | 
            ConvertTo-Json -Compress
            """
            
            result = subprocess.run(
                ["powershell", "-Command", ps_command],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0 and result.stdout.strip():
                try:
                    products = json.loads(result.stdout)
                    if not isinstance(products, list):
                        products = [products]
                    
                    for product in products[:30]:  # Limit to 30
                        if product.get("Name") and product.get("Version"):
                            software.append({
                                "name": product["Name"].lower(),
                                "version": product["Version"],
                                "source": "windows_wmi"
                            })
                    
                    print(f"[SystemScanner] Found {len(software)} programs via WMI")
                except json.JSONDecodeError:
                    print("[SystemScanner] Could not parse WMI output")
        except Exception as e:
            print(f"[SystemScanner] WMI scan failed: {e}")
        
        # Method 2: Windows Registry (Uninstall keys)
        software.extend(self._scan_windows_registry())
        
        # Method 3: Common program directories
        software.extend(self._scan_program_directories())
        
        return software
    
    def _scan_windows_registry(self) -> List[Dict[str, str]]:
        """
        Scan Windows Registry for installed programs
        """
        software = []
        
        try:
            # Query registry for installed programs
            reg_paths = [
                r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                r"HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
            ]
            
            for reg_path in reg_paths:
                try:
                    result = subprocess.run(
                        ["reg", "query", reg_path],
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    
                    if result.returncode == 0:
                        # Parse registry output
                        entries = result.stdout.split("\n\n")
                        
                        for entry in entries[:20]:  # Limit to 20
                            name_match = re.search(r'DisplayName\s+REG_SZ\s+(.+)', entry)
                            version_match = re.search(r'DisplayVersion\s+REG_SZ\s+(.+)', entry)
                            
                            if name_match:
                                name = name_match.group(1).strip()
                                version = version_match.group(1).strip() if version_match else "unknown"
                                
                                software.append({
                                    "name": name.lower(),
                                    "version": version,
                                    "source": "registry"
                                })
                        
                        print(f"[SystemScanner] Found {len(software)} programs in registry")
                except subprocess.TimeoutExpired:
                    print(f"[SystemScanner] Registry query timeout for {reg_path}")
                except Exception as e:
                    print(f"[SystemScanner] Registry query failed for {reg_path}: {e}")
        
        except Exception as e:
            print(f"[SystemScanner] Registry scan error: {e}")
        
        return software
    
    def _scan_program_directories(self) -> List[Dict[str, str]]:
        """
        Scan common program installation directories
        """
        software = []
        
        program_dirs = [
            r"C:\Program Files",
            r"C:\Program Files (x86)",
        ]
        
        # Known software patterns
        known_software = {
            "google chrome": "chrome",
            "mozilla firefox": "firefox",
            "microsoft edge": "edge",
            "nodejs": "node",
            "python": "python",
            "java": "java",
            "git": "git",
            "docker": "docker",
            "mysql": "mysql",
            "postgresql": "postgresql",
            "mongodb": "mongodb",
            "nginx": "nginx",
            "apache": "apache",
            "tomcat": "tomcat",
        }
        
        try:
            for prog_dir in program_dirs:
                try:
                    result = subprocess.run(
                        ["dir", "/b", prog_dir],
                        capture_output=True,
                        text=True,
                        shell=True,
                        timeout=10
                    )
                    
                    if result.returncode == 0:
                        folders = result.stdout.lower().split("\n")
                        
                        for folder in folders:
                            folder = folder.strip()
                            for pattern, soft_name in known_software.items():
                                if pattern in folder:
                                    software.append({
                                        "name": soft_name,
                                        "version": "unknown",
                                        "source": "program_files"
                                    })
                except Exception as e:
                    print(f"[SystemScanner] Error scanning {prog_dir}: {e}")
        except Exception as e:
            print(f"[SystemScanner] Program directory scan error: {e}")
        
        return software
    
    def _scan_linux_software(self) -> List[Dict[str, str]]:
        """Scan Linux installed packages"""
        software = []
        
        # Try dpkg (Debian/Ubuntu)
        try:
            result = subprocess.run(
                ["dpkg", "-l"],
                capture_output=True,
                text=True,
                timeout=15
            )
            
            if result.returncode == 0:
                lines = result.stdout.split("\n")
                for line in lines[:50]:  # Limit to 50
                    if line.startswith("ii"):
                        parts = line.split()
                        if len(parts) >= 3:
                            software.append({
                                "name": parts[1].lower(),
                                "version": parts[2],
                                "source": "dpkg"
                            })
                print(f"[SystemScanner] Found {len(software)} dpkg packages")
        except:
            pass
        
        # Try rpm (RedHat/CentOS)
        try:
            result = subprocess.run(
                ["rpm", "-qa"],
                capture_output=True,
                text=True,
                timeout=15
            )
            
            if result.returncode == 0:
                lines = result.stdout.split("\n")
                for line in lines[:50]:  # Limit to 50
                    if line:
                        match = re.match(r'(.+)-([0-9].+)', line)
                        if match:
                            software.append({
                                "name": match.group(1).lower(),
                                "version": match.group(2),
                                "source": "rpm"
                            })
                print(f"[SystemScanner] Found {len(software)} rpm packages")
        except:
            pass
        
        return software
    
    def _scan_macos_software(self) -> List[Dict[str, str]]:
        """Scan macOS installed software"""
        software = []
        
        # Homebrew packages
        try:
            result = subprocess.run(
                ["brew", "list", "--versions"],
                capture_output=True,
                text=True,
                timeout=15
            )
            
            if result.returncode == 0:
                lines = result.stdout.split("\n")
                for line in lines[:50]:  # Limit to 50
                    parts = line.split()
                    if len(parts) >= 2:
                        software.append({
                            "name": parts[0].lower(),
                            "version": parts[1],
                            "source": "homebrew"
                        })
                print(f"[SystemScanner] Found {len(software)} Homebrew packages")
        except:
            pass
        
        return software
    
    def _remove_duplicates(self, software_list: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Remove duplicate software entries"""
        seen = set()
        unique_software = []
        
        for soft in software_list:
            # Create unique key based on name
            key = soft["name"].lower().strip()
            
            if key not in seen and key:
                seen.add(key)
                unique_software.append(soft)
        
        return unique_software
    
    def get_software_summary(self) -> Dict[str, Any]:
        """Get summary of detected software"""
        sources = {}
        for soft in self.detected_software:
            source = soft.get("source", "unknown")
            sources[source] = sources.get(source, 0) + 1
        
        return {
            "total_detected": len(self.detected_software),
            "by_source": sources,
            "system": self.system
        }


# Test function
def test_system_scanner():
    """Test the system scanner"""
    scanner = SystemScanner()
    software = scanner.scan_all()
    
    print("\n" + "="*60)
    print("DETECTED SOFTWARE")
    print("="*60)
    
    for i, soft in enumerate(software[:20], 1):  # Show first 20
        print(f"{i}. {soft['name']} v{soft['version']} (from {soft['source']})")
    
    print("\n" + "="*60)
    summary = scanner.get_software_summary()
    print(f"Total: {summary['total_detected']} packages")
    print(f"System: {summary['system']}")
    print(f"Sources: {summary['by_source']}")
    print("="*60)


if __name__ == "__main__":
    test_system_scanner()

