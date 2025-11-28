"""
Security Vulnerability Agent (SVA) - Main API
FastAPI application for vulnerability scanning worker agent
"""

import os
import uuid
import json
import glob
from datetime import datetime
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from scanner import VulnerabilityScanner
from report_generator import ReportGenerator
from ltm_manager import LTMManager


# Initialize FastAPI app
app = FastAPI(
    title="Security Vulnerability Agent (SVA)",
    description="Worker agent for automated vulnerability scanning",
    version="1.0.0"
)

# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
scanner = VulnerabilityScanner()
ltm_manager = LTMManager(cache_file="ltm/cache.json")

# Get base URL from environment or detect automatically
# This works for both localhost and production
BASE_URL = os.getenv("BASE_URL", None)  # Will be set dynamically per request
report_generator = ReportGenerator(
    reports_dir="reports",
    templates_dir="templates",
    base_url=BASE_URL
)

# In-memory report cache for ephemeral storage (Render compatibility)
# This ensures reports are accessible even if disk storage is cleared
REPORT_CACHE: Dict[str, Dict[str, Any]] = {}

@app.get("/")
async def root():
    """Root endpoint with agent information"""
    return {
        "agent": "sva_agent",
        "name": "Security Vulnerability Agent",
        "status": "operational",
        "version": "1.0.0",
        "description": "Worker agent for automated vulnerability scanning using NVD API",
        "endpoints": {
            "health": "/health",
            "execute": "/execute",
            "reports_list": "/reports/list",
            "reports_files": "/reports/{filename}",
            "cache_stats": "/cache/stats",
            "cache_cleanup": "/cache/cleanup",
            "cache_clear": "/cache/clear",
            "frontend": "/frontend"
        }
    }


@app.get("/frontend", response_class=HTMLResponse)
async def frontend():
    """Serve the testing frontend UI"""
    try:
        with open("frontend.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return HTMLResponse(
            content="<h1>Frontend not found</h1><p>Make sure frontend.html exists in the project directory.</p>",
            status_code=404
        )


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    Required by supervisor agent to verify worker is operational
    """
    return {
        "status": "SVA is up and ready",
        "agent": "sva_agent",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "scanner": "operational",
            "ltm": "operational",
            "report_generator": "operational"
        }
    }


@app.get("/execute")
async def execute_info():
    """
    GET request to /execute - provides endpoint information
    The actual scanning endpoint requires POST requests with JSON payload
    """
    return {
        "agent": "sva_agent",
        "endpoint": "/execute",
        "method": "POST",
        "status": "operational",
        "message": "This endpoint requires a POST request with JSON payload. See documentation for details.",
        "documentation": "https://github.com/saymi313/Security-Vulnerability-Agent/blob/main/SUPERVISOR_API_SPECIFICATION.md",
        "example_request": {
            "message_id": "sup-msg-001",
            "sender": "supervisor",
            "recipient": "sva_agent",
            "type": "task_assignment",
            "timestamp": "2025-11-28T12:00:00Z",
            "task": {
                "action": "perform_scan",
                "target": "local",
                "applications": [],
                "scan_type": "full"
            }
        },
        "test_with_curl": 'curl -X POST https://security-vulnerability-agent.onrender.com/execute -H "Content-Type: application/json" -d \'{"message_id":"test-001","sender":"supervisor","recipient":"sva_agent","type":"task_assignment","timestamp":"2025-11-28T12:00:00Z","task":{"action":"perform_scan","target":"local","applications":["python"],"scan_type":"quick"}}\'',
        "frontend_url": "https://security-vulnerability-agent.onrender.com/frontend"
    }


@app.post("/execute")
async def execute_task(request: Request):
    """
    Main task execution endpoint
    Receives structured JSON from Supervisor Agent and performs vulnerability scan
    
    Expected Request Format:
    {
        "message_id": "uuid",
        "sender": "supervisor",
        "recipient": "sva_agent",
        "type": "task_assignment",
        "task": {
            "action": "perform_scan",
            "target": "local" | "network" | "192.168.x.x",
            "applications": ["chrome", "nginx", ...],
            "scan_type": "full" | "quick"
        },
        "timestamp": "2025-11-19T12:00:00Z"
    }
    
    Response Format:
    {
        "message_id": "new-uuid",
        "sender": "sva_agent",
        "recipient": "supervisor",
        "type": "completion_report",
        "related_message_id": "received-uuid",
        "status": "SUCCESS" | "FAILED",
        "results": {
            "summary": "...",
            "total_vulnerabilities": N,
            "critical": N,
            "high": N,
            "report_json_url": "https://...",
            "report_html_url": "https://...",
            "from_cache": true/false
        },
        "timestamp": "2025-11-19T12:05:23Z"
    }
    """
    try:
        # Get base URL from request (works for both localhost and production)
        base_url = f"{request.url.scheme}://{request.url.netloc}"
        
        # Parse incoming request
        request_data = await request.json()
        print(f"\n[SVA] Received task request:")
        print(f"  Message ID: {request_data.get('message_id')}")
        print(f"  Sender: {request_data.get('sender')}")
        print(f"  Base URL: {base_url}")
        
        # Validate request structure
        if not _validate_request(request_data):
            raise HTTPException(
                status_code=400,
                detail="Invalid request format. Expected supervisor task assignment."
            )
        
        # Extract task details
        message_id = request_data.get("message_id")
        task = request_data.get("task", {})
        action = task.get("action")
        target = task.get("target", "local")
        applications = task.get("applications", [])
        scan_type = task.get("scan_type", "full")
        
        print(f"[SVA] Task details:")
        print(f"  Action: {action}")
        print(f"  Target: {target}")
        print(f"  Applications: {applications}")
        print(f"  Scan Type: {scan_type}")
        
        # Check if action is supported
        if action != "perform_scan":
            return _create_error_response(
                message_id,
                f"Unsupported action: {action}. Only 'perform_scan' is supported."
            )
        
        # Step 1: Check Long-Term Memory (LTM) for cached results
        print("\n[SVA] Checking LTM cache...")
        cached_results = ltm_manager.get_from_cache(task)
        
        if cached_results:
            print("[SVA] Cache HIT! Returning cached results")
            
            # Get report URLs from cached results
            scan_id = cached_results.get("scan_id")
            json_url = f"{base_url}/reports/{scan_id}.json"
            html_url = f"{base_url}/reports/{scan_id}.html"
            
            # Ensure cached reports are in memory (may have been cleared)
            json_filename = f"{scan_id}.json"
            html_filename = f"{scan_id}.html"
            
            if json_filename not in REPORT_CACHE:
                try:
                    json_path = os.path.join("reports", json_filename)
                    if os.path.exists(json_path):
                        with open(json_path, 'r', encoding='utf-8') as f:
                            REPORT_CACHE[json_filename] = {
                                "content": f.read(),
                                "content_type": "application/json",
                                "timestamp": datetime.now()
                            }
                except Exception as e:
                    print(f"[SVA] Warning: Could not load cached JSON report: {e}")
            
            if html_filename not in REPORT_CACHE:
                try:
                    html_path = os.path.join("reports", html_filename)
                    if os.path.exists(html_path):
                        with open(html_path, 'r', encoding='utf-8') as f:
                            REPORT_CACHE[html_filename] = {
                                "content": f.read(),
                                "content_type": "text/html",
                                "timestamp": datetime.now()
                            }
                except Exception as e:
                    print(f"[SVA] Warning: Could not load cached HTML report: {e}")
            
            # Build response with cached data
            response = _create_success_response(
                message_id,
                cached_results,
                json_url,
                html_url,
                from_cache=True
            )
            
            return JSONResponse(content=response)
        
        # Step 2: Cache MISS - Perform actual scan
        print("[SVA] Cache MISS - Performing new scan...")
        scan_results = scanner.perform_scan(
            target=target,
            applications=applications if applications else None,
            scan_type=scan_type
        )
        
        # Step 3: Generate reports
        print("\n[SVA] Generating reports...")
        report_urls = report_generator.generate_reports(
            scan_results,
            from_cache=False,
            base_url=base_url
        )
        
        # Step 3.5: Cache reports in memory for Render ephemeral storage
        scan_id = scan_results.get("scan_id")
        try:
            json_filename = f"{scan_id}.json"
            html_filename = f"{scan_id}.html"
            
            # Read and cache JSON report
            json_path = os.path.join("reports", json_filename)
            if os.path.exists(json_path):
                with open(json_path, 'r', encoding='utf-8') as f:
                    REPORT_CACHE[json_filename] = {
                        "content": f.read(),
                        "content_type": "application/json",
                        "timestamp": datetime.now()
                    }
            
            # Read and cache HTML report
            html_path = os.path.join("reports", html_filename)
            if os.path.exists(html_path):
                with open(html_path, 'r', encoding='utf-8') as f:
                    REPORT_CACHE[html_filename] = {
                        "content": f.read(),
                        "content_type": "text/html",
                        "timestamp": datetime.now()
                    }
            
            print(f"[SVA] Reports cached in memory for {scan_id}")
        except Exception as e:
            print(f"[SVA] Warning: Failed to cache reports in memory: {e}")
        
        # Step 4: Save to LTM for future use
        print("[SVA] Saving results to LTM cache...")
        ltm_manager.save_to_cache(task, scan_results)
        
        # Step 5: Cleanup old cache entries (optional, runs periodically)
        ltm_manager.cleanup_cache(max_age_days=7)
        
        # Step 6: Build and return response
        response = _create_success_response(
            message_id,
            scan_results,
            report_urls["json_url"],
            report_urls["html_url"],
            from_cache=False
        )
        
        print(f"\n[SVA] Task completed successfully")
        print(f"  Total Vulnerabilities: {scan_results['total_vulnerabilities']}")
        print(f"  Summary: {scan_results['summary']}")
        
        return JSONResponse(content=response)
        
    except HTTPException as he:
        raise he
        
    except Exception as e:
        print(f"\n[SVA] Error executing task: {e}")
        import traceback
        traceback.print_exc()
        
        # Return error response in proper format
        message_id = request_data.get("message_id", "unknown") if 'request_data' in locals() else "unknown"
        return JSONResponse(
            content=_create_error_response(message_id, str(e)),
            status_code=500
        )


def _validate_request(request_data: Dict[str, Any]) -> bool:
    """
    Validate incoming request structure
    
    Args:
        request_data: Incoming request dictionary
        
    Returns:
        True if valid, False otherwise
    """
    required_fields = ["message_id", "sender", "recipient", "type", "task"]
    
    # Check all required fields exist
    for field in required_fields:
        if field not in request_data:
            print(f"[SVA] Validation failed: Missing field '{field}'")
            return False
    
    # Check recipient is correct
    if request_data.get("recipient") != "sva_agent":
        print(f"[SVA] Validation failed: Incorrect recipient '{request_data.get('recipient')}'")
        return False
    
    # Check type is task_assignment
    if request_data.get("type") != "task_assignment":
        print(f"[SVA] Validation failed: Incorrect type '{request_data.get('type')}'")
        return False
    
    # Check task has action field
    task = request_data.get("task", {})
    if "action" not in task:
        print("[SVA] Validation failed: Missing 'action' in task")
        return False
    
    return True


def _create_success_response(
    related_message_id: str,
    scan_results: Dict[str, Any],
    json_url: str,
    html_url: str,
    from_cache: bool = False
) -> Dict[str, Any]:
    """
    Create standardized success response
    
    Args:
        related_message_id: Original message ID from supervisor
        scan_results: Scan results dictionary
        json_url: URL to JSON report
        html_url: URL to HTML report
        from_cache: Whether results came from cache
        
    Returns:
        Response dictionary in required format
    """
    severity_counts = scan_results.get("severity_counts", {})
    
    response = {
        "message_id": str(uuid.uuid4()),
        "sender": "sva_agent",
        "recipient": "supervisor",
        "type": "completion_report",
        "related_message_id": related_message_id,
        "status": "SUCCESS",
        "results": {
            "summary": scan_results.get("summary", "Scan completed"),
            "total_vulnerabilities": scan_results.get("total_vulnerabilities", 0),
            "critical": severity_counts.get("CRITICAL", 0),
            "high": severity_counts.get("HIGH", 0),
            "medium": severity_counts.get("MEDIUM", 0),
            "low": severity_counts.get("LOW", 0),
            "report_json_url": json_url,
            "report_html_url": html_url,
            "from_cache": from_cache,
            "scan_id": scan_results.get("scan_id"),
            "target": scan_results.get("target"),
            "scan_type": scan_results.get("scan_type"),
            "duration_seconds": scan_results.get("duration_seconds", 0),
            "not_installed": scan_results.get("not_installed", []),
            "demo_apps": scan_results.get("demo_apps", []),
            "applications_scanned": scan_results.get("applications_scanned", [])
        },
        "timestamp": datetime.now().isoformat()
    }
    
    return response


def _create_error_response(
    related_message_id: str,
    error_message: str
) -> Dict[str, Any]:
    """
    Create standardized error response
    
    Args:
        related_message_id: Original message ID from supervisor
        error_message: Error description
        
    Returns:
        Error response dictionary in required format
    """
    response = {
        "message_id": str(uuid.uuid4()),
        "sender": "sva_agent",
        "recipient": "supervisor",
        "type": "completion_report",
        "related_message_id": related_message_id,
        "status": "FAILED",
        "error": error_message,
        "timestamp": datetime.now().isoformat()
    }
    
    return response


@app.get("/reports/{filename}")
async def get_report(filename: str):
    """
    Serve reports from memory cache (for Render ephemeral storage compatibility)
    Falls back to disk if not in cache
    """
    # First try memory cache
    if filename in REPORT_CACHE:
        cached_report = REPORT_CACHE[filename]
        content_type = cached_report["content_type"]
        content = cached_report["content"]
        
        if content_type == "text/html":
            return HTMLResponse(content=content)
        else:
            return JSONResponse(content=json.loads(content))
    
    # Fallback to disk
    file_path = os.path.join("reports", filename)
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Cache it for next time
        if filename.endswith('.json'):
            REPORT_CACHE[filename] = {
                "content": content,
                "content_type": "application/json",
                "timestamp": datetime.now()
            }
            return JSONResponse(content=json.loads(content))
        elif filename.endswith('.html'):
            REPORT_CACHE[filename] = {
                "content": content,
                "content_type": "text/html",
                "timestamp": datetime.now()
            }
            return HTMLResponse(content=content)
    
    # Report not found
    raise HTTPException(status_code=404, detail=f"Report {filename} not found")


@app.get("/reports/list")
async def list_reports():
    """List all available reports (from memory cache and disk)"""
    # Get reports from memory
    memory_reports = list(REPORT_CACHE.keys())
    
    # Get reports from disk
    disk_reports = report_generator.list_reports()
    
    # Combine and deduplicate
    all_reports = list(set(memory_reports + [r.get("filename") for r in disk_reports if r.get("filename")]))
    
    return {
        "agent": "sva_agent",
        "reports": all_reports,
        "in_memory": len(memory_reports),
        "on_disk": len(disk_reports)
    }


@app.get("/cache/stats")
async def cache_stats():
    """Get LTM cache statistics"""
    stats = ltm_manager.get_cache_stats()
    return {
        "agent": "sva_agent",
        "cache_stats": stats
    }


@app.post("/cache/cleanup")
async def cleanup_cache():
    """Manually trigger cache cleanup (removes old entries)"""
    ltm_manager.cleanup_cache(max_age_days=7)
    report_generator.cleanup_old_reports(max_age_days=30)
    stats = ltm_manager.get_cache_stats()
    return {
        "agent": "sva_agent",
        "status": "Cleanup completed",
        "removed_old_entries": "Entries older than 7 days removed",
        "remaining_entries": stats.get("total_entries", 0),
        "timestamp": datetime.now().isoformat()
    }


@app.post("/cache/clear")
async def clear_cache():
    """Clear ALL cache entries including memory cache (for testing)"""
    try:
        # Clear LTM cache completely
        with open("ltm/cache.json", 'w') as f:
            json.dump([], f)
        
        # Clear memory cache
        memory_reports = len(REPORT_CACHE)
        REPORT_CACHE.clear()
        
        # Remove all reports from disk
        import glob
        reports_removed = 0
        for report_file in glob.glob("reports/*.json") + glob.glob("reports/*.html"):
            if not report_file.endswith('.gitkeep'):
                try:
                    os.remove(report_file)
                    reports_removed += 1
                except:
                    pass
        
        return {
            "agent": "sva_agent",
            "status": "All cache cleared",
            "cache_entries_cleared": "All",
            "memory_reports_cleared": memory_reports,
            "disk_reports_removed": reports_removed,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "agent": "sva_agent",
            "status": "Error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }


# Reports are now served dynamically via /reports/{filename} endpoint
# This ensures compatibility with Render's ephemeral storage


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize agent on startup"""
    print("\n" + "="*60)
    print("  Security Vulnerability Agent (SVA) Starting...")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    print(f"Reports Directory: reports/")
    print(f"LTM Cache: ltm/cache.json")
    print("="*60 + "\n")
    
    # Ensure directories exist
    os.makedirs("reports", exist_ok=True)
    os.makedirs("ltm", exist_ok=True)
    
    print("Agent is ready to receive tasks from Supervisor")
    print("   Endpoints:")
    print("   - GET  /health")
    print("   - POST /execute")
    print("   - GET  /reports/list")
    print("   - GET  /cache/stats")
    print("\n")


# For local development
if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    
    print(f"Starting SVA Agent on port {port}...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )

