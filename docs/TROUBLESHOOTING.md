## Troubleshooting

### “pytest: command not found”

Run tests using:

```bash
python -m pytest -q
```

This works even if `pytest` isn’t on your PATH.

### Config validation errors

Config parsing uses `load_config` which raises `ValidationError` with structured issues.
Common problems:

- `env` is not a string
- `cache.ttl_sec` is negative or not an integer
- `strict` is not boolean-like

Validate quickly:

```bash
pipeline-runtime validate --config ./examples/config/basic.yml
```

### Includes don’t load

The include key must be either:

- `include: "path.yml"`
- `include: ["path.yml", "other.yml"]`

Include paths are resolved relative to the including file unless absolute.

Cycles are rejected (A includes B includes A).

### Why does `run` return the same payload?

`Pipeline` runs the registered processors. If you register none, it’s the identity transform.

With the CLI, add built-in processor flags:

```bash
pipeline-runtime run --config ./examples/config/basic.yml --payload '{"x":"2"}' --cast x=int
```

### My plugin doesn’t show up in `plugins`

Most common causes:

- The plugin package isn’t installed in the current environment
- The entry point group is wrong

Check:

```bash
python -c "from importlib import metadata; print(metadata.entry_points())"
```

And ensure your entry point group is:

- `pipeline_runtime.processors`

### Syslog normalization drops lines

The syslog file normalizer intentionally ignores lines it cannot parse unless you enable strict mode.

- To fail the command on any parse/normalize error:

```bash
pipeline-runtime security normalize-syslog-file --strict --input /var/log/auth.log --output /tmp/out.jsonl
```

- To capture bad lines for later analysis:

```bash
pipeline-runtime security normalize-syslog-file --error-output /tmp/bad-lines.log --input /var/log/auth.log --output /tmp/out.jsonl
```

### Unwanted commit trailers

If a tool automatically appends commit trailers you don’t want in this repository, remove them before pushing.

