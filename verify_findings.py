"""Reproduce the reported results from the repository root."""

from pathlib import Path
from runpy import run_path
import sys

harness = Path(__file__).resolve().parent / "code" / "harness"
sys.path.insert(0, str(harness))
run_path(str(harness / "verify_findings.py"), run_name="__main__")
