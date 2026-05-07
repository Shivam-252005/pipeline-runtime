## Plugins

`pipeline-runtime` supports an intentionally small plugin mechanism for **processors** via Python entry points.

### What is a processor plugin?

A processor is a callable that transforms a JSON-object payload:

- **v2 processor** signature:
  - `proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any)`
- **legacy processor** signature (still supported):
  - `proc(payload: dict[str, Any]) -> dict[str, Any)`

The registry supports both. v2 processors get a `ProcessorContext` which includes:

- `env`: environment name (e.g. `dev`, `staging`, `prod`)
- `strict`: strict vs permissive behavior

### Entry point group

By default, the CLI lists processors in the entry point group:

- `pipeline_runtime.processors`

You can list discovered plugin names via:

```bash
pipeline-runtime plugins
```

### Authoring a plugin package (minimal example)

Create a small Python package that exposes a **factory** returning a processor.

Example structure:

```
my-plugin/
  pyproject.toml
  src/my_plugin/__init__.py
```

`src/my_plugin/__init__.py`:

```python
from __future__ import annotations

from typing import Any
from pipeline_runtime.processors.base import ProcessorContext


def make_processor():
    def _proc(payload: dict[str, Any], ctx: ProcessorContext) -> dict[str, Any]:
        out = dict(payload)
        out["plugin_env"] = ctx.env
        return out

    return _proc
```

`pyproject.toml` (relevant parts):

```toml
[project]
name = "my-plugin"
version = "0.1.0"
dependencies = ["pipeline-runtime"]

[project.entry-points."pipeline_runtime.processors"]
plugin_env = "my_plugin:make_processor"
```

Install your plugin:

```bash
python -m pip install -e .
```

Then `pipeline-runtime plugins` should list `plugin_env`.

### Design constraints (intentional)

This plugin mechanism is kept minimal on purpose:

- No dynamic loading from arbitrary file paths in production mode
- No remote code fetching
- Deterministic ordering (sorted by plugin name)

If you need more sophisticated plugin isolation (version pinning, sandboxing),
it’s better to run processors in a separate service/process boundary.

