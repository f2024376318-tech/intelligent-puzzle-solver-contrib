"""Independent Exploration #2: Sudoku via CNF Encoding + DPLL SAT Solver.

Encodes 9x9 Sudoku into propositional logic (Conjunctive Normal Form):
- Boolean variable x(r, c, d) in 1..729 means "cell (r, c) holds digit d".
- Clauses enforce:
  * At least one digit per cell
  * At most one digit per cell
  * At most one occurrence of each digit per row, column, and 3x3 box
  * Unit clauses for all given clues

Then runs a pure-Python DPLL solver with iterative unit propagation,
conflict detection, and minimum-clause-size variable branching.
"""

from __future__ import annotations

import time
from itertools import combinations

from ..models import SolverResult
from .board import Grid, UNITS, is_valid_solution

Clause = list[int]


def _var(r: int, c: int, d: int) -> int:
    """Map (row 0..8, col 0..8, digit 1..9) -> positive SAT literal 1..729."""
    return r * 81 + c * 9 + d


def encode_sudoku_cnf(grid: Grid) -> list[Clause]:
    """Generate CNF clauses representing a 9x9 Sudoku instance."""
    clauses: list[Clause] = []

    # Cell constraints: at least one & at most one digit
    for r in range(9):
        for c in range(9):
            clauses.append([_var(r, c, d) for d in range(1, 10)])
            for d1, d2 in combinations(range(1, 10), 2):
                clauses.append([-_var(r, c, d1), -_var(r, c, d2)])

    # Unit constraints: each digit appears at least once & at most once in every unit
    for unit in UNITS:
        for d in range(1, 10):
            lits = [_var(r, c, d) for r, c in unit]
            clauses.append(lits)
            for l1, l2 in combinations(lits, 2):
                clauses.append([-l1, -l2])

    # Given clues as unit clauses
    for r in range(9):
        for c in range(9):
            val = grid[r][c]
            if val != 0:
                clauses.append([_var(r, c, val)])

    return clauses


def _unit_propagate(
    clauses: list[Clause], assignment: dict[int, bool]
) -> tuple[list[Clause] | None, int]:
    """Repeatedly satisfy unit clauses until fixpoint or conflict."""
    propagations = 0
    current = clauses
    while True:
        unit_lit: int | None = None
        for clause in current:
            if not clause:
                return None, propagations
            if len(clause) == 1:
                unit_lit = clause[0]
                break
        if unit_lit is None:
            return current, propagations

        var = abs(unit_lit)
        val = unit_lit > 0
        if var in assignment:
            if assignment[var] != val:
                return None, propagations
        else:
            assignment[var] = val
            propagations += 1

        next_clauses: list[Clause] = []
        neg = -unit_lit
        for clause in current:
            if unit_lit in clause:
                continue
            if neg in clause:
                reduced = [lit for lit in clause if lit != neg]
                if not reduced:
                    return None, propagations
                next_clauses.append(reduced)
            else:
                next_clauses.append(clause)
        current = next_clauses


def _choose_branch_literal(clauses: list[Clause]) -> int:
    """Choose a literal from the shortest remaining clause (MRV-like heuristic)."""
    shortest = min(clauses, key=len)
    return shortest[0]


def _simplify(clauses: list[Clause], lit: int) -> list[Clause] | None:
    """Condition CNF formula on `lit = True`."""
    neg = -lit
    result: list[Clause] = []
    for clause in clauses:
        if lit in clause:
            continue
        if neg in clause:
            reduced = [x for x in clause if x != neg]
            if not reduced:
                return None
            result.append(reduced)
        else:
            result.append(clause)
    return result


def solve_dpll_sat(grid: Grid, timeout_s: float = 5.0) -> SolverResult:
    """Solve 9x9 Sudoku by encoding to CNF and executing DPLL SAT search."""
    start = time.perf_counter()
    deadline = start + timeout_s
    cnf = encode_sudoku_cnf(grid)
    initial_clauses = len(cnf)

    decisions = 0
    backtracks = 0
    unit_props = 0
    timed_out = False

    def dpll(clauses: list[Clause], assignment: dict[int, bool]) -> dict[int, bool] | None:
        nonlocal decisions, backtracks, unit_props, timed_out
        if time.perf_counter() > deadline:
            timed_out = True
            return None

        simplified, props = _unit_propagate(clauses, assignment)
        unit_props += props
        if simplified is None:
            return None
        if not simplified:
            return assignment

        lit = _choose_branch_literal(simplified)
        var = abs(lit)
        for choice in (lit, -lit):
            decisions += 1
            next_clauses = _simplify(simplified, choice)
            if next_clauses is None:
                continue
            next_assign = assignment.copy()
            next_assign[var] = choice > 0
            res = dpll(next_clauses, next_assign)
            if res is not None:
                return res
            if timed_out:
                return None
            backtracks += 1
        return None

    model = dpll(cnf, {})
    solved = False
    solution: Grid | None = None
    if model is not None and not timed_out:
        cand = [[0] * 9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                for d in range(1, 10):
                    if model.get(_var(r, c, d), False):
                        cand[r][c] = d
                        break
        if is_valid_solution(cand, grid):
            solved = True
            solution = cand

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return SolverResult(
        algorithm="DPLL SAT (CNF)",
        puzzle_type="sudoku",
        solved=solved,
        solution=solution,
        nodes_explored=decisions,
        backtracks=backtracks,
        runtime_ms=elapsed_ms,
        timed_out=timed_out,
        extra={
            "cnf_variables": 729,
            "cnf_clauses": initial_clauses,
            "unit_propagations": unit_props,
        },
    )
