from __future__ import annotations


class DagError(RuntimeError):
    pass


class MissingNodeError(DagError):
    def __init__(self, node_id: str) -> None:
        super().__init__(f"missing node: {node_id}")
        self.node_id = node_id


class CycleError(DagError):
    def __init__(self, cycle: list[str]) -> None:
        super().__init__(f"cycle detected: {' -> '.join(cycle)}")
        self.cycle = list(cycle)


class SpecValidationError(DagError):
    """Invalid DAG spec shape (deps, duplicate ids, version, …)."""


class UnknownOpError(DagError):
    def __init__(self, op: str) -> None:
        super().__init__(f"unknown op: {op}")
        self.op = op

