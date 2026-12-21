"""Send one text review to the project's review agent (docs/decisions.md D8): brief + glossary + style + the file.

    python -X utf8 tools/review.py batch work/review/b001.txt        report to work/review/b001.md
    python -X utf8 tools/review.py all                               every shipped line as it stands in script/, one
                                                                     pairs file and report per script file, 4 at a time
    python -X utf8 tools/review.py story [CHAPTER.txt ..]            all chapters (or those), 4 at a time; reports to
                                                                     work/qa/story/reports/
"""
import json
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


def script_pairs(path):
    """One script file as a pairs file (batches.py pairs reads the translators' old output, not later fixes)."""
    entries = [e for e in json.loads(path.read_text(encoding="utf-8")) if e["en"] and e["status"] != "data"]
    out = ROOT / "work/review" / f"{path.stem}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"## {path.name}\n" + "".join(f">> {e['id']} | {e['jp']}\n   {e['en']}\n" for e in entries)
                   + f"## END - {len(entries)} entries\n", encoding="utf-8", newline="\n")
    return out.relative_to(ROOT).as_posix()


def main(argv):
    if argv[0] == "all":
        files = [script_pairs(p) for p in sorted((ROOT / "script").glob("*.json"))]
        with ThreadPoolExecutor(4) as pool:
            return max(pool.map(lambda f: review("docs/reviewer-brief.md", f, ROOT / Path(f).with_suffix(".md")), files))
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
