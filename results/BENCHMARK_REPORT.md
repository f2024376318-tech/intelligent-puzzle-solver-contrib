# Benchmark & Baseline Comparison Report

Generated: `2026-12-30T18:31:25.686465+00:00` | Per-instance timeout: `2.0s`

## Sudoku Solvers (Baseline: Naive Backtracking)

| Algorithm | Solved | Timeouts | Avg Runtime (ms) | Avg Nodes | Avg Backtracks |
|---|---:|---:|---:|---:|---:|
| Algorithm X (DLX) | 8/8 (100.0%) | 0 | 13.797 | 360.6 | 279.6 |
| Hybrid (Logic + AC-3 CSP) | 8/8 (100.0%) | 0 | 105.613 | 278.8 | 157.4 |
| CSP (AC-3 + MRV + LCV) | 8/8 (100.0%) | 0 | 528.509 | 1394.6 | 923.2 |
| CSP (MRV + Degree + LCV + FC) | 6/8 (75.0%) | 2 | 720.349 | 2141.5 | 1828.0 |
| DPLL SAT (CNF) | 6/8 (75.0%) | 2 | 1605.973 | 7.5 | 4.0 |
| Naive Backtracking | 5/8 (62.5%) | 3 | 994.546 | 278603.2 | 30931.1 |

## 8-Puzzle / Sliding Tile Search (Baseline: BFS)

| Algorithm | Solved | Timeouts | Avg Runtime (ms) | Avg Nodes | Avg Path Len |
|---|---:|---:|---:|---:|---:|
| A* (Manhattan) | 5/5 (100.0%) | 0 | 1.866 | 38.6 | 10.80 |
| A* (Linear Conflict) | 5/5 (100.0%) | 0 | 2.227 | 28.2 | 10.80 |
| Greedy Best-First (Manhattan) | 5/5 (100.0%) | 0 | 9.572 | 202.6 | 26.00 |
| A* (Misplaced Tiles) | 5/5 (100.0%) | 0 | 11.550 | 591.2 | 10.80 |
| BFS | 5/5 (100.0%) | 0 | 156.181 | 12990.0 | 10.80 |
| IDS (Iterative Deepening) | 4/5 (80.0%) | 1 | 476.271 | 66917.6 | 8.50 |

## N-Queens CSP Solvers (Baseline: Naive Backtracking)

| Algorithm | Solved | Timeouts | Avg Runtime (ms) | Avg Nodes | Avg Backtracks |
|---|---:|---:|---:|---:|---:|
| CSP (MRV + FC) | 5/5 (100.0%) | 0 | 1.347 | 85.0 | 73.0 |
| Min-Conflicts | 5/5 (100.0%) | 0 | 3.105 | 64.4 | 0.0 |
| Naive Backtracking | 4/5 (80.0%) | 1 | 494.310 | 170356.8 | 8948.6 |

## Per-Instance Detail

| Puzzle | Instance | Difficulty | Algorithm | Status | Runtime (ms) | Nodes |
|---|---|---|---|---|---:|---:|
| sudoku | Classic Starter | easy | Naive Backtracking | Solved | 95.776 | 37652 |
| sudoku | Classic Starter | easy | CSP (MRV + Degree + LCV + FC) | Solved | 8.872 | 51 |
| sudoku | Classic Starter | easy | CSP (AC-3 + MRV + LCV) | Solved | 14.998 | 51 |
| sudoku | Classic Starter | easy | Hybrid (Logic + AC-3 CSP) | Solved | 2.213 | 51 |
| sudoku | Classic Starter | easy | Algorithm X (DLX) | Solved | 6.434 | 81 |
| sudoku | Classic Starter | easy | DPLL SAT (CNF) | Solved | 1313.375 | 0 |
| sudoku | Symmetric Morning | easy | Naive Backtracking | Solved | 6.068 | 1605 |
| sudoku | Symmetric Morning | easy | CSP (MRV + Degree + LCV + FC) | Solved | 14.890 | 49 |
| sudoku | Symmetric Morning | easy | CSP (AC-3 + MRV + LCV) | Solved | 19.174 | 49 |
| sudoku | Symmetric Morning | easy | Hybrid (Logic + AC-3 CSP) | Solved | 7.601 | 49 |
| sudoku | Symmetric Morning | easy | Algorithm X (DLX) | Solved | 9.079 | 81 |
| sudoku | Symmetric Morning | easy | DPLL SAT (CNF) | Solved | 1543.191 | 0 |
| sudoku | Norvig Medium | medium | Naive Backtracking | Solved | 638.855 | 170978 |
| sudoku | Norvig Medium | medium | CSP (MRV + Degree + LCV + FC) | Solved | 12.018 | 94 |
| sudoku | Norvig Medium | medium | CSP (AC-3 + MRV + LCV) | Solved | 13.090 | 63 |
| sudoku | Norvig Medium | medium | Hybrid (Logic + AC-3 CSP) | Solved | 4.682 | 53 |
| sudoku | Norvig Medium | medium | Algorithm X (DLX) | Solved | 3.160 | 81 |
| sudoku | Norvig Medium | medium | DPLL SAT (CNF) | Solved | 1264.094 | 0 |
| sudoku | Balanced Logic | medium | Naive Backtracking | Solved | 756.510 | 121524 |
| sudoku | Balanced Logic | medium | CSP (MRV + Degree + LCV + FC) | Solved | 85.298 | 68 |
| sudoku | Balanced Logic | medium | CSP (AC-3 + MRV + LCV) | Solved | 77.611 | 57 |
| sudoku | Balanced Logic | medium | Hybrid (Logic + AC-3 CSP) | Solved | 35.098 | 58 |
| sudoku | Balanced Logic | medium | Algorithm X (DLX) | Solved | 12.471 | 120 |
| sudoku | Balanced Logic | medium | DPLL SAT (CNF) | Timeout | 2821.471 | 1 |
| sudoku | Norvig Hard 1 | hard | Naive Backtracking | Timeout | 2046.045 | 548864 |
| sudoku | Norvig Hard 1 | hard | CSP (MRV + Degree + LCV + FC) | Solved | 792.140 | 2400 |
| sudoku | Norvig Hard 1 | hard | CSP (AC-3 + MRV + LCV) | Solved | 864.473 | 1243 |
| sudoku | Norvig Hard 1 | hard | Hybrid (Logic + AC-3 CSP) | Solved | 44.453 | 72 |
| sudoku | Norvig Hard 1 | hard | Algorithm X (DLX) | Solved | 16.283 | 144 |
| sudoku | Norvig Hard 1 | hard | DPLL SAT (CNF) | Solved | 1661.257 | 36 |
| sudoku | Top95 #01 | hard | Naive Backtracking | Timeout | 2059.722 | 937984 |
| sudoku | Top95 #01 | hard | CSP (MRV + Degree + LCV + FC) | Timeout | 2379.256 | 9216 |
| sudoku | Top95 #01 | hard | CSP (AC-3 + MRV + LCV) | Solved | 2046.089 | 7851 |
| sudoku | Top95 #01 | hard | Hybrid (Logic + AC-3 CSP) | Solved | 5.081 | 64 |
| sudoku | Top95 #01 | hard | Algorithm X (DLX) | Solved | 2.872 | 81 |
| sudoku | Top95 #01 | hard | DPLL SAT (CNF) | Solved | 1034.774 | 0 |
| sudoku | AI Escargot (Inkala 2006) | evil | Naive Backtracking | Solved | 221.748 | 80491 |
| sudoku | AI Escargot (Inkala 2006) | evil | CSP (MRV + Degree + LCV + FC) | Solved | 401.072 | 1158 |
| sudoku | AI Escargot (Inkala 2006) | evil | CSP (AC-3 + MRV + LCV) | Solved | 145.758 | 383 |
| sudoku | AI Escargot (Inkala 2006) | evil | Hybrid (Logic + AC-3 CSP) | Solved | 186.280 | 423 |
| sudoku | AI Escargot (Inkala 2006) | evil | Algorithm X (DLX) | Solved | 12.356 | 196 |
| sudoku | AI Escargot (Inkala 2006) | evil | DPLL SAT (CNF) | Solved | 1171.215 | 9 |
| sudoku | World's Hardest (Inkala 2012) | evil | Naive Backtracking | Timeout | 2131.646 | 329728 |
| sudoku | World's Hardest (Inkala 2012) | evil | CSP (MRV + Degree + LCV + FC) | Timeout | 2069.241 | 4096 |
| sudoku | World's Hardest (Inkala 2012) | evil | CSP (AC-3 + MRV + LCV) | Solved | 1046.876 | 1460 |
| sudoku | World's Hardest (Inkala 2012) | evil | Hybrid (Logic + AC-3 CSP) | Solved | 559.496 | 1460 |
| sudoku | World's Hardest (Inkala 2012) | evil | Algorithm X (DLX) | Solved | 47.722 | 2101 |
| sudoku | World's Hardest (Inkala 2012) | evil | DPLL SAT (CNF) | Timeout | 2038.406 | 14 |
| sliding | Shallow Shuffle (Depth ~4) | easy | BFS | Solved | 0.617 | 33 |
| sliding | Shallow Shuffle (Depth ~4) | easy | IDS (Iterative Deepening) | Solved | 0.673 | 68 |
| sliding | Shallow Shuffle (Depth ~4) | easy | Greedy Best-First (Manhattan) | Solved | 0.260 | 5 |
| sliding | Shallow Shuffle (Depth ~4) | easy | A* (Misplaced Tiles) | Solved | 0.262 | 5 |
| sliding | Shallow Shuffle (Depth ~4) | easy | A* (Manhattan) | Solved | 0.302 | 5 |
| sliding | Shallow Shuffle (Depth ~4) | easy | A* (Linear Conflict) | Solved | 0.728 | 5 |
| sliding | Short Shuffle (Depth ~8) | easy | BFS | Solved | 3.560 | 311 |
| sliding | Short Shuffle (Depth ~8) | easy | IDS (Iterative Deepening) | Solved | 7.050 | 794 |
| sliding | Short Shuffle (Depth ~8) | easy | Greedy Best-First (Manhattan) | Solved | 2.825 | 25 |
| sliding | Short Shuffle (Depth ~8) | easy | A* (Misplaced Tiles) | Solved | 0.534 | 19 |
| sliding | Short Shuffle (Depth ~8) | easy | A* (Manhattan) | Solved | 0.558 | 13 |
| sliding | Short Shuffle (Depth ~8) | easy | A* (Linear Conflict) | Solved | 1.816 | 13 |
| sliding | Medium Shuffle (Depth ~12) | medium | BFS | Solved | 0.649 | 58 |
| sliding | Medium Shuffle (Depth ~12) | medium | IDS (Iterative Deepening) | Solved | 0.496 | 125 |
| sliding | Medium Shuffle (Depth ~12) | medium | Greedy Best-First (Manhattan) | Solved | 0.239 | 7 |
| sliding | Medium Shuffle (Depth ~12) | medium | A* (Misplaced Tiles) | Solved | 0.249 | 7 |
| sliding | Medium Shuffle (Depth ~12) | medium | A* (Manhattan) | Solved | 0.372 | 7 |
| sliding | Medium Shuffle (Depth ~12) | medium | A* (Linear Conflict) | Solved | 0.811 | 7 |
| sliding | Deep Shuffle (Depth 16) | hard | BFS | Solved | 112.431 | 9139 |
| sliding | Deep Shuffle (Depth 16) | hard | IDS (Iterative Deepening) | Solved | 370.809 | 41761 |
| sliding | Deep Shuffle (Depth 16) | hard | Greedy Best-First (Manhattan) | Solved | 14.966 | 366 |
| sliding | Deep Shuffle (Depth 16) | hard | A* (Misplaced Tiles) | Solved | 14.977 | 582 |
| sliding | Deep Shuffle (Depth 16) | hard | A* (Manhattan) | Solved | 4.980 | 76 |
| sliding | Deep Shuffle (Depth 16) | hard | A* (Linear Conflict) | Solved | 3.869 | 42 |
| sliding | Challenging (Depth ~20) | evil | BFS | Solved | 663.646 | 55409 |
| sliding | Challenging (Depth ~20) | evil | IDS (Iterative Deepening) | Timeout | 2002.327 | 291840 |
| sliding | Challenging (Depth ~20) | evil | Greedy Best-First (Manhattan) | Solved | 29.569 | 610 |
| sliding | Challenging (Depth ~20) | evil | A* (Misplaced Tiles) | Solved | 41.730 | 2343 |
| sliding | Challenging (Depth ~20) | evil | A* (Manhattan) | Solved | 3.115 | 92 |
| sliding | Challenging (Depth ~20) | evil | A* (Linear Conflict) | Solved | 3.910 | 74 |
| nqueens | 4-Queens | easy | Naive Backtracking | Solved | 0.065 | 26 |
| nqueens | 4-Queens | easy | CSP (MRV + FC) | Solved | 0.096 | 8 |
| nqueens | 4-Queens | easy | Min-Conflicts | Solved | 0.219 | 13 |
| nqueens | 8-Queens | easy | Naive Backtracking | Solved | 1.567 | 876 |
| nqueens | 8-Queens | easy | CSP (MRV + FC) | Solved | 0.820 | 75 |
| nqueens | 8-Queens | easy | Min-Conflicts | Solved | 2.144 | 111 |
| nqueens | 12-Queens | medium | Naive Backtracking | Solved | 8.012 | 3066 |
| nqueens | 12-Queens | medium | CSP (MRV + FC) | Solved | 1.117 | 153 |
| nqueens | 12-Queens | medium | Min-Conflicts | Solved | 0.343 | 37 |
| nqueens | 16-Queens | hard | Naive Backtracking | Solved | 354.933 | 160712 |
| nqueens | 16-Queens | hard | CSP (MRV + FC) | Solved | 1.088 | 44 |
| nqueens | 16-Queens | hard | Min-Conflicts | Solved | 11.204 | 128 |
| nqueens | 20-Queens | evil | Naive Backtracking | Timeout | 2106.971 | 687104 |
| nqueens | 20-Queens | evil | CSP (MRV + FC) | Solved | 3.616 | 145 |
| nqueens | 20-Queens | evil | Min-Conflicts | Solved | 1.614 | 33 |
