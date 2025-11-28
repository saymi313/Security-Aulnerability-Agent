"""
Long-Term Memory (LTM) Manager for Security Vulnerability Agent
Caches scan results to avoid redundant scanning of identical targets
"""

import json
import hashlib
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any


class LTMManager:
    """Manages long-term memory cache for vulnerability scans"""
    
    def __init__(self, cache_file: str = "ltm/cache.json"):
        """
        Initialize LTM Manager
        
        Args:
            cache_file: Path to the JSON cache file
        """
        self.cache_file = cache_file
        self._ensure_cache_file()
    
    def _ensure_cache_file(self):
        """Ensure cache file exists and is valid JSON"""
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        
        if not os.path.exists(self.cache_file):
            with open(self.cache_file, 'w') as f:
                json.dump([], f)
        else:
            # Validate existing file
            try:
                with open(self.cache_file, 'r') as f:
                    json.load(f)
            except json.JSONDecodeError:
                # If invalid, reset to empty list
                with open(self.cache_file, 'w') as f:
                    json.dump([], f)
    
    def _generate_cache_key(self, task: Dict[str, Any]) -> str:
        """
        Generate a unique cache key from task parameters
        
        Args:
            task: Task dictionary containing target, applications, scan_type
            
        Returns:
            MD5 hash string as cache key
        """
        # Extract relevant fields for cache key
        target = task.get("target", "local")
        applications = sorted(task.get("applications", []))  # Sort for consistency
        scan_type = task.get("scan_type", "full")
        
        # Get current date (for daily cache expiry)
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Create composite key
        key_data = f"{target}:{','.join(applications)}:{scan_type}:{today}"
        
        # Generate MD5 hash
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get_from_cache(self, task: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached scan results if available and valid
        
        Args:
            task: Task dictionary to check cache for
            
        Returns:
            Cached results dictionary or None if not found/expired
        """
        cache_key = self._generate_cache_key(task)
        
        try:
            with open(self.cache_file, 'r') as f:
                cache_entries = json.load(f)
            
            # Search for matching cache entry
            for entry in cache_entries:
                if entry.get("cache_key") == cache_key:
                    # Check if entry is still valid (less than 24 hours old)
                    cached_time = datetime.fromisoformat(entry.get("timestamp"))
                    age = datetime.now() - cached_time
                    
                    if age < timedelta(hours=24):
                        print(f"[LTM] Cache HIT for key: {cache_key}")
                        return entry.get("results")
                    else:
                        print(f"[LTM] Cache entry expired (age: {age})")
            
            print(f"[LTM] Cache MISS for key: {cache_key}")
            return None
            
        except Exception as e:
            print(f"[LTM] Error reading cache: {e}")
            return None
    
    def save_to_cache(self, task: Dict[str, Any], results: Dict[str, Any]):
        """
        Save scan results to cache
        
        Args:
            task: Task dictionary that was executed
            results: Results dictionary to cache
        """
        cache_key = self._generate_cache_key(task)
        
        try:
            # Load existing cache
            with open(self.cache_file, 'r') as f:
                cache_entries = json.load(f)
            
            # Remove any existing entry with same key (update scenario)
            cache_entries = [e for e in cache_entries if e.get("cache_key") != cache_key]
            
            # Add new entry
            new_entry = {
                "cache_key": cache_key,
                "timestamp": datetime.now().isoformat(),
                "task": task,
                "results": results
            }
            cache_entries.append(new_entry)
            
            # Save back to file
            with open(self.cache_file, 'w') as f:
                json.dump(cache_entries, f, indent=2)
            
            print(f"[LTM] Saved to cache with key: {cache_key}")
            
        except Exception as e:
            print(f"[LTM] Error saving to cache: {e}")
    
    def cleanup_cache(self, max_age_days: int = 7):
        """
        Remove cache entries older than specified days
        
        Args:
            max_age_days: Maximum age of cache entries in days (default: 7)
        """
        try:
            with open(self.cache_file, 'r') as f:
                cache_entries = json.load(f)
            
            # Filter out old entries
            cutoff_time = datetime.now() - timedelta(days=max_age_days)
            valid_entries = []
            removed_count = 0
            
            for entry in cache_entries:
                cached_time = datetime.fromisoformat(entry.get("timestamp"))
                if cached_time >= cutoff_time:
                    valid_entries.append(entry)
                else:
                    removed_count += 1
            
            # Save filtered cache
            with open(self.cache_file, 'w') as f:
                json.dump(valid_entries, f, indent=2)
            
            print(f"[LTM] Cleanup complete: removed {removed_count} old entries")
            
        except Exception as e:
            print(f"[LTM] Error during cleanup: {e}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the cache
        
        Returns:
            Dictionary with cache statistics
        """
        try:
            with open(self.cache_file, 'r') as f:
                cache_entries = json.load(f)
            
            total_entries = len(cache_entries)
            
            # Count valid (non-expired) entries
            valid_entries = 0
            for entry in cache_entries:
                cached_time = datetime.fromisoformat(entry.get("timestamp"))
                age = datetime.now() - cached_time
                if age < timedelta(hours=24):
                    valid_entries += 1
            
            return {
                "total_entries": total_entries,
                "valid_entries": valid_entries,
                "expired_entries": total_entries - valid_entries
            }
            
        except Exception as e:
            print(f"[LTM] Error getting cache stats: {e}")
            return {"error": str(e)}


