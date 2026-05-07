# pipeline-runtime

`pipeline-runtime` is a **production-oriented** runtime for configuration-driven data processing pipelines.
It’s designed for teams who need deterministic transforms, local-first operations, and extension points
without pulling in heavy external dependencies.

## Used in (realistic workflow)

Common usage in internal data platforms:

- Ingest JSON events (files/queues/HTTP)
- Normalize + validate payloads (schema DSL) and redact secrets before storage
- Run config-defined processor chains and/or DAGs
- Emit JSONL outputs with run reports, counters, and debug traces
- Keep run history (SQLite + JSONL) for incident response and regression analysis

## Install

```bash
python -m pip install -e ".[dev]"
```

## Run tests

```bash
python -m pytest -q
```

## CLI quickstart

```bash
pipeline-runtime run --config examples/config/basic.yml --payload "$(cat examples/payloads/basic.json)" --pretty
pipeline-runtime dag validate --spec examples/dag/basic.yml
pipeline-runtime dag run --spec examples/dag/basic.yml --initial "$(cat examples/payloads/basic.json)" --pretty
```

## Library example

```python
from pipeline_runtime import Pipeline, Registry, load_config

cfg = load_config(
    yaml_text=\"\"\"\n\
env: dev\n\
cache: {ttl_sec: 0}\n\
strict: true\n\
\"\"\"\n
)

r = Registry()
r.register(\"add_x\", lambda d: {**d, \"x\": d.get(\"x\", 0) + 1}, priority=0)

p = Pipeline(cfg, r)
print(p.run({\"x\": 1}))  # {'x': 2}
```

## Contributing

See `CONTRIBUTING.md`.

## Docs

- `docs/SECURITY_LOG_PIPELINE.md` (production workflow)
- `docs/RUNBOOK_INCIDENT_RESPONSE.md`
- `docs/ERROR_BUDGET.md`
- `docs/PROVENANCE.md` (offline history note)
- `docs/ROADMAP_12W.md` (2 commits/week plan)
- `docs/CONFIG.md`
- `docs/PROCESSORS.md`
- `docs/PIPELINE_SPEC.md`
- `docs/REFERENCE.md`
- `docs/COOKBOOK.md`
- `docs/PLUGINS.md`
- `docs/DESIGN.md`
- `docs/DAG.md`
- `docs/STORAGE.md`
- `docs/OBSERVABILITY.md`
- `docs/CLI.md`
- `docs/SECURITY.md`
- `docs/FAQ.md`
- `docs/TUTORIAL.md`
- `docs/API.md`
- `docs/EXAMPLES.md`
- `docs/RECIPES.md`
- `docs/TESTING.md`
- `docs/GLOSSARY.md`
- `docs/STYLE_GUIDE.md`
- `docs/ROADMAP_DETAILED.md`
- `docs/OPERATIONS.md`
- `docs/CHANGELOG_NOTES.md`
- `docs/DETERMINISM.md`
- `docs/VERSIONING.md`
- `docs/SUPPORT.md`
- `docs/TROUBLESHOOTING.md`

