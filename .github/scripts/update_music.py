#!/usr/bin/env python3
"""Rotate up to 10 YouTube / YouTube Music tracks into Catppuccin Mocha/Latte SVGs."""

from __future__ import annotations

import base64
import html
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

CONFIG_PATH = Path(".github/data/youtube-music.json")
OUT_DIR = Path("dist")

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


@dataclass(frozen=True)
class Theme:
    name: str
    base: str
    mantle: str
    surface0: str
    text: str
    subtext: str
    mauve: str
    blue: str
    teal: str


MOCHA = Theme(
    name="dark",
    base="#1e1e2e",
    mantle="#181825",
    surface0="#313244",
    text="#cdd6f4",
    subtext="#a6adc8",
    mauve="#cba6f7",
    blue="#89b4fa",
    teal="#94e2d5",
)

LATTE = Theme(
    name="light",
    base="#eff1f5",
    mantle="#e6e9ef",
    surface0="#ccd0da",
    text="#4c4f69",
    subtext="#6c6f85",
    mauve="#8839ef",
    blue="#1e66f5",
    teal="#179299",
)


@dataclass(frozen=True)
class Track:
    video_id: str
    title: str
    artist: str
    thumb_data_uri: str | None = None


def truncate(value: str, limit: int) -> str:
    """Truncate display text cleanly with an ellipsis."""
    cleaned = " ".join(value.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rstrip() + "…"


def extract_playlist_id(raw: str) -> str | None:
    """Extract a YouTube playlist ID from a URL or bare ID."""
    value = raw.strip()
    if not value:
        return None
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme and parsed.netloc:
        qs = urllib.parse.parse_qs(parsed.query)
        return qs.get("list", [None])[0]
    return value


def extract_video_id(raw: str) -> str | None:
    """Extract an 11-character YouTube video ID from a watch, music, shorts, or youtu.be URL."""
    value = raw.strip()
    if not value:
        return None
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", value):
        return value
    parsed = urllib.parse.urlparse(value)
    host = parsed.netloc.lower()
    if "youtu.be" in host:
        seg = parsed.path.strip("/").split("/")[0]
        return seg if seg else None
    if "youtube.com" in host:
        qs = urllib.parse.parse_qs(parsed.query)
        if "v" in qs and qs["v"]:
            return qs["v"][0]
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("shorts", "embed", "live"):
            return parts[1]
    return None


def fetch_bytes(url: str) -> bytes:
    """Perform a simple HTTP GET returning raw bytes."""
    req = urllib.request.Request(url, headers={"User-Agent": "dilruk25-music-rotator"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read()


def fetch_playlist_tracks(playlist_id: str, max_tracks: int) -> list[Track]:
    """Fetch up to max_tracks entries from YouTube's public Atom playlist feed."""
    feed_url = f"https://www.youtube.com/feeds/videos.xml?playlist_id={urllib.parse.quote(playlist_id)}"
    xml_bytes = fetch_bytes(feed_url)
    root = ET.fromstring(xml_bytes)
    tracks: list[Track] = []
    for entry in root.findall("atom:entry", ATOM_NS)[:max_tracks]:
        vid_el = entry.find("yt:videoId", ATOM_NS)
        title_el = entry.find("atom:title", ATOM_NS)
        author_el = entry.find("atom:author/atom:name", ATOM_NS)
        if vid_el is None or not (vid_el.text or "").strip():
            continue
        tracks.append(
            Track(
                video_id=vid_el.text.strip(),
                title=(title_el.text or "Untitled Track").strip() if title_el is not None else "Untitled Track",
                artist=(author_el.text or "YouTube Music").strip() if author_el is not None else "YouTube Music",
            )
        )
    return tracks


def fetch_oembed_track(video_id: str, title_override: str = "", artist_override: str = "") -> Track:
    """Resolve video title and channel/artist via YouTube's public oEmbed endpoint."""
    title = title_override.strip()
    artist = artist_override.strip()
    if not title or not artist:
        watch_url = urllib.parse.quote(f"https://www.youtube.com/watch?v={video_id}", safe="")
        oembed_url = f"https://www.youtube.com/oembed?url={watch_url}&format=json"
        try:
            data = json.loads(fetch_bytes(oembed_url).decode("utf-8"))
            title = title or data.get("title", "Untitled Track")
            artist = artist or data.get("author_name", "YouTube Music")
        except Exception:
            title = title or f"Track {video_id}"
            artist = artist or "YouTube Music"
    return Track(video_id=video_id, title=title, artist=artist)


def resolve_tracks(config: dict) -> list[Track]:
    """Load up to max_tracks entries from either playlist_url or explicit tracks list."""
    max_tracks = max(1, min(10, int(config.get("max_tracks", 10))))
    tracks: list[Track] = []

    raw_tracks = config.get("tracks") or []
    for entry in raw_tracks[:max_tracks]:
        if isinstance(entry, str):
            vid = extract_video_id(entry)
            if vid:
                tracks.append(fetch_oembed_track(vid))
        elif isinstance(entry, dict):
            vid = extract_video_id(str(entry.get("url", "")))
            if vid:
                tracks.append(
                    fetch_oembed_track(
                        vid,
                        str(entry.get("title", "")),
                        str(entry.get("artist", "")),
                    )
                )

    if not tracks and config.get("playlist_url"):
        pid = extract_playlist_id(str(config["playlist_url"]))
        if pid:
            tracks = fetch_playlist_tracks(pid, max_tracks)

    return tracks[:max_tracks]


def fetch_thumb_data_uri(video_id: str) -> str | None:
    """Download YouTube thumbnail and encode as a Base64 data URI for GitHub camo."""
    for quality in ("mqdefault.jpg", "hqdefault.jpg"):
        try:
            blob = fetch_bytes(f"https://i.ytimg.com/vi/{video_id}/{quality}")
            mime = "image/png" if blob.startswith(b"\x89PNG") else "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(blob).decode('ascii')}"
        except Exception:
            continue
    return None


def select_track(tracks: list[Track], run_number: int) -> tuple[Track, int]:
    """Deterministically rotate through the track list using workflow run number."""
    idx = run_number % len(tracks)
    chosen = tracks[idx]
    thumb = fetch_thumb_data_uri(chosen.video_id)
    return Track(chosen.video_id, chosen.title, chosen.artist, thumb), idx + 1


def render_music_svg(track: Track, index: int, total: int, t: Theme) -> str:
    """Render a Catppuccin-themed 840x104 rotating track SVG card."""
    badge = f"TRACK {index:02d} / {total:02d} · YOUTUBE"
    title_text = truncate(track.title, 44)
    artist_text = truncate(track.artist, 58)

    eq_heights = [10, 18, 14, 22, 12, 16]
    eq_colors = [t.mauve, t.blue, t.teal]
    eq_bars = []
    for i, h in enumerate(eq_heights):
        x = 772 + i * 7
        y = 76 - h
        c = eq_colors[i % len(eq_colors)]
        delay = i * 0.14
        eq_bars.append(
            f'<rect x="{x}" y="{y}" width="3.5" height="{h}" rx="1.75" fill="{c}" class="eq-bar" style="animation-delay: {delay:.2f}s;" />'
        )

    cover_block = (
        f'<image href="{track.thumb_data_uri}" x="16" y="16" width="128" height="72" preserveAspectRatio="xMidYMid slice" clip-path="url(#thumb-clip-{t.name})" />'
        if track.thumb_data_uri
        else (
            f'<rect x="16" y="16" width="128" height="72" rx="8" fill="{t.base}" stroke="{t.surface0}" stroke-width="1" />'
            f'<path d="M72 60 V41 L88 38 V56 M72 46 L88 43" fill="none" stroke="{t.mauve}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />'
            f'<circle cx="69" cy="60" r="4" fill="{t.mauve}" />'
            f'<circle cx="85" cy="56" r="4" fill="{t.teal}" />'
        )
    )

    badge_w = len(badge) * 6.7 + 24
    badge_x = 824 - badge_w - 24

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 104" width="840" height="104" role="img" aria-label="{html.escape(badge)}: {html.escape(title_text)}">
  <defs>
    <clipPath id="thumb-clip-{t.name}">
      <rect x="16" y="16" width="128" height="72" rx="8" />
    </clipPath>
    <linearGradient id="yt-accent-{t.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.mauve}" />
      <stop offset="50%" stop-color="{t.blue}" />
      <stop offset="100%" stop-color="{t.teal}" />
    </linearGradient>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .badge {{ font-size: 10px; font-weight: 700; letter-spacing: 0.7px; fill: {t.teal}; }}
    .title {{ font-size: 15.5px; font-weight: 700; fill: {t.text}; }}
    .sub {{ font-size: 12.5px; font-weight: 400; fill: {t.subtext}; }}
    .eq-bar {{
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: eqPulse 1.3s ease-in-out infinite;
    }}
    @keyframes eqPulse {{
      0%, 100% {{ transform: scaleY(0.38); opacity: 0.52; }}
      50% {{ transform: scaleY(1); opacity: 0.95; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .eq-bar {{ animation: none; }}
    }}
  </style>

  <rect x="1" y="1" width="838" height="102" rx="12" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.4" />
  <rect x="18" y="1" width="804" height="2" rx="1" fill="url(#yt-accent-{t.name})" opacity="0.85" />

  {cover_block}
  <rect x="16" y="16" width="128" height="72" rx="8" fill="none" stroke="{t.surface0}" stroke-width="1" />

  <rect x="{badge_x:.1f}" y="16" width="{badge_w:.1f}" height="20" rx="10" fill="{t.base}" stroke="{t.teal}" stroke-opacity="0.45" stroke-width="1" />
  <circle cx="{badge_x + 11:.1f}" cy="26" r="2.5" fill="{t.teal}" />
  <text x="{badge_x + 19:.1f}" y="29.5" class="mono badge">{html.escape(badge)}</text>
  <path d="M808 21 H816 V29 M816 21 L807 30" fill="none" stroke="{t.subtext}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />

  <text x="160" y="46" class="sans title">{html.escape(title_text)}</text>
  <text x="160" y="70" class="sans sub">{html.escape(artist_text)}</text>

  {''.join(eq_bars)}
</svg>
"""


def main() -> None:
    if not CONFIG_PATH.exists():
        print(f"::notice::{CONFIG_PATH} not found; skipping music card generation.")
        return

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    tracks = resolve_tracks(config)
    if not tracks:
        print("::notice::No playlist_url or tracks configured in .github/data/youtube-music.json yet; skipping.")
        return

    run_number = int(os.environ.get("GITHUB_RUN_NUMBER", "0"))
    chosen, index = select_track(tracks, run_number)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for theme in (MOCHA, LATTE):
        svg = render_music_svg(chosen, index, len(tracks), theme)
        (OUT_DIR / f"music-{theme.name}.svg").write_text(svg, encoding="utf-8")
    print(f"Generated music-dark.svg and music-light.svg for track {index}/{len(tracks)}")


if __name__ == "__main__":
    main()
