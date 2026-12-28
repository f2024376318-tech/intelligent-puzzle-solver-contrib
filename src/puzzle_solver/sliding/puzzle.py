"""Sliding Tile Puzzle (8-Puzzle / 15-Puzzle) state space and admissible heuristics."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable

from ..models import PuzzleError

State = tuple[int, ...]
DEFAULT_GOAL_8: State = (1, 2, 3, 4, 5, 6, 7, 8, 0)

_MOVES: tuple[tuple[int, int, str], ...] = (
    (-1, 0, "Up"),
    (1, 0, "Down"),
    (0, -1, "Left"),
    (0, 1, "Right"),
)


def validate_state(raw: Iterable[int]) -> tuple[State, int]:
    """Validate a sliding puzzle permutation and return (state_tuple, board_size)."""
    state = tuple(int(x) for x in raw)
    n_sq = len(state)
    size = math.isqrt(n_sq)
    if size * size != n_sq or size < 2:
        raise PuzzleError(f"Expected square tile count (e.g., 9 or 16), got {n_sq}.")
    if set(state) != set(range(n_sq)):
        raise PuzzleError(f"State must contain every tile 0..{n_sq - 1} exactly once.")
    return state, size


def inversion_count(state: State) -> int:
    """Count out-of-order pairs excluding the blank tile (0)."""
    tiles = [t for t in state if t != 0]
    inv = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inv += 1
    return inv


def is_solvable(start: State, goal: State = DEFAULT_GOAL_8) -> bool:
    """Mathematical parity test for N-puzzle solvability (supports odd and even N)."""
    start, size = validate_state(start)
    goal, goal_size = validate_state(goal)
    if size != goal_size:
        return False
    # Remap tiles according to goal positions so arbitrary goals work cleanly
    goal_rank = {tile: idx for idx, tile in enumerate(goal) if tile != 0}
    mapped_start = [goal_rank[t] for t in start if t != 0]
    inv = 0
    for i in range(len(mapped_start)):
        for j in range(i + 1, len(mapped_start)):
            if mapped_start[i] > mapped_start[j]:
                inv += 1
    if size % 2 == 1:
        return inv % 2 == 0
    # Even board width: combine inversion parity with blank row distance from bottom
    start_blank_row = start.index(0) // size
    goal_blank_row = goal.index(0) // size
    return (inv + start_blank_row) % 2 == (0 + goal_blank_row) % 2


def h_misplaced(state: State, goal: State = DEFAULT_GOAL_8) -> int:
    """Admissible heuristic: count of non-blank tiles not in their goal position."""
    return sum(1 for s, g in zip(state, goal) if s != 0 and s != g)


def h_manhattan(state: State, goal: State = DEFAULT_GOAL_8) -> int:
    """Admissible heuristic: sum of L1 distances of all tiles to their goal cells."""
    size = math.isqrt(len(state))
    goal_pos = {tile: (idx // size, idx % size) for idx, tile in enumerate(goal)}
    dist = 0
    for idx, tile in enumerate(state):
        if tile == 0:
            continue
        r, c = idx // size, idx % size
        gr, gc = goal_pos[tile]
        dist += abs(r - gr) + abs(c - gc)
    return dist


def h_linear_conflict(state: State, goal: State = DEFAULT_GOAL_8) -> int:
    """Admissible heuristic dominating Manhattan: Manhattan + 2 * linear conflicts.

    Two tiles conflict if both are in their goal row (or column) and reversed
    relative to their goal ordering; resolving them requires at least 2 extra moves.
    """
    size = math.isqrt(len(state))
    goal_pos = {tile: (idx // size, idx % size) for idx, tile in enumerate(goal)}
    manhattan = 0
    conflicts = 0

    for idx, tile in enumerate(state):
        if tile == 0:
            continue
        r, c = idx // size, idx % size
        gr, gc = goal_pos[tile]
        manhattan += abs(r - gr) + abs(c - gc)

    # Row linear conflicts
    for r in range(size):
        row_tiles = []
        for c in range(size):
            tile = state[r * size + c]
            if tile != 0 and goal_pos[tile][0] == r:
                row_tiles.append(goal_pos[tile][1])
        for i in range(len(row_tiles)):
            for j in range(i + 1, len(row_tiles)):
                if row_tiles[i] > row_tiles[j]:
                    conflicts += 1

    # Column linear conflicts
    for c in range(size):
        col_tiles = []
        for r in range(size):
            tile = state[r * size + c]
            if tile != 0 and goal_pos[tile][1] == c:
                col_tiles.append(goal_pos[tile][0])
        for i in range(len(col_tiles)):
            for j in range(i + 1, len(col_tiles)):
                if col_tiles[i] > col_tiles[j]:
                    conflicts += 1

    return manhattan + 2 * conflicts


@dataclass(frozen=True, slots=True)
class SlidingPuzzle:
    """Immutable sliding tile puzzle specification."""

    start: State
    goal: State = DEFAULT_GOAL_8

    def __post_init__(self) -> None:
        s, sz = validate_state(self.start)
        g, gsz = validate_state(self.goal)
        if sz != gsz:
            raise PuzzleError("Start and goal states must have identical dimensions.")
        object.__setattr__(self, "start", s)
        object.__setattr__(self, "goal", g)

    @property
    def size(self) -> int:
        return math.isqrt(len(self.start))

    def neighbors(self, state: State) -> list[tuple[State, str]]:
        """Generate legal successor states and corresponding move labels."""
        size = self.size
        zero_idx = state.index(0)
        zr, zc = zero_idx // size, zero_idx % size
        out: list[tuple[State, str]] = []
        for dr, dc, move in _MOVES:
            nr, nc = zr + dr, zc + dc
            if 0 <= nr < size and 0 <= nc < size:
                n_idx = nr * size + nc
                lst = list(state)
                lst[zero_idx], lst[n_idx] = lst[n_idx], lst[zero_idx]
                # Label describes tile direction (sliding the blank is opposite)
                out.append((tuple(lst), move))
        return out
