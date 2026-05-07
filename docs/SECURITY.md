## Security

This project is a local-first toolkit. Security decisions are intentionally conservative.

### No remote code execution

The project does not fetch or execute code from remote locations.

- No network calls are made by default.
- Plugin loading is done via Python entry points (installed packages), not by scanning arbitrary paths.

### Configuration loading

Configuration is loaded via `yaml.safe_load` (not full YAML parsing with object tags).

### Sensitive data

If you process sensitive data, use redaction processors or strip sensitive fields before writing run logs.

Places where data may be written:

- JSONL output files (`run-batch`)
- JSONL run logs (`JsonlRunHistory`)
- SQLite run history (`RunHistory`)

### Git hygiene

Do not commit secrets:

- `.env` files
- API tokens
- private keys

### Dependency auditing

The repository includes a security workflow (`pip-audit`) to detect known vulnerable dependencies.

### Reporting vulnerabilities

If you believe you have found a security vulnerability:

- Do **not** open a public issue with exploit details.
- Share a minimal report including affected versions and reproduction steps.
- Redact secrets and tokens from logs before sharing.

This repository is designed for local-first operation; any environment-specific operational security
should be handled by your organization’s security team.

