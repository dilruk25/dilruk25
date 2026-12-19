#!/usr/bin/env python3
"""Rotate up to 10 YouTube / YouTube Music tracks into Catppuccin Mocha/Latte SVGs."""

from __future__ import annotations

import base64
import html
import json
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catppuccin import FONT_MONO, FONT_SANS, LATTE, MOCHA, THEMES, Theme, fetch_bytes, minify_svg, truncate

CONFIG_PATH = Path(".github/data/youtube-music.json")
OUT_DIR = Path("dist")

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


@dataclass(frozen=True)
class Track:
    video_id: str
    title: str
    artist: str
    thumb_data_uri: str | None = None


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
        return seg or None
    if "youtube.com" in host:
        qs = urllib.parse.parse_qs(parsed.query)
        if "v" in qs and qs["v"]:
            return qs["v"][0]
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("shorts", "embed", "live"):
            return parts[1]
    return None


def fetch_playlist_tracks(playlist_id: str, max_tracks: int) -> list[Track]:
    """Fetch up to max_tracks entries from YouTube's public Atom playlist feed."""
    feed_url = f"https://www.youtube.com/feeds/videos.xml?playlist_id={urllib.parse.quote(playlist_id)}"
    xml_bytes = fetch_bytes(feed_url, user_agent="dilruk25-music-rotator")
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
            data = json.loads(fetch_bytes(oembed_url, user_agent="dilruk25-music-rotator").decode("utf-8"))
            title = title or data.get("title", "Untitled Track")
            artist = artist or data.get("author_name", "YouTube Music")
        except Exception:
            title = title or f"Track {video_id}"
            artist = artist or "YouTube Music"
    return Track(video_id=video_id, title=title, artist=artist)


def _parse_max_tracks(config: dict) -> int:
    try:
        return max(1, min(10, int(config.get("max_tracks", 10))))
    except (TypeError, ValueError):
        return 10


def _parse_track_entry(entry: object) -> tuple[str, str, str] | None:
    if isinstance(entry, str):
        vid = extract_video_id(entry)
        return (vid, "", "") if vid else None
    if isinstance(entry, dict):
        vid = extract_video_id(str(entry.get("url", "")))
        if vid:
            return (vid, str(entry.get("title", "")), str(entry.get("artist", "")))
    return None


def fetch_thumb_data_uri(video_id: str) -> str | None:
    """Download YouTube thumbnail and encode as a Base64 data URI for GitHub camo."""
    for quality in ("mqdefault.jpg", "hqdefault.jpg"):
        try:
            blob = fetch_bytes(f"https://i.ytimg.com/vi/{video_id}/{quality}", user_agent="dilruk25-music-rotator")
            mime = "image/png" if blob.startswith(b"\x89PNG") else "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(blob).decode('ascii')}"
        except Exception:
            continue
    return None


def select_and_resolve_track(config: dict, run_number: int) -> tuple[Track, int, int] | None:
    """Select one rotating track in O(1) network calls when explicit tracks are provided."""
    max_tracks = _parse_max_tracks(config)
    raw_entries = [p for e in (config.get("tracks") or [])[:max_tracks] if (p := _parse_track_entry(e)) is not None]

    if raw_entries:
        total = len(raw_entries)
        idx = run_number % total
        vid, title_ov, artist_ov = raw_entries[idx]
        chosen = fetch_oembed_track(vid, title_ov, artist_ov)
        thumb = fetch_thumb_data_uri(chosen.video_id)
        return Track(chosen.video_id, chosen.title, chosen.artist, thumb), idx + 1, total

    if config.get("playlist_url"):
        pid = extract_playlist_id(str(config["playlist_url"]))
        if pid:
            tracks = fetch_playlist_tracks(pid, max_tracks)
            if tracks:
                total = len(tracks)
                idx = run_number % total
                chosen = tracks[idx]
                thumb = fetch_thumb_data_uri(chosen.video_id)
                return Track(chosen.video_id, chosen.title, chosen.artist, thumb), idx + 1, total

    return None


def render_music_svg(track: Track, index: int, total: int, t: Theme) -> str:
    """Render a Catppuccin-themed 840x104 rotating track SVG card."""
    badge = f"TRACK {index:02d} / {total:02d} · YOUTUBE"
    title_text = truncate(track.title, 44)
    artist_text = truncate(track.artist, 58)

    eq_heights = [10, 18, 14, 22, 12, 16]
    eq_colors = [t.mauve, t.blue, t.teal]
    eq_bars = [
        f'<rect x="{772 + i * 7}" y="{76 - h}" width="3.5" height="{h}" rx="1.75" fill="{eq_colors[i % 3]}" class="eq-bar" style="animation-delay:{i * 0.14:.2f}s" />'
        for i, h in enumerate(eq_heights)
    ]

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

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 104" width="840" height="104" role="img" aria-label="{html.escape(badge)}: {html.escape(title_text)}">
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
    .sans{{font-family:{FONT_SANS};}}
    .mono{{font-family:{FONT_MONO};}}
    .badge{{font-size:10px;font-weight:700;letter-spacing:0.7px;fill:{t.teal};}}
    .title{{font-size:15.5px;font-weight:700;fill:{t.text};}}
    .sub{{font-size:12.5px;font-weight:400;fill:{t.subtext};}}
    .eq-bar{{transform-box:fill-box;transform-origin:center bottom;animation:eqPulse 1.3s ease-in-out infinite;}}
    @keyframes eqPulse{{0%,100%{{transform:scaleY(0.38);opacity:0.52;}}50%{{transform:scaleY(1);opacity:0.95;}}}}
    @media (prefers-reduced-motion:reduce){{.eq-bar{{animation:none;}}}}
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
</svg>"""
    return minify_svg(svg)


def main() -> None:
    if not CONFIG_PATH.exists():
        print(f"::notice::{CONFIG_PATH} not found; skipping music card generation.")
        return

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    run_number = int(os.environ.get("GITHUB_RUN_NUMBER", "0"))
    selected = select_and_resolve_track(config, run_number)
    if selected is None:
        print("::notice::No playlist_url or tracks configured in .github/data/youtube-music.json yet; skipping.")
        return

    chosen, index, total = selected
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        svg = render_music_svg(chosen, index, total, theme)
        (OUT_DIR / f"music-{theme.name}.svg").write_text(svg, encoding="utf-8")
    print(f"Generated music-dark.svg and music-light.svg for track {index}/{total}")


if __name__ == "__main__":
    main()
