"""Core 9x9 Sudoku board representation, precomputed constraint graph, and validation."""

from __future__ import annotations

from typing import Iterable

from ..models import PuzzleError

Grid = list[list[int]]
Coord = tuple[int, int]

ALL_DIGITS: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 9)
ALL_CELLS: tuple[Coord, ...] = tuple((r, c) for r in range(9) for c in range(9))

ROW_UNITS: tuple[tuple[Coord, ...], ...] = tuple(
    tuple((r, c) for c in range(9)) for r in range(9)
)
COL_UNITS: tuple[tuple[Coord, ...], ...] = tuple(
    tuple((r, c) for r in range(9)) for c in range(9)
)
BOX_UNITS: tuple[tuple[Coord, ...], ...] = tuple(
    tuple((br + dr, bc + dc) for dr in range(3) for dc in range(3))
    for br in (0, 3, 6)
    for bc in (0, 3, 6)
)

UNITS: tuple[tuple[Coord, ...], ...] = ROW_UNITS + COL_UNITS + BOX_UNITS


def _build_unit_names() -> dict[tuple[Coord, ...], str]:
    names: dict[tuple[Coord, ...], str] = {}
    for i, u in enumerate(ROW_UNITS):
        names[u] = f"Row {i + 1}"
    for i, u in enumerate(COL_UNITS):
        names[u] = f"Column {i + 1}"
    for i, u in enumerate(BOX_UNITS):
        names[u] = f"Box {i + 1}"
    return names


UNIT_NAMES: dict[tuple[Coord, ...], str] = _build_unit_names()

UNITS_OF: dict[Coord, tuple[tuple[Coord, ...], ...]] = {
    cell: tuple(u for u in UNITS if cell in u) for cell in ALL_CELLS
}

PEERS: dict[Coord, frozenset[Coord]] = {
    cell: frozenset(p for u in UNITS_OF[cell] for p in u if p != cell)
    for cell in ALL_CELLS
}


def cell_label(r: int, c: int) -> str:
    """Human-friendly 1-indexed coordinate label, e.g. R2C5."""
    return f"R{r + 1}C{c + 1}"


def box_index(r: int, c: int) -> int:
    """Return 0-based box index (0..8) for cell (r, c)."""
    return (r // 3) * 3 + (c // 3)


def copy_grid(grid: Grid) -> Grid:
    return [row[:] for row in grid]


def parse_grid(raw: str | Iterable[Iterable[int]]) -> Grid:
    """Parse an 81-char Sudoku string (`.` or `0` for empty) or 9x9 matrix."""
    if isinstance(raw, str):
        cleaned = [
            ch for ch in raw if ch in "0123456789."
        ]
        if len(cleaned) != 81:
            raise PuzzleError(
                f"Expected 81 Sudoku cells (digits 0-9 or '.'), got {len(cleaned)}."
            )
        grid = [
            [0 if cleaned[r * 9 + c] in ("0", ".") else int(cleaned[r * 9 + c]) for c in range(9)]
            for r in range(9)
        ]
    else:
        rows = [list(row) for row in raw]
        if len(rows) != 9 or any(len(row) != 9 for row in rows):
            raise PuzzleError("Sudoku matrix must have exact dimensions 9x9.")
        grid = []
        for row in rows:
            parsed_row = []
            for val in row:
                if not isinstance(val, int) or isinstance(val, bool) or not (0 <= val <= 9):
                    raise PuzzleError(f"Invalid cell value {val!r}; expected integer 0..9.")
                parsed_row.append(val)
            grid.append(parsed_row)

    if not is_consistent(grid):
        conflicts = find_conflicts(grid)
        first = conflicts[0]
        raise PuzzleError(
            f"Puzzle violates Sudoku constraints in {first['unit']}: "
            f"duplicate digit {first['value']} at {first['cells']}."
        )
    return grid


def grid_to_string(grid: Grid) -> str:
    """Serialize a 9x9 grid into an 81-character string (0 for empty)."""
    return "".join(str(grid[r][c]) for r in range(9) for c in range(9))


def format_grid(grid: Grid) -> str:
    """Pretty ASCII rendering for CLI output."""
    lines: list[str] = []
    for r in range(9):
        if r % 3 == 0:
            lines.append("+-------+-------+-------+")
        row_parts: list[str] = []
        for c in range(9):
            if c % 3 == 0:
                row_parts.append("|")
            val = grid[r][c]
            row_parts.append(str(val) if val != 0 else ".")
        row_parts.append("|")
        lines.append(" ".join(row_parts))
    lines.append("+-------+-------+-------+")
    return "\n".join(lines)


def count_givens(grid: Grid) -> int:
    return sum(1 for r in range(9) for c in range(9) if grid[r][c] != 0)


def find_conflicts(grid: Grid) -> list[dict]:
    """Return every row/column/box conflict for consistency checking."""
    conflicts: list[dict] = []
    for unit in UNITS:
        seen: dict[int, list[Coord]] = {}
        for r, c in unit:
            val = grid[r][c]
            if val != 0:
                seen.setdefault(val, []).append((r, c))
        for val, cells in seen.items():
            if len(cells) > 1:
                conflicts.append(
                    {
                        "unit": UNIT_NAMES[unit],
                        "value": val,
                        "cells": [cell_label(r, c) for r, c in cells],
                    }
                )
    return conflicts


def is_consistent(grid: Grid) -> bool:
    """True if no non-zero digit repeats in any row, column, or 3x3 box."""
    for unit in UNITS:
        seen = 0
        for r, c in unit:
            val = grid[r][c]
            if val:
                bit = 1 << val
                if seen & bit:
                    return False
                seen |= bit
    return True


def is_complete(grid: Grid) -> bool:
    return all(grid[r][c] != 0 for r in range(9) for c in range(9))


def is_valid_solution(grid: Grid, original: Grid | None = None) -> bool:
    """Verify a grid is a complete, consistent Sudoku solution matching givens."""
    if not is_complete(grid) or not is_consistent(grid):
        return False
    if original is not None:
        for r in range(9):
            for c in range(9):
                if original[r][c] != 0 and grid[r][c] != original[r][c]:
                    return False
    return True


def validate_move(grid: Grid, r: int, c: int, value: int) -> bool:
    """Check whether placing `value` at `(r, c)` violates any peer constraint."""
    if value == 0:
        return True
    if not (1 <= value <= 9):
        return False
    for pr, pc in PEERS[(r, c)]:
        if grid[pr][pc] == value:
            return False
    return True


def compute_candidates(grid: Grid) -> dict[Coord, set[int]]:
    """Compute initial candidate domains for all 81 cells."""
    candidates: dict[Coord, set[int]] = {}
    for r in range(9):
        for c in range(9):
            val = grid[r][c]
            if val != 0:
                candidates[(r, c)] = {val}
            else:
                used = {grid[pr][pc] for pr, pc in PEERS[(r, c)] if grid[pr][pc] != 0}
                candidates[(r, c)] = set(ALL_DIGITS) - used
    return candidates
