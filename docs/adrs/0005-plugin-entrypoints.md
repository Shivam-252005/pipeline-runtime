## ADR 0005: Plugin discovery via Python entry points

### Status

Accepted

### Context

Operators want to extend processor catalogs without forking the runtime.

### Decision

Plugins are discovered via Python entry points under the `pipeline_runtime.processors` group.

### Consequences

- Works with standard packaging/distribution tooling
- Keeps core runtime stable while allowing domain-specific extensions

