#!/usr/bin/env python3
"""Validate generated SVGs, GitHub Actions YAML, configs, and README.md."""

from __future__ import annotations

import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
WORKFLOW = ROOT / ".github/workflows/generate-snake.yml"
MUSIC_WORKFLOW = ROOT / ".github/workflows/update-music.yml"
MUSIC_CONFIG = ROOT / ".github/data/youtube-music.json"
ASSETS = ROOT / "assets"

FORBIDDEN_WORDS = (
    "university",
    "college",
    "institute",
    "degree",
    "bachelor",
    "master",
    "undergraduate",
    "gpa",
    "employer",
    "workplace",
    "company",
    "intern",
    "westminster",
    "informatics",
    "sri lanka",
)


def github_slug(heading: str) -> str:
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"\s", "-", slug)
    return slug


def parse_yaml(path: Path) -> dict:
    proc = subprocess.run(
        [
            "ruby",
            "-ryaml",
            "-rjson",
            "-e",
            "puts JSON.generate(YAML.safe_load(File.read(ARGV[0])))",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise ValueError(proc.stderr.strip())
    return json.loads(proc.stdout)


def validate_svgs() -> list[str]:
    errors: list[str] = []
    svg_files = sorted(ASSETS.glob("*.svg"))
    if len(svg_files) != 60:
        errors.append(f"Expected 60 SVG files, found {len(svg_files)}")

    for svg_path in svg_files:
        text = svg_path.read_text(encoding="utf-8")
        try:
            root = ET.fromstring(text)
        except ET.ParseError as exc:
            errors.append(f"{svg_path.name}: XML parse error: {exc}")
            continue

        if not root.tag.endswith("svg"):
            errors.append(f"{svg_path.name}: root tag is {root.tag}")

        for attr in ("viewBox", "width", "height", "role", "aria-label"):
            if attr not in root.attrib:
                errors.append(f"{svg_path.name}: missing attribute {attr}")

        lower = (
            text.replace("http://www.w3.org/2000/svg", "")
            .replace("http://www.w3.org/1999/xlink", "")
            .lower()
        )
        for banned in ("<script", "<foreignobject", "http://", "https://", "@import", "undefined"):
            if banned in lower:
                errors.append(f"{svg_path.name}: contains disallowed construct {banned}")

        if "@keyframes" in text and "prefers-reduced-motion" not in text:
            errors.append(f"{svg_path.name}: missing prefers-reduced-motion media query")

    return errors


def validate_workflows() -> list[str]:
    errors: list[str] = []
    try:
        data = parse_yaml(WORKFLOW)
    except ValueError as exc:
        return [f"Snake YAML parse error: {exc}"]

    on_block = data.get("on") or data.get("true")
    if not isinstance(on_block, dict):
        errors.append("Snake workflow missing 'on' triggers")
    else:
        for trig in ("schedule", "workflow_dispatch"):
            if trig not in on_block:
                errors.append(f"Snake workflow missing {trig} trigger")

    if data.get("permissions", {}).get("contents") != "write":
        errors.append("Snake workflow missing permissions.contents == 'write'")

    steps = data.get("jobs", {}).get("generate", {}).get("steps", [])
    uses_list = [s.get("uses", "") for s in steps]
    for required in ("actions/checkout@v4", "Platane/snk/svg-only@v3", "crazy-max/ghaction-github-pages@v4"):
        if required not in uses_list:
            errors.append(f"Snake workflow missing action {required}")

    if not MUSIC_WORKFLOW.exists():
        errors.append("Missing .github/workflows/update-music.yml")
    else:
        try:
            mw_data = parse_yaml(MUSIC_WORKFLOW)
            if mw_data.get("permissions", {}).get("contents") != "write":
                errors.append("Music workflow missing permissions.contents == 'write'")
        except ValueError as exc:
            errors.append(f"Music workflow YAML parse error: {exc}")

    if not MUSIC_CONFIG.exists():
        errors.append("Missing .github/data/youtube-music.json")
    else:
        try:
            json.loads(MUSIC_CONFIG.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"youtube-music.json invalid JSON: {exc}")

    return errors


def validate_readme() -> list[str]:
    errors: list[str] = []
    text = README.read_text(encoding="utf-8")
    lower = text.lower()

    for word in FORBIDDEN_WORDS:
        if word in lower:
            errors.append(f"README contains forbidden term: {word!r}")

    cdn_assets = re.findall(r"https://cdn\.jsdelivr\.net/gh/dilruk25/dilruk25@main/assets/([A-Za-z0-9._-]+\.svg)(?:\?[^\s\"<>]+)?", text)
    local_assets = re.findall(r"\./assets/([A-Za-z0-9._-]+\.svg)", text)
    referenced = set(cdn_assets) | set(local_assets)
    if not referenced:
        errors.append("No SVG assets referenced in README")
    for name in referenced:
        if not (ASSETS / name).exists():
            errors.append(f"Missing referenced asset: assets/{name}")

    pictures = re.findall(r"<picture>(.*?)</picture>", text, flags=re.DOTALL)
    if not pictures:
        errors.append("No <picture> elements found in README")
    for idx, pic in enumerate(pictures, start=1):
        if "prefers-color-scheme: dark" not in pic:
            errors.append(f"<picture> #{idx} missing dark source")
        if "prefers-color-scheme: light" not in pic:
            errors.append(f"<picture> #{idx} missing light source")
        alt_match = re.search(r'<img\b[^>]*\balt="([^"]*)"', pic)
        if not alt_match or not alt_match.group(1).strip():
            errors.append(f"<picture> #{idx} missing non-empty img alt")

        # Prevent mobile letterboxing gaps: wide images must not hardcode height="..."
        w_match = re.search(r'\bwidth="(\d+)"', pic)
        if w_match and int(w_match.group(1)) >= 300 and re.search(r'\bheight="\d+"', pic):
            errors.append(f"<picture> #{idx} sets fixed height on wide image (causes mobile gap)")

    headings = re.findall(r"^#{1,6}\s+(.+)$", text, flags=re.MULTILINE)
    slugs = {github_slug(h) for h in headings}
    internal_links = re.findall(r'href="#([^"]+)"', text)
    if not internal_links:
        errors.append("No internal anchor links found in README")
    for anchor in internal_links:
        norm = anchor.removeprefix("user-content-")
        if norm not in slugs:
            errors.append(f"Broken internal anchor #{anchor} (available: {sorted(slugs)})")

    return errors


def main() -> None:
    all_errors = [
        *validate_svgs(),
        *validate_workflows(),
        *validate_readme(),
    ]
    if all_errors:
        for err in all_errors:
            print(f"FAIL: {err}")
        raise SystemExit(1)
    print("PASS: 60 SVGs, workflows, configs, and README.md validated cleanly.")


if __name__ == "__main__":
    main()
