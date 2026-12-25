# Intelligent Security Vulnerability Assessment Agent

An autonomous, task-oriented cybersecurity worker agent that coordinates software discovery, vulnerability intelligence retrieval, risk classification, and security report generation.

Rather than functioning as a collection of standalone scanning scripts, the system operates as a service-oriented agent within a multi-agent architecture. It receives structured objectives from a supervisor, interprets the requested assessment parameters, invokes the relevant discovery and vulnerability-assessment components, manages reusable scan context, and returns a structured completion report. Its workflow combines host-level software inventory, external vulnerability intelligence from the National Vulnerability Database (NVD), CVSS-based severity classification, and automated reporting.

The agent is implemented in Python and exposed through a FastAPI service, with a browser-based interface for direct interaction and a deployment configuration for cloud hosting.

**Live deployment:** https://security-vulnerability-agent.onrender.com

| Resource | Link |
|---|---|
| Service information | https://security-vulnerability-agent.onrender.com/ |
| Health check | https://security-vulnerability-agent.onrender.com/health |
| Web interface | https://security-vulnerability-agent.onrender.com/frontend |
| API documentation | https://security-vulnerability-agent.onrender.com/docs |
| Scan execution endpoint | https://security-vulnerability-agent.onrender.com/execute |

---

## Overview

Keeping software environments secure requires identifying installed components, checking them against known vulnerability disclosures, and communicating the resulting risks in a form that can support remediation.

The Security Vulnerability Assessment Agent (SVA) is designed to carry out this workflow as a dedicated cybersecurity agent. Given an assessment task, it processes the requested scan scope, coordinates local software discovery with vulnerability lookup, organizes findings using Common Vulnerability Scoring System (CVSS) severity levels, and produces machine-readable and human-readable reports.

SVA functions as a **worker agent** in a multi-agent system. A supervisor assigns a task through a structured message, the agent executes its assessment workflow through specialized components, and it sends a completion report linked to the original request. This agent-based design separates the responsibility for vulnerability assessment from task orchestration and makes the capability reusable by other services.

### Core capabilities

- Cross-platform discovery of installed software.
- Retrieval of publicly available vulnerability information through the NVD API.
- CVSS-based severity classification.
- JSON and HTML report generation.
- Local caching of scan results to reduce repeated requests.
- REST API integration with a supervisor agent.
- Web interface for running scans and reviewing results.
- Cloud deployment support.

## Technical Objectives

The agent is designed around a goal-directed assessment workflow. Its core responsibilities include:

1. **Software inventory:** Identify software and packages present on a host instead of assuming that requested applications are installed.
2. **Vulnerability intelligence:** Retrieve relevant vulnerability information from a public vulnerability database.
3. **Risk visibility:** Organize findings by severity to make potentially important issues easier to review.
4. **Result traceability:** Generate structured reports that can be retained, inspected, and consumed by other services.
5. **Operational efficiency:** Cache previous results and expose endpoints for monitoring and integration.
6. **Modular integration:** Separate scanning, system discovery, caching, reporting, and API responsibilities.

---

## Features

### 1. Cross-platform software discovery

The system includes platform-specific discovery mechanisms to identify software installed on the host.

| Platform | Discovery mechanisms |
|---|---|
| Windows | Registry, WMI, and Program Files directories |
| Linux | dpkg and rpm package managers |
| macOS | Homebrew |
| Python environments | pip package inventory |

The scanner uses detected software information to guide the assessment. Requested applications that are not detected are distinguished from applications that are actually present.

**Important:** Software discovery and vulnerability matching are separate steps. The accuracy of the final findings depends on the quality of the detected product names and versions, as well as the vulnerability data returned by the NVD.

### 2. NVD vulnerability intelligence

The scanner integrates with the National Vulnerability Database API to retrieve publicly disclosed CVE information.

The retrieved information is used to:

- Identify vulnerability records relevant to scanned software.
- Present CVE identifiers and descriptions.
- Display available CVSS scores and severity classifications.
- Include remediation guidance in generated reports where available.

NVD data availability, API limits, and the quality of product/version matching can affect scan completeness. Results should therefore be treated as an assessment aid and validated before remediation decisions.

### 3. CVSS-based severity classification

Findings are organized into four severity categories:

- Critical
- High
- Medium
- Low

This classification provides a consistent way to review reported vulnerabilities and understand their relative severity.

### 4. Scan-result caching

The Long-Term Memory (LTM) component stores scan results to avoid repeating identical work unnecessarily.

Configured behaviour includes:

- A 24-hour validity period for cached scan results.
- Reuse of cached results for matching scans.
- Automatic cleanup of entries older than seven days.
- Manual cleanup of expired entries.
- An option to clear the complete cache.
- Cache statistics exposed through the API and web interface.

The cache is intended to improve responsiveness and reduce repeated external API requests. A cached result is not a substitute for a fresh assessment when software versions or vulnerability disclosures may have changed.

### 5. Structured security reporting

Each assessment can produce two report formats:

**JSON reports**
- Suitable for programmatic processing and integration.
- Include scan metadata, vulnerability totals, severity counts, and individual findings.
- Can be consumed by other agents or services.

**HTML reports**
- Designed for human review.
- Present vulnerability findings in a structured layout.
- Use severity-based visual classification.
- Distinguish simulated data from detected software where applicable.
- Include remediation information when available.

### 6. Supervisor-agent integration

SVA communicates through a structured JSON message format.

The integration supports:

- Task assignment from a supervisor.
- Sender and recipient identification.
- Message ID tracking.
- Association of completion reports with their original requests.
- Explicit success or failure status.
- Structured scan results.

This design makes the scanner suitable for integration into a broader multi-agent security assessment workflow.

### 7. Web-based control interface

The included frontend provides an interface for interacting with the agent without manually constructing API requests.

Available functions include:

- Quick, full, and custom scan operations.
- Application selection for custom scans.
- Scan progress and console output.
- Health checks.
- Cache statistics and cache management.
- Report listing and access.
- Visibility into detected, unavailable, and simulated application data.

---

## Architecture

The agent uses a modular architecture in which the API layer manages task communication and delegates work to specialized components. These components collectively implement the agent's assessment workflow, rather than operating as unrelated command-line scripts.

```text
                         Supervisor Agent
                                |
                                | Task assignment (JSON)
                                v
                    +-------------------------+
                    | Security Vulnerability  |
                    | Assessment Agent (SVA)  |
                    +-------------------------+
                                |
                                v
                    +-------------------------+
                    |       FastAPI API       |
                    | Request validation and  |
                    | response coordination   |
                    +-------------------------+
                                |
                +---------------+----------------+
                |               |                |
                v               v                v
        System Scanner     Vulnerability     LTM Manager
        Software inventory   Scanner         Result caching
                |               |
                |               v
                |         NVD API
                |               |
                +---------------+
                                |
                                v
                       Report Generator
                         /           \
                        v             v
                   JSON Report   HTML Report
                        \             /
                         \           /
                          v         v
                       Completion Report
                                |
                                v
                         Supervisor Agent
```

### Module responsibilities

| Module | Responsibility |
|---|---|
| `main.py` | FastAPI application, API endpoints, request handling, and response formatting |
| `system_scanner.py` | Platform-specific discovery of installed software |
| `scanner.py` | Vulnerability assessment and NVD API integration |
| `ltm_manager.py` | Cache management, cache keys, expiry, and statistics |
| `report_generator.py` | Generation of JSON and HTML assessment reports |
| `frontend.html` | Browser-based control interface |
| `templates/report.html` | HTML report template |

### Technology stack

| Technology | Role |
|---|---|
| Python 3.8+ | Core implementation |
| FastAPI | REST API and request handling |
| Uvicorn | ASGI application server |
| Requests | Communication with the NVD API |
| Jinja2 | HTML report templating |
| APScheduler | Task scheduling dependency |
| python-multipart | Multipart and file-upload support |

---

## Repository Structure

```text
sva-agent/
├── main.py
├── scanner.py
├── system_scanner.py
├── report_generator.py
├── ltm_manager.py
├── requirements.txt
├── render.yaml
├── frontend.html
├── test_agent.py
├── test_detection.py
├── test_real_scan.py
├── OPEN_FRONTEND.bat
├── templates/
│   └── report.html
├── reports/
│   └── .gitkeep
└── ltm/
    └── cache.json
```

Generated reports and cache data are stored separately from the main application modules.

---

## Getting Started

### Prerequisites

- Python 3.8 or later.
- pip.
- Internet connectivity for NVD API requests.
- Access to the relevant package managers or system information sources for platform-specific software discovery.

### Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd sva-agent
```

Create and activate a virtual environment.

**Windows**

```powershell
python -m venv venv
.\venv\Scripts\activate
```

**Linux/macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Run the application

```bash
python main.py
```

The service is available locally at:

| Resource | URL |
|---|---|
| Agent | http://localhost:8000 |
| Web interface | http://localhost:8000/frontend |
| Health check | http://localhost:8000/health |
| Interactive API documentation | http://localhost:8000/docs |

---

## Using the Application

### Web interface

Open:

```text
http://localhost:8000/frontend
```

The interface supports the following workflow:

1. Run a quick scan to test the assessment workflow.
2. Run a full scan to discover and assess installed software.
3. Select applications for a custom scan.
4. Review scan output and severity summaries.
5. Inspect generated JSON and HTML reports.
6. Review cache statistics or clear cached results when required.

The interface distinguishes detected software from simulated or unavailable application data. This distinction is important when interpreting assessment results.

### REST API

The API exposes endpoints for service monitoring, scan execution, report access, and cache management.

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Agent information |
| `/health` | GET | Service health check |
| `/execute` | POST | Submit a vulnerability assessment task |
| `/frontend` | GET | Web control interface |
| `/reports/list` | GET | List generated reports |
| `/reports/{file}` | GET | Retrieve a report |
| `/cache/stats` | GET | Retrieve cache statistics |
| `/cache/cleanup` | POST | Remove expired cache entries |
| `/cache/clear` | POST | Clear the cache |

### Example task request

The `/execute` endpoint accepts a structured task-assignment message.

```json
{
  "message_id": "scan-001",
  "sender": "supervisor",
  "recipient": "sva_agent",
  "type": "task_assignment",
  "task": {
    "action": "perform_scan",
    "target": "local",
    "scan_type": "full",
    "applications": ["python", "git", "chrome"]
  },
  "timestamp": "2025-11-28T12:00:00Z"
}
```

### Task parameters

| Parameter | Description |
|---|---|
| `message_id` | Identifier for the incoming task |
| `sender` | Originating agent, normally the supervisor |
| `recipient` | Target agent, `sva_agent` |
| `type` | Message type, `task_assignment` |
| `action` | Requested operation, `perform_scan` |
| `target` | Assessment target, currently `local` |
| `scan_type` | Scan mode, `quick` or `full` |
| `applications` | List of applications to assess, or an empty list for automatic discovery |
| `timestamp` | ISO 8601 timestamp |

### Example API request

```bash
curl -X POST http://localhost:8000/execute \
  -H "Content-Type: application/json" \
  -d '{
    "message_id": "scan-001",
    "sender": "supervisor",
    "recipient": "sva_agent",
    "type": "task_assignment",
    "task": {
      "action": "perform_scan",
      "target": "local",
      "scan_type": "full",
      "applications": []
    },
    "timestamp": "2025-11-28T12:00:00Z"
  }'
```

### Response structure

The agent returns a completion report associated with the original task.

```json
{
  "message_id": "response-001",
  "sender": "sva_agent",
  "recipient": "supervisor",
  "type": "completion_report",
  "related_message_id": "scan-001",
  "status": "SUCCESS",
  "results": {
    "summary": "Assessment completed",
    "total_vulnerabilities": 0,
    "critical": 0,
    "high": 0,
    "medium": 0,
    "low": 0,
    "report_json_url": "REPORT_JSON_URL",
    "report_html_url": "REPORT_HTML_URL",
    "from_cache": false,
    "duration_seconds": 0,
    "applications_scanned": [],
    "not_installed": [],
    "demo_apps": []
  },
  "timestamp": "2025-11-28T12:00:00Z"
}
```

The values above illustrate the response structure, not the result of a particular scan.

---

## Testing

The repository includes separate test scripts for API functionality, software discovery, and real system scanning.

### Agent test suite

```bash
python test_agent.py
```

The documented test coverage includes:

- Health-check endpoint.
- Quick and full scan workflows.
- Cache hit and cache miss behaviour.
- Report generation.
- Report listing.
- Cache statistics.
- Error handling.

### Software discovery tests

```bash
python test_detection.py
```

The detection tests cover automatic discovery and selected-application scenarios, including the distinction between installed software and simulated data.

### Real system scan tests

```bash
python test_real_scan.py
```

The documented checks include:

- Windows Registry discovery.
- WMI-based detection.
- Program Files discovery.
- Package-manager discovery.
- Python package inventory.

Run the tests in an environment appropriate to the platform-specific checks. The presence of test scripts does not, by itself, establish that every test passes on every operating system.

---

## Deployment

The project includes a Render deployment configuration (`render.yaml`) and can be deployed as a Python web service.

### Deployment configuration

Typical service settings:

| Setting | Value |
|---|---|
| Runtime | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Port | Supplied through the `PORT` environment variable |
| Base URL | Public service URL |

### Deployment workflow

1. Push the project to a GitHub repository.
2. Create a web service on Render.
3. Connect the GitHub repository.
4. Configure the build and start commands if they are not detected automatically.
5. Deploy the service.
6. Verify the deployment using the `/health` endpoint.

Set the `BASE_URL` environment variable to the deployed service URL when required by the application configuration.

**Deployment considerations:** The included deployment setup demonstrates cloud hosting, but a production security service would also require appropriate authentication, authorization, rate limiting, secret management, persistent storage, monitoring, and deployment hardening. These controls should not be assumed to exist unless implemented and verified.

---

## Design Considerations and Limitations

A vulnerability assessment tool is only as reliable as its inventory, matching logic, and vulnerability data. The following considerations are relevant when interpreting SVA results.

### Software identification and version matching

Installed software discovery can vary across operating systems and installation methods. Product naming and version normalization are important for matching local inventory against vulnerability records.

### Vulnerability data coverage

The NVD provides public vulnerability information, but API availability, rate limits, record updates, and the completeness of product metadata can affect results. An empty result does not necessarily prove that software is free from vulnerabilities.

### Simulated data

The project supports clearly labelled simulated or demonstration data for selected workflows. Such data is useful for demonstrating reporting and integration behaviour, but must not be interpreted as a confirmed vulnerability in an installed application.

### Cache freshness

Cached results improve response time but may not reflect newly published CVEs or changes to the local software inventory. The configured cache lifetime should be considered when interpreting scan results.

### Assessment scope

The documented implementation focuses on local software inventory and vulnerability assessment. Network scanning and broader infrastructure assessment are not presented as implemented capabilities.

These limitations provide useful directions for further development, particularly improved product/version matching, richer asset inventory, authenticated service communication, and more comprehensive validation of assessment results.

---

## Security and Responsible Use

SVA is intended for authorized software inventory and vulnerability assessment.

- Run local assessments only on systems you own or are authorized to assess.
- Treat generated reports as potentially sensitive because they may reveal installed software and known vulnerabilities.
- Review vulnerability matches before making remediation decisions.
- Keep dependencies and deployment environments updated.
- Protect externally accessible API endpoints with suitable access controls before using the service in a sensitive environment.

---

## Potential Areas for Further Development

The modular design provides a foundation for extending the assessment workflow. Potential improvements include:

- More comprehensive software identification and version normalization.
- Additional package-manager and operating-system integrations.
- Improved CVE-to-product matching and validation.
- Configurable NVD API credentials and request handling.
- Authentication and authorization for API access.
- Persistent database-backed asset and scan history.
- Scheduled reassessment and change detection.
- Integration with remediation tracking and security dashboards.
- Additional vulnerability intelligence sources.

These are proposed directions, not claims about existing functionality.

---

## Project Context

| Attribute | Details |
|---|---|
| Project | Security Vulnerability Assessment Agent |
| Agent identifier | `sva_agent` |
| Project type | Worker agent within a multi-agent system |
| Academic context | Software Project Management, Fall 2025 |
| Core language | Python |
| API framework | FastAPI |
| Vulnerability intelligence | National Vulnerability Database |
| Deployment platform | Render |

SVA demonstrates an agent-oriented approach to cybersecurity automation: it accepts assessment objectives, coordinates specialized software components, consults external vulnerability intelligence, maintains reusable scan context, and communicates its findings to a supervising system through structured messages. Its current assessment logic is implemented through deterministic software workflows and external data sources; it does not depend on a large language model.

---

## License

This project is distributed under the MIT License for educational and development purposes. Refer to the repository's license file for the applicable terms.

## Contact and Contributions

Contributions and technical feedback are welcome. When extending the project, maintain the separation between software discovery, vulnerability assessment, caching, report generation, and API communication. Add or update tests when changing assessment logic or API behaviour.

---

**Intelligent Security Vulnerability Assessment Agent**  
*An autonomous worker agent for software inventory, vulnerability intelligence, and security reporting.*

