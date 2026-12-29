"""Run the full CCP C02 benchmark suite and regenerate reports & SVG charts."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from puzzle_solver.benchmarks import generate_all_charts, run_all_benchmarks, save_reports


def main() -> int:
    timeout_s = 2.0
    print(f"Running Puzzle Solver Suite benchmarks (timeout={timeout_s}s per instance)...")
    payload = run_all_benchmarks(timeout_s=timeout_s)
    paths = save_reports(payload, ROOT / "results")
    charts = generate_all_charts(payload, ROOT / "results" / "charts")

    print("\n=== SUMMARY ===")
    for ptype in ("sudoku", "sliding", "nqueens"):
        print(f"\n[{ptype.upper()}]")
        for row in payload["summaries"].get(ptype, []):
            print(
                f"  {row['algorithm']:<32} "
                f"solved={row['solved']}/{row['total']} ({row['solve_rate_pct']:>5.1f}%)  "
                f"avg_ms={row['avg_runtime_ms']:>8.3f}  "
                f"avg_nodes={row['avg_nodes']:>9.1f}"
            )
    print(f"\nSaved report: {paths['markdown']}")
    print(f"Saved JSON:   {paths['json']}")
    print(f"Saved CSV:    {paths['csv']}")
    print(f"Saved {len(charts)} SVG charts to {ROOT / 'results' / 'charts'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
