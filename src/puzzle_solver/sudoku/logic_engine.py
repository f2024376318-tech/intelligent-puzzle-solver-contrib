"""Rule-based deductive inference engine and explainable Hint generator for Sudoku.

Implements classical propositional/constraint deduction rules in increasing order
of conceptual difficulty:
1. Naked Single        (domain size == 1)
2. Hidden Single       (digit can only appear in one cell within a unit)
3. Naked Pair          (two cells in a unit share the exact same 2-digit domain)
4. Pointing Pair/Triple (locked candidates in a box restricted to one row/col)
5. Box-Line Reduction  (locked candidates in a row/col restricted to one box)
6. Hidden Pair         (two digits appear in only two cells within a unit)

Each deduction produces a structured `Hint` object containing the rule name,
affected cells, eliminations, and a human-readable logical proof explanation.
"""

from __future__ import annotations

from itertools import combinations

from ..models import Hint
from .board import (
    ALL_CELLS,
    ALL_DIGITS,
    BOX_UNITS,
    COL_UNITS,
    Coord,
    Grid,
    PEERS,
    ROW_UNITS,
    UNIT_NAMES,
    UNITS,
    box_index,
    cell_label,
    compute_candidates,
    copy_grid,
)


class LogicEngine:
    """Forward-chaining rule engine operating over candidate domains."""

    def __init__(self, grid: Grid) -> None:
        self.grid: Grid = copy_grid(grid)
        self.domains: dict[Coord, set[int]] = compute_candidates(self.grid)
        self.history: list[Hint] = []

    def has_contradiction(self) -> Coord | None:
        """Return first cell with an empty candidate domain, if any."""
        for cell in ALL_CELLS:
            if not self.domains[cell]:
                return cell
        return None

    def assign(self, cell: Coord, value: int) -> bool:
        """Assign value to cell and eliminate it from all peer domains."""
        r, c = cell
        if value not in self.domains[cell]:
            return False
        self.grid[r][c] = value
        self.domains[cell] = {value}
        for peer in PEERS[cell]:
            if peer != cell and value in self.domains[peer]:
                self.domains[peer].discard(value)
                if not self.domains[peer]:
                    return False
        return True

    def eliminate(self, cell: Coord, value: int) -> bool:
        """Remove value from cell's domain; return False if domain becomes empty."""
        self.domains[cell].discard(value)
        return bool(self.domains[cell])

    def find_next_deduction(self) -> Hint | None:
        """Return the simplest valid logical deduction available on the board."""
        for finder in (
            self._find_naked_single,
            self._find_hidden_single,
            self._find_naked_pair,
            self._find_pointing_candidates,
            self._find_box_line_reduction,
            self._find_hidden_pair,
        ):
            hint = finder()
            if hint is not None:
                return hint
        return None

    def apply_hint(self, hint: Hint) -> bool:
        """Apply a previously generated Hint to this engine's state."""
        if hint.value is not None:
            ok = self.assign((hint.row, hint.col), hint.value)
            if ok:
                self.history.append(hint)
            return ok
        ok = True
        for r, c, v in hint.eliminations:
            if not self.eliminate((r, c), v):
                ok = False
        if ok:
            self.history.append(hint)
        return ok

    def propagate_all(self) -> list[Hint]:
        """Repeatedly apply logical deductions until solved, stuck, or inconsistent."""
        applied: list[Hint] = []
        while True:
            if self.has_contradiction() is not None:
                break
            hint = self.find_next_deduction()
            if hint is None:
                break
            if not self.apply_hint(hint):
                break
            applied.append(hint)
        return applied

    def is_solved(self) -> bool:
        return all(self.grid[r][c] != 0 for r, c in ALL_CELLS)

    # ------------------------------------------------------------------
    # Rule 1: Naked Single
    # ------------------------------------------------------------------
    def _find_naked_single(self) -> Hint | None:
        for r, c in ALL_CELLS:
            if self.grid[r][c] == 0 and len(self.domains[(r, c)]) == 1:
                val = next(iter(self.domains[(r, c)]))
                present = sorted(
                    {self.grid[pr][pc] for pr, pc in PEERS[(r, c)] if self.grid[pr][pc] != 0}
                )
                return Hint(
                    level=3,
                    rule="Naked Single",
                    row=r,
                    col=c,
                    value=val,
                    focus_cells=[(r, c)],
                    unit_name=f"Row {r + 1} / Column {c + 1} / Box {box_index(r, c) + 1}",
                    summary=f"Cell {cell_label(r, c)} can only be {val}.",
                    explanation=(
                        f"Peers of {cell_label(r, c)} already contain digits "
                        f"{', '.join(map(str, present))}. By elimination, {val} is the "
                        f"only remaining legal candidate in {cell_label(r, c)}."
                    ),
                )
        return None

    # ------------------------------------------------------------------
    # Rule 2: Hidden Single
    # ------------------------------------------------------------------
    def _find_hidden_single(self) -> Hint | None:
        for unit in UNITS:
            uname = UNIT_NAMES[unit]
            for d in ALL_DIGITS:
                if any(self.grid[r][c] == d for r, c in unit):
                    continue
                spots = [(r, c) for r, c in unit if d in self.domains[(r, c)]]
                if len(spots) == 1:
                    r, c = spots[0]
                    return Hint(
                        level=3,
                        rule="Hidden Single",
                        row=r,
                        col=c,
                        value=d,
                        focus_cells=[(r, c)],
                        unit_name=uname,
                        summary=f"Digit {d} in {uname} fits only in {cell_label(r, c)}.",
                        explanation=(
                            f"Every other empty cell in {uname} has digit {d} eliminated by "
                            f"existing row, column, or box constraints. Therefore "
                            f"{cell_label(r, c)} must be {d}."
                        ),
                    )
        return None

    # ------------------------------------------------------------------
    # Rule 3: Naked Pair
    # ------------------------------------------------------------------
    def _find_naked_pair(self) -> Hint | None:
        for unit in UNITS:
            uname = UNIT_NAMES[unit]
            pair_cells = [
                cell for cell in unit
                if self.grid[cell[0]][cell[1]] == 0 and len(self.domains[cell]) == 2
            ]
            for c1, c2 in combinations(pair_cells, 2):
                if self.domains[c1] == self.domains[c2]:
                    digits = sorted(self.domains[c1])
                    elims: list[tuple[int, int, int]] = []
                    for other in unit:
                        if other in (c1, c2) or self.grid[other[0]][other[1]] != 0:
                            continue
                        for d in digits:
                            if d in self.domains[other]:
                                elims.append((other[0], other[1], d))
                    if elims:
                        r, c = elims[0][0], elims[0][1]
                        return Hint(
                            level=2,
                            rule="Naked Pair",
                            row=r,
                            col=c,
                            value=None,
                            eliminations=elims,
                            focus_cells=[c1, c2],
                            unit_name=uname,
                            summary=(
                                f"Naked pair {{{digits[0]}, {digits[1]}}} at "
                                f"{cell_label(*c1)} & {cell_label(*c2)} in {uname}."
                            ),
                            explanation=(
                                f"Cells {cell_label(*c1)} and {cell_label(*c2)} in {uname} "
                                f"can only contain {{{digits[0]}, {digits[1]}}}. Thus those "
                                f"two digits must occupy those two cells and can be eliminated "
                                f"from {len(elims)} candidate slot(s) elsewhere in {uname}."
                            ),
                        )
        return None

    # ------------------------------------------------------------------
    # Rule 4: Pointing Pair / Triple (Box -> Line)
    # ------------------------------------------------------------------
    def _find_pointing_candidates(self) -> Hint | None:
        for b_idx, box in enumerate(BOX_UNITS):
            for d in ALL_DIGITS:
                if any(self.grid[r][c] == d for r, c in box):
                    continue
                spots = [(r, c) for r, c in box if d in self.domains[(r, c)]]
                if len(spots) < 2:
                    continue
                rows = {r for r, _ in spots}
                cols = {c for _, c in spots}
                if len(rows) == 1:
                    row_idx = next(iter(rows))
                    elims = [
                        (r, c, d)
                        for r, c in ROW_UNITS[row_idx]
                        if (r, c) not in box and d in self.domains[(r, c)]
                    ]
                    if elims:
                        return Hint(
                            level=2,
                            rule="Pointing Candidates",
                            row=elims[0][0],
                            col=elims[0][1],
                            value=None,
                            eliminations=elims,
                            focus_cells=spots,
                            unit_name=f"Box {b_idx + 1} -> Row {row_idx + 1}",
                            summary=f"Digit {d} in Box {b_idx + 1} is locked to Row {row_idx + 1}.",
                            explanation=(
                                f"Within Box {b_idx + 1}, candidate {d} can only appear in "
                                f"{', '.join(cell_label(r, c) for r, c in spots)}, all inside "
                                f"Row {row_idx + 1}. Therefore {d} can be removed from the rest "
                                f"of Row {row_idx + 1}."
                            ),
                        )
                if len(cols) == 1:
                    col_idx = next(iter(cols))
                    elims = [
                        (r, c, d)
                        for r, c in COL_UNITS[col_idx]
                        if (r, c) not in box and d in self.domains[(r, c)]
                    ]
                    if elims:
                        return Hint(
                            level=2,
                            rule="Pointing Candidates",
                            row=elims[0][0],
                            col=elims[0][1],
                            value=None,
                            eliminations=elims,
                            focus_cells=spots,
                            unit_name=f"Box {b_idx + 1} -> Column {col_idx + 1}",
                            summary=f"Digit {d} in Box {b_idx + 1} is locked to Column {col_idx + 1}.",
                            explanation=(
                                f"Within Box {b_idx + 1}, candidate {d} can only appear in "
                                f"{', '.join(cell_label(r, c) for r, c in spots)}, all inside "
                                f"Column {col_idx + 1}. Therefore {d} can be removed from the rest "
                                f"of Column {col_idx + 1}."
                            ),
                        )
        return None

    # ------------------------------------------------------------------
    # Rule 5: Box-Line Reduction (Line -> Box)
    # ------------------------------------------------------------------
    def _find_box_line_reduction(self) -> Hint | None:
        line_units = [(ROW_UNITS[i], f"Row {i + 1}") for i in range(9)] + [
            (COL_UNITS[i], f"Column {i + 1}") for i in range(9)
        ]
        for line, line_name in line_units:
            for d in ALL_DIGITS:
                if any(self.grid[r][c] == d for r, c in line):
                    continue
                spots = [(r, c) for r, c in line if d in self.domains[(r, c)]]
                if len(spots) < 2:
                    continue
                boxes = {box_index(r, c) for r, c in spots}
                if len(boxes) == 1:
                    b_idx = next(iter(boxes))
                    box = BOX_UNITS[b_idx]
                    elims = [
                        (r, c, d)
                        for r, c in box
                        if (r, c) not in line and d in self.domains[(r, c)]
                    ]
                    if elims:
                        return Hint(
                            level=2,
                            rule="Box-Line Reduction",
                            row=elims[0][0],
                            col=elims[0][1],
                            value=None,
                            eliminations=elims,
                            focus_cells=spots,
                            unit_name=f"{line_name} -> Box {b_idx + 1}",
                            summary=f"Digit {d} in {line_name} is confined to Box {b_idx + 1}.",
                            explanation=(
                                f"Within {line_name}, candidate {d} appears only in "
                                f"{', '.join(cell_label(r, c) for r, c in spots)}, all inside "
                                f"Box {b_idx + 1}. Hence {d} can be eliminated from all other "
                                f"cells in Box {b_idx + 1}."
                            ),
                        )
        return None

    # ------------------------------------------------------------------
    # Rule 6: Hidden Pair
    # ------------------------------------------------------------------
    def _find_hidden_pair(self) -> Hint | None:
        for unit in UNITS:
            uname = UNIT_NAMES[unit]
            digit_spots: dict[int, list[Coord]] = {}
            for d in ALL_DIGITS:
                if any(self.grid[r][c] == d for r, c in unit):
                    continue
                spots = [(r, c) for r, c in unit if d in self.domains[(r, c)]]
                if len(spots) == 2:
                    digit_spots[d] = spots
            for d1, d2 in combinations(sorted(digit_spots.keys()), 2):
                if digit_spots[d1] == digit_spots[d2]:
                    c1, c2 = digit_spots[d1]
                    elims: list[tuple[int, int, int]] = []
                    for cell in (c1, c2):
                        for d in sorted(self.domains[cell]):
                            if d not in (d1, d2):
                                elims.append((cell[0], cell[1], d))
                    if elims:
                        return Hint(
                            level=2,
                            rule="Hidden Pair",
                            row=c1[0],
                            col=c1[1],
                            value=None,
                            eliminations=elims,
                            focus_cells=[c1, c2],
                            unit_name=uname,
                            summary=(
                                f"Hidden pair {{{d1}, {d2}}} locked to "
                                f"{cell_label(*c1)} & {cell_label(*c2)} in {uname}."
                            ),
                            explanation=(
                                f"In {uname}, digits {d1} and {d2} can only be placed in "
                                f"{cell_label(*c1)} and {cell_label(*c2)}. All other candidates "
                                f"in those two cells can safely be eliminated."
                            ),
                        )
        return None


def solve_with_logic(grid: Grid) -> tuple[Grid, list[Hint], bool]:
    """Run pure deductive logic. Returns (resulting_grid, hints_used, solved)."""
    engine = LogicEngine(grid)
    hints = engine.propagate_all()
    return engine.grid, hints, engine.is_solved()


def explain_next_hint(grid: Grid, max_level: int = 3) -> Hint | None:
    """Produce a single human-readable hint for the current Sudoku board.

    If pure logical rules cannot make progress, falls back to CSP deduction
    using the AC-3 solver to provide a verified cell value with explanation.
    """
    engine = LogicEngine(grid)
    hint = engine.find_next_deduction()
    if hint is not None:
        if max_level <= 1:
            return Hint(
                level=1,
                rule=hint.rule,
                row=hint.row,
                col=hint.col,
                value=None,
                eliminations=[],
                focus_cells=hint.focus_cells,
                unit_name=hint.unit_name,
                summary=f"Focus on {hint.unit_name} around {cell_label(hint.row, hint.col)}.",
                explanation=f"A '{hint.rule}' deduction is available here. Request Level 2 or 3 for the proof.",
            )
        if max_level == 2 and hint.value is not None:
            return Hint(
                level=2,
                rule=hint.rule,
                row=hint.row,
                col=hint.col,
                value=None,
                eliminations=[],
                focus_cells=hint.focus_cells,
                unit_name=hint.unit_name,
                summary=f"Apply '{hint.rule}' in {hint.unit_name} at {cell_label(hint.row, hint.col)}.",
                explanation=(
                    f"Using the {hint.rule} rule in {hint.unit_name}, cell "
                    f"{cell_label(hint.row, hint.col)} has a forced value. Request Level 3 to reveal it."
                ),
            )
        return hint

    # Fallback: CSP solver deduction (for evil/guessing puzzles)
    from .csp_solver import solve_ac3_csp

    res = solve_ac3_csp(grid, timeout_s=3.0)
    if not res.solved or res.solution is None:
        return None
    for r, c in ALL_CELLS:
        if grid[r][c] == 0:
            val = res.solution[r][c]
            return Hint(
                level=max_level,
                rule="CSP Deduction (AC-3 Fallback)",
                row=r,
                col=c,
                value=val if max_level >= 3 else None,
                focus_cells=[(r, c)],
                unit_name=f"Row {r + 1} / Column {c + 1} / Box {box_index(r, c) + 1}",
                summary=(
                    f"No single-step basic rule applies; CSP search deduces "
                    f"{cell_label(r, c)} = {val}."
                    if max_level >= 3
                    else f"Advanced deduction required near {cell_label(r, c)}."
                ),
                explanation=(
                    "Pure local logic (singles, pairs, locked candidates) reached a fixed point. "
                    "Arc-consistency + backtracking (CSP) confirmed this cell's required digit."
                ),
            )
    return None
