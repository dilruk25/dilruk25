#!/usr/bin/env python3
"""Pre-fetch GitHub analytics SVGs into dist/ with XML validation and cached fallback."""

from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catppuccin import fetch_bytes

OUT_DIR = Path("dist")
OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "dilruk25")
FALLBACK_BASE = f"https://raw.githubusercontent.com/{OWNER}/{OWNER}/output"

CARDS: dict[str, str] = {
    "stats-dark.svg": f"https://github-stats-extended.vercel.app/api?username={OWNER}&show_icons=true&hide_border=true&theme=catppuccin_mocha",
    "stats-light.svg": f"https://github-stats-extended.vercel.app/api?username={OWNER}&show_icons=true&hide_border=true&theme=catppuccin_latte",
    "langs-dark.svg": f"https://github-stats-extended.vercel.app/api/top-langs/?username={OWNER}&layout=compact&hide_border=true&theme=catppuccin_mocha",
    "langs-light.svg": f"https://github-stats-extended.vercel.app/api/top-langs/?username={OWNER}&layout=compact&hide_border=true&theme=catppuccin_latte",
    "streak-dark.svg": f"https://streak-stats.demolab.com/?user={OWNER}&hide_border=true&theme=catppuccin-mocha",
    "streak-light.svg": f"https://streak-stats.demolab.com/?user={OWNER}&hide_border=true&theme=catppuccin-latte",
    "activity-dark.svg": f"https://github-readme-activity-graph.ashutosh-dwivedi0710.workers.dev/graph?username={OWNER}&bg_color=1e1e2e&color=cdd6f4&title_color=94e2d5&line=cba6f7&point=89b4fa&area=true&area_color=313244&hide_border=true",
    "activity-light.svg": f"https://github-readme-activity-graph.ashutosh-dwivedi0710.workers.dev/graph?username={OWNER}&bg_color=eff1f5&color=4c4f69&title_color=179299&line=8839ef&point=1e66f5&area=true&area_color=ccd0da&hide_border=true",
}


def fetch_valid_svg(url: str) -> bytes | None:
    """Download an SVG and verify it parses as an <svg> element."""
    try:
        blob = fetch_bytes(url, user_agent="dilruk25-analytics-cache")
        root = ET.fromstring(blob)
        if root.tag.endswith("svg"):
            return blob
    except Exception as exc:
        print(f"::warning::Failed to fetch {url}: {exc}")
    return None


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for filename, primary_url in CARDS.items():
        blob = fetch_valid_svg(primary_url)
        source = "upstream"
        if blob is None:
            blob = fetch_valid_svg(f"{FALLBACK_BASE}/{filename}")
            source = "cached-output"
        if blob is not None:
            (OUT_DIR / filename).write_bytes(blob)
            print(f"Saved {filename} ({len(blob)} B from {source})")
        else:
            print(f"::warning::No valid SVG available for {filename}; skipped.")


if __name__ == "__main__":
    main()
