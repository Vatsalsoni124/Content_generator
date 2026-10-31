# ADR-0004: SQLite records and immutable local artifacts

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: there is one creator and one render worker. Run inspection, resume, approvals, rights evidence and metrics need reliable persistence; media should not live as database blobs.

## Recommendation

Use stdlib `sqlite3`, foreign keys enabled, short explicit transactions, a bounded busy timeout and rollback journaling initially. A single writer avoids the need for WAL; consider WAL only after concurrent reads/writes become a demonstrated issue and the installed SQLite version is checked. Ordered numbered SQL migrations and a schema-version table are sufficient. Validate domain payload JSON with Pydantic when reading/writing it. No ORM or vector store initially.

Database and artifacts live under a configurable **local, unsynced** data directory: `%LOCALAPPDATA%/content_generator` on Windows, `~/Library/Application Support/content_generator` on macOS, `$XDG_DATA_HOME/content_generator` or `~/.local/share/content_generator` on Linux. The repo is currently inside OneDrive; do not put the active SQLite database there by default. Tests use a temporary directory. `CG_DATA_DIR` can override the location, with a warning/rejection for known remote/sync-backed live database paths in the later implementation.

Planned layout:

```text
<data>/state.sqlite3
<data>/runs/<run_id>/request.json
<data>/runs/<run_id>/config.snapshot.json
<data>/runs/<run_id>/steps/<stage>/<item_id>/<attempt_id>/output.json
<data>/runs/<run_id>/steps/<stage>/<item_id>/<attempt_id>/manifest.json
<data>/runs/<run_id>/artifacts/<content_id>/<asset_id>.<ext>
<data>/runs/<run_id>/reviews/<content_id>.json
<data>/runs/<run_id>/drafts/<content_id>/...
<data>/runs/<run_id>/trace.jsonl
<data>/runs/<run_id>/state.json
```

`state.sqlite3` is the authority for transitions; `state.json` is an inspectable export, not a competing database. A manifest records relative paths, MIME type, size and SHA-256. Draft folders reference/copy only reviewed files and include their complete licence/disclosure evidence. Assets rejected by QA remain in the run's quarantined artifacts, not draft folders.

Write attempt files in a temporary sibling directory, flush/close and atomically replace the finalized manifest, then commit successful state and its manifest hash in SQLite. Filesystem rename and SQLite commit are **not** one transaction. A crash between them leaves orphaned files, never a successful missing checkpoint; reconciliation validates files before reuse and repairs derived exports. Resume reuses only matching input/version hashes plus intact outputs. Missing/corrupt artifacts invalidate that step and its downstream dependencies, not unrelated completed items. Never erase old attempts to hide failures.

Backups use SQLite's backup facility and a consistent artifact manifest; do not copy a live DB file alone as a claimed complete backup. No auto-deletion policy for approved drafts or licence evidence. Later retention settings may remove reproducible intermediates while preserving audit/rights records.

## Alternatives and trade-offs

| Option | Benefit | Cost / reason not selected |
| --- | --- | --- |
| SQLite + files | Local transactions, simple inspection and no service | Single writer and file/DB reconciliation are our responsibility. |
| JSON files only | Most readable and no SQL | Concurrent updates, filtering history and atomic multi-entity approvals become fragile. |
| PostgreSQL + object storage | Multi-user writers and remote workers | Credentials/server/backup deployment unnecessary for one laptop. |
| Vector database | Semantic retrieval across large content archives | Not required for initial duplicate checks: normalized hashes and n-gram similarity suffice. |

Migration path: retain UUID/text IDs, versioned payloads and stable artifact URIs; port repository operations to PostgreSQL and file references to object storage only when remote/multi-user execution is required. Export/validate/import on a copy with count/hash checks; do not promise a zero-effort database swap.

Evidence checked 2026-10-31: [SQLite appropriate use](https://www.sqlite.org/whentouse.html), [SQLite WAL limitations](https://www.sqlite.org/wal.html). Atomic-manifest/reconciliation behavior is an application requirement to test, not an automatic SQLite guarantee.
