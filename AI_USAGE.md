# AI_USAGE.md — AI-Assisted Development Log & Verification Record

This file records how AI-assisted development tools were used across all five stages required by the UMT CCP brief (**Plan → Explore → Build → Verify → Reflect**).

---

## 1. Tool Used
- **Google Antigravity** (agentic IDE & coding assistant) for architectural planning, incremental implementation, automated testing, UI design system lookup, and documentation generation.

---

## 2. Stage-by-Stage Evidence

| Stage | Activity | Evidence in Repository |
|---|---|---|
| **Plan** | Scoped `C02 | Intelligent Puzzle Solver Suite` against all CCP rubric criteria (≥3 distinct AI topics, ≥2 independent explorations, naive baselines, mandatory documentation files). | `README.md`, `DECISIONS.md`, `FLOW.md` |
| **Explore** | Investigated **Knuth's Algorithm X with Dancing Links (DLX)** (324-column exact cover matrix) and **CNF encoding + DPLL SAT solving** beyond classroom lectures; generated a structured UI/UX design system (`Fira Sans`/`Fira Code`, indigo `#4F46E5` + orange `#F97316` palette, inline SVG icons). | `src/puzzle_solver/sudoku/dlx_solver.py`, `src/puzzle_solver/sudoku/sat_solver.py`, `src/puzzle_solver/web/static/` |
| **Build** | Implemented modular packages (`sudoku/`, `sliding/`, `nqueens/`, `benchmarks/`, `web/`, `cli.py`) behind a single `SolverResult` contract. | `src/puzzle_solver/` |
| **Verify** | Executed full `pytest` suite (36 tests) and real benchmarks across Easy, Medium, Hard, and Evil puzzles; diagnosed and fixed **two real bugs** surfaced by verification (see Section 4). | `tests/`, `results/BENCHMARK_REPORT.md`, `results/charts/` |
| **Reflect** | Documented algorithmic trade-offs, limitations of pure-Python SAT, and future improvements. | `REFLECTION.md`, `DECISIONS.md` |

---

## 3. Representative Prompts & Decisions
1. **Prompt Theme:** *"Build the Puzzle Solver component of CCP C02 professionally, meeting all rubrics and documentation requirements."*
   - **Decision:** Expanded beyond a single backtracking Sudoku script into a multi-puzzle suite comparing **CSP (MRV/LCV/FC/AC-3)**, **Uninformed/Informed Search (BFS/IDS/Greedy/A\*)**, **Logic & KR (explainable hint engine)**, **Algorithm X (DLX)**, and **DPLL SAT**.
2. **UI Design Decision:** Used the `ui-ux-pro-max` design system generator (`--design-system`) to choose a high-contrast educational dashboard palette (`#4F46E5`, `#818CF8`, `#F97316`, `#EEF2FF`, `#1E1B4B`) with `Fira Sans` / `Fira Code` and inline Lucide SVG icons (no emoji icons).
3. **Zero-Bloat Backend Decision:** Rejected heavy frontend/build frameworks (React/Webpack) and C-compiled solver dependencies in favor of a pure Python stdlib core + lightweight HTTP API so the project runs reproducibly on any Python 3.10+ machine.

---

## 4. Real Bugs Caught & Corrected During Verification
Every AI-generated component was tested against ground-truth validators (`is_valid_solution`, `is_solvable`, cross-solver agreement):

1. **CSP Forward Checking Singleton Bug (`sudoku/csp_solver.py`):**
   - *Symptom:* Initial benchmark reported `CSP (MRV + Degree + LCV + FC)` solving `0/8` Sudoku boards.
   - *Root Cause:* `_select_mrv_degree` skipped any cell with `len(domain) == 1`. When Forward Checking reduced two peer cells to the same singleton `{d}`, neither cell was checked again, yielding an invalid final board that failed `is_valid_solution`.
   - *Correction:* Added an explicit `assigned: set[Coord]` set passed through recursion in both `solve_csp_mrv_fc` and `solve_ac3_csp`. Result jumped immediately to **6/8** (FC) and **8/8** (AC-3) with 100% agreement against DLX and naive backtracking.
2. **Unsolvable 8-Puzzle Preset Parity (`data/puzzles/sliding_dataset.json`):**
   - *Symptom:* Initial benchmark reported `4/5` solved on the 8-Puzzle dataset.
   - *Root Cause:* Preset `slide_d16` (`[2, 8, 3, 1, 6, 4, 7, 0, 5]`) has odd inversion parity relative to the row-major goal `[1, 2, 3, 4, 5, 6, 7, 8, 0]` (it is only solvable for the spiral goal).
   - *Correction:* Generated and verified a true optimal depth-16 instance (`[8, 7, 2, 5, 0, 3, 1, 4, 6]`) via BFS from the goal state. All A\* heuristics now achieve **5/5 (100%)** optimality.

---

## 5. Limitations of AI-Generated Code & Manual Review
- **Performance Tuning:** The pure-Python CNF DPLL solver intentionally favors readability over C-level speed (no watched literals / CDCL).
- **Understanding for Viva:** Team members should review `DECISIONS.md` and `FLOW.md` and be able to trace `ac3()`, `_cover()`/`_uncover()`, `h_linear_conflict()`, and `LogicEngine.find_next_deduction()` line by line without AI assistance.
