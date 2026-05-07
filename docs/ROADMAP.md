## Roadmap

This is a small internal toolkit, but there are a few directions that could make it more useful:

- configuration sources: layered file + env + CLI overrides
- richer registry: opt-in validation of processor output shape
- observability: counters + spans for pipeline runs
- CLI UX: subcommands (`run`, `validate`, `dump-config`)

Known gaps :

- no strict schema for the YAML config beyond what `load_config` validates
- experimental helpers may be incomplete or slightly inconsistent

Nice-to-have:

- JSONL utilities could expose streaming helpers for very large files
- a minimal plugin discovery mechanism (entry points) for processors

Next concrete steps:

- add `examples/` and reference them from the main README
- improve CLI help text and error messages (keep exit codes consistent)
- extend the processor model to support a context object without breaking existing processors

