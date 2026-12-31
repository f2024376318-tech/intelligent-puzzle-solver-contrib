# DECISIONS.md — Architectural & Algorithmic Decision Record

This file documents significant technical choices, alternatives considered, and trade-offs made while building the **Intelligent Puzzle Solver Suite (CCP C02)**. It serves as the primary engineering log for code review and viva defense.

---

## ADR-001: Pure Python Standard Library Core
- **Decision:** Implement all solvers, the HTTP API server, and the SVG chart generator using only the Python 3.10+ standard library (`pytest` only for tests).
- **Alternatives Considered:** OR-Tools, python-sat (`pysat`), FastAPI + React + Node build pipeline, matplotlib.
- **Rationale:** Zero platform-specific C++ wheel failures on evaluators' machines, complete transparency of every algorithm line during the individual viva (no black-box solver calls), and instant reproducibility (`pip install -r requirements.txt`).
- **Trade-off:** Our pure-Python DPLL SAT solver is orders of magnitude slower than compiled C++ solvers like MiniSat/CaDiCaL on hard Sudoku instances — which we explicitly measure and report in `results/BENCHMARK_REPORT.md`.

## ADR-002: Multi-Puzzle Suite (Sudoku + 8-Puzzle + N-Queens)
- **Decision:** Include Sudoku (primary), 8-Puzzle (state-space search), and N-Queens (scalability CSP) behind one unified `SolverResult` schema.
- **Alternatives Considered:** Sudoku-only solver suite.
- **Rationale:** Sudoku naturally demonstrates CSP and deductive Logic/KR, while the 8-Puzzle makes **uninformed vs. informed search (BFS, IDS, Greedy, A\*)** and **heuristic admissibility/dominance** concrete and provably optimal. N-Queens visually highlights the asymptotic gap between naive backtracking, MRV + Forward Checking, and Min-Conflicts local search.
- **Trade-off:** Broader surface area requiring disciplined modularization and more tests (36 total).

## ADR-003: Separate Deductive Logic Engine from Search Solvers
- **Decision:** Implement `LogicEngine` (`sudoku/logic_engine.py`) with 6 explicit human-readable rules (Naked Single, Hidden Single, Naked Pair, Pointing Candidates, Box-Line Reduction, Hidden Pair) returning structured `Hint` objects with proof strings.
- **Alternatives Considered:** Deriving hints by peeking at a backtracking solution.
- **Rationale:** Peeking at a solution provides an answer, not an explanation. A forward-chaining rule engine genuinely implements **Logic & Knowledge Representation**, gives progressive Level 1/2/3 hints, and combines naturally with AC-3 into our **Hybrid (Logic + AC-3 CSP)** solver (lowest average node count at 278.8 nodes!).
- **Trade-off:** Extremely hard/evil puzzles (*AI Escargot*, *Inkala 2012*) require rules beyond pairs/locked candidates (e.g., X-Wing, Swordfish, forcing chains), so `explain_next_hint` gracefully falls back to AC-3 CSP deduction when pure logic reaches a fixed point.

## ADR-004: Track Explicit `assigned` Set in CSP Solvers (Bug Fix)
- **Decision:** Pass an explicit `assigned: set[Coord]` into `_select_mrv_degree` and `_order_lcv` rather than inferring assignment from `len(domain) == 1`.
- **Context / Discovery:** During initial benchmarking, `solve_csp_mrv_fc` returned `0/8` solved even though it found candidate completions. Root cause: when Forward Checking pruned two peer cells down to the same singleton `{d}`, skipping all `len == 1` cells allowed `search()` to terminate without detecting the hidden peer conflict, which was then correctly caught by `is_valid_solution`.
- **Outcome:** Tracking `assigned` explicitly fixed correctness immediately (`6/8` within 2s timeout for FC, `8/8` for AC-3), verified by cross-checking outputs against DLX and naive backtracking.

## ADR-005: Independent Exploration — Algorithm X (DLX) + DPLL SAT (CNF)
- **Decision:** Implement both **Knuth's Algorithm X with Dancing Links** (324-column Exact Cover) and a **pure-Python CNF DPLL SAT solver** (729 Boolean variables).
- **Rationale:** Both techniques go well beyond introductory AI lectures and illustrate **representation choice**:
  - Exact Cover (DLX) excels at Sudoku because every constraint maps to O(1) doubly-linked-list cover/uncover operations (8/8 solved, **13.8 ms avg**).
  - General CNF SAT is maximally expressive across NP-complete problems, but naive linear clause scanning in Python creates heavy overhead on 11,988+ clauses (6/8 solved, **1,606 ms avg**).

## ADR-006: Mathematical Parity Validation for 8-Puzzle
- **Decision:** Validate every 8-puzzle input using generalized inversion-count parity (`is_solvable`) before launching BFS, IDS, or A\*.
- **Context / Discovery:** An initial preset (`[2, 8, 3, 1, 6, 4, 7, 0, 5]`) is solvable for the *spiral* goal, not the row-major goal `[1..8, 0]`. Our parity check caught it immediately. We replaced it with a BFS-verified exact optimal depth-16 instance (`[8, 7, 2, 5, 0, 3, 1, 4, 6]`) and kept `[1, 2, 3, 4, 5, 6, 8, 7, 0]` as an explicit edge-case test.

## ADR-007: Standardized Timeout & Zero-Dependency SVG Charts
- **Decision:** Enforce a bounded per-instance timeout (default `2.0s` in benchmarks, `4.0s` in UI) and generate standalone SVG charts (`benchmarks/charts.py`).
- **Rationale:** Prevents exponential baseline algorithms (Naive Backtracking on *Inkala 2012*, or IDS on depth 20) from freezing demos, while clearly recording timeouts as failure evidence in JSON/CSV/Markdown. SVG charts render crisply at any zoom level with zero external image dependencies.
