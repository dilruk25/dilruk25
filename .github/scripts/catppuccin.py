"""Shared Catppuccin Mocha/Latte palettes, SVG minification, and resilient HTTP helpers."""

from __future__ import annotations

import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


@dataclass(frozen=True)
class Theme:
    """Color palette definition for a single Catppuccin flavor."""

    name: str
    base: str
    mantle: str
    crust: str
    surface0: str
    surface1: str
    text: str
    subtext: str
    mauve: str
    blue: str
    teal: str
    green: str
    yellow: str
    red: str


MOCHA = Theme(
    name="dark",
    base="#1e1e2e",
    mantle="#181825",
    crust="#11111b",
    surface0="#313244",
    surface1="#45475a",
    text="#cdd6f4",
    subtext="#a6adc8",
    mauve="#cba6f7",
    blue="#89b4fa",
    teal="#94e2d5",
    green="#a6e3a1",
    yellow="#f9e2af",
    red="#f38ba8",
)

LATTE = Theme(
    name="light",
    base="#eff1f5",
    mantle="#e6e9ef",
    crust="#dce0e8",
    surface0="#ccd0da",
    surface1="#bcc0cc",
    text="#4c4f69",
    subtext="#6c6f85",
    mauve="#8839ef",
    blue="#1e66f5",
    teal="#179299",
    green="#40a02b",
    yellow="#df8e1d",
    red="#d20f39",
)

THEMES = (MOCHA, LATTE)


def truncate(value: str, limit: int) -> str:
    """Normalize whitespace and truncate display text cleanly with an ellipsis."""
    cleaned = " ".join(value.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rstrip() + "…"


def minify_svg(svg: str) -> str:
    """Strip XML/CSS comments and redundant whitespace while keeping exact rendering."""
    cleaned = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.S)
    cleaned = re.sub(r">\s+<", "><", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned.strip() + "\n"


def fetch_bytes(url: str, user_agent: str = "dilruk25-profile-bot", retries: int = 2, timeout: int = 15) -> bytes:
    """Perform an HTTP GET with bounded retry on transient network or 5xx errors."""
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": user_agent})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code < 500 or attempt >= retries:
                raise
        except urllib.error.URLError as exc:
            last_exc = exc
            if attempt >= retries:
                raise
        time.sleep(0.5 * (attempt + 1))
    assert last_exc is not None
    raise last_exc
