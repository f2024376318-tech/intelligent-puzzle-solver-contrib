"""Reproducible benchmark suite comparing all solvers against naive baselines."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..nqueens import SOLVERS as NQUEENS_SOLVERS
from ..sliding import SOLVERS as SLIDING_SOLVERS
from ..sudoku import SOLVERS as SUDOKU_SOLVERS, parse_grid

ROOT_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT_DIR / "data" / "puzzles"
RESULTS_DIR = ROOT_DIR / "results"


def load_datasets(data_dir: Path = DATA_DIR) -> dict[str, list[dict[str, Any]]]:
    return {
        "sudoku": json.loads((data_dir / "sudoku_dataset.json").read_text(encoding="utf-8")),
        "sliding": json.loads((data_dir / "sliding_dataset.json").read_text(encoding="utf-8")),
        "nqueens": json.loads((data_dir / "nqueens_dataset.json").read_text(encoding="utf-8")),
    }


def run_all_benchmarks(
    timeout_s: float = 2.0,
    data_dir: Path = DATA_DIR,
) -> dict[str, Any]:
    """Execute Sudoku, Sliding Tile, and N-Queens benchmarks and aggregate stats."""
    datasets = load_datasets(data_dir)
    records: list[dict[str, Any]] = []

    # 1. Sudoku benchmark
    for item in datasets["sudoku"]:
        grid = parse_grid(item["grid"])
        for key, fn in SUDOKU_SOLVERS.items():
            # SAT pure-python CNF is informative on easy/medium/hard; keep bounded timeout
            res = fn(grid, timeout_s=timeout_s)
            records.append(
                {
                    "puzzle_type": "sudoku",
                    "instance_id": item["id"],
                    "instance_name": item["name"],
                    "difficulty": item["difficulty"],
                    "algo_key": key,
                    "algorithm": res.algorithm,
                    "solved": res.solved,
                    "timed_out": res.timed_out,
                    "nodes_explored": res.nodes_explored,
                    "backtracks": res.backtracks,
                    "runtime_ms": round(res.runtime_ms, 4),
                    "path_length": res.path_length,
                    "peak_frontier": res.peak_frontier,
                }
            )

    # 2. Sliding Tile benchmark (exclude edge/unsolvable from aggregate solve rate)
    for item in datasets["sliding"]:
        if item["difficulty"] == "edge":
            continue
        state = tuple(item["state"])
        goal = tuple(item["goal"])
        for key, fn in SLIDING_SOLVERS.items():
            res = fn(state, goal, timeout_s=timeout_s)
            records.append(
                {
                    "puzzle_type": "sliding",
                    "instance_id": item["id"],
                    "instance_name": item["name"],
                    "difficulty": item["difficulty"],
                    "algo_key": key,
                    "algorithm": res.algorithm,
                    "solved": res.solved,
                    "timed_out": res.timed_out,
                    "nodes_explored": res.nodes_explored,
                    "backtracks": res.backtracks,
                    "runtime_ms": round(res.runtime_ms, 4),
                    "path_length": res.path_length,
                    "peak_frontier": res.peak_frontier,
                }
            )

    # 3. N-Queens benchmark
    for item in datasets["nqueens"]:
        n = item["n"]
        for key, fn in NQUEENS_SOLVERS.items():
            res = fn(n, timeout_s=timeout_s)
            records.append(
                {
                    "puzzle_type": "nqueens",
                    "instance_id": item["id"],
                    "instance_name": f"{n}-Queens",
                    "difficulty": item["difficulty"],
                    "algo_key": key,
                    "algorithm": res.algorithm,
                    "solved": res.solved,
                    "timed_out": res.timed_out,
                    "nodes_explored": res.nodes_explored,
                    "backtracks": res.backtracks,
                    "runtime_ms": round(res.runtime_ms, 4),
                    "path_length": None,
                    "peak_frontier": None,
                }
            )

    summaries = _summarize(records)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "timeout_s": timeout_s,
        "records": records,
        "summaries": summaries,
    }


def _summarize(records: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for rec in records:
        grouped.setdefault(rec["puzzle_type"], {}).setdefault(rec["algo_key"], []).append(rec)

    summaries: dict[str, list[dict[str, Any]]] = {}
    for ptype, algos in grouped.items():
        rows: list[dict[str, Any]] = []
        for algo_key, items in algos.items():
            total = len(items)
            solved_items = [r for r in items if r["solved"]]
            avg_runtime = sum(r["runtime_ms"] for r in items) / total
            avg_nodes = sum(r["nodes_explored"] for r in items) / total
            avg_bt = sum(r["backtracks"] for r in items) / total
            avg_path = (
                sum(r["path_length"] for r in solved_items if r["path_length"] is not None)
                / len(solved_items)
                if solved_items and any(r["path_length"] is not None for r in solved_items)
                else None
            )
            rows.append(
                {
                    "algo_key": algo_key,
                    "algorithm": items[0]["algorithm"],
                    "total": total,
                    "solved": len(solved_items),
                    "timed_out": sum(1 for r in items if r["timed_out"]),
                    "solve_rate_pct": round(100.0 * len(solved_items) / total, 1),
                    "avg_runtime_ms": round(avg_runtime, 3),
                    "avg_nodes": round(avg_nodes, 1),
                    "avg_backtracks": round(avg_bt, 1),
                    "avg_path_length": round(avg_path, 2) if avg_path is not None else None,
                }
            )
        rows.sort(key=lambda r: (-r["solved"], r["avg_runtime_ms"]))
        summaries[ptype] = rows
    return summaries


def _render_markdown_report(payload: dict[str, Any]) -> str:
    lines = [
        "# Benchmark & Baseline Comparison Report",
        "",
        f"Generated: `{payload['generated_at']}` | Per-instance timeout: `{payload['timeout_s']}s`",
        "",
    ]
    titles = {
        "sudoku": "Sudoku Solvers (Baseline: Naive Backtracking)",
        "sliding": "8-Puzzle / Sliding Tile Search (Baseline: BFS)",
        "nqueens": "N-Queens CSP Solvers (Baseline: Naive Backtracking)",
    }
    for ptype in ("sudoku", "sliding", "nqueens"):
        rows = payload["summaries"].get(ptype, [])
        if not rows:
            continue
        lines.append(f"## {titles[ptype]}")
        lines.append("")
        if ptype == "sliding":
            lines.append("| Algorithm | Solved | Timeouts | Avg Runtime (ms) | Avg Nodes | Avg Path Len |")
            lines.append("|---|---:|---:|---:|---:|---:|")
            for r in rows:
                pl = f"{r['avg_path_length']:.2f}" if r["avg_path_length"] is not None else "—"
                lines.append(
                    f"| {r['algorithm']} | {r['solved']}/{r['total']} ({r['solve_rate_pct']}%) | "
                    f"{r['timed_out']} | {r['avg_runtime_ms']:.3f} | {r['avg_nodes']:.1f} | {pl} |"
                )
        else:
            lines.append("| Algorithm | Solved | Timeouts | Avg Runtime (ms) | Avg Nodes | Avg Backtracks |")
            lines.append("|---|---:|---:|---:|---:|---:|")
            for r in rows:
                lines.append(
                    f"| {r['algorithm']} | {r['solved']}/{r['total']} ({r['solve_rate_pct']}%) | "
                    f"{r['timed_out']} | {r['avg_runtime_ms']:.3f} | {r['avg_nodes']:.1f} | {r['avg_backtracks']:.1f} |"
                )
        lines.append("")
    lines.append("## Per-Instance Detail")
    lines.append("")
    lines.append("| Puzzle | Instance | Difficulty | Algorithm | Status | Runtime (ms) | Nodes |")
    lines.append("|---|---|---|---|---|---:|---:|")
    for r in payload["records"]:
        status = "Solved" if r["solved"] else ("Timeout" if r["timed_out"] else "Unsolved")
        lines.append(
            f"| {r['puzzle_type']} | {r['instance_name']} | {r['difficulty']} | "
            f"{r['algorithm']} | {status} | {r['runtime_ms']:.3f} | {r['nodes_explored']} |"
        )
    lines.append("")
    return "\n".join(lines)


def save_reports(payload: dict[str, Any], out_dir: Path = RESULTS_DIR) -> dict[str, Path]:
    """Write JSON, CSV, and Markdown benchmark reports to `out_dir`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "benchmark_results.json"
    csv_path = out_dir / "benchmark_results.csv"
    md_path = out_dir / "BENCHMARK_REPORT.md"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    fieldnames = [
        "puzzle_type",
        "instance_id",
        "instance_name",
        "difficulty",
        "algo_key",
        "algorithm",
        "solved",
        "timed_out",
        "nodes_explored",
        "backtracks",
        "runtime_ms",
        "path_length",
        "peak_frontier",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(payload["records"])

    md_path.write_text(_render_markdown_report(payload), encoding="utf-8")
    return {"json": json_path, "csv": csv_path, "markdown": md_path}
