## Determinism

This project treats determinism as a first-class requirement.

### Why determinism?

Determinism reduces operational surprises:

- identical inputs produce identical outputs
- ordering is predictable
- caches are reliable
- tests are stable

### Where determinism matters here

#### Processor ordering

The processor registry sorts by priority:

- lower `priority` runs first
- stable ordering makes runs reproducible

#### Serialization

JSON output uses stable key sorting.

This matters for:

- comparing outputs in tests
- stable caching keys
- stable JSONL output

#### Hashing

Cache keys are generated using stable hashing utilities.

The hashing input includes:

- `env`
- `strict`
- payload contents

#### Plugin discovery

Entry points are sorted by name to avoid nondeterministic load order.

#### DAG execution order

DAG nodes execute in topological order.

If multiple valid topo orders exist, the implementation uses stable ordering rules to keep outputs reproducible.

### What determinism does not mean

Determinism does not imply:

- no timestamps ever (run history includes timestamps)
- distributed consensus
- identical performance (performance depends on environment)

### Testing determinism

Good tests for determinism include:

- stable ordering checks
- round-trip serialization tests
- golden-file tests where output must match exactly

