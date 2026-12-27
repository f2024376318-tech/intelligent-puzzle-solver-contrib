"""CSP Sudoku solvers: Naive Backtracking baseline, MRV/LCV + FC, AC-3, and Logic+CSP hybrid."""

from __future__ import annotations

import time
from collections import deque

from ..models import SearchStep, SolverResult
from .board import (
    ALL_CELLS,
    ALL_DIGITS,
    Coord,
    Grid,
    PEERS,
    compute_candidates,
    copy_grid,
    is_valid_solution,
    validate_move,
)
from .logic_engine import LogicEngine


# ---------------------------------------------------------------------------
# Baseline: Naive chronological backtracking (no heuristics, no propagation)
# ---------------------------------------------------------------------------
def solve_naive_backtracking(
    grid: Grid,
    timeout_s: float = 5.0,
    record_steps: bool = False,
    max_steps: int = 1200,
) -> SolverResult:
    """Baseline solver: scans cells row-major, tries digits 1..9 with plain validation."""
    start = time.perf_counter()
    deadline = start + timeout_s
    work = copy_grid(grid)
    empties = [(r, c) for r, c in ALL_CELLS if work[r][c] == 0]
    nodes = 0
    backtracks = 0
    timed_out = False
    steps: list[dict] = []

    def backtrack(idx: int) -> bool:
        nonlocal nodes, backtracks, timed_out
        if nodes & 1023 == 0 and time.perf_counter() > deadline:
            timed_out = True
            return False
        if idx == len(empties):
            return True
        r, c = empties[idx]
        for val in ALL_DIGITS:
            nodes += 1
            if validate_move(work, r, c, val):
                work[r][c] = val
                if record_steps and len(steps) < max_steps:
                    steps.append(
                        SearchStep("assign", r, c, val, f"Try {val}").to_dict()
                    )
                if backtrack(idx + 1):
                    return True
                if timed_out:
                    return False
                work[r][c] = 0
                backtracks += 1
                if record_steps and len(steps) < max_steps:
                    steps.append(
                        SearchStep("backtrack", r, c, 0, f"Undo {val}").to_dict()
                    )
        return False

    solved = backtrack(0) and not timed_out and is_valid_solution(work, grid)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    extra = {"steps": steps} if record_steps else {}
    return SolverResult(
        algorithm="Naive Backtracking",
        puzzle_type="sudoku",
        solved=solved,
        solution=work if solved else None,
        nodes_explored=nodes,
        backtracks=backtracks,
        runtime_ms=elapsed_ms,
        timed_out=timed_out,
        extra=extra,
    )


# ---------------------------------------------------------------------------
# Helpers for CSP solvers
# ---------------------------------------------------------------------------
def _select_mrv_degree(
    domains: dict[Coord, set[int]], assigned: set[Coord]
) -> Coord | None:
    """Minimum Remaining Values (MRV) with Degree Heuristic tie-breaking."""
    best_cell: Coord | None = None
    best_key: tuple[int, int] | None = None
    for cell in ALL_CELLS:
        if cell in assigned:
            continue
        dlen = len(domains[cell])
        if dlen == 0:
            return cell
        degree = sum(1 for p in PEERS[cell] if p not in assigned)
        key = (dlen, -degree)
        if best_key is None or key < best_key:
            best_key = key
            best_cell = cell
    return best_cell


def _order_lcv(
    cell: Coord, domains: dict[Coord, set[int]], assigned: set[Coord]
) -> list[int]:
    """Least Constraining Value (LCV): try values eliminating fewest peer options."""
    vals = sorted(domains[cell])
    if len(vals) <= 1:
        return vals
    return sorted(
        vals,
        key=lambda v: sum(1 for p in PEERS[cell] if p not in assigned and v in domains[p]),
    )


def _assign_with_fc(
    domains: dict[Coord, set[int]], cell: Coord, val: int
) -> dict[Coord, set[int]] | None:
    """Forward checking: prune assigned digit from all peers."""
    next_domains = {k: v.copy() for k, v in domains.items()}
    next_domains[cell] = {val}
    for peer in PEERS[cell]:
        if val in next_domains[peer]:
            next_domains[peer].discard(val)
            if not next_domains[peer]:
                return None
    return next_domains


def _revise(domains: dict[Coord, set[int]], xi: Coord, xj: Coord) -> bool:
    """Make arc (xi, xj) consistent under the AllDifferent binary inequality."""
    if len(domains[xj]) != 1:
        return False
    only_val = next(iter(domains[xj]))
    if only_val in domains[xi]:
        domains[xi].discard(only_val)
        return True
    return False


def ac3(
    domains: dict[Coord, set[int]],
    queue: deque[tuple[Coord, Coord]] | None = None,
) -> tuple[bool, int]:
    """Run AC-3 arc consistency propagation in place. Returns (consistent, prunes)."""
    if queue is None:
        queue = deque(
            (xi, xj)
            for xi in ALL_CELLS
            for xj in PEERS[xi]
            if len(domains[xj]) == 1
        )
    prunes = 0
    while queue:
        xi, xj = queue.popleft()
        if _revise(domains, xi, xj):
            prunes += 1
            if not domains[xi]:
                return False, prunes
            if len(domains[xi]) == 1:
                for xk in PEERS[xi]:
                    if xk != xj:
                        queue.append((xk, xi))
    return True, prunes


def _domains_to_grid(domains: dict[Coord, set[int]]) -> Grid:
    return [
        [next(iter(domains[(r, c)])) for c in range(9)]
        for r in range(9)
    ]


# ---------------------------------------------------------------------------
# CSP #1: Backtracking + MRV + Degree + LCV + Forward Checking
# ---------------------------------------------------------------------------
def solve_csp_mrv_fc(
    grid: Grid,
    timeout_s: float = 5.0,
    record_steps: bool = False,
    max_steps: int = 1200,
) -> SolverResult:
    """CSP solver using MRV/Degree variable ordering, LCV value ordering, and FC."""
    start = time.perf_counter()
    deadline = start + timeout_s
    domains = compute_candidates(grid)
    nodes = 0
    backtracks = 0
    timed_out = False
    steps: list[dict] = []

    if any(len(domains[c]) == 0 for c in ALL_CELLS):
        return SolverResult(
            algorithm="CSP (MRV + Degree + LCV + FC)",
            puzzle_type="sudoku",
            solved=False,
            runtime_ms=(time.perf_counter() - start) * 1000.0,
        )

    initial_assigned = {cell for cell in ALL_CELLS if grid[cell[0]][cell[1]] != 0}

    def search(
        dom: dict[Coord, set[int]], assigned: set[Coord]
    ) -> dict[Coord, set[int]] | None:
        nonlocal nodes, backtracks, timed_out
        if nodes & 511 == 0 and time.perf_counter() > deadline:
            timed_out = True
            return None
        cell = _select_mrv_degree(dom, assigned)
        if cell is None:
            return dom
        if len(dom[cell]) == 0:
            return None
        for val in _order_lcv(cell, dom, assigned):
            nodes += 1
            next_dom = _assign_with_fc(dom, cell, val)
            if next_dom is None:
                continue
            if record_steps and len(steps) < max_steps:
                steps.append(
                    SearchStep("assign", cell[0], cell[1], val, f"MRV select ({len(dom[cell])} opts)").to_dict()
                )
            assigned.add(cell)
            res = search(next_dom, assigned)
            assigned.remove(cell)
            if res is not None:
                return res
            if timed_out:
                return None
            backtracks += 1
            if record_steps and len(steps) < max_steps:
                steps.append(
                    SearchStep("backtrack", cell[0], cell[1], 0, f"Backtrack {val}").to_dict()
                )
        return None

    sol_dom = search(domains, set(initial_assigned))
    solved = False
    solution: Grid | None = None
    if sol_dom is not None and not timed_out:
        cand = _domains_to_grid(sol_dom)
        if is_valid_solution(cand, grid):
            solved = True
            solution = cand

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    extra = {"steps": steps} if record_steps else {}
    return SolverResult(
        algorithm="CSP (MRV + Degree + LCV + FC)",
        puzzle_type="sudoku",
        solved=solved,
        solution=solution,
        nodes_explored=nodes,
        backtracks=backtracks,
        runtime_ms=elapsed_ms,
        timed_out=timed_out,
        extra=extra,
    )


# ---------------------------------------------------------------------------
# CSP #2: AC-3 Arc Consistency + MRV/LCV Backtracking (MAC)
# ---------------------------------------------------------------------------
def solve_ac3_csp(
    grid: Grid,
    timeout_s: float = 5.0,
    record_steps: bool = False,
    max_steps: int = 1200,
) -> SolverResult:
    """Maintaining Arc Consistency (MAC): AC-3 propagation + MRV/LCV backtracking."""
    start = time.perf_counter()
    deadline = start + timeout_s
    domains = compute_candidates(grid)
    nodes = 0
    backtracks = 0
    total_prunes = 0
    timed_out = False
    steps: list[dict] = []

    consistent, prunes = ac3(domains)
    total_prunes += prunes
    if not consistent:
        return SolverResult(
            algorithm="CSP (AC-3 + MRV + LCV)",
            puzzle_type="sudoku",
            solved=False,
            runtime_ms=(time.perf_counter() - start) * 1000.0,
            extra={"ac3_prunes": total_prunes},
        )

    initial_assigned = {cell for cell in ALL_CELLS if grid[cell[0]][cell[1]] != 0}

    def search(
        dom: dict[Coord, set[int]], assigned: set[Coord]
    ) -> dict[Coord, set[int]] | None:
        nonlocal nodes, backtracks, total_prunes, timed_out
        if nodes & 511 == 0 and time.perf_counter() > deadline:
            timed_out = True
            return None
        cell = _select_mrv_degree(dom, assigned)
        if cell is None:
            return dom
        if len(dom[cell]) == 0:
            return None
        for val in _order_lcv(cell, dom, assigned):
            nodes += 1
            next_dom = {k: v.copy() for k, v in dom.items()}
            next_dom[cell] = {val}
            queue = deque((peer, cell) for peer in PEERS[cell])
            ok, prunes = ac3(next_dom, queue)
            total_prunes += prunes
            if not ok:
                continue
            if record_steps and len(steps) < max_steps:
                steps.append(
                    SearchStep("propagate", cell[0], cell[1], val, f"AC-3 pruned {prunes}").to_dict()
                )
            assigned.add(cell)
            res = search(next_dom, assigned)
            assigned.remove(cell)
            if res is not None:
                return res
            if timed_out:
                return None
            backtracks += 1
            if record_steps and len(steps) < max_steps:
                steps.append(
                    SearchStep("backtrack", cell[0], cell[1], 0, f"Undo {val}").to_dict()
                )
        return None

    sol_dom = search(domains, set(initial_assigned))
    solved = False
    solution: Grid | None = None
    if sol_dom is not None and not timed_out:
        cand = _domains_to_grid(sol_dom)
        if is_valid_solution(cand, grid):
            solved = True
            solution = cand

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    extra: dict = {"ac3_prunes": total_prunes}
    if record_steps:
        extra["steps"] = steps
    return SolverResult(
        algorithm="CSP (AC-3 + MRV + LCV)",
        puzzle_type="sudoku",
        solved=solved,
        solution=solution,
        nodes_explored=nodes,
        backtracks=backtracks,
        runtime_ms=elapsed_ms,
        timed_out=timed_out,
        extra=extra,
    )


# ---------------------------------------------------------------------------
# Hybrid: Logic Engine Deduction -> AC-3 CSP Fallback
# ---------------------------------------------------------------------------
def solve_logic_csp(
    grid: Grid,
    timeout_s: float = 5.0,
    record_steps: bool = False,
    max_steps: int = 1200,
) -> SolverResult:
    """Apply human-style deductive logic rules first, then AC-3 CSP if stuck."""
    start = time.perf_counter()
    engine = LogicEngine(grid)
    hints = engine.propagate_all()
    steps: list[dict] = []
    if record_steps:
        for h in hints:
            if h.value is not None and len(steps) < max_steps:
                steps.append(
                    SearchStep("deduce", h.row, h.col, h.value, h.rule).to_dict()
                )

    if engine.is_solved() and is_valid_solution(engine.grid, grid):
        return SolverResult(
            algorithm="Hybrid (Logic + AC-3 CSP)",
            puzzle_type="sudoku",
            solved=True,
            solution=engine.grid,
            nodes_explored=len(hints),
            backtracks=0,
            runtime_ms=(time.perf_counter() - start) * 1000.0,
            extra={
                "logic_deductions": len(hints),
                "csp_fallback_used": False,
                **({"steps": steps} if record_steps else {}),
            },
        )

    sub = solve_ac3_csp(
        engine.grid,
        timeout_s=max(0.1, timeout_s - (time.perf_counter() - start)),
        record_steps=record_steps,
        max_steps=max(0, max_steps - len(steps)),
    )
    solved = sub.solved and sub.solution is not None and is_valid_solution(sub.solution, grid)
    if record_steps and "steps" in sub.extra:
        steps.extend(sub.extra["steps"])
    return SolverResult(
        algorithm="Hybrid (Logic + AC-3 CSP)",
        puzzle_type="sudoku",
        solved=solved,
        solution=sub.solution if solved else None,
        nodes_explored=len(hints) + sub.nodes_explored,
        backtracks=sub.backtracks,
        runtime_ms=(time.perf_counter() - start) * 1000.0,
        timed_out=sub.timed_out,
        extra={
            "logic_deductions": len(hints),
            "csp_fallback_used": True,
            **({"steps": steps} if record_steps else {}),
        },
    )
