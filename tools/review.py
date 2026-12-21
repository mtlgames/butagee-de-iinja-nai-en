"""Send one text review to the project's review agent (docs/decisions.md D8): brief + glossary + style + the file.

    python -X utf8 tools/review.py batch work/review/b001.txt        report to work/review/b001.md
    python -X utf8 tools/review.py story [CHAPTER.txt ..]            all chapters (or those), 4 at a time; reports to
                                                                     work/qa/story/reports/
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

AGENT = "antigravity:gemini-helium-high"


def review(brief, path, out):
    parts = [brief, "docs/synopsis.md", "docs/style-reference.md", "glossary.md", path]
    prompt = "Everything you need is below; run no tools. Return only the report.\n" + "".join(
        f"\n\n===== {p} =====\n" + (ROOT / p).read_text(encoding="utf-8") for p in parts)
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/review_agent.py", AGENT, "--out", str(out)],
                       input=prompt, encoding="utf-8", cwd=ROOT)
    print(out.relative_to(ROOT), "OK" if r.returncode == 0 else "FAILED")
    return r.returncode


def main(argv):
    if argv[0] == "batch":
        path = Path(argv[1])
        return review("docs/reviewer-brief.md", argv[1], ROOT / path.with_suffix(".md"))
    folder = ROOT / "work/qa/story"
    todo = [Path(a) for a in argv[1:]] or sorted((folder / "chapters").glob("*.txt"))
    with ThreadPoolExecutor(4) as pool:
        codes = pool.map(lambda p: review("docs/story-reviewer-brief.md", (ROOT / p).relative_to(ROOT).as_posix(),
                                          folder / "reports" / f"{p.stem}.md"), todo)
        return max(codes)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
