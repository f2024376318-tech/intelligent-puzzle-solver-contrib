# AGENTS.md — Repository Context & Engineering Guidelines

This file provides persistent context and conventions for AI coding agents (e.g., Antigravity, Cursor, Claude Code, GitHub Copilot) operating inside the **Intelligent Puzzle Solver Suite (UMT CCP C02)** repository.

## Project Context
- **Course Project:** UMT School of Artificial Intelligence — 5th Semester CCP (`C02 | Intelligent Puzzle Solver Suite`).
- **Core AI Topics:** CSP (MRV/Degree/LCV/FC/AC-3), Uninformed/Informed Search (BFS/IDS/Greedy/A*), Logic & Knowledge Representation (forward-chaining rule engine + hints), plus independent exploration (Algorithm X with Dancing Links and CNF DPLL SAT).
- **Zero-Bloat Core:** All solvers, the benchmark runner, SVG chart generator, and local HTTP web studio use only the **Python 3.10+ standard library**. Do not introduce heavy runtime frameworks unless explicitly requested.

## Repository Layout
- `src/puzzle_solver/models.py` — shared dataclasses (`SolverResult`, `Hint`, `SearchStep`, `PuzzleError`).
- `src/puzzle_solver/sudoku/` — `board.py`, `logic_engine.py`, `csp_solver.py`, `dlx_solver.py`, `sat_solver.py`.
- `src/puzzle_solver/sliding/` — `puzzle.py`, `search.py`.
- `src/puzzle_solver/nqueens/` — `solver.py`.
- `src/puzzle_solver/benchmarks/` — `runner.py`, `charts.py`.
- `src/puzzle_solver/web/` — `server.py` and `static/{index.html,styles.css,app.js}`.
- `src/puzzle_solver/cli.py` — argparse CLI entry point.
- `data/puzzles/` — curated JSON benchmark datasets (do not break JSON schema).
- `tests/` — pytest test suite (keep all tests passing).

## Coding Conventions
1. **Type Annotations:** Use `from __future__ import annotations` and explicit parameter/return types on public functions.
2. **Standardized Output:** Every solver function must return a `SolverResult` with accurate `solved`, `solution`, `nodes_explored`, `backtracks`, `runtime_ms`, and `timed_out` fields.
3. **Timeout Discipline:** Long-running searches must periodically check `time.perf_counter() > deadline` and return `timed_out=True` instead of hanging.
4. **Validation First:** Always validate user input with `parse_grid`, `validate_state`, or `_validate_n` and verify solved outputs (`is_valid_solution`, `is_valid_nqueens`).
5. **UI Standards:** No emoji characters as icons (use inline Lucide SVGs), maintain 4.5:1 contrast with the `#4F46E5` / `#F97316` / `#EEF2FF` / `#1E1B4B` palette, keep `cursor-pointer` on clickable elements, and avoid layout-shifting scale hover transforms.

## Verification Commands
```bash
pytest -v
python scripts/run_benchmarks.py
python -m puzzle_solver serve --no-browser
```

## Safety & Submission Rules
- Never commit API keys, `.env`, virtual environments, or `__pycache__`.
- Never claim performance numbers without running `scripts/run_benchmarks.py` and updating `results/`.
- Any algorithm change must be accompanied by unit tests verifying correctness against the naive baseline or DLX/BFS ground truth.
