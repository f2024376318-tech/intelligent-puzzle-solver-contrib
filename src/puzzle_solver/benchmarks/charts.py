"""Zero-dependency SVG chart generator for benchmark comparisons."""

from __future__ import annotations

import html
import math
from pathlib import Path
from typing import Any


def _bar_chart_svg(
    title: str,
    subtitle: str,
    rows: list[dict[str, Any]],
    metric_key: str,
    unit: str,
    accent_color: str = "#4F46E5",
    highlight_key: str | None = None,
) -> str:
    width = 920
    row_h = 44
    top_pad = 78
    bottom_pad = 40
    height = top_pad + len(rows) * row_h + bottom_pad
    label_w = 240
    value_w = 215
    chart_w = width - label_w - value_w - 40

    max_val = max((float(r[metric_key]) for r in rows), default=1.0)
    if max_val <= 0:
        max_val = 1.0

    bars: list[str] = []
    for idx, r in enumerate(rows):
        val = float(r[metric_key])
        bar_w = max(4.0, (val / max_val) * chart_w) if val > 0 else 2.0
        y = top_pad + idx * row_h
        is_baseline = r["algo_key"] == highlight_key
        fill = "#F97316" if is_baseline else accent_color
        status_note = ""
        if r.get("timed_out", 0) > 0:
            status_note = f" ({r['solved']}/{r['total']} solved)"
        label = html.escape(r["algorithm"])
        val_txt = f"{val:,.2f} {unit}{status_note}" if unit == "ms" else f"{val:,.0f} {unit}{status_note}"
        bars.append(
            f'<g transform="translate(0,{y})">'
            f'<text x="{label_w - 14}" y="22" text-anchor="end" '
            f'font-family="Fira Sans, Segoe UI, sans-serif" font-size="13" font-weight="500" fill="#1E1B4B">{label}</text>'
            f'<rect x="{label_w}" y="7" width="{chart_w}" height="22" rx="6" fill="#E0E7FF"/>'
            f'<rect x="{label_w}" y="7" width="{bar_w:.1f}" height="22" rx="6" fill="{fill}"/>'
            f'<text x="{label_w + chart_w + 12}" y="22" '
            f'font-family="Fira Code, Consolas, monospace" font-size="12" fill="#312E81">{html.escape(val_txt)}</text>'
            f'</g>'
        )

    legend = (
        f'<g transform="translate({label_w}, {height - 20})">'
        f'<rect width="12" height="12" rx="3" fill="{accent_color}"/>'
        f'<text x="18" y="10" font-family="Fira Sans, sans-serif" font-size="11" fill="#4338CA">Proposed Method</text>'
        f'<rect x="130" width="12" height="12" rx="3" fill="#F97316"/>'
        f'<text x="148" y="10" font-family="Fira Sans, sans-serif" font-size="11" fill="#9A3412">Baseline</text>'
        f'</g>'
    ) if highlight_key else ""

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
        f'<rect width="{width}" height="{height}" rx="16" fill="#FFFFFF" stroke="#C7D2FE" stroke-width="1.5"/>'
        f'<text x="28" y="34" font-family="Fira Sans, Segoe UI, sans-serif" font-size="18" font-weight="700" fill="#1E1B4B">{html.escape(title)}</text>'
        f'<text x="28" y="54" font-family="Fira Sans, Segoe UI, sans-serif" font-size="12" fill="#6366F1">{html.escape(subtitle)}</text>'
        f'{"".join(bars)}'
        f'{legend}'
        f'</svg>'
    )


def generate_all_charts(payload: dict[str, Any], charts_dir: Path) -> list[Path]:
    """Generate clean SVG comparison charts for Sudoku, 8-Puzzle, and N-Queens."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []
    summaries = payload["summaries"]

    if "sudoku" in summaries:
        p1 = charts_dir / "sudoku_runtime_ms.svg"
        p1.write_text(
            _bar_chart_svg(
                "Sudoku: Average Runtime by Solver (Lower is Better)",
                "Measured across Easy, Medium, Hard & Evil datasets (AI Escargot, Inkala 2012)",
                summaries["sudoku"],
                "avg_runtime_ms",
                "ms",
                highlight_key="naive",
            ),
            encoding="utf-8",
        )
        p2 = charts_dir / "sudoku_nodes.svg"
        p2.write_text(
            _bar_chart_svg(
                "Sudoku: Average Nodes / Decisions Explored",
                "Comparing Naive Backtracking baseline against CSP, AC-3, Logic+CSP, DLX, and DPLL SAT",
                summaries["sudoku"],
                "avg_nodes",
                "nodes",
                accent_color="#6366F1",
                highlight_key="naive",
            ),
            encoding="utf-8",
        )
        generated.extend([p1, p2])

    if "sliding" in summaries:
        p3 = charts_dir / "sliding_nodes.svg"
        p3.write_text(
            _bar_chart_svg(
                "8-Puzzle: Average Nodes Expanded (Lower is Better)",
                "BFS & IDS uninformed baselines vs Greedy and A* with admissible heuristics",
                summaries["sliding"],
                "avg_nodes",
                "nodes",
                accent_color="#4F46E5",
                highlight_key="bfs",
            ),
            encoding="utf-8",
        )
        generated.append(p3)

    if "nqueens" in summaries:
        p4 = charts_dir / "nqueens_runtime_ms.svg"
        p4.write_text(
            _bar_chart_svg(
                "N-Queens: Average Runtime (N = 4, 8, 12, 16, 20)",
                "Naive Backtracking vs CSP (MRV + Forward Checking) vs Min-Conflicts local search",
                summaries["nqueens"],
                "avg_runtime_ms",
                "ms",
                accent_color="#4F46E5",
                highlight_key="naive",
            ),
            encoding="utf-8",
        )
        generated.append(p4)

    return generated
