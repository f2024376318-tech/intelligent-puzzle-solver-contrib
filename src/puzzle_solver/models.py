"""Shared data structures returned by all solvers and hint engines."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class PuzzleError(ValueError):
    """Raised when a puzzle input is malformed or violates fundamental constraints."""


@dataclass(slots=True)
class SolverResult:
    """Standardized result envelope for consistent benchmarking and UI rendering."""

    algorithm: str
    puzzle_type: str
    solved: bool
    solution: Any = None
    nodes_explored: int = 0
    backtracks: int = 0
    runtime_ms: float = 0.0
    timed_out: bool = False
    path_length: int | None = None
    peak_frontier: int | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "algorithm": self.algorithm,
            "puzzle_type": self.puzzle_type,
            "solved": self.solved,
            "solution": self.solution,
            "nodes_explored": self.nodes_explored,
            "backtracks": self.backtracks,
            "runtime_ms": round(self.runtime_ms, 4),
            "timed_out": self.timed_out,
            "path_length": self.path_length,
            "peak_frontier": self.peak_frontier,
            "extra": self.extra,
        }


@dataclass(slots=True)
class Hint:
    """Explainable logical or CSP hint produced for a human player."""

    level: int
    rule: str
    row: int
    col: int
    value: int | None
    eliminations: list[tuple[int, int, int]] = field(default_factory=list)
    focus_cells: list[tuple[int, int]] = field(default_factory=list)
    summary: str = ""
    explanation: str = ""
    unit_name: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "level": self.level,
            "rule": self.rule,
            "row": self.row,
            "col": self.col,
            "value": self.value,
            "eliminations": [
                {"row": r, "col": c, "value": v} for r, c, v in self.eliminations
            ],
            "focus_cells": [{"row": r, "col": c} for r, c in self.focus_cells],
            "summary": self.summary,
            "explanation": self.explanation,
            "unit_name": self.unit_name,
        }


@dataclass(slots=True)
class SearchStep:
    """Single traceable step used for visual playback of solver execution."""

    kind: str  # "assign", "backtrack", "propagate", "deduce"
    row: int
    col: int
    value: int
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "row": self.row,
            "col": self.col,
            "value": self.value,
            "note": self.note,
        }
