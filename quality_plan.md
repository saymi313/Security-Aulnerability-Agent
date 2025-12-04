# Quality Plan — Security Vulnerability Agent
Date: 2025-11-30

## Purpose
Ensure the SVA meets functional and non-functional requirements through defined test strategies, CI gates, and acceptance criteria. This document maps tests to WBS items and defines roles and responsibilities for quality activities.

## Scope
- Unit testing of modules (Scanner, Communicator, MemoryAdapter, Fixer)
- Integration testing with a simulated Supervisor API
- System-level smoke tests (register -> heartbeat -> request_job -> run_scan -> post_results)
- Security tests (auth, input sanitization, PII redaction)
- Performance tests (memory/cpu under expected workloads)

## Test Strategy
- Unit Tests: fast, deterministic tests for core logic. Use `pytest` with mock adapters for network and storage. Target: critical-path logic >= 80% coverage.
- Integration Tests: use a local test Supervisor (HTTP mock) to validate register/heartbeat/job/result flows. Run in CI pipeline on PRs for `main`.
- System / Acceptance Tests: end-to-end smoke tests executed nightly or on release candidates; validate sample target systems and verify expected findings.
- Security Tests: static analysis (bandit/flake8), dependency scanning, and basic fuzzing of scanner inputs.
- Performance Tests: lightweight load tests to ensure agent remains within resource budgets.

## Test Environments
- Local dev: developers run unit tests and quick integration mocks.
- CI environment: GitHub Actions or similar — runs unit tests, lint, and selected integration tests.
- Staging/testbed: isolated VMs/containers for full system tests and performance runs.

## Roles & Responsibilities
- QA/Test Owner: creates test cases, runs integration tests, and reports issues — `Usairam Saeed`.
- Devs: write unit tests for features they implement and address test failures.
- Tech Lead: approves test metrics and oversees regression strategy — `Syed Ali Hassan Gillani`.
- PM/Owner: gate approvals for release and risk acceptance — `Obaid Ullah`.

## CI / Gate Requirements
- On each PR: run linting, unit tests, and static analysis. PR cannot be merged if any check fails.
- On `main`: run full test suite (unit + integration), and build artifacts.
- Coverage threshold: critical modules must maintain >= 80% coverage. Coverage report published as CI artifact.

## Test Matrix (sample mapping)
| WBS Item | Test Type | Responsible | Acceptance Criteria |
|---|---|---|---|
| 3.3 Scanner Module | Unit & Integration | Devs | Correct findings for known test inputs; no crashes on malformed inputs |
| 3.4 Integration | Integration | QA | Supervisor receives results; idempotency respected; auth validated |
| 3.5 Deployment | System | All | Agent installs, registers, and runs smoke test on staging |

## Sample Test Cases
- Q-REG-01: Agent registration success
  - Preconditions: Supervisor mock available
  - Steps: start agent; agent posts `/api/v1/agents/register` with valid key
  - Expected: 200 OK, `agent_token` returned, local config applied

- Q-HB-01: Heartbeat health
  - Preconditions: agent registered
  - Steps: agent sends heartbeat
  - Expected: 200 OK, Supervisor acknowledges and returns no-ops

- Q-JOB-01: Request job and post results
  - Preconditions: agent registered
  - Steps: agent requests job; receives no-op scan job; runs job; posts results
  - Expected: final POST returns 200 and ack id; server stores results

## Security & Privacy Tests
- Verify that sensitive fields are redacted or hashed in any payload before upload.
- Verify TLS/mTLS handshake and rejection of invalid certificates.
- Static code checks for unsafe operations and injection risks.

## Performance Tests
- Define expected resource budgets (e.g., < 150MB RAM, < 60s scan time on test VM). Run short stress tests that push agent to limits and verify graceful degradation.

## Regression & Release Criteria
- Release when: all critical CI checks pass, integration tests pass in staging, no open high-severity defects, and QA sign-off is recorded.
- Rollback plan: deploy previous version and open incident ticket with RCA.

## Metrics & Monitoring
- Unit test pass rate (CI), integration success rate, average scan duration, memory/cpu usage, false positive rate on validation dataset.
- Track metrics over time and set alert thresholds (e.g., FP rate > 10% triggers triage).

## Test Tools & Config
- Python: `pytest`, `requests-mock` for Supervisor simulation
- Static: `flake8`, `bandit`
- CI: GitHub Actions or GitLab CI with matrix runs

## Document Control
- Owner: `Usairam Saeed` (QA) — responsible for updates to this plan.
- Review cadence: weekly during active development; before each release.

---
Appendix: Example CI GitHub Actions job (skeleton)
```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install deps
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest -q
      - name: Upload coverage
        if: success()
        run: coverage xml
```
