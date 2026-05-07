## Configuration

This document describes configuration loading and layering.

### AppConfig schema

The minimal configuration schema is:

```yaml
env: dev
cache:
  ttl_sec: 30
strict: true
```

These map to `AppConfig`:

- `env: str`
- `cache.ttl_sec: int` (non-negative)
- `strict: bool`

### Environment overrides

`load_config` supports environment overrides using a prefix (default: `SCC_`).

Override rule:

- `SCC_CACHE__TTL_SEC=60` maps to `cache.ttl_sec: 60`

Double-underscore (`__`) splits nested path segments.

Examples:

```bash
export SCC_ENV=prod
export SCC_CACHE__TTL_SEC=0
```

### Includes

Configuration files may include other configuration files using an `include:` key.

Example:

`base.yml`:

```yaml
env: prod
cache:
  ttl_sec: 30
strict: true
```

`app.yml`:

```yaml
include: ["./base.yml"]
cache:
  ttl_sec: 0
```

Load order:

- includes are loaded first
- including file is loaded last

So `app.yml` overrides `base.yml` where keys overlap.

Cycles are rejected. If `a.yml` includes `b.yml` and `b.yml` includes `a.yml`, loading fails.

### CLI overrides (`--set`)

Several CLI commands accept `--set key=value` where:

- `key` is a dotted path (e.g. `cache.ttl_sec`)
- `value` is best-effort parsed into a scalar (bool/int/float) or YAML/JSON value

Examples:

```bash
pipeline-runtime dump-config --config ./app.yml --set cache.ttl_sec=0
pipeline-runtime validate --config ./app.yml --set strict=false
```

### Debugging

To see what configuration the toolkit *actually* uses (after includes + overrides + env), run:

```bash
pipeline-runtime dump-config --config ./app.yml
```

To see the JSON schema:

```bash
pipeline-runtime schema --pretty
```

### Design notes

Configuration layering uses a **deep merge** so nested keys can be overridden without
repeating the entire nested structure.

Example:

- base: `cache: {ttl_sec: 30}`
- override: `cache: {ttl_sec: 0}`
- result: `cache: {ttl_sec: 0}`

This behavior is preferable for operational config files where multiple layers
commonly override only a few nested leaf keys.

