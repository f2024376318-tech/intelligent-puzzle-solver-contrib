"""Intelligent Puzzle Solver Suite (CCP C02).

A modular AI puzzle-solving engine integrating:
- Constraint Satisfaction Problems (CSP): Naive Backtracking, MRV/Degree/LCV, Forward Checking, AC-3
- Uninformed & Informed Search: BFS, DFS, IDS, Greedy Best-First, A* (multiple admissible heuristics)
- Logic & Knowledge Representation: Rule-based deductive inference engine with explainable hints
- Independent Exploration: Knuth's Algorithm X with Dancing Links (DLX) and DPLL SAT solver (CNF)
"""

from .models import Hint, SearchStep, SolverResult, PuzzleError

__all__ = ["Hint", "SearchStep", "SolverResult", "PuzzleError"]
__version__ = "1.0.0"
