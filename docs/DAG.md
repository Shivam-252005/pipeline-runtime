## DAG engine

`pipeline-runtime` includes a small DAG engine that executes a dependency graph of nodes.

The DAG feature is designed for:

- deterministic execution order (topological sort)
- simple JSON-object payloads
- configuration-driven transformations (each node runs an op)
- easy testing (spec round-trips, validation, and runtime outputs)

### Spec format

The DAG spec is a YAML/JSON object:

```yaml
version: 1
nodes:
  - id: init
    deps: []
    op: noop
    params: {}
```

Each node:

- `id`: unique node id
- `deps`: list of node ids that must run before this node
- `op`: operation name
- `params`: op parameters (object)

### CLI usage

Validate:

```bash
pipeline-runtime dag validate --spec ./examples/dag/basic.yml
```

Run:

```bash
pipeline-runtime dag run --spec ./examples/dag/basic.yml --initial '{"x": 1}' --pretty
```

Plan (topological order):

```bash
pipeline-runtime dag plan --spec ./examples/dag/basic.yml
```

### Validation

Validation checks include:

- spec is an object
- `version` is supported
- `nodes` is a list
- node ids are non-empty strings and unique
- `deps` reference existing nodes
- no cycles
- `op` exists in the builtin operation registry

### Built-in operations

This project intentionally keeps ops small and dependency-free.

#### `noop`

Returns a copy of the current payload.

```yaml
op: noop
params: {}
```

#### `const`

Adds a constant field.

```yaml
op: const
params:
  name: one
  value: 1
```

If `name` is omitted, it defaults to the node id.

#### `select`

Select a subset of top-level keys.

```yaml
op: select
params:
  keys: ["x", "y"]
```

#### `merge`

Merge a constant mapping into the payload.

```yaml
op: merge
params:
  extra:
    one: 1
    two: 2
```

#### `drop_keys`

Drop top-level keys.

```yaml
op: drop_keys
params:
  keys: ["token", "password"]
```

#### `rename_keys`

Rename top-level keys.

```yaml
op: rename_keys
params:
  mapping:
    user_id: userId
    created_ms: createdMs
```

#### `assert`

Fail the DAG if a boolean condition is false.

```yaml
op: assert
params:
  cond: true
  message: "unexpected state"
```

This is useful for wiring invariants into a spec when you want validation-like behavior at runtime.

#### `add`

Add two numeric fields:

```yaml
op: add
params:
  a: x
  b: one
  out: x2
```

If a field is missing, the operation uses a default (`0`) for addition.

#### `mul`

Multiply two numeric fields:

```yaml
op: mul
params:
  a: x
  b: y
  out: xy
```

If a field is missing, the operation uses a default (`1`) for multiplication.

#### `expr`

Evaluate an expression using the internal expression language.

```yaml
op: expr
params:
  source: "x + y"
  out: sum
```

The expression language is intentionally small (no attribute access, no imports).
It’s designed for predictable computed fields, not general-purpose scripting.

### Execution model

Nodes are executed in topological order:

- the engine collects each node output
- downstream nodes see the *current* payload state at that node
- the CLI can print either all node outputs or a single node output via `--node`

### Deterministic output

- Node order is deterministic via topo sort
- Outputs are stored in a dict keyed by node id
- JSON output is printed with stable key sorting

### Extending ops

The DAG operation registry is in `pipeline_runtime.dag.ops`.
To extend it, you can:

- add new built-in ops (small and reviewed)
- or add a plugin layer on top of the current design (future work)

