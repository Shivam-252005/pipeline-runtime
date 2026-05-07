from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", "pipeline_runtime.cli", *args]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src") + (
        (os.pathsep + env["PYTHONPATH"]) if env.get("PYTHONPATH") else ""
    )
    return subprocess.run(cmd, text=True, capture_output=True, env=env)


def test_cli_dag_validate_ok(tmp_path: Path) -> None:
    spec = tmp_path / "spec.yml"
    spec.write_text(
        "\n".join(
            [
                "version: 1",
                "nodes:",
                "  - id: n1",
                "    op: const",
                "    params: {name: a, value: 2}",
                "  - id: n2",
                "    deps: [n1]",
                "    op: merge",
                "    params: {extra: {b: 3}}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    p = _run("dag", "validate", "--spec", str(spec))
    assert p.returncode == 0
    assert p.stdout.strip() == "ok"


def test_cli_dag_run_outputs_all_nodes(tmp_path: Path) -> None:
    spec = tmp_path / "spec.yml"
    spec.write_text(
        "\n".join(
            [
                "version: 1",
                "nodes:",
                "  - id: n1",
                "    op: const",
                "    params: {name: a, value: 2}",
                "  - id: n2",
                "    deps: [n1]",
                "    op: merge",
                "    params: {extra: {b: 3}}",
                "  - id: n3",
                "    deps: [n2]",
                "    op: add",
                "    params: {a: a, b: b, out: c}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    p = _run("dag", "run", "--spec", str(spec))
    assert p.returncode == 0
    out = json.loads(p.stdout)
    assert out["n3"]["c"] == 5


def test_cli_dag_run_outputs_single_node(tmp_path: Path) -> None:
    spec = tmp_path / "spec.yml"
    spec.write_text(
        "\n".join(
            [
                "version: 1",
                "nodes:",
                "  - id: a",
                "    op: const",
                "    params: {name: x, value: 7}",
                "  - id: b",
                "    deps: [a]",
                "    op: select",
                "    params: {keys: [x]}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    p = _run("dag", "run", "--spec", str(spec), "--node", "b")
    assert p.returncode == 0
    out = json.loads(p.stdout)
    assert out == {"x": 7}


def test_cli_dag_unknown_op_is_error(tmp_path: Path) -> None:
    spec = tmp_path / "spec.yml"
    spec.write_text(
        "\n".join(
            [
                "version: 1",
                "nodes:",
                "  - id: n",
                "    op: does_not_exist",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    p = _run("dag", "validate", "--spec", str(spec))
    assert p.returncode != 0
    assert "error:" in p.stderr


def test_cli_dag_plan_prints_order(tmp_path: Path) -> None:
    spec = tmp_path / "spec.yml"
    spec.write_text(
        "\n".join(
            [
                "version: 1",
                "nodes:",
                "  - id: a",
                "    op: noop",
                "  - id: b",
                "    deps: [a]",
                "    op: noop",
                "  - id: c",
                "    deps: [b]",
                "    op: noop",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    p = _run("dag", "plan", "--spec", str(spec))
    assert p.returncode == 0
    assert p.stdout.strip().splitlines() == ["a", "b", "c"]

