from __future__ import annotations

"""Curated configuration recipes.

This module contains copy/paste friendly, runnable pipeline configs expressed as
YAML strings. The intent is to provide *realistic* starting points for:
- local demos
- onboarding and tutorials
- regression tests that need representative configs

Recipes are intentionally self-contained: they inline processors and schema.
"""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Recipe:
    name: str
    summary: str
    yaml_text: str


def built_in_recipes() -> list[Recipe]:
    recipes: list[Recipe] = []

    recipes.append(
        Recipe(
            name="basic-cleanup",
            summary="Normalize keys, require fields, redact secrets, compute derived fields.",
            yaml_text="""
env: {}
strict: true

processors:
  - op: normalize_payload_keys
    name: normalize_payload_keys
    priority: 10
    params:
      lower: true
      strip: true

  - op: require_keys
    name: require_keys
    priority: 20
    params:
      keys: [user_id, event_type]

  - op: redact_paths
    name: redact_paths
    priority: 30
    params:
      paths: [auth.token, credentials.password]
      replacement: "***"

  - op: enrich_expressions
    name: enrich_expressions
    priority: 40
    params:
      mapping:
        derived.is_signup: "event_type == 'signup'"
        derived.user_key: "coalesce(user_id, '')"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="schema-validate",
            summary="Validate payload using schema DSL.",
            yaml_text="""
env: {}
strict: true

processors:
  - op: schema_validate_dsl
    name: schema_validate_dsl
    priority: 10
    params:
      schema:
        type: object
        allow_extra: false
        fields:
          - name: user
            required: true
            schema:
              type: object
              allow_extra: true
              fields:
                - name: id
                  required: true
                  schema: {type: int, min_value: 1}
          - name: items
            required: false
            schema:
              type: array
              items:
                type: object
                allow_extra: true
                fields:
                  - name: sku
                    required: true
                    schema: {type: string, min_len: 1}
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="paths-transform",
            summary="Rename/drop/select nested paths and cast fields.",
            yaml_text="""
env: {}
strict: true

processors:
  - op: rename_paths
    name: rename_paths
    priority: 10
    params:
      mapping:
        user.id: user.user_id
        user.email: user.contact.email

  - op: drop_paths
    name: drop_paths
    priority: 20
    params:
      paths: [debug, raw]

  - op: cast_fields
    name: cast_fields
    priority: 30
    params:
      mapping:
        user.user_id: int
        user.contact.email: str

  - op: select_paths
    name: select_paths
    priority: 40
    params:
      paths: [user.user_id, user.contact.email]
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="text-and-numeric",
            summary="Normalize strings and scale numeric fields.",
            yaml_text="""
env: {}
strict: true

processors:
  - op: regex_replace
    name: regex_replace
    priority: 10
    params:
      path: message
      pattern: "\\\\s+"
      repl: " "

  - op: apply_expression
    name: apply_expression
    priority: 20
    params:
      path: score_scaled
      expr: "float(score) * 100"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="run-history-demo",
            summary="Example showing how you might store run history (client-side).",
            yaml_text="""
env:
  run_history:
    sqlite_path: ".cache/runs.sqlite"
    jsonl_path: ".cache/runs.jsonl"
strict: false

processors:
  - op: add_uuid
    name: add_uuid
    priority: 10
    params:
      path: meta.run_id

  - op: add_timestamp_ms
    name: add_timestamp_ms
    priority: 20
    params:
      path: meta.created_ms
""".lstrip(),
        )
    )

    # A few more practical templates (kept verbose by design).
    recipes.append(
        Recipe(
            name="batch-clean-tags",
            summary="Cleanup a list-valued tags field (compact, normalize, unique).",
            yaml_text="""
env: {}
strict: true

processors:
  - op: apply_expression
    name: apply_expression
    priority: 10
    params:
      path: tags
      expr: "tags"

  - op: apply_expression
    name: apply_expression
    priority: 20
    params:
      path: tags_count
      expr: "len(tags)"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="dag-basic",
            summary="A DAG recipe showing a few builtin ops.",
            yaml_text="""
dag:
  nodes:
    - id: n1
      op: const
      args:
        value: {a: 1, b: 2}
    - id: n2
      op: merge
      deps: [n1]
      args:
        overrides: {b: 3, c: 4}
    - id: n3
      op: select
      deps: [n2]
      args:
        paths: [b, c]
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="api-run-request",
            summary="Example body for POST /run on the local API server.",
            yaml_text="""
# This is a JSON object encoded as YAML for readability.
config_yaml: |
  env: {}
  strict: true
  processors:
    - op: normalize_payload_keys
      name: normalize_payload_keys
      priority: 10
      params: {lower: true, strip: true}
    - op: enrich_expressions
      name: enrich_expressions
      priority: 20
      params:
        mapping:
          derived.hello: "coalesce(name, 'world')"
payload:
  Name: "Alice"
overrides:
  - "strict=false"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="validate-request",
            summary="Example body for POST /validate using schema DSL.",
            yaml_text="""
schema_yaml: |
  type: object
  allow_extra: false
  fields:
    - name: x
      required: true
      schema: {type: int, min_value: 0}
payload:
  x: 3
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="prometheus-metrics-demo",
            summary="Notes for scraping /metrics from serve-metrics.",
            yaml_text="""
steps:
  - "Start server: pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000"
  - "Health: curl http://127.0.0.1:8000/healthz"
  - "Metrics: curl http://127.0.0.1:8000/metrics"
expected:
  - "Text format suitable for Prometheus scrape configs"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="jsonops-patch",
            summary="Patch operations example (library-level).",
            yaml_text="""
ops:
  - {op: set, path: "user.id", value: 123}
  - {op: set, path: "user.role", value: "admin"}
  - {op: rename, path: "user.role", dst: "user.roles.0"}
  - {op: delete, path: "debug"}
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="reporting-runbook",
            summary="A small runbook for common CLI flows.",
            yaml_text="""
flows:
  dump_config:
    cmd: "pipeline-runtime dump-config --config examples/config/basic.yml"
  validate_config:
    cmd: "pipeline-runtime validate --config examples/config/basic.yml"
  run_once:
    cmd: "pipeline-runtime run --config examples/config/basic.yml --payload '{\"hello\":\"world\"}'"
  run_batch:
    cmd: "pipeline-runtime run-batch --config examples/config/basic.yml --input examples/payloads/basic.jsonl --output /tmp/out.jsonl"
  validate_payload:
    cmd: "pipeline-runtime validate-payload --schema examples/schema/basic.yml --payload '{\"x\":1}'"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="pipeline-spec-template",
            summary="A verbose template for writing pipeline specs.",
            yaml_text="""
# Minimal required keys:
env: {}
strict: true

# Optional application-level settings (examples):
app:
  name: "example-app"
  version: "0.0.0"

# Processor chain:
processors:
  - op: require_keys
    name: require_keys
    priority: 10
    params:
      keys: [user_id, event_type]

  - op: normalize_payload_keys
    name: normalize_payload_keys
    priority: 20
    params:
      lower: true
      strip: true

  - op: rename_paths
    name: rename_paths
    priority: 30
    params:
      mapping:
        user.id: user.user_id
        user.email: user.contact.email

  - op: cast_fields
    name: cast_fields
    priority: 40
    params:
      mapping:
        user.user_id: int

  - op: redact_paths
    name: redact_paths
    priority: 50
    params:
      paths: [auth.token]
      replacement: "***"

  - op: enrich_expressions
    name: enrich_expressions
    priority: 60
    params:
      mapping:
        derived.is_error: "event_type == 'error'"
        derived.user_key: "coalesce(user.user_id, '')"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="schema-dsl-cheatsheet",
            summary="A larger schema DSL example covering primitives, arrays, and objects.",
            yaml_text="""
type: object
allow_extra: false
fields:
  - name: id
    required: true
    schema: {type: string, min_len: 3, max_len: 64}
  - name: created_ms
    required: true
    schema: {type: int, min_value: 0}
  - name: active
    required: false
    schema: {type: bool}
  - name: tags
    required: false
    schema:
      type: array
      items: {type: string, min_len: 1}
  - name: user
    required: true
    schema:
      type: object
      allow_extra: true
      fields:
        - name: id
          required: true
          schema: {type: int, min_value: 1}
        - name: email
          required: false
          schema: {type: string, pattern: "^[^@]+@[^@]+\\\\.[^@]+$"}
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="batch-runner-config",
            summary="Example inputs/outputs for BatchRunner usage.",
            yaml_text="""
input_jsonl_example:
  - {user_id: 1, event_type: "click"}
  - {user_id: 2, event_type: "signup"}

output_jsonl_example:
  - {user_id: 1, event_type: "click", derived: {is_signup: false}}
  - {user_id: 2, event_type: "signup", derived: {is_signup: true}}

notes:
  - "The CLI run-batch streams JSONL and writes JSONL."
  - "The library BatchRunner exposes similar logic for embedding."
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="history-runbook",
            summary="Example commands to inspect run history locally.",
            yaml_text="""
sqlite_history:
  count: "pipeline-runtime history count --sqlite .cache/runs.sqlite"
  list: "pipeline-runtime history list --sqlite .cache/runs.sqlite --limit 20 --pretty"
  get:  "pipeline-runtime history get --sqlite .cache/runs.sqlite --run-id <id> --pretty"

jsonl_log:
  tail: "pipeline-runtime history tail-jsonl --jsonl .cache/runs.jsonl --n 10 --pretty"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="jsonops-flatten-example",
            summary="Flatten/unflatten example data (library-level).",
            yaml_text="""
input:
  user:
    id: 7
    attrs:
      region: "us"
  items:
    - {sku: "a", qty: 1}
    - {sku: "b", qty: 2}
flattened:
  user.id: 7
  user.attrs.region: "us"
  items.0.sku: "a"
  items.0.qty: 1
  items.1.sku: "b"
  items.1.qty: 2
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="end-to-end-demo",
            summary="An end-to-end demo config combining validation + transforms.",
            yaml_text="""
env: {}
strict: true

processors:
  - op: schema_validate_dsl
    name: schema_validate_dsl
    priority: 10
    params:
      schema:
        type: object
        allow_extra: true
        fields:
          - name: user_id
            required: true
            schema: {type: int, min_value: 1}
          - name: email
            required: false
            schema: {type: string}
          - name: tags
            required: false
            schema:
              type: array
              items: {type: string}

  - op: enrich_expressions
    name: enrich_expressions
    priority: 20
    params:
      mapping:
        derived.user_id_str: "str(user_id)"
        derived.has_email: "email != ''"

  - op: redact_paths
    name: redact_paths
    priority: 30
    params:
      paths: [auth.token]
      replacement: "***"

  - op: add_uuid
    name: add_uuid
    priority: 40
    params:
      path: meta.run_id

  - op: add_timestamp_ms
    name: add_timestamp_ms
    priority: 50
    params:
      path: meta.created_ms
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="config-layering-example",
            summary="Illustrates how includes + overrides can layer configuration.",
            yaml_text="""
base_config: |
  env: {region: us}
  strict: false
  processors:
    - op: require_keys
      name: require_keys
      priority: 10
      params: {keys: [user_id]}

override_config: |
  strict: true
  env: {region: eu}
  processors:
    - op: enrich_expressions
      name: enrich_expressions
      priority: 20
      params:
        mapping:
          derived.region: "region"

cli_override_examples:
  - "strict=false"
  - "env.region=apac"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="security-redaction-playbook",
            summary="Suggested redaction paths for common payloads.",
            yaml_text="""
paths:
  - auth.token
  - auth.refresh_token
  - credentials.password
  - credentials.secret
  - headers.authorization
  - headers.cookie
replacement: "***"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="processor-ordering-guide",
            summary="Notes on choosing processor priorities.",
            yaml_text="""
rules:
  - "Use low numbers (10..50) for normalization and validation."
  - "Use medium numbers (100..200) for core transforms."
  - "Use high numbers (900+) for debug/telemetry additions."
example:
  processors:
    - {op: normalize_payload_keys, priority: 10, params: {lower: true, strip: true}}
    - {op: schema_validate_dsl, priority: 20, params: {schema: {type: object, allow_extra: true, fields: []}}}
    - {op: enrich_expressions, priority: 100, params: {mapping: {derived.x: \"1+1\"}}}
    - {op: add_uuid, priority: 900, params: {path: meta.run_id}}
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="processor-reference-yaml",
            summary="A verbose YAML reference of many built-in processors (copy/paste snippets).",
            yaml_text="""
# This file is intentionally verbose: it is meant as a quick reference.
# Each section shows a processor entry that can be pasted under `processors:`.

reference:
  require_keys:
    - op: require_keys
      name: require_keys
      priority: 10
      params:
        keys: [user_id, event_type]
        strict: true

  keep_keys:
    - op: keep_keys
      name: keep_keys
      priority: 20
      params:
        keys: [user, event]

  drop_keys:
    - op: drop_keys
      name: drop_keys
      priority: 30
      params:
        keys: [debug, raw]

  select_paths:
    - op: select_paths
      name: select_paths
      priority: 40
      params:
        paths: [user.id, user.email]
        strict: false

  drop_paths:
    - op: drop_paths
      name: drop_paths
      priority: 50
      params:
        paths: [debug]

  rename_paths:
    - op: rename_paths
      name: rename_paths
      priority: 60
      params:
        mapping:
          user.id: user.user_id
          user.email: user.contact.email

  normalize_payload_keys:
    - op: normalize_payload_keys
      name: normalize_payload_keys
      priority: 70
      params:
        lower: true
        strip: true

  cast_fields:
    - op: cast_fields
      name: cast_fields
      priority: 80
      params:
        mapping:
          user.user_id: int
          user.age: int
          purchase.amount: float
        strict: false

  redact_paths:
    - op: redact_paths
      name: redact_paths
      priority: 90
      params:
        paths:
          - auth.token
          - credentials.password
        replacement: "***"

  enrich_expressions:
    - op: enrich_expressions
      name: enrich_expressions
      priority: 100
      params:
        mapping:
          derived.is_admin: "role == 'admin'"
          derived.key: "coalesce(user_id, '')"
          derived.when: "now_ms()"

  schema_validate_dsl:
    - op: schema_validate_dsl
      name: schema_validate_dsl
      priority: 110
      params:
        schema:
          type: object
          allow_extra: true
          fields:
            - name: user_id
              required: true
              schema: {type: int, min_value: 1}

  default_paths:
    - op: default_paths
      name: default_paths
      priority: 120
      params:
        defaults:
          meta.source: "unknown"
          meta.region: "us"

  require_paths:
    - op: require_paths
      name: require_paths
      priority: 130
      params:
        paths: [meta.source, meta.region]
        strict: true

  delete_if_present:
    - op: delete_if_present
      name: delete_if_present
      priority: 140
      params:
        paths: [debug, raw]

  regex_replace:
    - op: regex_replace
      name: regex_replace
      priority: 150
      params:
        path: message
        pattern: "\\\\s+"
        repl: " "
        flags: 0
        strict: false

  split_field:
    - op: split_field
      name: split_field
      priority: 160
      params:
        path: tags_csv
        sep: ","
        out: tags
        strip: true
        strict: false

  join_field:
    - op: join_field
      name: join_field
      priority: 170
      params:
        path: tags
        sep: ","
        out: tags_csv
        strict: false

  stable_hash_fields:
    - op: stable_hash_fields
      name: stable_hash_fields
      priority: 180
      params:
        paths: [user.user_id, event_type, meta.created_ms]
        out: meta.hash
        algorithm: sha256
        strict: false

  add_uuid:
    - op: add_uuid
      name: add_uuid
      priority: 190
      params:
        path: meta.run_id

  add_timestamp_ms:
    - op: add_timestamp_ms
      name: add_timestamp_ms
      priority: 200
      params:
        path: meta.created_ms

  apply_expression:
    - op: apply_expression
      name: apply_expression
      priority: 210
      params:
        path: derived.score_scaled
        expr: "float(score) * 100"
        strict: false

notes:
  - "Not every library processor is representable as a spec op. Built-ins are."
  - "Use `pipeline-runtime catalog` to get structured metadata."
  - "Use `pipeline-runtime validate` to validate configs."
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="expression-stdlib-reference",
            summary="Examples of expression language + stdlib functions.",
            yaml_text="""
stdlib:
  conversions:
    - expr: "int('42')"
      result: 42
    - expr: "float('1.5')"
      result: 1.5
    - expr: "bool('true')"
      result: true
    - expr: "str(123)"
      result: "123"

  strings:
    - expr: "lower('Hello')"
      result: "hello"
    - expr: "upper('Hello')"
      result: "HELLO"
    - expr: "strip('  x  ')"
      result: "x"
    - expr: "replace('a-b-c', '-', '_')"
      result: "a_b_c"
    - expr: "startswith('abc', 'a')"
      result: true
    - expr: "endswith('abc', 'c')"
      result: true

  containers:
    - expr: "len(tags)"
      note: "tags must be a list in the evaluation env"
    - expr: "contains('abc', 'b')"
      result: true
    - expr: "contains(tags, 'x')"
      note: "works for list membership checks"
    - expr: "get(obj, 'key', 'default')"
      note: "safe dict get"

  control:
    - expr: "coalesce('', null, 'x')"
      note: "skips empty string and null"

  time_and_ids:
    - expr: "now_ms()"
      note: "current unix ms"
    - expr: "uuid4()"
      note: "uuid4 hex"

  json:
    - expr: "json_dumps(obj)"
      note: "canonical JSON (sorted keys)"
    - expr: "json_loads('{\"x\":1}')"
      note: "parse JSON string"

env_examples:
  - name: "Simple payload env"
    env:
      user_id: 7
      role: "admin"
      tags: ["a", "b"]
      obj: {key: "value"}

processor_usage_example:
  - op: enrich_expressions
    name: enrich_expressions
    priority: 10
    params:
      mapping:
        derived.user_key: "str(user_id)"
        derived.is_admin: "role == 'admin'"
        derived.tags_len: "len(tags)"
        derived.safe: "coalesce('', null, 'fallback')"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="troubleshooting-playbook",
            summary="Common troubleshooting steps for configs, CLI, and runtime.",
            yaml_text="""
troubleshooting:
  config_errors:
    - symptom: "validate reports error"
      steps:
        - "Run: pipeline-runtime validate --config <file>"
        - "Check YAML indentation and mapping/list structure"
        - "If using includes, ensure relative paths resolve"

  pipeline_spec_errors:
    - symptom: "unknown processor or wrong params"
      steps:
        - "Run: pipeline-runtime catalog --pretty"
        - "Compare your `processors:` entries to catalog metadata"
        - "Use validate-payload with a schema to narrow input issues"

  payload_validation:
    - symptom: "schema validation fails"
      steps:
        - "Start by validating a minimal payload"
        - "Add fields incrementally to find the failing branch"
        - "Use allow_extra: true for exploratory phases"

  batch_processing:
    - symptom: "run-batch stops early or outputs fewer rows"
      steps:
        - "Confirm input JSONL has one JSON object per line"
        - "Use smaller flush sizes if the output file isn't updated"
        - "Print a report: pipeline-runtime run-batch --report ..."

  metrics:
    - symptom: "metrics endpoint not reachable"
      steps:
        - "Check port in logs"
        - "Try: curl http://127.0.0.1:<port>/healthz"
        - "Then: curl http://127.0.0.1:<port>/metrics"

  api_server:
    - symptom: "serve-api returns 500"
      steps:
        - "Try GET /healthz to confirm server is running"
        - "Validate your request JSON shape (RunRequest/ValidateRequest)"
        - "Confirm config_yaml is valid YAML and contains processors list"

  determinism:
    - symptom: "outputs differ between runs"
      checks:
        - "Avoid non-deterministic processors unless desired"
        - "UUID/timestamp processors intentionally vary"
        - "Sort keys when comparing JSON"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="cookbook-snippets",
            summary="Copy/paste snippets for common transforms.",
            yaml_text="""
snippets:
  drop_debug_fields:
    processors:
      - op: drop_paths
        name: drop_paths
        priority: 10
        params: {paths: [debug, raw]}

  rename_and_project:
    processors:
      - op: rename_paths
        name: rename_paths
        priority: 10
        params:
          mapping:
            user.id: user.user_id
            user.email: user.contact.email
      - op: select_paths
        name: select_paths
        priority: 20
        params:
          paths:
            - user.user_id
            - user.contact.email

  compute_flags:
    processors:
      - op: enrich_expressions
        name: enrich_expressions
        priority: 10
        params:
          mapping:
            derived.is_prod: "env == 'prod'"
            derived.is_mobile: "device == 'mobile'"

  validate_then_enrich:
    processors:
      - op: schema_validate_dsl
        name: schema_validate_dsl
        priority: 10
        params:
          schema:
            type: object
            allow_extra: true
            fields:
              - name: user_id
                required: true
                schema: {type: int, min_value: 1}
      - op: enrich_expressions
        name: enrich_expressions
        priority: 20
        params:
          mapping:
            derived.user_id_str: "str(user_id)"
            derived.created_ms: "now_ms()"

  redact_common:
    processors:
      - op: redact_paths
        name: redact_paths
        priority: 10
        params:
          paths:
            - auth.token
            - headers.authorization
            - credentials.password
          replacement: "***"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="cli-cheatsheet",
            summary="A longer CLI cheatsheet (commands + notes).",
            yaml_text="""
cli:
  config:
    validate:
      cmd: "pipeline-runtime validate --config path/to/config.yml"
      notes:
        - "Validates YAML shape and config schema"
    dump:
      cmd: "pipeline-runtime dump-config --config path/to/config.yml --format yaml"
      notes:
        - "Shows merged config after includes + overrides + env"

  running:
    single_payload:
      cmd: "pipeline-runtime run --config path/to/config.yml --payload '{\"k\":\"v\"}' --pretty"
      notes:
        - "Runs pipeline on one JSON object"
        - "Use --report for stats/warnings"
    with_overrides:
      cmd: "pipeline-runtime run --config path/to/config.yml --payload '{\"k\":\"v\"}' --set strict=false --set env.region=eu"
      notes:
        - "Overrides support dotted keys"

  payload_validation:
    validate_payload:
      cmd: "pipeline-runtime validate-payload --schema path/to/schema.yml --payload '{\"x\":1}'"
      notes:
        - "Uses schema DSL"
    validate_jsonl:
      cmd: "pipeline-runtime validate-jsonl --schema path/to/schema.yml --input path/to/in.jsonl --limit 1000"
      notes:
        - "Reports ok/rows/errors"

  batch:
    run_batch:
      cmd: "pipeline-runtime run-batch --config path/to/config.yml --input in.jsonl --output out.jsonl --report"
      notes:
        - "Streams JSONL; flushes periodically"

  history:
    sqlite_count:
      cmd: "pipeline-runtime history count --sqlite .cache/runs.sqlite"
    sqlite_list:
      cmd: "pipeline-runtime history list --sqlite .cache/runs.sqlite --limit 20 --pretty"
    sqlite_get:
      cmd: "pipeline-runtime history get --sqlite .cache/runs.sqlite --run-id <id> --pretty"
    jsonl_tail:
      cmd: "pipeline-runtime history tail-jsonl --jsonl .cache/runs.jsonl --n 10 --pretty"

  docs_and_tooling:
    catalog:
      cmd: "pipeline-runtime catalog --pretty"
      notes:
        - "Processor catalog metadata"
    dag_catalog:
      cmd: "pipeline-runtime dag catalog --pretty"
      notes:
        - "DAG operation catalog metadata"
    recipes:
      cmd: "pipeline-runtime recipes"
      notes:
        - "Lists built-in YAML recipes"
    recipes_print:
      cmd: "pipeline-runtime recipes --name basic-cleanup"
      notes:
        - "Prints recipe YAML"

  servers:
    metrics:
      cmd: "pipeline-runtime serve-metrics --host 127.0.0.1 --port 8000"
      notes:
        - "GET /healthz"
        - "GET /metrics"
    api:
      cmd: "pipeline-runtime serve-api --host 127.0.0.1 --port 8080"
      notes:
        - "GET /healthz"
        - "POST /run"
        - "POST /validate"
        - "GET /processors/catalog"
        - "GET /config/schema"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="api-examples",
            summary="Example requests for the local API server.",
            yaml_text="""
api:
  base_url: "http://127.0.0.1:8080"
  endpoints:
    healthz:
      method: GET
      path: /healthz
      response: {ok: true}

    config_schema:
      method: GET
      path: /config/schema
      notes:
        - "Returns JSON schema-like document for AppConfig"

    processor_catalog:
      method: GET
      path: /processors/catalog
      notes:
        - "Returns list of processors with params"

    validate:
      method: POST
      path: /validate
      request_yaml: |
        schema_yaml: |
          type: object
          allow_extra: false
          fields:
            - name: x
              required: true
              schema: {type: int, min_value: 0}
        payload:
          x: 1
      response_yaml: |
        ok: true
        normalized: {x: 1}

    run:
      method: POST
      path: /run
      request_yaml: |
        config_yaml: |
          env: {}
          strict: true
          processors:
            - op: normalize_payload_keys
              name: normalize_payload_keys
              priority: 10
              params: {lower: true, strip: true}
            - op: enrich_expressions
              name: enrich_expressions
              priority: 20
              params:
                mapping:
                  derived.hello: "coalesce(Name, 'world')"
        payload:
          Name: "Alice"
        overrides: []
      response_yaml: |
        output:
          name: "Alice"
          derived:
            hello: "Alice"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="versioning-notes",
            summary="A small versioning/release checklist.",
            yaml_text="""
release:
  checklist:
    - "Update CHANGELOG.md"
    - "Run tests: python -m pytest -q"
    - "Run lint/typecheck if enabled in CI"
    - "Tag a release: git tag vX.Y.Z && git push --tags"

semantic_versioning:
  major:
    - "Breaking changes to public APIs"
  minor:
    - "New features, backwards compatible"
  patch:
    - "Bug fixes only"

ci:
  expected_workflows:
    - "pytest (ci.yml)"
    - "ruff lint (lint.yml)"
    - "mypy (typecheck.yml)"
    - "pip-audit (security.yml)"
    - "codeql (codeql.yml)"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="contributing-checklist",
            summary="A lightweight contributor checklist (source hygiene).",
            yaml_text="""
contributing:
  before_opening_pr:
    - "Run tests: python -m pytest -q"
    - "Update or add tests for new behavior"
    - "Keep public APIs stable when possible"
    - "Prefer small, reviewable changes"

commit_hygiene:
  - "Write meaningful commit messages"
  - "Avoid committing secrets (.env, tokens)"
  - "Ensure commit trailers do not include automated co-authors"

style:
  - "Keep modules dependency-free unless strongly justified"
  - "Prefer deterministic behavior"
  - "Raise ValidationError with issues for user-facing input problems"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="dev-tools-notes",
            summary="Notes for local lint/typecheck loops.",
            yaml_text="""
dev:
  python:
    - "Use a virtualenv to isolate dependencies"
  lint:
    - "ruff check ."
    - "ruff format ."
  typecheck:
    - "mypy src/config_pipeline_toolkit"
  tests:
    - "python -m pytest -q"

ci_debugging:
  - "Re-run the exact command from the workflow logs"
  - "Confirm Python version matches CI (see workflows)"
  - "Use verbose flags when needed"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="design-notes",
            summary="Concise design notes for key modules (quick reference).",
            yaml_text="""
design:
  goals:
    - "local-first"
    - "deterministic transforms"
    - "dependency-free core"

  modules:
    config_sources:
      - "load YAML config"
      - "apply includes"
      - "apply env + CLI overrides"
    pipeline_spec:
      - "config-driven processor list"
      - "build Registry from spec"
    processors:
      - "v2 processors accept (payload, ctx)"
      - "legacy processors are still supported via registry adapter"
    storage:
      - "SQLite run history for querying"
      - "JSONL runlog for append-only streaming"
    observability:
      - "metrics counters + prometheus text format"
      - "local /metrics server for scraping"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="glossary-mini",
            summary="Mini glossary for quick scanning.",
            yaml_text="""
glossary:
  cloc: "Count Lines of Code (excludes blank/comment lines)"
  jsonl: "JSON Lines: one JSON object per line"
  schema_dsl: "Lightweight schema language used for payload validation"
  processor: "A payload transform function (v2 signature: payload, ctx -> payload)"
  registry: "Holds ordered processors and runs them"
  pipeline_spec: "YAML format that defines config + processor list"
  dag: "Directed acyclic graph execution engine"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="notes",
            summary="Miscellaneous notes.",
            yaml_text="""
notes:
  - "This file is a library module, but recipes are primarily for humans."
  - "Recipes are safe to vendor into internal docs or runbooks."
  - "Use `recipes --name <recipe>` to print any snippet."
  - "Prefer validating configs and payloads early in your pipeline."
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="quickstart",
            summary="Quickstart reminder (minimal steps).",
            yaml_text="""
quickstart:
  - "Install: pip install -e .[dev]"
  - "Test: python -m pytest -q"
  - "Run: pipeline-runtime run --config examples/config/basic.yml --payload '{\"hello\":\"world\"}'"
  - "Catalog: pipeline-runtime catalog --pretty"
  - "Recipes: pipeline-runtime recipes"
  - "DAG: pipeline-runtime dag plan --spec examples/dag/basic.yml"
  - "Validate JSONL: pipeline-runtime validate-jsonl --schema <schema.yml> --input <in.jsonl>"
  - "Serve metrics: pipeline-runtime serve-metrics --port 8000"
  - "Serve API: pipeline-runtime serve-api --port 8080"
  - "History (sqlite): pipeline-runtime history count --sqlite .cache/runs.sqlite"
  - "History (jsonl): pipeline-runtime history tail-jsonl --jsonl .cache/runs.jsonl --n 5"
  - "Validate config schema: pipeline-runtime schema --pretty"
  - "Print DAG catalog: pipeline-runtime dag catalog --pretty"
""".lstrip(),
        )
    )

    recipes.append(
        Recipe(
            name="maintenance",
            summary="Maintenance reminders for keeping the project healthy.",
            yaml_text="""
maintenance:
  weekly:
    - "Review dependency updates"
    - "Check CI workflows are green"
    - "Scan for flaky tests"
    - "Run a smoke test of CLI commands"
    - "Spot-check catalog output for regressions"
    - "Recompute src CLOC if required by downstream checks"
    - "Review open issues for regressions"
    - "Validate example configs still parse"
    - "Run validate-payload on a known fixture"
    - "Check that history commands work on local cache"
    - "Ensure API server still starts cleanly"
    - "Spot-check dag catalog output"
    - "Confirm no secrets in repository"
    - "Ensure README examples remain accurate"
    - "Re-run lint locally if configured"
    - "Review changelog notes for clarity"
    - "Check local API endpoints quickly"
    - "Validate processor-reference recipe formatting"
    - "Verify JSONL reader/writer behavior with sample data"
    - "Ensure history sqlite file migrations are not needed"
    - "Confirm processor catalog includes recent additions"
    - "Re-run `recipes` CLI to ensure names list is stable"
    - "Double-check git status is clean before release"
  before_release:
    - "Update docs and changelog"
    - "Run full test suite"
    - "Cut a tag"
    - "Verify example configs still run"
    - "Run pip-audit locally if possible"
  after_release:
    - "Verify artifacts (if publishing)"
    - "Announce changes to users"
    - "Open follow-up issues for known gaps"
    - "Monitor incoming bug reports"
    - "Backfill documentation gaps found by users"
    - "Add regression tests for reported bugs"
""".lstrip(),
        )
    )

    return recipes


def recipe_names() -> list[str]:
    return sorted([r.name for r in built_in_recipes()])


def get_recipe(name: str) -> Recipe:
    n = str(name)
    for r in built_in_recipes():
        if r.name == n:
            return r
    raise KeyError(n)


def render_recipe(name: str) -> str:
    return get_recipe(name).yaml_text

