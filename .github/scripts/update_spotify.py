#!/usr/bin/env python3
"""Fetch current/recent Spotify track and render Catppuccin Mocha/Latte SVGs."""

from __future__ import annotations

import base64
import html
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

OUT_DIR = Path("dist")

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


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
    green: str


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
    green="#a6e3a1",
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
    green="#40a02b",
)


@dataclass(frozen=True)
class TrackInfo:
    title: str
    artists: str
    album: str
    is_playing: bool
    cover_data_uri: str | None


def truncate(value: str, limit: int) -> str:
    """Truncate display text cleanly with an ellipsis."""
    cleaned = " ".join(value.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rstrip() + "…"


def refresh_access_token(client_id: str, client_secret: str, refresh_token: str) -> str:
    """Exchange a Spotify refresh token for a short-lived access token."""
    creds = base64.b64encode(f"{client_id}:{client_secret}".encode("utf-8")).decode("ascii")
    payload = urllib.parse.urlencode(
        {"grant_type": "refresh_token", "refresh_token": refresh_token}
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=payload,
        headers={
            "Authorization": f"Basic {creds}",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "dilruk25-spotify-card",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["access_token"]
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            err = json.loads(body)
            code = err.get("error", "unknown")
            desc = err.get("error_description", body)
        except json.JSONDecodeError:
            code, desc = "http_error", body
        raise RuntimeError(f"Spotify token refresh failed ({exc.code} {code}): {desc}") from exc


def spotify_get(path: str, access_token: str) -> tuple[int, dict | None]:
    """Perform an authenticated GET request against the Spotify Web API."""
    req = urllib.request.Request(
        f"https://api.spotify.com/v1/{path}",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as exc:
        if exc.code == 204:
            return 204, None
        raise


def fetch_cover_data_uri(images: list[dict]) -> str | None:
    """Download album cover art and return a Base64 data URI for GitHub camo compatibility."""
    if not images:
        return None
    # Prefer ~300px image (index 1) when available, otherwise fallback to first entry.
    target = images[1] if len(images) > 1 else images[0]
    url = target.get("url")
    if not url:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "dilruk25-spotify-card"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            blob = resp.read()
        mime = "image/png" if blob.startswith(b"\x89PNG") else "image/jpeg"
        encoded = base64.b64encode(blob).decode("ascii")
        return f"data:{mime};base64,{encoded}"
    except Exception:
        return None


def parse_track(item: dict, is_playing: bool) -> TrackInfo:
    """Extract normalized TrackInfo from a Spotify track payload."""
    artists = ", ".join(a.get("name", "") for a in item.get("artists", []) if a.get("name"))
    album_obj = item.get("album", {})
    return TrackInfo(
        title=item.get("name") or "Unknown Track",
        artists=artists or "Unknown Artist",
        album=album_obj.get("name") or "",
        is_playing=is_playing,
        cover_data_uri=fetch_cover_data_uri(album_obj.get("images", [])),
    )


def fetch_current_or_recent(access_token: str) -> TrackInfo | None:
    """Fetch currently playing track, or fallback to the latest recently played track."""
    status, current = spotify_get("me/player/currently-playing", access_token)
    if status == 200 and current and isinstance(current.get("item"), dict):
        return parse_track(current["item"], bool(current.get("is_playing")))

    _, recent = spotify_get("me/player/recently-played?limit=1", access_token)
    if recent and recent.get("items"):
        track_item = recent["items"][0].get("track")
        if isinstance(track_item, dict):
            return parse_track(track_item, False)
    return None


def render_spotify_svg(track: TrackInfo | None, t: Theme) -> str:
    """Render a Catppuccin-themed 840x104 Spotify card SVG."""
    if track is None:
        status_label = "SPOTIFY IDLE"
        status_color = t.subtext
        title_text = "No recent playback available"
        subtitle_text = "Play a track on Spotify to update this card"
        cover_uri = None
        is_playing = False
    else:
        status_label = "NOW PLAYING" if track.is_playing else "RECENTLY PLAYED"
        status_color = t.green if track.is_playing else t.mauve
        title_text = truncate(track.title, 46)
        sub = f"{track.artists} · {track.album}" if track.album else track.artists
        subtitle_text = truncate(sub, 62)
        cover_uri = track.cover_data_uri
        is_playing = track.is_playing

    eq_heights = [10, 18, 14, 20, 12, 16]
    eq_colors = [t.mauve, t.blue, t.teal]
    eq_bars = []
    for idx, h in enumerate(eq_heights):
        x = 772 + idx * 7
        y = 74 - h
        c = eq_colors[idx % len(eq_colors)]
        delay = idx * 0.14
        anim_cls = "eq-live" if is_playing else "eq-idle"
        eq_bars.append(
            f'<rect x="{x}" y="{y}" width="3.5" height="{h}" rx="1.75" fill="{c}" class="{anim_cls}" style="animation-delay: {delay:.2f}s;" />'
        )

    cover_block = (
        f'<image href="{cover_uri}" x="16" y="16" width="72" height="72" preserveAspectRatio="xMidYMid slice" clip-path="url(#cover-clip-{t.name})" />'
        if cover_uri
        else (
            f'<rect x="16" y="16" width="72" height="72" rx="8" fill="{t.base}" stroke="{t.surface0}" stroke-width="1" />'
            f'<path d="M46 61 V40 L61 37 V57 M46 45 L61 42" fill="none" stroke="{t.mauve}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />'
            f'<circle cx="43" cy="61" r="4" fill="{t.mauve}" />'
            f'<circle cx="58" cy="57" r="4" fill="{t.teal}" />'
        )
    )

    status_w = len(status_label) * 6.8 + 24
    status_x = 824 - status_w

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 104" width="840" height="104" role="img" aria-label="{html.escape(status_label)}: {html.escape(title_text)}">
  <defs>
    <clipPath id="cover-clip-{t.name}">
      <rect x="16" y="16" width="72" height="72" rx="8" />
    </clipPath>
    <linearGradient id="spot-accent-{t.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.mauve}" />
      <stop offset="50%" stop-color="{t.blue}" />
      <stop offset="100%" stop-color="{t.teal}" />
    </linearGradient>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .status {{ font-size: 10px; font-weight: 700; letter-spacing: 0.7px; fill: {status_color}; }}
    .title {{ font-size: 15.5px; font-weight: 700; fill: {t.text}; }}
    .sub {{ font-size: 12.5px; font-weight: 400; fill: {t.subtext}; }}
    .eq-live {{
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: pulseLive 1.1s ease-in-out infinite;
    }}
    .eq-idle {{
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: pulseIdle 2.8s ease-in-out infinite;
    }}
    @keyframes pulseLive {{
      0%, 100% {{ transform: scaleY(0.35); opacity: 0.55; }}
      50% {{ transform: scaleY(1); opacity: 0.95; }}
    }}
    @keyframes pulseIdle {{
      0%, 100% {{ transform: scaleY(0.5); opacity: 0.45; }}
      50% {{ transform: scaleY(0.75); opacity: 0.75; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .eq-live, .eq-idle {{ animation: none; }}
    }}
  </style>

  <rect x="1" y="1" width="838" height="102" rx="12" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.4" />
  <rect x="18" y="1" width="804" height="2" rx="1" fill="url(#spot-accent-{t.name})" opacity="0.85" />

  {cover_block}
  <rect x="16" y="16" width="72" height="72" rx="8" fill="none" stroke="{t.surface0}" stroke-width="1" />

  <!-- Status Pill -->
  <rect x="{status_x:.1f}" y="16" width="{status_w:.1f}" height="20" rx="10" fill="{t.base}" stroke="{status_color}" stroke-opacity="0.45" stroke-width="1" />
  <circle cx="{status_x + 11:.1f}" cy="26" r="2.5" fill="{status_color}" />
  <text x="{status_x + 19:.1f}" y="29.5" class="mono status">{html.escape(status_label)}</text>

  <!-- Track Metadata -->
  <text x="104" y="45" class="sans title">{html.escape(title_text)}</text>
  <text x="104" y="68" class="sans sub">{html.escape(subtitle_text)}</text>

  <!-- Equalizer Bars -->
  {''.join(eq_bars)}
</svg>
"""


def clean_secret(name: str) -> str:
    """Read an environment secret and strip accidental whitespace or quotes."""
    return os.environ[name].strip().strip("\"'")


def main() -> None:
    client_id = clean_secret("SPOTIFY_CLIENT_ID")
    client_secret = clean_secret("SPOTIFY_CLIENT_SECRET")
    refresh_token = clean_secret("SPOTIFY_REFRESH_TOKEN")

    access_token = refresh_access_token(client_id, client_secret, refresh_token)
    track = fetch_current_or_recent(access_token)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for theme in (MOCHA, LATTE):
        svg = render_spotify_svg(track, theme)
        (OUT_DIR / f"spotify-{theme.name}.svg").write_text(svg, encoding="utf-8")
    print(f"Generated spotify-dark.svg and spotify-light.svg in {OUT_DIR}")


if __name__ == "__main__":
    main()
