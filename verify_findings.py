"""Reproduce the reported results from the repository root."""

from pathlib import Path
from runpy import run_path
import sys

benchmark = Path(__file__).resolve().parent / "benchmark"
sys.path.insert(0, str(benchmark))
run_path(str(benchmark / "verify_findings.py"), run_name="__main__")
