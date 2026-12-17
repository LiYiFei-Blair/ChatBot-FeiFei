"""Runs every test. Usage: python3 tests/run_all.py"""
import subprocess, sys
from pathlib import Path

here = Path(__file__).parent
SAMPLES = ("brief_A_chatbot.pdf", "handbook_B_studio.docx", "brief_C_portfolio.txt")
if not all((here / "samples" / n).exists() for n in SAMPLES):  # the samples ship with the project
    subprocess.run([sys.executable, str(here / "make_samples.py")], check=True)
failed = [t for t in ("test_brief_reader.py", "test_flow.py", "test_robustness.py", "test_features.py", "test_wheel.py")
          if subprocess.run([sys.executable, str(here / t)], stdout=subprocess.DEVNULL).returncode]
print("ALL TESTS PASSED" if not failed else f"FAILED: {', '.join(failed)}")
sys.exit(1 if failed else 0)
