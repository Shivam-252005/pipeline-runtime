from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .pipeline import Pipeline, parse_json
from .registry import Registry
from .config import load_config
from .config_schema import app_config_json_schema, app_config_to_dict
from .config_sources import load_from_path, overrides_from_kv
from .reporting import to_json, to_text
from .dag import DagRunner, build_dag
from .dag.serde import load_spec_json, load_spec_yaml
from .dag.graph import topo_sort
from .dag.catalog import dag_catalog_as_dict
from .serialization import dumps_json, dumps_yaml
from .storage.jsonl import JsonlReader, JsonlWriter
from .storage.history_query import HistoryQuery, RunHistoryQuery
from .storage.runlog import JsonlRunHistory
from .processors.base import ProcessorContext
from .processors import builtins as pb
from .metrics import Metrics
from .server import MetricsHTTPServer, ServerConfig
from .pipeline_spec import build_registry_from_spec, load_pipeline_spec
from .payload_validation import load_payload_schema, validate_jsonl_file, validate_payload_json
from .catalog import catalog_as_json_schema
from .api_server import ApiServer, ApiServerConfig
from .recipes import get_recipe, recipe_names
from .integrations.security_logs import JsonlSink, SplunkHecJsonlSink, normalize_syslog_event, parse_rfc3164, to_ecs


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pipeline-runtime")
    sub = p.add_subparsers(dest="cmd", required=False)

    # run (default)
    run = sub.add_parser("run", help="Run the pipeline on a JSON payload")
    run.add_argument("--config", type=Path, required=True, help="Path to YAML config")
    run.add_argument("--payload", type=str, required=True, help="JSON object payload")
    run.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    run.add_argument("--report", action="store_true", help="Print a run report (stats + warnings)")
    run.add_argument("--set", dest="overrides", action="append", default=[], help="Override config key=value (dotted keys)")
    # lightweight built-in processor flags (composable)
    run.add_argument("--require-key", action="append", default=[], help="Require a key in payload (repeatable)")
    run.add_argument("--drop-path", action="append", default=[], help="Drop a dotted path (repeatable)")
    run.add_argument("--rename-path", action="append", default=[], help="Rename path src=dst (repeatable)")
    run.add_argument("--redact-path", action="append", default=[], help="Redact a dotted path (repeatable)")
    run.add_argument("--cast", action="append", default=[], help="Cast a field path=type (repeatable)")
    run.add_argument("--enrich", action="append", default=[], help="Compute field path=expr (repeatable)")

    plugins = sub.add_parser("plugins", help="List discovered plugin names")
    plugins.add_argument("--group", type=str, default="pipeline_runtime.processors")

    validate = sub.add_parser("validate", help="Validate a YAML config file")
    validate.add_argument("--config", type=Path, required=True, help="Path to YAML config")
    validate.add_argument("--set", dest="overrides", action="append", default=[], help="Override config key=value (dotted keys)")

    dump_cfg = sub.add_parser("dump-config", help="Print the merged config (after includes + overrides + env)")
    dump_cfg.add_argument("--config", type=Path, required=True, help="Path to YAML config")
    dump_cfg.add_argument("--set", dest="overrides", action="append", default=[], help="Override config key=value (dotted keys)")
    dump_cfg.add_argument("--format", choices=["yaml", "json"], default="yaml")
    dump_cfg.add_argument("--pretty", action="store_true", help="Pretty-print JSON output (json format only)")

    schema = sub.add_parser("schema", help="Print config schema")
    schema.add_argument("--format", choices=["json"], default="json")
    schema.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")

    batch = sub.add_parser("run-batch", help="Run pipeline on a JSONL file")
    batch.add_argument("--config", type=Path, required=True, help="Path to YAML config")
    batch.add_argument("--input", type=Path, required=True, help="Path to input JSONL (object per line)")
    batch.add_argument("--output", type=Path, required=True, help="Path to output JSONL")
    batch.add_argument("--set", dest="overrides", action="append", default=[], help="Override config key=value (dotted keys)")
    batch.add_argument("--report", action="store_true", help="Print aggregate batch stats to stderr")

    bench = sub.add_parser("bench", help="Micro-benchmark a pipeline run")
    bench.add_argument("--config", type=Path, required=True, help="Path to YAML config")
    bench.add_argument("--payload", type=str, required=True, help="JSON object payload")
    bench.add_argument("--iters", type=int, default=1000, help="Number of iterations")
    bench.add_argument("--set", dest="overrides", action="append", default=[], help="Override config key=value (dotted keys)")

    serve = sub.add_parser("serve-metrics", help="Serve /healthz and /metrics over HTTP")
    serve.add_argument("--host", type=str, default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)

    vp = sub.add_parser("validate-payload", help="Validate a JSON payload against a schema")
    vp.add_argument("--schema", type=Path, required=True, help="Path to payload schema YAML")
    vp.add_argument("--payload", type=str, required=True, help="Payload JSON (object)")

    vj = sub.add_parser("validate-jsonl", help="Validate a JSONL file (object per line) against a schema")
    vj.add_argument("--schema", type=Path, required=True, help="Path to payload schema YAML")
    vj.add_argument("--input", type=Path, required=True, help="Path to JSONL file")
    vj.add_argument("--limit", type=int, default=0, help="Max rows to validate (0 means all)")

    hist = sub.add_parser("history", help="Inspect local run history (sqlite/jsonl)")
    hist_sub = hist.add_subparsers(dest="hist_cmd", required=True)

    hist_count = hist_sub.add_parser("count", help="Count runs in SQLite history")
    hist_count.add_argument("--sqlite", type=Path, required=True, help="Path to history sqlite file")

    hist_get = hist_sub.add_parser("get", help="Get a run record by id from SQLite history")
    hist_get.add_argument("--sqlite", type=Path, required=True)
    hist_get.add_argument("--run-id", type=str, required=True)
    hist_get.add_argument("--pretty", action="store_true")

    hist_list = hist_sub.add_parser("list", help="List runs from SQLite history")
    hist_list.add_argument("--sqlite", type=Path, required=True)
    hist_list.add_argument("--limit", type=int, default=20)
    hist_list.add_argument("--oldest-first", action="store_true")
    hist_list.add_argument("--pretty", action="store_true")

    log_tail = hist_sub.add_parser("tail-jsonl", help="Tail JSONL run log")
    log_tail.add_argument("--jsonl", type=Path, required=True)
    log_tail.add_argument("--n", type=int, default=10)
    log_tail.add_argument("--pretty", action="store_true")

    cat = sub.add_parser("catalog", help="Print built-in processor catalog metadata")
    cat.add_argument("--pretty", action="store_true")

    api = sub.add_parser("serve-api", help="Serve a local HTTP API")
    api.add_argument("--host", type=str, default="127.0.0.1")
    api.add_argument("--port", type=int, default=8080)

    rec = sub.add_parser("recipes", help="List or print built-in config recipes")
    rec.add_argument("--name", type=str, default="", help="If set, print this recipe's YAML")

    sec = sub.add_parser("security", help="Security log pipeline utilities")
    sec_sub = sec.add_subparsers(dest="sec_cmd", required=True)

    syslog_parse = sec_sub.add_parser("parse-syslog", help="Parse RFC3164 syslog into JSON")
    syslog_parse.add_argument("--line", type=str, required=True, help="A single syslog line")
    syslog_parse.add_argument("--pretty", action="store_true")

    syslog_norm = sec_sub.add_parser("normalize-syslog", help="Normalize a syslog line to OCSF-like JSON")
    syslog_norm.add_argument("--line", type=str, required=True)
    syslog_norm.add_argument("--pretty", action="store_true")

    syslog_file = sec_sub.add_parser("normalize-syslog-file", help="Normalize syslog file -> JSONL")
    syslog_file.add_argument("--input", type=Path, required=True)
    syslog_file.add_argument("--output", type=Path, required=True)
    syslog_file.add_argument("--limit", type=int, default=0)
    syslog_file.add_argument("--format", choices=["normalized", "splunk-hec", "ecs"], default="normalized")
    syslog_file.add_argument("--strict", action="store_true", help="Fail if any line cannot be parsed/normalized")
    syslog_file.add_argument("--max-errors", type=int, default=0, help="Stop after N errors (0 means unlimited)")
    syslog_file.add_argument("--error-output", type=Path, default=None, help="If set, write bad lines to this file")
    syslog_file.add_argument("--hec-host", type=str, default="localhost")
    syslog_file.add_argument("--hec-source", type=str, default="pipeline-runtime")
    syslog_file.add_argument("--hec-sourcetype", type=str, default="pipeline_runtime:security")
    syslog_file.add_argument("--hec-index", type=str, default="")

    dag = sub.add_parser("dag", help="Work with DAG specs (YAML/JSON)")
    dag_sub = dag.add_subparsers(dest="dag_cmd", required=True)

    dag_validate = dag_sub.add_parser("validate", help="Validate a DAG spec file")
    dag_validate.add_argument("--spec", type=Path, required=True, help="Path to DAG spec (.yml/.yaml/.json)")

    dag_run = dag_sub.add_parser("run", help="Run a DAG spec file")
    dag_run.add_argument("--spec", type=Path, required=True, help="Path to DAG spec (.yml/.yaml/.json)")
    dag_run.add_argument("--initial", type=str, default="{}", help="Initial JSON object payload")
    dag_run.add_argument("--node", type=str, default="", help="If set, output only this node's output")
    dag_run.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")

    dag_plan = dag_sub.add_parser("plan", help="Print DAG execution order (topo sort)")
    dag_plan.add_argument("--spec", type=Path, required=True, help="Path to DAG spec (.yml/.yaml/.json)")

    dag_cat = dag_sub.add_parser("catalog", help="Print built-in DAG operation catalog")
    dag_cat.add_argument("--pretty", action="store_true")

    return p


def main(argv: list[str] | None = None) -> int:
    # Backwards-compatible mode: if argv starts with flags, treat it as `run`.
    raw_argv = list(argv) if argv is not None else sys.argv[1:]
    if raw_argv and raw_argv[0].startswith("--"):
        raw_argv = ["run", *raw_argv]

    args = _build_parser().parse_args(raw_argv)

    if args.cmd in {None, "run"}:
        overrides = overrides_from_kv(list(getattr(args, "overrides", [])))
        # If config contains a `processors:` list, use the pipeline spec loader.
        try:
            spec = load_pipeline_spec(args.config, overrides=getattr(args, "overrides", []))
            cfg = spec.cfg
            registry = build_registry_from_spec(spec)
        except Exception:
            cfg = load_from_path(args.config, overrides=overrides) if overrides else load_config(yaml_text=args.config.read_text(encoding="utf-8"))
            registry = Registry()
        ctx = ProcessorContext(env=cfg.env, strict=cfg.strict)

        # wire built-in processors from flags (stable priority buckets)
        prio = 1000  # keep flag processors after spec processors by default
        if args.require_key:
            registry.register("require_keys", pb.require_keys(args.require_key), priority=prio)
            prio += 10
        if args.rename_path:
            mapping: dict[str, str] = {}
            for item in args.rename_path:
                if "=" not in item:
                    sys.stderr.write(f"error: --rename-path must be src=dst, got {item!r}\n")
                    return 2
                src, dst = item.split("=", 1)
                mapping[src] = dst
            registry.register("rename_paths", pb.rename_paths(mapping), priority=prio)
            prio += 10
        if args.drop_path:
            registry.register("drop_paths", pb.drop_paths(args.drop_path), priority=prio)
            prio += 10
        if args.redact_path:
            registry.register("redact_paths", pb.redact_paths(args.redact_path), priority=prio)
            prio += 10
        if args.cast:
            cm: dict[str, str] = {}
            for item in args.cast:
                if "=" not in item:
                    sys.stderr.write(f"error: --cast must be path=type, got {item!r}\n")
                    return 2
                path, typ = item.split("=", 1)
                cm[path] = typ
            registry.register("cast_fields", pb.cast_fields(cm), priority=prio)
            prio += 10
        if args.enrich:
            em: dict[str, str] = {}
            for item in args.enrich:
                if "=" not in item:
                    sys.stderr.write(f"error: --enrich must be path=expr, got {item!r}\n")
                    return 2
                path, expr = item.split("=", 1)
                em[path] = expr
            registry.register("enrich_expressions", pb.enrich_expressions(em), priority=prio)
            prio += 10

        pipeline = Pipeline(cfg, registry)
        payload = parse_json(args.payload)

        if args.report:
            report = pipeline.run_with_report(payload)
            sys.stdout.write(to_text(report))
            sys.stdout.write(to_json(report, pretty=args.pretty))
            return 0

        out: dict[str, Any] = pipeline.run(payload)
        if args.pretty:
            sys.stdout.write(json.dumps(out, sort_keys=True, indent=2) + "\n")
        else:
            sys.stdout.write(json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n")
        return 0

    if args.cmd == "validate":
        overrides = overrides_from_kv(list(getattr(args, "overrides", [])))
        _ = load_from_path(args.config, overrides=overrides) if overrides else load_config(yaml_text=args.config.read_text(encoding="utf-8"))
        sys.stdout.write("ok\n")
        return 0

    if args.cmd == "dump-config":
        overrides = overrides_from_kv(list(getattr(args, "overrides", [])))
        cfg = load_from_path(args.config, overrides=overrides) if overrides else load_config(yaml_text=args.config.read_text(encoding="utf-8"))
        obj = app_config_to_dict(cfg)
        if args.format == "json":
            sys.stdout.write(dumps_json(obj, pretty=bool(args.pretty)) + "\n")
        else:
            sys.stdout.write(dumps_yaml(obj))
        return 0

    if args.cmd == "schema":
        obj = app_config_json_schema()
        sys.stdout.write(dumps_json(obj, pretty=bool(args.pretty)) + "\n")
        return 0

    if args.cmd == "run-batch":
        overrides = overrides_from_kv(list(getattr(args, "overrides", [])))
        try:
            spec = load_pipeline_spec(args.config, overrides=getattr(args, "overrides", []))
            pipeline = Pipeline(spec.cfg, build_registry_from_spec(spec))
        except Exception:
            cfg = load_from_path(args.config, overrides=overrides) if overrides else load_config(yaml_text=args.config.read_text(encoding="utf-8"))
            pipeline = Pipeline(cfg, Registry())

        ran = 0
        rows_out: list[dict[str, Any]] = []
        for row in JsonlReader(args.input).iter_rows():
            ran += 1
            out = pipeline.run(dict(row))
            rows_out.append(out)
            if len(rows_out) >= 1000:
                JsonlWriter(args.output).append(rows_out)
                rows_out = []
        if rows_out:
            JsonlWriter(args.output).append(rows_out)
        if args.report:
            sys.stderr.write(f"rows_ran: {ran}\n")
        return 0

    if args.cmd == "bench":
        import time

        overrides = overrides_from_kv(list(getattr(args, "overrides", [])))
        try:
            spec = load_pipeline_spec(args.config, overrides=getattr(args, "overrides", []))
            pipeline = Pipeline(spec.cfg, build_registry_from_spec(spec))
        except Exception:
            cfg = load_from_path(args.config, overrides=overrides) if overrides else load_config(yaml_text=args.config.read_text(encoding="utf-8"))
            pipeline = Pipeline(cfg, Registry())
        payload = parse_json(args.payload)
        iters = int(args.iters)
        if iters <= 0:
            sys.stderr.write("error: --iters must be positive\n")
            return 2
        t0 = time.perf_counter()
        for _ in range(iters):
            pipeline.run(payload)
        t1 = time.perf_counter()
        per = (t1 - t0) / iters
        sys.stdout.write(json.dumps({"iters": iters, "seconds_total": (t1 - t0), "seconds_per_iter": per}, sort_keys=True) + "\n")
        return 0

    if args.cmd == "serve-metrics":
        # This server is intentionally minimal; it exposes counters only.
        m = Metrics()
        m.inc("server_start_total")
        srv = MetricsHTTPServer(cfg=ServerConfig(host=str(args.host), port=int(args.port)), metrics=m)
        sys.stderr.write(f"listening on http://{args.host}:{args.port}\n")
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            return 0

    if args.cmd == "validate-payload":
        try:
            schema = load_payload_schema(args.schema)
            _ = validate_payload_json(schema, args.payload)
        except Exception as e:
            sys.stderr.write(f"error: {e}\n")
            return 2
        sys.stdout.write("ok\n")
        return 0

    if args.cmd == "validate-jsonl":
        try:
            schema = load_payload_schema(args.schema)
            limit = int(args.limit)
            summary = validate_jsonl_file(schema, args.input, limit=(None if limit <= 0 else limit))
        except Exception as e:
            sys.stderr.write(f"error: {e}\n")
            return 2
        sys.stdout.write(json.dumps({"ok": summary.ok, "rows": summary.rows, "errors": summary.errors}, sort_keys=True) + "\n")
        return 0

    if args.cmd == "history":
        if args.hist_cmd == "count":
            h = RunHistoryQuery(args.sqlite)
            sys.stdout.write(str(h.count()) + "\n")
            return 0
        if args.hist_cmd == "get":
            h = RunHistoryQuery(args.sqlite)
            rec = h.get(str(args.run_id))
            if rec is None:
                sys.stderr.write("error: not found\n")
                return 2
            obj = {
                "run_id": rec.run_id,
                "created_ms": rec.created_ms,
                "payload_in": rec.payload_in,
                "payload_out": rec.payload_out,
                "meta": rec.meta,
            }
            sys.stdout.write(dumps_json(obj, pretty=bool(args.pretty)) + "\n")
            return 0
        if args.hist_cmd == "list":
            h = RunHistoryQuery(args.sqlite)
            q = HistoryQuery(limit=int(args.limit), newest_first=not bool(args.oldest_first))
            recs = h.list_runs(q)
            obj = [
                {
                    "run_id": r.run_id,
                    "created_ms": r.created_ms,
                    "meta": r.meta,
                }
                for r in recs
            ]
            sys.stdout.write(dumps_json(obj, pretty=bool(args.pretty)) + "\n")
            return 0
        if args.hist_cmd == "tail-jsonl":
            h = JsonlRunHistory(args.jsonl)
            recs = h.tail(int(args.n))
            obj = [
                {
                    "run_id": r.run_id,
                    "created_ms": r.created_ms,
                    "meta": r.meta,
                    "payload_in": r.payload_in,
                    "payload_out": r.payload_out,
                }
                for r in recs
            ]
            sys.stdout.write(dumps_json(obj, pretty=bool(args.pretty)) + "\n")
            return 0

    if args.cmd == "catalog":
        obj = catalog_as_json_schema()
        sys.stdout.write(dumps_json(obj, pretty=bool(args.pretty)) + "\n")
        return 0

    if args.cmd == "serve-api":
        srv = ApiServer(ApiServerConfig(host=str(args.host), port=int(args.port)))
        sys.stderr.write(f"listening on http://{args.host}:{args.port}\n")
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            return 0

    if args.cmd == "recipes":
        if args.name:
            try:
                sys.stdout.write(get_recipe(str(args.name)).yaml_text)
                if not get_recipe(str(args.name)).yaml_text.endswith("\n"):
                    sys.stdout.write("\n")
            except KeyError:
                sys.stderr.write("error: unknown recipe\n")
                return 2
            return 0
        for name in recipe_names():
            sys.stdout.write(name + "\n")
        return 0

    if args.cmd == "security":
        if args.sec_cmd == "parse-syslog":
            try:
                ev = parse_rfc3164(str(args.line))
            except Exception as e:
                sys.stderr.write(f"error: {e}\n")
                return 2
            sys.stdout.write(dumps_json(ev.to_dict(), pretty=bool(args.pretty)) + "\n")
            return 0
        if args.sec_cmd == "normalize-syslog":
            try:
                ev = parse_rfc3164(str(args.line))
                out = normalize_syslog_event(ev).to_dict()
            except Exception as e:
                sys.stderr.write(f"error: {e}\n")
                return 2
            sys.stdout.write(dumps_json(out, pretty=bool(args.pretty)) + "\n")
            return 0
        if args.sec_cmd == "normalize-syslog-file":
            lim = int(args.limit)
            rows_ok = 0
            errors = 0
            rows: list[dict[str, Any]] = []
            err_f = args.error_output.open("a", encoding="utf-8") if getattr(args, "error_output", None) else None
            with args.input.open("r", encoding="utf-8") as f:
                for line in f:
                    if lim > 0 and rows_ok >= lim:
                        break
                    s = line.rstrip("\n")
                    if not s.strip():
                        continue
                    try:
                        ev = parse_rfc3164(s)
                        out = normalize_syslog_event(ev).to_dict()
                        if args.format == "ecs":
                            out = to_ecs(out)
                        rows.append(out)
                        rows_ok += 1
                        if len(rows) >= 1000:
                            if args.format == "splunk-hec":
                                SplunkHecJsonlSink(
                                    args.output,
                                    host=str(args.hec_host),
                                    source=str(args.hec_source),
                                    sourcetype=str(args.hec_sourcetype),
                                    index=(str(args.hec_index) if str(args.hec_index) else None),
                                ).write(rows)
                            else:
                                JsonlSink(args.output).write(rows)
                            rows = []
                    except Exception:
                        errors += 1
                        if err_f is not None:
                            err_f.write(s + "\n")
                        if int(getattr(args, "max_errors", 0)) > 0 and errors >= int(getattr(args, "max_errors", 0)):
                            break
                        continue
            if rows:
                if args.format == "splunk-hec":
                    SplunkHecJsonlSink(
                        args.output,
                        host=str(args.hec_host),
                        source=str(args.hec_source),
                        sourcetype=str(args.hec_sourcetype),
                        index=(str(args.hec_index) if str(args.hec_index) else None),
                    ).write(rows)
                else:
                    JsonlSink(args.output).write(rows)
            if err_f is not None:
                err_f.close()
            sys.stderr.write(f"rows_ok: {rows_ok}\n")
            sys.stderr.write(f"rows_error: {errors}\n")
            if bool(getattr(args, "strict", False)) and errors > 0:
                return 2
            return 0
        return 2

    if args.cmd == "plugins":
        from .plugins import load_plugin_names

        names = load_plugin_names(group=args.group)
        for n in names:
            sys.stdout.write(n + "\n")
        return 0

    if args.cmd == "dag":
        if args.dag_cmd == "catalog":
            sys.stdout.write(dumps_json(dag_catalog_as_dict(), pretty=bool(args.pretty)) + "\n")
            return 0
        try:
            spec_text = args.spec.read_text(encoding="utf-8")
            if args.spec.suffix.lower() == ".json":
                spec = load_spec_json(spec_text)
            else:
                spec = load_spec_yaml(spec_text)

            dag = build_dag(spec)
        except Exception as e:
            sys.stderr.write(f"error: {e}\n")
            return 2

        if args.dag_cmd == "validate":
            sys.stdout.write("ok\n")
            return 0

        if args.dag_cmd == "run":
            initial = parse_json(args.initial)
            st = DagRunner(dag).run(initial=initial)
            out: Any
            if args.node:
                out = st.outputs.get(args.node)
            else:
                out = st.outputs
            if args.pretty:
                sys.stdout.write(json.dumps(out, sort_keys=True, indent=2) + "\n")
            else:
                sys.stdout.write(json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n")
            return 0

        if args.dag_cmd == "plan":
            order = topo_sort(dag)
            for node_id in order:
                sys.stdout.write(node_id + "\n")
            return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())

