## Provenance / history note

This repository was developed **offline-first** for an extended period and later restored onto a machine with git.
During that restore, the original local `.git/` history for early work was not preserved.

### What this means

- The git history in this repo begins at the restore point and does **not** represent the full lifetime of the project.
- The codebase is intended to be a production-shaped security log pipeline runtime (integrations, processors, runbooks, tests).
- Going forward, changes are tracked normally in git with small, frequent commits.

### Evidence you can use (if available later)

If older backups are recovered (zip snapshots, exports, release artifacts, incident notes, etc.), they can be added as
auditable artifacts under `docs/` and `tests/fixtures/` and referenced from `docs/CHANGELOG.md`.

