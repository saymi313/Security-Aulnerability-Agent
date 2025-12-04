# Prompts & Manual Steps — Project Artifacts
Date: 2025-11-30

This file contains concise generator prompts for four artifacts (Gantt chart, Cost Estimate, Risk Register, Quality Plan) and clear manual steps to create each artifact locally. Use the generator prompts with an image/diagram tool (PlantUML, Mermaid, draw.io, or an LLM+diagram plugin) or follow the manual workflow below.

---
## Gantt Chart

Generator prompt (short)
"Produce a Gantt chart for the Security Vulnerability Agent project using the provided WBS table. Use the listed start/finish dates and dependencies, produce a 12-week baseline schedule, annotate the critical path, and highlight milestone bars for: 'Architecture signoff' (8-Oct-25), 'MVP release' (5-Nov-25), 'Supervisor integration complete' (11-Nov-25), and 'Production rollout' (4-Dec-25). Export as PNG and SVG and include a CSV of tasks (columns: WBS ID, Task, Start, Finish, Duration, Dependencies, Owner)."

Generator prompt (detailed)
"Input: WBS CSV. Output: (1) Gantt image (PNG & SVG) with grouped phases (Initiating, Planning, Executing, Monitoring & Controlling, Closing), (2) baseline schedule table, (3) critical path highlighted, (4) milestone list with dates and owners. Use working days and assume no holidays. Provide a short summary of float per major task."

Manual creation steps (recommended)
- Option A — Mermaid (quick, reproducible): create `gantt.mmd` with Mermaid syntax, then render with `mmdc` (mermaid-cli).
  - Example `gantt.mmd` header snippet:
    ```
    %%{init: {'theme':'default'}}%%
    gantt
      dateFormat  DD-MMM-YY
      title SVA Project Gantt
      section Initiating
      Identify stakeholders :a1, 01-Sep-25, 1d
      Project charter :a2, after a1, 2d
      section Planning
      Create WBS :b1, 12-Sep-25, 4d
      ...
    ```
  - Render (PowerShell):
    ```powershell
    npm install -g @mermaid-js/mermaid-cli
    mmdc -i gantt.mmd -o gantt.png
    mmdc -i gantt.mmd -o gantt.svg
    ```
- Option B — Spreadsheet: build CSV with columns `WBS ID,Task,Start,Finish,Duration,Dependencies,Owner` then import to Excel/Google Sheets and use built-in Gantt templates or create stacked bar chart.

Recommended output files
- `gantt.png`, `gantt.svg`, `gantt.csv` (or `gantt.mmd` source)

Acceptance checklist (manual)
- Tasks plotted with correct dates and dependencies
- Critical path identified and visible
- Milestones clearly highlighted

---
## Cost Estimate

Generator prompt (short)
"Create a detailed cost estimate table for the Security Vulnerability Agent project. Break out labor by role (Project Manager, Tech Lead, Developer, QA), estimated hours per WBS phase, hourly rates (assume defaults if not provided), infrastructure/cloud/test costs, tooling, and a 15% contingency. Output CSV and a summarized Markdown table with assumptions."

Generator prompt (detailed)
"Produce a cost workbook: sheet1 'Labor' (role, hourly_rate, hours, subtotal), sheet2 'Infrastructure' (item, monthly_cost, duration_months, subtotal), sheet3 'Licenses & Tools', sheet4 'Contingency & Total'. Provide line-item assumptions and total cost. Highlight largest cost drivers and provide a sensitivity note (±10% labor hours)."

Manual creation steps (recommended)
- Create `cost_estimate.csv` or use Excel with the following columns: `Category,Line Item,Role/Resource,Unit Cost,Units,Duration,Subtotal,Notes`.
- Populate reasonable default rates (example): PM $40/hr, Tech Lead $35/hr, Dev $25/hr, QA $20/hr — adjust per local rates.
- Calculate subtotals and apply 15% contingency on the total direct cost.

Sample CSV header
```
Category,Line Item,Role,Unit Cost,Units,Duration (days),Subtotal,Notes
Labor,Design,Tech Lead,35,120,15,4200,"3 persons x 40h/week"
Infrastructure,Test VMs,Azure,200,3,2,1200,"per month"
```

Recommended output files
- `cost_estimate.csv`, `cost_estimate_summary.md`

Acceptance checklist
- Labor totals reconcile with WBS effort
- Contingency applied and assumptions documented

---
## Risk Register

Generator prompt (short)
"Generate a risk register table (CSV) for the Security Vulnerability Agent project. Columns: Risk ID, Description, Likelihood (Low/Medium/High), Impact (Low/Medium/High/Critical), Score (LxI), Mitigation, Owner, Detection Trigger, Current Status. Provide 8–12 typical risks and suggested mitigations." 

Generator prompt (detailed)
"Return a CSV with prioritized risks sorted by Score. For each risk include recommended trigger checks and concrete mitigations (owner-assigned). Add one example of residual risk after mitigation and contingency actions." 

Manual creation steps (recommended)
- Create `risk_register.csv` with headers: `risk_id,description,likelihood,impact,score,mitigation,owner,trigger,status`.
- Populate with project-specific risks (integration auth issues, false positives, resource constraints, NVD API rate limits, environment variability, data privacy). Score as numeric values (Low=1, Med=2, High=3) then compute `score = likelihood * impact`.

Sample rows (CSV)
```
R1,Agent cannot register due to network/NAT issues,Medium,High,6,"Use outbound-only HTTPS, add retry/backoff and fallback relay",Obaid Ullah,agent_missed_3_heartbeats,Open
R2,NVD API rate limits affect classification,High,Medium,6,"Cache CVE data, implement local fallback and backoff",Syed Ali Hassan Gillani,api_429_errors,Open
```

Recommended output files
- `risk_register.csv`, `risk_register.md` (human readable)

Acceptance checklist
- Each high score risk has an owner and mitigation
- Detection triggers are practical and observable

---
## Quality Plan

Generator prompt (short)
"Create a Quality Plan document for the Security Vulnerability Agent project. Include test strategy (unit, integration, system, acceptance), test environments, responsibilities, CI gate definitions, code review checklist, metrics (coverage, FP rate), regression plan, and release criteria. Output as Markdown with sections and example test cases mapping to acceptance criteria." 

Generator prompt (detailed)
"Produce a Quality Plan with: test types and entry/exit criteria; test matrix mapping WBS items to tests; example test cases for register->heartbeat->scan->post_results flows; CI configuration recommendations (required checks); and monitoring metrics with thresholds (e.g., FP rate < 10%)." 

Manual creation steps (recommended)
- Create `quality_plan.md` with the following sections: Purpose, Scope, Test Strategy, Test Environments, Test Cases (sample), CI/CD Gates, Review & Acceptance Criteria, Metrics & Monitoring, Roles & Responsibilities.
- Example test case skeleton:
  - ID: Q-REG-01
  - Title: Agent registration success
  - Preconditions: Supervisor test endpoint available
  - Steps: 1) Start agent; 2) Agent calls /register; 3) Verify 200 + agent_token
  - Expected: agent receives config and token; `agents` list includes agent_id

Recommended output files
- `quality_plan.md` (detailed), `test_matrix.csv`, `ci_requirements.md`

Acceptance checklist
- CI gates configured for unit tests and critical integration tests
- Mapping from requirements to test cases exists and is complete for critical features

---
## How I recommend you use these prompts
- For automated diagram generation use PlantUML/Mermaid + LLM or diagram tool. Send the "short" prompt to a diagram generator or paste the WBS/CSV into a tool like draw.io and use the detailed prompts to refine.
- For manual creation, start from the sample CSV/Markdown templates above and refine values to match local hourly rates, holidays, or vendor costs.
- When ready, tell me which artifact to generate first (I can render Gantt or WBS diagrams and produce the CSV/PNG files and insert them into `projectReport.md`).

---
Files to create locally when following this guidance:
- `gantt.mmd` / `gantt.csv`
- `cost_estimate.csv` and `cost_estimate_summary.md`
- `risk_register.csv` and `risk_register.md`
- `quality_plan.md` and `test_matrix.csv`

If you want, I can generate any of these now and add them to the repository (PNG, SVG, CSV, and Markdown outputs). Tell me which artifact to create first and which format you prefer.

---
## Diagrams — Architecture & Communication (prompts)

Below are generator prompts and manual creation tips for the four requested diagrams: High-level Architecture, Module/Class, Data Flow, and Agent Communication Sequence. Use these with PlantUML, Mermaid, draw.io, or an LLM-driven diagram tool.

### High-level Architecture Diagram
Generator prompt (short):
"Draw a high-level architecture diagram for the Security Vulnerability Agent system. Show: Agent(s) on managed hosts, Supervisor/orchestration server, Long-term storage (DB), Reporter/UI, optional Message Broker, and Network boundary. Show arrows for Registration, Heartbeat, Job Dispatch, Results Upload, and Fix Commands. Label protocols (HTTPS, mTLS), recommended ports, and security controls (auth, encryption at rest). Export PNG and SVG."

Generator prompt (detailed):
"Create a crisp architecture diagram illustrating components and responsibilities: Agent (Scanner, Fixer, Memory), Communicator (mTLS client), Supervisor (API, job queue), LTM DB, Reporter/UI, and optional Broker for streaming. Annotate data classification (sensitive vs non-sensitive), transport security (mTLS details), and failure isolation patterns (local STM, retry policies). Provide a short legend and a list of key design decisions."

Manual tips:
- Use draw.io or Lucidchart to drag standard shapes; export as PNG/SVG.
- For PlantUML: use `@startuml` with cloud/queue/database icons and arrows. Example element names: `Agent`, `Supervisor(API)`, `LTM_DB`, `Reporter`.

Recommended output files:
- `architecture.png`, `architecture.svg`, `architecture.puml` (PlantUML source)

Acceptance checklist:
- All main components shown and labeled
- Data flows for registration/heartbeat/jobs/results are present and annotated with protocol
- Security controls and storage boundaries visible

### Module / Class Diagram
Generator prompt (short):
"Produce a module/class diagram for the agent codebase. Include modules: AgentRunner, Scheduler, ScannerManager (plugin loader), Detector classes, Fixer, MemoryAdapter (STM), Communicator (HTTP client), Reporter (formatter). Show key classes, main methods/attributes, and module boundaries. Export as PNG and PlantUML."

Generator prompt (detailed):
"Return a UML class diagram with packages: `core`, `scanner_plugins`, `fixer`, `memory`, `comm`, `reporter`. For each class show public methods and key attributes. Indicate relationships (composition, aggregation, dependencies). Provide a short mapping from classes to file paths in the repo."

Manual tips:
- Use PlantUML class diagram syntax for clear class boxes. Example: `class AgentRunner { +start() +stop() -jobs }`.
- Keep the diagram focused on public interfaces; details belong in docs.

Recommended output files:
- `class_diagram.png`, `class_diagram.puml`

Acceptance checklist:
- All major modules included and relationships shown
- Methods/attributes enough to understand interactions and test points

### Data Flow Diagram (DFD)
Generator prompt (short):
"Create a data-flow diagram for the SVA scan lifecycle: Supervisor creates job -> Agent receives job -> Agent executes scan -> Agent writes to STM -> Agent uploads results to Supervisor -> Supervisor persists to LTM and triggers Reporter. Annotate data schemas and estimated sizes per transfer. Export PNG and SVG."

Generator prompt (detailed):
"Produce a level-1 DFD showing processes, data stores, and external entities. Include data schemas for job and finding (field names and sample types), expected payload sizes (small/medium/large), and mention privacy steps (redaction) before upload. Include arrows with labels and a legend."

Manual tips:
- Use draw.io or PlantUML with DFD shapes. Include boxes for stores (`STM`, `LTM`) and label data flows with schema names.

Recommended output files:
- `data_flow.png`, `data_flow.svg`, `data_flow.puml`

Acceptance checklist:
- End-to-end scan lifecycle represented
- Data schemas for `job` and `finding` included
- Privacy/redaction steps annotated

### Agent Communication Sequence Diagram
Generator prompt (short):
"Draw a sequence diagram showing: Agent startup -> registration handshake (mTLS or token exchange) -> periodic heartbeat -> Supervisor assigns job -> Agent executes scan and optionally streams partial results -> Agent posts final results -> Supervisor acknowledges -> (if requested) Supervisor issues fix command and Agent applies fix (dry-run/apply). Include retries, timeouts, and error branches. Export PNG/PlantUML."

Generator prompt (detailed):
"Create a sequence diagram including timing notes: registration latency, heartbeat interval, job TTL, result ack flow, idempotency handling, and retry/backoff behavior. Show optional streaming channel (WebSocket) and fallback (polling). Annotate expected HTTP endpoints and headers (Idempotency-Key, Authorization)."

Manual tips:
- Use PlantUML sequence diagram syntax and label lifelines (Agent, Supervisor API, LTM). Represent alternative flows with `alt`/`opt` blocks for retries and errors.

Recommended output files:
- `sequence.png`, `sequence.puml`

Acceptance checklist:
- Clear happy-path and error/retry paths
- Auth handshake and idempotency are shown

