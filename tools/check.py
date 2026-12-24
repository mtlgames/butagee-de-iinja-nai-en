"""One-command check (the pre-commit hook runs it). Exit code gates the commit; add each phase's checks to STEPS."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

STEPS = (
    ["-m", "unittest", "discover", "-s", "tests", "-t", "."],
    ["tools/batches.py", "lint"],
    ["tools/box_gate.py"],
    ["tools/subs.py", "check"],
    ["tools/race_subs.py", "check"],
    [str(Path(SKILL) / "scripts/qa_gate.py"), "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts"],
)

for step in STEPS:
    r = subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT)
    if r.returncode:
        sys.exit(r.returncode)
