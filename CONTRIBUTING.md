# CONTRIBUTING.md — Team Responsibilities & Contributions

> **Course:** Introduction to Artificial Intelligence (5th Semester) — UMT School of Artificial Intelligence  
> **Project:** Complex Computing Problem (CCP) — **C02 | Intelligent Puzzle Solver Suite**  
> **Work Split:** 50% / 50% across both team members  
> *(Note: The CCP brief lists 3 members per team; confirm approval for a 2-member group with instructor Maryam Afzal.)*

## Team Breakdown

### Aleesha Naz (`F2024376318`) — 50% Contribution
- **Focus Area:** Sudoku CSP, Logic Inference Engine, Advanced Solvers & CLI
- **Components:**
  - `src/puzzle_solver/models.py` — shared `SolverResult`, `Hint`, `SearchStep`, and `PuzzleError` contracts.
  - `src/puzzle_solver/sudoku/board.py` — board parsing, bitmask consistency checks, candidate domains, and conflict detection.
  - `src/puzzle_solver/sudoku/logic_engine.py` — forward-chaining deductive engine (6 rules) & Level 1–3 explainable hint generator.
  - `src/puzzle_solver/sudoku/csp_solver.py` — Naive Backtracking baseline, `MRV + Degree + LCV + Forward Checking`, AC-3 Arc Consistency, and Hybrid (`Logic + AC-3`).
  - `src/puzzle_solver/sudoku/dlx_solver.py` & `sat_solver.py` — Algorithm X (Dancing Links) and CNF DPLL SAT solver.
  - `src/puzzle_solver/cli.py` & `tests/test_sudoku.py` — CLI entry point and Sudoku test suite.

### Khunsha Shahbaz (`F2024376073`) — 50% Contribution
- **Focus Area:** State-Space Search, N-Queens CSP, Benchmarking, Web Studio & QA
- **Components:**
  - `src/puzzle_solver/sliding/puzzle.py` — N-puzzle state space, generalized inversion-parity solvability check, and 3 admissible heuristics (Misplaced, Manhattan, Linear Conflict).
  - `src/puzzle_solver/sliding/search.py` — BFS, IDS, Greedy Best-First, and A\* search algorithms.
  - `src/puzzle_solver/nqueens/solver.py` — Naive Backtracking, CSP (`MRV + FC`), and Min-Conflicts local search.
  - `data/puzzles/*.json` — curated benchmark datasets across Easy, Medium, Hard, Evil, and edge cases.
  - `src/puzzle_solver/benchmarks/{runner.py,charts.py}` & `scripts/run_benchmarks.py` — benchmark runner, CSV/JSON/Markdown reporting, and SVG chart generator.
  - `src/puzzle_solver/web/` — stdlib HTTP JSON API server and interactive Puzzle Solver Studio frontend (`index.html`, `styles.css`, `app.js`).
  - `tests/test_sliding.py`, `tests/test_nqueens.py`, `tests/test_api.py` — search, N-Queens, and API test suites.

---

## Shared Responsibilities
- Joint architecture review, documentation (`README.md`, `DECISIONS.md`, `FLOW.md`, `AI_USAGE.md`, `REFLECTION.md`), live demonstration, and individual viva preparation.
- Both members must understand the entire codebase and use their own GitHub accounts for commits and pull requests.
