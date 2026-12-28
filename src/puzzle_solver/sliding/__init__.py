"""Sliding Tile (8-Puzzle) state representation, heuristics, and search algorithms."""

from .puzzle import (
    DEFAULT_GOAL_8,
    SlidingPuzzle,
    h_linear_conflict,
    h_manhattan,
    h_misplaced,
    is_solvable,
    validate_state,
)
from .search import (
    SOLVERS,
    solve_astar_linear_conflict,
    solve_astar_manhattan,
    solve_astar_misplaced,
    solve_bfs,
    solve_greedy_manhattan,
    solve_ids,
)

__all__ = [
    "DEFAULT_GOAL_8",
    "SOLVERS",
    "SlidingPuzzle",
    "h_linear_conflict",
    "h_manhattan",
    "h_misplaced",
    "is_solvable",
    "solve_astar_linear_conflict",
    "solve_astar_manhattan",
    "solve_astar_misplaced",
    "solve_bfs",
    "solve_greedy_manhattan",
    "solve_ids",
    "validate_state",
]
