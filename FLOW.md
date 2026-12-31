# FLOW.md — System Workflow & End-to-End Data Flow

This document traces how information enters, moves through, is verified by, and exits every component of the **Intelligent Puzzle Solver Suite**.

---

## 1. High-Level Data Flow Diagram

```mermaid
flowchart TD
    IN[Input: 81-char Sudoku / 9-tile State / Integer N] --> VAL[Validation Layer]
    VAL -->|Invalid| ERR[PuzzleError / HTTP 400 / CLI Exit 2]
    VAL -->|Valid| ROUTE{Requested Operation}

    ROUTE -->|Hint| LE[LogicEngine Forward-Chaining]
    LE -->|Rule Fired| HINT[Structured Hint Level 1-3]
    LE -->|Stuck| AC3F[AC-3 CSP Fallback]
    AC3F --> HINT

    ROUTE -->|Solve / Compare| ENGINE{Domain Engine}
    ENGINE -->|Sudoku| S_ENG[Naive / CSP-FC / AC-3 / Logic+CSP / DLX / DPLL SAT]
    ENGINE -->|8-Puzzle| P_ENG[Parity Check -> BFS / IDS / Greedy / A* Heuristics]
    ENGINE -->|N-Queens| Q_ENG[Naive / CSP-MRV+FC / Min-Conflicts]

    S_ENG --> VER[Post-Solve Solution Verifier]
    P_ENG --> VER
    Q_ENG --> VER
    VER --> RES[SolverResult Envelope]

    RES --> CLI_OUT[CLI ASCII Table / Grid]
    RES --> API_OUT[JSON HTTP Response -> Web Studio]
    RES --> BENCH_OUT[JSON / CSV / Markdown / SVG Charts]
```

---

## 2. Step-by-Step Pipeline Walkthrough

### A. Sudoku Solve Flow
1. **Input Parsing (`sudoku/board.py:parse_grid`):** Accepts an 81-character string (`0`/`.` for blanks) or a 9×9 integer matrix.
2. **Consistency Check (`is_consistent` / `find_conflicts`):** Uses bitmasks across all 27 units (9 rows, 9 cols, 9 boxes) to reject duplicate givens before search begins.
3. **Solver Execution:**
   - **Naive Backtracking:** Row-major empty cell scan, tries digits 1–9 with `validate_move`.
   - **CSP (MRV + Degree + LCV + FC):** Builds candidate domains, selects the unassigned cell with fewest legal values (highest peer degree tie-break), orders values by fewest peer eliminations, and prunes peers via Forward Checking.
   - **CSP (AC-3 + MRV + LCV):** Runs initial AC-3 propagation over all arcs `(xi, xj)` and maintains arc consistency after every tentative assignment.
   - **Hybrid (Logic + AC-3 CSP):** Runs `LogicEngine.propagate_all()` to apply human-readable deductions until fixed point; only invokes AC-3 CSP if empty cells remain.
   - **Algorithm X (DLX):** Constructs a 324-column Exact Cover binary matrix and executes recursive cover/uncover backtracking with the S-heuristic.
   - **DPLL SAT (CNF):** Encodes the board into 729 Boolean variables and ~11,988+ clauses, then runs iterative unit propagation and shortest-clause branching.
4. **Trace Recording (Optional):** When `record_steps=True`, solvers record `SearchStep` entries (`assign`, `deduce`, `propagate`, `backtrack`) for live animation in the web UI.
5. **Post-Solve Verification (`is_valid_solution`):** Confirms every cell is non-zero, every unit has digits 1–9 exactly once, and all original givens are preserved.

### B. Explainable Hint Flow
1. `explain_next_hint(grid, max_level)` initializes a `LogicEngine`.
2. Rules are tried in ascending conceptual difficulty: `Naked Single` → `Hidden Single` → `Naked Pair` → `Pointing Candidates` → `Box-Line Reduction` → `Hidden Pair`.
3. Verbosity filter shapes the `Hint`:
   - **Level 1:** Highlights the focus region/cells only.
   - **Level 2:** Names the logical rule and unit scope without revealing the forced digit.
   - **Level 3:** Reveals the exact digit (or eliminations) with a natural-language proof referencing peer cells.
4. If no local rule applies, `explain_next_hint` invokes `solve_ac3_csp` and labels the hint transparently as `CSP Deduction (AC-3 Fallback)`.

### C. 8-Puzzle Search Flow
1. `validate_state` confirms a square permutation containing `0..N²-1` exactly once.
2. `is_solvable` checks generalized inversion parity against the goal state in O(N²). Unsolvable inputs fail fast with `reason: "Unsolvable parity"`.
3. Search algorithm (`bfs`, `ids`, `greedy`, `astar_misplaced`, `astar_manhattan`, `astar_linear`) expands legal tile moves using a FIFO queue, depth-limited stack, or min-heap priority queue ordered by `f = g_weight * g + h`.
4. Path reconstruction walks `came_from` pointers back to the start state and returns both `states` and `moves` arrays for playback.

### D. N-Queens Flow
1. Validates positive integer `N` (handles impossible cases `N=2, 3` explicitly).
2. Solves using Naive Backtracking, CSP (`MRV + Forward Checking`), or `Min-Conflicts` (deterministic RNG seed `42`).
3. Verifies row/column/diagonal uniqueness via `is_valid_nqueens`.

### E. Web Studio & API Flow
- `src/puzzle_solver/web/server.py` serves static files from `web/static/` and exposes:
  - `GET /api/health`
  - `GET /api/presets`
  - `GET /api/benchmarks`
  - `POST /api/sudoku/solve` | `/compare` | `/hint` | `/validate`
  - `POST /api/sliding/solve` | `/compare`
  - `POST /api/nqueens/solve` | `/compare`
- All API errors return clean JSON `{"error": "..."}` with appropriate HTTP status codes (`400`, `404`, `500`).

### F. Benchmark Pipeline Flow
- `scripts/run_benchmarks.py` loads all datasets from `data/puzzles/`, runs every solver with a bounded timeout (`2.0s`), aggregates solve rate / runtime / nodes / backtracks / path length, and outputs:
  - `results/benchmark_results.json`
  - `results/benchmark_results.csv`
  - `results/BENCHMARK_REPORT.md`
  - `results/charts/*.svg`
