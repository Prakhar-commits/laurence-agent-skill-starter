"""Build the two ready-to-use downloads in dist/ from skills/amazon-ads-analyst.

  dist/amazon-ads-analyst.zip         upload as a skill in Claude (folder amazon-ads-analyst/ at the zip root)
  dist/amazon-ads-analyst-paste.md    one file to paste into any AI tool's instructions / system prompt
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "amazon-ads-analyst"
DIST = ROOT / "dist"


def main() -> None:
    DIST.mkdir(exist_ok=True)
    with zipfile.ZipFile(DIST / "amazon-ads-analyst.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(SKILL.rglob("*.md")):
            z.write(f, Path("amazon-ads-analyst") / f.relative_to(SKILL))

    body = re.sub(r"\A---\n.*?\n---\n", "", (SKILL / "SKILL.md").read_text(encoding="utf-8"), flags=re.S)
    parts = ["# Amazon Ads Analyst (unofficial; definitions follow Laurence's public docs)\n", body]
    for f in sorted((SKILL / "reference").glob("*.md")):
        parts.append(f"\n\n---\n\n<!-- reference: {f.name} -->\n" + f.read_text(encoding="utf-8"))
    (DIST / "amazon-ads-analyst-paste.md").write_text("\n".join(parts), encoding="utf-8")
    for f in sorted(DIST.iterdir()):
        print(f"{f.name}: {f.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
