"""Reproduce the reported results from the repository root."""

from pathlib import Path
from runpy import run_path
import sys

code = Path(__file__).resolve().parent / "code"
sys.path.insert(0, str(code))
run_path(str(code / "verify_findings.py"), run_name="__main__")
