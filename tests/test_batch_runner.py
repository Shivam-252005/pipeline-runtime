from __future__ import annotations

from pathlib import Path

from pipeline_runtime.runner import BatchRunner, BatchRunnerConfig


def test_batch_runner_jsonl(tmp_path: Path) -> None:
    inp = tmp_path / "in.jsonl"
    out = tmp_path / "out.jsonl"
    inp.write_text('{"x": 1}\n{"x": 2}\n', encoding="utf-8")

    r = BatchRunner(cfg=BatchRunnerConfig(flush_every=1))

    def fn(row: dict[str, object]) -> dict[str, object]:
        return {"y": int(row["x"]) + 1}

    summary = r.run_jsonl(input_path=inp, output_path=out, fn=fn)
    assert summary.rows_total == 2
    assert summary.rows_ok == 2
    assert out.read_text(encoding="utf-8").strip().splitlines()[0] == '{"y":2}'

