"""Run a controlled boundary mutation in disposable copies of the Day 1 lab."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CONTROL = """
import unittest
from lab import evaluate

class Neighbors(unittest.TestCase):
    def test_59(self):
        self.assertEqual(evaluate(dict(dateOfBirth="2026-01-01", policyStartDate="2026-03-01"), 60), (59, "Ineligible"))

    def test_61(self):
        self.assertEqual(evaluate(dict(dateOfBirth="2026-01-01", policyStartDate="2026-03-03"), 60), (61, "Eligible"))
"""


def run():
    source = (ROOT / "lab.py").read_text()
    if source.count("age >= minimum") != 1:
        raise RuntimeError("Expected exactly one inclusive age comparison")
    mutant = source.replace("age >= minimum", "age > minimum")
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        for name in ("test_lab.py", "openapi.json"):
            shutil.copyfile(ROOT / name, work / name)
        (work / "neighbors.py").write_text(CONTROL)
        for label, code in [("Original", source), ("Mutant", mutant)]:
            (work / "lab.py").write_text(code)
            for suite in ("neighbors", "test_lab"):
                print(f"\n{label} / {suite}", flush=True)
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "unittest", "-v", suite],
                    cwd=work, stderr=subprocess.STDOUT, stdout=subprocess.PIPE, text=True)
                print(result.stdout, flush=True)
                if label == "Mutant" and suite == "test_lab":
                    if result.returncode != 1 or "FAIL: test_boundary " not in result.stdout or "ERROR" in result.stdout:
                        raise SystemExit("Expected a boundary assertion failure")
                elif result.returncode:
                    raise SystemExit("Unexpected test failure")
    print("Confirmed: the two neighbors missed the mutation. The Day 1 suite caught it.")


if __name__ == "__main__":
    run()
