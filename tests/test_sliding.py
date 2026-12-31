"""Unit tests for Sliding Tile (8-Puzzle) solvability, heuristics, and search algorithms."""

import pytest

from puzzle_solver.models import PuzzleError
from puzzle_solver.sliding import (
    DEFAULT_GOAL_8,
    h_linear_conflict,
    h_manhattan,
    h_misplaced,
    is_solvable,
    solve_astar_linear_conflict,
    solve_astar_manhattan,
    solve_astar_misplaced,
    solve_bfs,
    solve_greedy_manhattan,
    solve_ids,
    validate_state,
)


def test_validate_state_errors():
    with pytest.raises(PuzzleError):
        validate_state([1, 2, 3])
    with pytest.raises(PuzzleError):
        validate_state([1, 1, 2, 3, 4, 5, 6, 7, 0])


def test_solvability_parity():
    assert is_solvable([1, 2, 3, 4, 5, 6, 7, 8, 0]) is True
    assert is_solvable([1, 2, 3, 5, 0, 6, 4, 7, 8]) is True
    assert is_solvable([1, 2, 3, 4, 5, 6, 8, 7, 0]) is False


def test_unsolvable_returns_false_quickly():
    res = solve_astar_linear_conflict([1, 2, 3, 4, 5, 6, 8, 7, 0])
    assert res.solved is False
    assert res.extra.get("reason") == "Unsolvable parity"


def test_heuristic_dominance_and_admissibility():
    state = (4, 1, 2, 7, 5, 3, 0, 8, 6)
    opt = solve_bfs(state).path_length
    assert h_misplaced(state) <= h_manhattan(state) <= h_linear_conflict(state) <= opt


def test_astar_heuristics_match_bfs_optimal_path():
    state = (4, 1, 2, 7, 5, 3, 0, 8, 6)
    r_bfs = solve_bfs(state)
    r_ids = solve_ids(state)
    r_mis = solve_astar_misplaced(state)
    r_man = solve_astar_manhattan(state)
    r_lin = solve_astar_linear_conflict(state)
    r_grd = solve_greedy_manhattan(state)

    assert all(r.solved for r in (r_bfs, r_ids, r_mis, r_man, r_lin, r_grd))
    assert r_bfs.path_length == r_ids.path_length == r_mis.path_length == r_man.path_length == r_lin.path_length
    assert r_lin.nodes_explored <= r_man.nodes_explored <= r_mis.nodes_explored <= r_bfs.nodes_explored


def test_depth_16_solved_optimally():
    state = (8, 7, 2, 5, 0, 3, 1, 4, 6)
    res = solve_astar_linear_conflict(state)
    assert res.solved is True
    assert res.path_length == 16
    assert tuple(res.solution["states"][-1]) == DEFAULT_GOAL_8
