"""Benchmark runner and standalone SVG chart generator."""

from .charts import generate_all_charts
from .runner import load_datasets, run_all_benchmarks, save_reports

__all__ = ["generate_all_charts", "load_datasets", "run_all_benchmarks", "save_reports"]
