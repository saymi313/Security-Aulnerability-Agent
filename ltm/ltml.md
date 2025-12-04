# LTM / STM Logic (ltml)

Purpose
- Explain how Long-Term Memory (LTM) and Short-Term Memory (STM) are used in this project and where data lives on disk.

Where data is stored
- LTM: persisted scan reports are file-based under `reports/` as JSON files (example: `reports/scan-20251128-075419.json`). These are the canonical long-term artifacts.
- STM: a lightweight local cache lives at `ltm/cache.json` (currently an array). STM holds short-lived metadata, indexes, or recent scan state to avoid reprocessing.

Basic behavior
- Agent runs scans and writes a final report JSON to `reports/`. Supervisor (or ingest process) may update indexes.
- The STM cache is used for quick lookups (recent scans, dedup keys, CVE cache) and can be TTL-based or periodically flushed.

Recommended index & query model
- Add a small SQLite index file at `ltm/index.sqlite` to avoid scanning every JSON file. Suggested schema:

```
CREATE TABLE reports (
  id TEXT PRIMARY KEY,       -- filename or generated UUID
  path TEXT,                 -- relative path to JSON file
  scan_id TEXT,
  timestamp TEXT,            -- ISO8601
  target TEXT,
  total_vulnerabilities INTEGER,
  severity_counts JSON       -- optional JSON blob
);
CREATE INDEX idx_scan_time ON reports(timestamp);
```

Example report schema (core fields)
- `scan_id`, `timestamp`, `target`, `scan_type`, `duration_seconds`, `total_vulnerabilities`, `severity_counts`, `vulnerabilities` (array of objects with `cve_id`, `software`, `version`, `cvss_score`, `severity`, `remediation`).

Privacy & redaction
- Before persisting to LTM, remove or redact any sensitive data (full file paths, PII). Store only necessary evidence (hashes, excerpts).

Retention & housekeeping
- Keep a retention policy (e.g., 90 days for raw reports, longer for aggregated findings). Use an index to find and delete old files safely.

Access & security
- Restrict `reports/` and `ltm/` file permissions. If exposing APIs to read LTM, require auth and return redacted views where appropriate.

Quick next steps (one-liners)
- Add `scripts/index_reports.py` to populate `ltm/index.sqlite` from `reports/` and keep `ltm/cache.json` as STM for most-recent lookups.
- Implement a TTL policy for `ltm/cache.json` entries and a cron/CI job to compact or archive old LTM JSON files.

Contact
- If you want, I can create the indexer script now and show example queries to browse `reports/` quickly.
