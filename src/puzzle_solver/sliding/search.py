"""Uninformed and informed search algorithms for the Sliding Tile Puzzle.

Algorithms implemented:
- BFS (Uninformed — optimal, high memory usage)
- IDS (Iterative Deepening Search — uninformed, optimal, linear memory)
- Greedy Best-First Search (Informed — fast, NOT guaranteed optimal)
- A* with Misplaced Tiles (admissible)
- A* with Manhattan Distance (admissible, dominates Misplaced)
- A* with Linear Conflict (admissible, dominates Manhattan)
"""

from __future__ import annotations

import heapq
import time
from collections import deque
from typing import Callable

from ..models import SolverResult
from .puzzle import (
    DEFAULT_GOAL_8,
    SlidingPuzzle,
    State,
    h_linear_conflict,
    h_manhattan,
    h_misplaced,
    is_solvable,
)

HeuristicFn = Callable[[State, State], int]


def _reconstruct_path(
    came_from: dict[State, tuple[State | None, str | None]],
    goal: State,
) -> tuple[list[list[int]], list[str]]:
    states: list[list[int]] = []
    moves: list[str] = []
    cur: State | None = goal
    while cur is not None:
        states.append(list(cur))
        prev, move = came_from[cur]
        if move is not None:
            moves.append(move)
        cur = prev
    states.reverse()
    moves.reverse()
    return states, moves


def solve_bfs(
    start: State | list[int],
    goal: State = DEFAULT_GOAL_8,
    timeout_s: float = 5.0,
) -> SolverResult:
    """Breadth-First Search baseline (uninformed, optimal on unit-cost moves)."""
    t0 = time.perf_counter()
    deadline = t0 + timeout_s
    puzzle = SlidingPuzzle(tuple(start), goal)
    if not is_solvable(puzzle.start, puzzle.goal):
        return SolverResult(
            algorithm="BFS",
            puzzle_type="sliding",
            solved=False,
            runtime_ms=(time.perf_counter() - t0) * 1000.0,
            extra={"reason": "Unsolvable parity"},
        )

    queue: deque[State] = deque([puzzle.start])
    came_from: dict[State, tuple[State | None, str | None]] = {
        puzzle.start: (None, None)
    }
    explored = 0
    peak_frontier = 1
    timed_out = False

    while queue:
        if explored & 1023 == 0 and time.perf_counter() > deadline:
            timed_out = True
            break
        state = queue.popleft()
        explored += 1
        if state == puzzle.goal:
            states, moves = _reconstruct_path(came_from, state)
            return SolverResult(
                algorithm="BFS",
                puzzle_type="sliding",
                solved=True,
                solution={"states": states, "moves": moves},
                nodes_explored=explored,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
                path_length=len(moves),
                peak_frontier=peak_frontier,
            )
        for nxt, move in puzzle.neighbors(state):
            if nxt not in came_from:
                came_from[nxt] = (state, move)
                queue.append(nxt)
        if len(queue) > peak_frontier:
            peak_frontier = len(queue)

    return SolverResult(
        algorithm="BFS",
        puzzle_type="sliding",
        solved=False,
        nodes_explored=explored,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
        timed_out=timed_out,
        peak_frontier=peak_frontier,
    )


def solve_ids(
    start: State | list[int],
    goal: State = DEFAULT_GOAL_8,
    timeout_s: float = 5.0,
    max_depth: int = 32,
) -> SolverResult:
    """Iterative Deepening Depth-First Search (uninformed, optimal, low memory)."""
    t0 = time.perf_counter()
    deadline = t0 + timeout_s
    puzzle = SlidingPuzzle(tuple(start), goal)
    if not is_solvable(puzzle.start, puzzle.goal):
        return SolverResult(
            algorithm="IDS (Iterative Deepening)",
            puzzle_type="sliding",
            solved=False,
            runtime_ms=(time.perf_counter() - t0) * 1000.0,
            extra={"reason": "Unsolvable parity"},
        )

    explored = 0
    timed_out = False

    def dls(
        state: State,
        depth: int,
        limit: int,
        path_states: list[State],
        path_moves: list[str],
        in_path: set[State],
    ) -> bool:
        nonlocal explored, timed_out
        if explored & 1023 == 0 and time.perf_counter() > deadline:
            timed_out = True
            return False
        explored += 1
        if state == puzzle.goal:
            return True
        if depth == limit:
            return False
        for nxt, move in puzzle.neighbors(state):
            if nxt in in_path:
                continue
            in_path.add(nxt)
            path_states.append(nxt)
            path_moves.append(move)
            if dls(nxt, depth + 1, limit, path_states, path_moves, in_path):
                return True
            path_moves.pop()
            path_states.pop()
            in_path.remove(nxt)
            if timed_out:
                return False
        return False

    for limit in range(max_depth + 1):
        p_states = [puzzle.start]
        p_moves: list[str] = []
        if dls(puzzle.start, 0, limit, p_states, p_moves, {puzzle.start}):
            return SolverResult(
                algorithm="IDS (Iterative Deepening)",
                puzzle_type="sliding",
                solved=True,
                solution={"states": [list(s) for s in p_states], "moves": p_moves},
                nodes_explored=explored,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
                path_length=len(p_moves),
                peak_frontier=limit + 1,
            )
        if timed_out:
            break

    return SolverResult(
        algorithm="IDS (Iterative Deepening)",
        puzzle_type="sliding",
        solved=False,
        nodes_explored=explored,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
        timed_out=timed_out,
    )


def _best_first_search(
    start: State | list[int],
    goal: State,
    algorithm_name: str,
    heuristic: HeuristicFn,
    g_weight: int,
    timeout_s: float,
) -> SolverResult:
    t0 = time.perf_counter()
    deadline = t0 + timeout_s
    puzzle = SlidingPuzzle(tuple(start), goal)
    if not is_solvable(puzzle.start, puzzle.goal):
        return SolverResult(
            algorithm=algorithm_name,
            puzzle_type="sliding",
            solved=False,
            runtime_ms=(time.perf_counter() - t0) * 1000.0,
            extra={"reason": "Unsolvable parity"},
        )

    counter = 0
    h0 = heuristic(puzzle.start, puzzle.goal)
    frontier: list[tuple[int, int, int, State]] = [(h0, h0, counter, puzzle.start)]
    came_from: dict[State, tuple[State | None, str | None]] = {
        puzzle.start: (None, None)
    }
    best_g: dict[State, int] = {puzzle.start: 0}
    explored = 0
    peak_frontier = 1
    timed_out = False

    while frontier:
        if explored & 1023 == 0 and time.perf_counter() > deadline:
            timed_out = True
            break
        _, _, _, state = heapq.heappop(frontier)
        explored += 1
        if state == puzzle.goal:
            states, moves = _reconstruct_path(came_from, state)
            return SolverResult(
                algorithm=algorithm_name,
                puzzle_type="sliding",
                solved=True,
                solution={"states": states, "moves": moves},
                nodes_explored=explored,
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
                path_length=len(moves),
                peak_frontier=peak_frontier,
                extra={"initial_h": h0},
            )
        cur_g = best_g[state]
        for nxt, move in puzzle.neighbors(state):
            ng = cur_g + 1
            if nxt not in best_g or ng < best_g[nxt]:
                best_g[nxt] = ng
                came_from[nxt] = (state, move)
                h = heuristic(nxt, puzzle.goal)
                f = g_weight * ng + h
                counter += 1
                heapq.heappush(frontier, (f, h, counter, nxt))
        if len(frontier) > peak_frontier:
            peak_frontier = len(frontier)

    return SolverResult(
        algorithm=algorithm_name,
        puzzle_type="sliding",
        solved=False,
        nodes_explored=explored,
        runtime_ms=(time.perf_counter() - t0) * 1000.0,
        timed_out=timed_out,
        peak_frontier=peak_frontier,
    )


def solve_greedy_manhattan(
    start: State | list[int],
    goal: State = DEFAULT_GOAL_8,
    timeout_s: float = 5.0,
) -> SolverResult:
    """Greedy Best-First Search using Manhattan distance (fast, non-optimal)."""
    return _best_first_search(
        start, goal, "Greedy Best-First (Manhattan)", h_manhattan, g_weight=0, timeout_s=timeout_s
    )


def solve_astar_misplaced(
    start: State | list[int],
    goal: State = DEFAULT_GOAL_8,
    timeout_s: float = 5.0,
) -> SolverResult:
    """A* search with Misplaced Tiles admissible heuristic."""
    return _best_first_search(
        start, goal, "A* (Misplaced Tiles)", h_misplaced, g_weight=1, timeout_s=timeout_s
    )


def solve_astar_manhattan(
    start: State | list[int],
    goal: State = DEFAULT_GOAL_8,
    timeout_s: float = 5.0,
) -> SolverResult:
    """A* search with Manhattan Distance admissible heuristic."""
    return _best_first_search(
        start, goal, "A* (Manhattan)", h_manhattan, g_weight=1, timeout_s=timeout_s
    )


def solve_astar_linear_conflict(
    start: State | list[int],
    goal: State = DEFAULT_GOAL_8,
    timeout_s: float = 5.0,
) -> SolverResult:
    """A* search with Linear Conflict admissible heuristic."""
    return _best_first_search(
        start, goal, "A* (Linear Conflict)", h_linear_conflict, g_weight=1, timeout_s=timeout_s
    )


SOLVERS = {
    "bfs": solve_bfs,
    "ids": solve_ids,
    "greedy": solve_greedy_manhattan,
    "astar_misplaced": solve_astar_misplaced,
    "astar_manhattan": solve_astar_manhattan,
    "astar_linear": solve_astar_linear_conflict,
}
