## FAQ

### Is this a framework?

No. It’s a small toolkit with a narrow scope:

- deterministic behavior
- predictable config parsing
- a small processor pipeline and DAG engine
- minimal dependencies

If you need a full workflow/orchestration system, you’ll likely want to integrate this toolkit into that system rather than replace it.

### Why not use full JSONPath?

Full JSONPath support adds substantial complexity and dependency surface area.
This project supports a tiny subset (dotted paths) which covers many practical cases:

- selecting nested keys
- renaming nested fields
- dropping nested fields

If you truly need full JSONPath, consider implementing it as an optional plugin processor in a separate package.

### Why is config merging a deep merge?

Most operational config layering wants:

- base config with nested defaults
- local overrides that change only a nested leaf value

Deep merge allows this without repeating the full nested structure.

### Why are metrics so minimal?

Metrics are intentionally limited to counters because:

- they’re easy to test deterministically
- they don’t require clocks or buckets
- they can be exported to Prometheus text format

For richer metrics, use your existing observability stack.

### What’s the difference between JSONL run logs and SQLite run history?

- JSONL is append-only and stream-friendly
- SQLite supports durable lookups and counting

Both store the same conceptual record (`RunRecord` fields).

### Does the CLI support config-driven processors?

The library supports a `processors:` list via `pipeline_spec.py`.
The CLI currently focuses on:

- flags for common processor operations
- config inspection (dump/validate/schema)

You can still use the spec-driven pipeline via library APIs.

