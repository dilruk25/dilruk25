#!/usr/bin/env python3
"""Generate Catppuccin Mocha (dark) and Latte (light) SVG assets for dilruk25."""

from __future__ import annotations

import re
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catppuccin import FONT_MONO, FONT_SANS, THEMES, Theme, minify_svg

ROOT_DIR = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT_DIR / "assets"
ICONS_DIR = ROOT_DIR / ".github/data/skillicons"


def write_svg(filename: str, content: str) -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / filename).write_text(minify_svg(content), encoding="utf-8")


def build_hero(t: Theme) -> str:
    phrases = [
        "Building backend systems.",
        "Java & Spring Boot.",
        "Microservices & distributed systems.",
        "Exploring frontend engineering.",
        "Building, learning and improving.",
    ]
    phrase_nodes = []
    for idx, phrase in enumerate(phrases):
        cls = "phrase-first" if idx == 0 else "phrase-rest"
        delay = idx * 3.0
        phrase_nodes.append(
            f'<text x="72" y="121" class="mono phrase {cls}" style="animation-delay: {delay:.1f}s;">{escape(phrase)}</text>'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 160" width="840" height="160" role="img" aria-label="Dilruk Jayasinghe - Software Engineer">
  <defs>
    <linearGradient id="accent-grad-{t.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.mauve}" />
      <stop offset="50%" stop-color="{t.blue}" />
      <stop offset="100%" stop-color="{t.teal}" />
    </linearGradient>
    <linearGradient id="glow-grad-{t.name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t.mauve}" stop-opacity="0.10" />
      <stop offset="100%" stop-color="{t.teal}" stop-opacity="0.03" />
    </linearGradient>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .title {{ font-size: 28px; font-weight: 700; letter-spacing: 2.4px; fill: {t.text}; }}
    .subtitle {{ font-size: 13.5px; font-weight: 500; fill: {t.subtext}; }}
    .sep {{ fill: {t.mauve}; font-weight: 700; }}
    .prompt {{ font-size: 13.5px; font-weight: 600; fill: {t.teal}; }}
    .phrase {{
      font-size: 13.5px;
      font-weight: 500;
      fill: {t.text};
      opacity: 0;
      animation: phraseCycle 15s ease-in-out infinite;
    }}
    .cursor {{
      font-size: 15px; font-weight: 700; fill: {t.mauve};
      animation: blink 1s steps(2, start) infinite;
    }}
    .pulse-bar {{
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: eq 1.8s ease-in-out infinite;
    }}
    .b1 {{ animation-delay: 0.0s; }}
    .b2 {{ animation-delay: 0.25s; }}
    .b3 {{ animation-delay: 0.5s; }}
    .b4 {{ animation-delay: 0.15s; }}
    .b5 {{ animation-delay: 0.4s; }}
    @keyframes phraseCycle {{
      0%   {{ opacity: 0; clip-path: inset(0 100% 0 0); }}
      4%   {{ opacity: 1; clip-path: inset(0 0 0 0); }}
      17%  {{ opacity: 1; clip-path: inset(0 0 0 0); }}
      20%  {{ opacity: 0; clip-path: inset(0 0 0 0); }}
      100% {{ opacity: 0; clip-path: inset(0 100% 0 0); }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.15; }}
    }}
    @keyframes eq {{
      0%, 100% {{ transform: scaleY(0.45); opacity: 0.45; }}
      50% {{ transform: scaleY(1); opacity: 0.9; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .phrase-first {{ opacity: 1; clip-path: none; animation: none; }}
      .phrase-rest {{ opacity: 0; animation: none; }}
      .cursor, .pulse-bar {{ animation: none; }}
    }}
  </style>

  <rect x="1" y="1" width="838" height="158" rx="14" fill="{t.base}" stroke="{t.surface0}" stroke-width="1.5" />
  <rect x="2" y="2" width="836" height="156" rx="13" fill="url(#glow-grad-{t.name})" />
  <rect x="24" y="1" width="792" height="3" rx="1.5" fill="url(#accent-grad-{t.name})" />

  <!-- Subtle right-side audio-inspired rhythm bars -->
  <g transform="translate(748, 56)" opacity="0.78">
    <rect x="0"  y="12" width="4" height="24" rx="2" fill="{t.mauve}" class="pulse-bar b1" />
    <rect x="10" y="4"  width="4" height="32" rx="2" fill="{t.blue}"  class="pulse-bar b2" />
    <rect x="20" y="0"  width="4" height="36" rx="2" fill="{t.teal}"  class="pulse-bar b3" />
    <rect x="30" y="8"  width="4" height="28" rx="2" fill="{t.blue}"  class="pulse-bar b4" />
    <rect x="40" y="14" width="4" height="22" rx="2" fill="{t.mauve}" class="pulse-bar b5" />
  </g>

  <text x="36" y="54" class="sans title">DILRUK JAYASINGHE</text>
  <text x="36" y="82" class="sans subtitle">
    Software Engineer <tspan class="sep"> | </tspan> Backend-focused <tspan class="sep"> | </tspan> Full-stack curious
  </text>

  <!-- Typing prompt box -->
  <rect x="36" y="100" width="528" height="32" rx="8" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1" />
  <text x="48" y="121" class="mono prompt">~/</text>
  {''.join(phrase_nodes)}
  <text x="544" y="122" class="mono cursor">/</text>
</svg>
"""


def build_terminal(t: Theme) -> str:
    lines = [
        ("cmd", 0.2, 70, "whoami", t.text),
        ("out", 0.85, 94, "Software Engineer  ·  Backend-focused developer", t.subtext),
        ("cmd", 1.45, 130, "interests", t.text),
        ("bullet", 2.0, 154, "Java & Spring Boot", t.text),
        ("bullet", 2.25, 176, "REST APIs & Microservices", t.text),
        ("bullet", 2.5, 198, "Distributed Systems & Event-Driven Architecture", t.text),
        ("bullet", 2.75, 220, "MySQL, MariaDB, Redis, Kafka & RabbitMQ", t.text),
        ("bullet", 3.0, 242, "TypeScript, React & Clean Maintainable Code", t.text),
        ("cmd", 3.6, 276, "currently", t.text),
        ("out", 4.15, 300, "Building  ·  Learning  ·  Improving", t.teal),
    ]

    body_elements = []
    for kind, delay, y, text, color in lines:
        if kind == "cmd":
            body_elements.append(
                f"""
                <text x="26" y="{y}" class="mono reveal-cmd" style="animation-delay: {delay:.2f}s;">
                  <tspan class="prompt-user">dilruk@github</tspan><tspan class="prompt-sep">:</tspan><tspan class="prompt-path">~</tspan><tspan class="prompt-sym">$ </tspan><tspan class="cmd" fill="{color}">{escape(text)}</tspan>
                </text>"""
            )
        elif kind == "bullet":
            body_elements.append(
                f"""
                <text x="30" y="{y}" class="mono reveal" style="animation-delay: {delay:.2f}s;">
                  <tspan class="chevron">&gt; </tspan><tspan class="out" fill="{color}">{escape(text)}</tspan>
                </text>"""
            )
        else:
            body_elements.append(
                f"""
                <text x="26" y="{y}" class="mono out reveal" fill="{color}" style="animation-delay: {delay:.2f}s;">{escape(text)}</text>"""
            )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 364" width="840" height="364" role="img" aria-label="Animated developer terminal introduction">
  <style>
    .mono {{ font-family: {FONT_MONO}; font-size: 13px; }}
    .title-bar-text {{ font-family: {FONT_MONO}; font-size: 12px; fill: {t.subtext}; }}
    .badge-text {{ font-family: {FONT_MONO}; font-size: 11px; fill: {t.teal}; }}
    .prompt-user {{ fill: {t.mauve}; font-weight: 600; }}
    .prompt-sep {{ fill: {t.subtext}; }}
    .prompt-path {{ fill: {t.blue}; font-weight: 600; }}
    .prompt-sym {{ fill: {t.teal}; font-weight: 600; }}
    .cmd {{ font-weight: 600; }}
    .chevron {{ fill: {t.mauve}; font-weight: 700; }}
    .out {{ font-weight: 400; }}
    .reveal {{
      opacity: 0;
      animation: fadeUp 0.28s ease-out forwards;
    }}
    .reveal-cmd {{
      opacity: 0;
      animation: typeReveal 0.45s ease-out forwards;
    }}
    .slash-cursor-wrap {{
      opacity: 0;
      animation: fadeUp 0.25s ease-out 4.5s forwards;
    }}
    .slash-cursor {{
      fill: {t.mauve};
      font-weight: 700;
      font-size: 15px;
      transform-box: fill-box;
      transform-origin: center;
      animation: slashBlink 1.1s steps(2, start) infinite, slashTremble 4.8s ease-in-out 5s infinite;
    }}
    /* Active when SVG is viewed directly in a browser */
    .slash-cursor-wrap:hover .slash-cursor {{
      fill: {t.teal};
      animation: slashShakeHover 0.35s ease-in-out infinite;
    }}
    @keyframes fadeUp {{
      from {{ opacity: 0; transform: translateY(3px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes typeReveal {{
      0% {{ opacity: 0; clip-path: inset(0 75% 0 0); }}
      20% {{ opacity: 1; clip-path: inset(0 65% 0 0); }}
      100% {{ opacity: 1; clip-path: inset(0 0 0 0); }}
    }}
    @keyframes slashBlink {{
      0%, 52% {{ opacity: 1; }}
      53%, 100% {{ opacity: 0.18; }}
    }}
    @keyframes slashTremble {{
      0%, 88%, 100% {{ transform: rotate(0deg) translateX(0); }}
      90% {{ transform: rotate(-10deg) translateX(-1px); }}
      92% {{ transform: rotate(10deg) translateX(1px); }}
      94% {{ transform: rotate(-8deg) translateX(-1px); }}
      96% {{ transform: rotate(6deg) translateX(0.5px); }}
    }}
    @keyframes slashShakeHover {{
      0%, 100% {{ transform: rotate(0deg) translateX(0); }}
      25% {{ transform: rotate(-12deg) translateX(-1.5px); }}
      50% {{ transform: rotate(12deg) translateX(1.5px); }}
      75% {{ transform: rotate(-8deg) translateX(-1px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .reveal, .reveal-cmd, .slash-cursor-wrap {{ opacity: 1; clip-path: none; animation: none; }}
      .slash-cursor {{ animation: none; }}
    }}
  </style>

  <!-- Terminal Window Frame -->
  <rect x="1" y="1" width="838" height="362" rx="12" fill="{t.base}" stroke="{t.surface0}" stroke-width="1.5" />

  <!-- Title Bar -->
  <path d="M 1 13 A 12 12 0 0 1 13 1 H 827 A 12 12 0 0 1 839 13 V 38 H 1 Z" fill="{t.mantle}" />
  <line x1="1" y1="38" x2="839" y2="38" stroke="{t.surface0}" stroke-width="1" />

  <!-- Window Controls -->
  <circle cx="24" cy="20" r="5.5" fill="{t.red}" />
  <circle cx="44" cy="20" r="5.5" fill="{t.yellow}" />
  <circle cx="64" cy="20" r="5.5" fill="{t.green}" />

  <text x="420" y="24" text-anchor="middle" class="title-bar-text">dilruk@github: ~</text>
  <rect x="780" y="10" width="40" height="20" rx="5" fill="{t.crust}" stroke="{t.surface0}" stroke-width="1" />
  <text x="800" y="24" text-anchor="middle" class="badge-text">zsh</text>

  <!-- Progressive Terminal Output -->
  {''.join(body_elements)}

  <!-- Final Prompt with Animated Slash Cursor -->
  <text x="26" y="336" class="mono slash-cursor-wrap">
    <tspan class="prompt-user">dilruk@github</tspan><tspan class="prompt-sep">:</tspan><tspan class="prompt-path">~</tspan><tspan class="prompt-sym">$ </tspan><tspan class="slash-cursor">/</tspan>
  </text>
</svg>
"""


def build_workflow_stages(t: Theme) -> dict[str, str]:
    stages = [
        (
            "1-build",
            "01",
            "BUILD",
            "Java · Spring · APIs",
            t.mauve,
            0.0,
            '<path d="M21 22 L17 26 L21 30 M29 22 L33 26 L29 30 M26.5 20.5 L23.5 31.5" fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" />',
        ),
        (
            "2-data",
            "02",
            "DATA",
            "MySQL · MariaDB · Redis",
            t.blue,
            0.6,
            '<ellipse cx="25" cy="21" rx="7" ry="2.6" fill="none" stroke="{c}" stroke-width="1.8" />'
            '<path d="M18 21 V30.5 C18 32 21.1 33.2 25 33.2 C28.9 33.2 32 32 32 30.5 V21" fill="none" stroke="{c}" stroke-width="1.8" />'
            '<path d="M18 25.8 C18 27.3 21.1 28.5 25 28.5 C28.9 28.5 32 27.3 32 25.8" fill="none" stroke="{c}" stroke-width="1.6" />',
        ),
        (
            "3-events",
            "03",
            "EVENTS",
            "Kafka · RabbitMQ",
            t.teal,
            1.2,
            '<circle cx="19" cy="26" r="2.3" fill="none" stroke="{c}" stroke-width="1.8" />'
            '<circle cx="31" cy="21.5" r="2.3" fill="none" stroke="{c}" stroke-width="1.8" />'
            '<circle cx="31" cy="30.5" r="2.3" fill="none" stroke="{c}" stroke-width="1.8" />'
            '<path d="M21.2 25.2 L28.8 22.3 M21.2 26.8 L28.8 29.7" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" />',
        ),
        (
            "4-test",
            "04",
            "TEST",
            "Quality · Reliability",
            t.green,
            1.8,
            '<path d="M25 19 L32 21.8 V26.5 C32 30.5 29 33 25 34.2 C21 33 18 30.5 18 26.5 V21.8 Z" fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round" />'
            '<path d="M22 26.5 L24.2 28.8 L28.5 24" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />',
        ),
        (
            "5-ship",
            "05",
            "SHIP",
            "Docker · CI/CD",
            t.yellow,
            2.4,
            '<path d="M18 23.5 L25 19.5 L32 23.5 V30 L25 34 L18 30 Z" fill="none" stroke="{c}" stroke-width="1.8" stroke-linejoin="round" />'
            '<path d="M18 23.5 L25 27.2 L32 23.5 M25 27.2 V34" fill="none" stroke="{c}" stroke-width="1.6" stroke-linejoin="round" />',
        ),
    ]

    result: dict[str, str] = {}
    for slug, num, title, sub, accent, delay, icon_tpl in stages:
        icon = icon_tpl.format(c=accent)
        has_next = num != "05"
        arrow_svg = (
            f'<path d="M144 45 L149 49 L144 53" fill="none" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" opacity="0.7" />'
            if has_next
            else ""
        )
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 156 98" width="156" height="98" role="img" aria-label="{title}: {sub}">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    .num {{ font-size: 10px; font-weight: 700; fill: {accent}; opacity: 0.85; }}
    .stage {{ font-size: 13px; font-weight: 700; letter-spacing: 1px; fill: {t.text}; }}
    .sub {{ font-size: 10px; font-weight: 500; fill: {t.subtext}; }}
    .node-pulse {{
      animation: pulseGlow 3s ease-in-out {delay:.1f}s infinite;
    }}
    @keyframes pulseGlow {{
      0%, 100% {{ opacity: 0.75; }}
      35% {{ opacity: 1; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .node-pulse {{ animation: none; }}
    }}
  </style>

  <rect x="1" y="1" width="154" height="96" rx="10" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.5" />
  <rect x="12" y="1" width="132" height="2.5" rx="1.25" fill="{accent}" opacity="0.85" />

  <rect x="12" y="13" width="26" height="26" rx="6" fill="{t.base}" stroke="{t.surface0}" stroke-width="1" />
  <g class="node-pulse">
    {icon}
  </g>

  <text x="142" y="25" text-anchor="end" class="mono num">{num}</text>
  <text x="14" y="57" class="sans stage">{title}</text>
  <text x="14" y="73" class="sans sub">{escape(sub)}</text>

  <line x1="14" y1="86" x2="142" y2="86" stroke="{t.surface0}" stroke-width="2" stroke-linecap="round" />
  <circle cx="14" cy="86" r="2.8" fill="{accent}">
    <animate attributeName="cx" values="14;142" dur="3s" begin="{delay:.1f}s" repeatCount="indefinite" />
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.85;1" dur="3s" begin="{delay:.1f}s" repeatCount="indefinite" />
  </circle>
  {arrow_svg}
</svg>
"""
        result[f"workflow-{slug}-{t.name}.svg"] = svg
    return result


def build_wave(t: Theme) -> str:
    bar_heights = [10, 18, 26, 14, 30, 22, 12, 28, 34, 20, 16, 30, 24, 12, 26, 18, 12, 8]
    colors = [t.mauve, t.blue, t.teal]
    bars = []
    start_x = 420 - (len(bar_heights) * 8) // 2
    for i, h in enumerate(bar_heights):
        x = start_x + i * 8
        y = 24 - h // 2
        c = colors[i % len(colors)]
        delay = (i * 0.11) % 1.4
        bars.append(
            f'<rect x="{x}" y="{y}" width="3.5" height="{h}" rx="1.75" fill="{c}" class="eq-bar" style="animation-delay: {delay:.2f}s;" />'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 56" width="840" height="56" role="img" aria-label="Music-inspired waveform separator">
  <defs>
    <linearGradient id="line-l-{t.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.surface0}" stop-opacity="0" />
      <stop offset="100%" stop-color="{t.mauve}" stop-opacity="0.7" />
    </linearGradient>
    <linearGradient id="line-r-{t.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.teal}" stop-opacity="0.7" />
      <stop offset="100%" stop-color="{t.surface0}" stop-opacity="0" />
    </linearGradient>
  </defs>
  <style>
    .eq-bar {{
      transform-box: fill-box;
      transform-origin: center;
      animation: eqPulse 1.5s ease-in-out infinite;
    }}
    .caption {{
      font-family: {FONT_MONO};
      font-size: 9.5px;
      letter-spacing: 1.5px;
      fill: {t.subtext};
      opacity: 0.75;
    }}
    @keyframes eqPulse {{
      0%, 100% {{ transform: scaleY(0.42); opacity: 0.5; }}
      50% {{ transform: scaleY(1); opacity: 0.95; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .eq-bar {{ animation: none; }}
    }}
  </style>

  <line x1="20" y1="24" x2="326" y2="24" stroke="url(#line-l-{t.name})" stroke-width="1.5" />
  <line x1="514" y1="24" x2="820" y2="24" stroke="url(#line-r-{t.name})" stroke-width="1.5" />

  {''.join(bars)}

  <text x="420" y="51" text-anchor="middle" class="caption">EDM · DANCE · TRANCE · POP</text>
</svg>
"""


def build_contacts(t: Theme) -> dict[str, str]:
    items = [
        (
            "github",
            "GitHub",
            t.mauve,
            122,
            '<path d="M18 11.5a6.5 6.5 0 0 0-2.05 12.67c.32.06.44-.14.44-.31v-1.1c-1.8.39-2.18-.87-2.18-.87-.3-.75-.72-.95-.72-.95-.59-.4.04-.39.04-.39.65.05.99.67.99.67.58.99 1.52.7 1.89.54.06-.42.23-.7.41-.86-1.44-.16-2.95-.72-2.95-3.2 0-.71.25-1.29.67-1.74-.07-.16-.29-.82.06-1.72 0 0 .55-.18 1.79.66a6.2 6.2 0 0 1 3.26 0c1.24-.84 1.79-.66 1.79-.66.35.9.13 1.56.06 1.72.42.45.67 1.03.67 1.74 0 2.49-1.51 3.04-2.96 3.2.23.2.44.6.44 1.21v1.8c0 .17.12.37.44.31A6.5 6.5 0 0 0 18 11.5z" fill="{c}" />',
        ),
        (
            "linkedin",
            "LinkedIn",
            t.blue,
            132,
            '<rect x="11.5" y="11.5" width="13" height="13" rx="2.5" fill="none" stroke="{c}" stroke-width="1.6" />'
            '<circle cx="15" cy="15" r="1" fill="{c}" />'
            '<path d="M15 17.5 V21.5 M18 21.5 V17.5 M18 19 C18 17.6 21 17.6 21 19.2 V21.5" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" />',
        ),
        (
            "email",
            "Email",
            t.teal,
            114,
            '<rect x="11" y="13" width="14" height="10" rx="2" fill="none" stroke="{c}" stroke-width="1.6" />'
            '<path d="M11.5 14 L18 19 L24.5 14" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />',
        ),
        (
            "leetcode",
            "LeetCode",
            t.yellow,
            134,
            '<path d="M19.5 12.5 L14 18 L19.5 23.5 M15.5 18 H23" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />',
        ),
        (
            "stackoverflow",
            "Stack Overflow",
            t.green,
            164,
            '<path d="M13 19.5 V23 H23 V19.5 M15 20.5 H21 M15.3 18 L21.1 19.2 M16.3 15.3 L21.7 17.8 M18 12.8 L22.5 16.5" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" />',
        ),
        (
            "portfolio",
            "Portfolio",
            t.teal,
            128,
            '<circle cx="18" cy="18" r="6.2" fill="none" stroke="{c}" stroke-width="1.5" />'
            '<ellipse cx="18" cy="18" rx="2.8" ry="6.2" fill="none" stroke="{c}" stroke-width="1.3" />'
            '<line x1="12" y1="18" x2="24" y2="18" stroke="{c}" stroke-width="1.3" />',
        ),
    ]

    result: dict[str, str] = {}
    for slug, label, accent, width, icon_tpl in items:
        icon = icon_tpl.format(c=accent)
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 36" width="{width}" height="36" role="img" aria-label="{label}">
  <style>
    .lbl {{ font-family: {FONT_SANS}; font-size: 12.5px; font-weight: 600; fill: {t.text}; }}
  </style>
  <rect x="1" y="1" width="{width - 2}" height="34" rx="8" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.2" />
  <rect x="1" y="7" width="3" height="22" rx="1.5" fill="{accent}" />
  {icon}
  <text x="33" y="22.5" class="lbl">{label}</text>
</svg>
"""
        result[f"contact-{slug}-{t.name}.svg"] = svg
    return result


def build_interests(t: Theme) -> str:
    columns = [
        (
            "Core Architecture",
            t.mauve,
            ("Backend Systems", "Microservices Architecture", "Domain-Driven Design"),
        ),
        (
            "Distributed & Data",
            t.blue,
            ("Distributed Systems", "Event-Driven Architecture", "Database Design"),
        ),
        (
            "Craft & Quality",
            t.teal,
            ("API Design", "Software Quality", "Performance & Maintainability"),
        ),
    ]

    col_blocks = []
    col_w = 258
    gap = 15
    start_x = 18
    for idx, (heading, accent, items) in enumerate(columns):
        x = start_x + idx * (col_w + gap)
        pills = []
        for row, item in enumerate(items):
            py = 56 + row * 32
            pills.append(
                f"""
                <rect x="{x + 14}" y="{py}" width="{col_w - 28}" height="24" rx="6" fill="{t.base}" stroke="{t.surface0}" stroke-width="1" />
                <circle cx="{x + 26}" cy="{py + 12}" r="2.5" fill="{accent}" />
                <text x="{x + 36}" y="{py + 16}" class="sans item">{escape(item)}</text>"""
            )
        col_blocks.append(
            f"""
            <rect x="{x}" y="14" width="{col_w}" height="146" rx="10" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.3" />
            <rect x="{x + 14}" y="14" width="{col_w - 28}" height="2.5" rx="1.25" fill="{accent}" opacity="0.9" />
            <text x="{x + 16}" y="40" class="mono col-title" fill="{accent}">{escape(heading.upper())}</text>
            {''.join(pills)}"""
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 174" width="840" height="174" role="img" aria-label="Engineering Interests">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    .col-title {{ font-size: 11px; font-weight: 700; letter-spacing: 0.9px; }}
    .item {{ font-size: 12px; font-weight: 500; fill: {t.text}; }}
  </style>
  <rect x="1" y="1" width="838" height="172" rx="12" fill="{t.base}" stroke="{t.surface0}" stroke-width="1.5" />
  {''.join(col_blocks)}
</svg>
"""


def build_projects(t: Theme) -> dict[str, str]:
    projects = [
        (
            "Ticketcorner",
            "Completed backend system (not publicly listed on GitHub)",
            "Backend Completed",
            t.green,
            t.mauve,
            ("Backend",),
            False,
        ),
        (
            "portfolio",
            "Developer portfolio website in Catppuccin Mocha & Latte",
            "Completed",
            t.green,
            t.teal,
            ("Next.js", "TypeScript", "Tailwind CSS"),
            True,
        ),
        (
            "employee-management-system",
            "Spring Boot REST API with controller, service, and JPA persistence layers",
            "Backend Completed",
            t.green,
            t.blue,
            ("Java", "Spring Boot", "JPA", "MySQL", "H2", "Maven"),
            True,
        ),
        (
            "book-trail",
            "Library Book Lending system web application",
            "Completed",
            t.green,
            t.teal,
            ("React", "TypeScript", "Tailwind CSS", "Vite"),
            True,
        ),
        (
            "occacia-monorepo",
            "AI-Powered Occasion Planning Marketplace — CI/CD, Docker, and full-stack contributions",
            "Completed",
            t.green,
            t.mauve,
            ("Python", "TypeScript", "Docker", "CI/CD"),
            True,
        ),
        (
            "plane-booking-system",
            "Java seat allocation and booking management system",
            "Completed",
            t.green,
            t.blue,
            ("Java",),
            True,
        ),
        (
            "Flame-Jumper-Red-Cap-Rescue",
            "Interactive browser mini-game with score progression and asset pipeline",
            "Completed",
            t.green,
            t.yellow,
            ("JavaScript", "HTML", "CSS"),
            True,
        ),
    ]

    result: dict[str, str] = {}
    for slug, desc, status, status_color, accent, stack, is_public in projects:
        # Build bottom compact stack tags
        tag_nodes = []
        cursor_x = 20
        for tech in stack:
            tw = max(48, len(tech) * 7 + 18)
            tag_nodes.append(
                f"""
                <rect x="{cursor_x}" y="58" width="{tw}" height="20" rx="5" fill="{t.base}" stroke="{t.surface0}" stroke-width="1" />
                <text x="{cursor_x + tw / 2:.1f}" y="71.5" text-anchor="middle" class="mono tag">{escape(tech)}</text>"""
            )
            cursor_x += tw + 8

        status_w = len(status) * 6.8 + 22
        status_x = 820 - status_w - (28 if is_public else 12)
        trailing_icon = (
            f'<path d="M806 20 H814 V28 M814 20 L805 29" fill="none" stroke="{t.subtext}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />'
            if is_public
            else ""
        )

        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 92" width="840" height="92" role="img" aria-label="{escape(slug)}: {escape(desc)}">
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .repo {{ font-size: 14.5px; font-weight: 700; fill: {t.text}; }}
    .desc {{ font-size: 12.5px; font-weight: 400; fill: {t.subtext}; }}
    .status {{ font-size: 10.5px; font-weight: 600; fill: {status_color}; }}
    .tag {{ font-size: 10.5px; font-weight: 500; fill: {t.text}; }}
  </style>

  <rect x="1" y="1" width="838" height="90" rx="11" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.4" />
  <rect x="1" y="14" width="3.5" height="64" rx="1.75" fill="{accent}" />

  <!-- Minimal repo icon -->
  <path d="M22 18 H32 V30 H22 Z M24.5 18 V30 M25.5 22 H30 M25.5 25.5 H29" fill="none" stroke="{accent}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />

  <text x="42" y="28" class="mono repo">{escape(slug)}</text>

  <!-- Status pill -->
  <rect x="{status_x:.1f}" y="14" width="{status_w:.1f}" height="20" rx="10" fill="{t.base}" stroke="{status_color}" stroke-opacity="0.45" stroke-width="1" />
  <circle cx="{status_x + 10:.1f}" cy="24" r="2.5" fill="{status_color}" />
  <text x="{status_x + 17:.1f}" y="27.5" class="mono status">{escape(status)}</text>

  {trailing_icon}

  <text x="20" y="48" class="sans desc">{escape(desc)}</text>

  {''.join(tag_nodes)}
</svg>
"""
        result[f"project-{slug}-{t.name}.svg"] = svg
    return result


def embed_icon_strip(slug: str, theme_name: str, x: int = 18, y: int = 12, target_h: int = 36) -> str:
    """Load a bundled skillicons SVG and embed it as a sized nested <svg>."""
    raw = (ICONS_DIR / f"icons-{slug}-{theme_name}.svg").read_text(encoding="utf-8").strip()
    w_match = re.search(r'\bwidth="([0-9.]+)"', raw)
    h_match = re.search(r'\bheight="([0-9.]+)"', raw)
    orig_w = float(w_match.group(1)) if w_match else 160.5
    orig_h = float(h_match.group(1)) if h_match else 48.0
    scaled_w = round(orig_w * (target_h / orig_h), 2)
    tag_end = raw.index(">") + 1
    head = raw[:tag_end]
    head = re.sub(r'\bwidth="[^"]+"', f'x="{x}" y="{y}" width="{scaled_w}"', head, count=1)
    head = re.sub(r'\bheight="[^"]+"', f'height="{target_h}"', head, count=1)
    return head + raw[tag_end:]


def build_tech_cards(t: Theme) -> dict[str, str]:
    groups = [
        ("backend", "Backend Engineering", t.mauve, ("Java", "Spring Boot", "REST APIs", "Microservices", "Domain-Driven Design")),
        ("data", "Databases and Caching", t.blue, ("MySQL", "MariaDB", "Redis")),
        ("messaging", "Messaging and Distributed Systems", t.teal, ("Apache Kafka", "RabbitMQ", "Event-Driven Architecture", "Distributed Systems")),
        ("frontend", "Frontend Development", t.mauve, ("TypeScript", "JavaScript", "React", "HTML", "CSS", "Tailwind CSS")),
        ("testing", "Testing and Quality", t.green, ("Postman", "GitLab CI/CD", "Software Quality", "API Design")),
        ("devops", "DevOps and Tools", t.yellow, ("Docker", "Git", "GitLab", "GitLab CI/CD", "Linux", "Maven", "Postman", "DataGrip")),
        ("languages", "Additional Programming", t.blue, ("Python",)),
    ]

    result: dict[str, str] = {}
    for slug, label, accent, items in groups:
        pills = []
        cursor_x = 18
        for item in items:
            pw = max(48, round(len(item) * 6.9 + 22))
            pills.append(
                f"""
                <rect x="{cursor_x}" y="56" width="{pw}" height="24" rx="6" fill="{t.base}" stroke="{t.surface0}" stroke-width="1" />
                <circle cx="{cursor_x + 11}" cy="68" r="2.2" fill="{accent}" />
                <text x="{cursor_x + 19}" y="71.5" class="mono tag">{escape(item)}</text>"""
            )
            cursor_x += pw + 8
        if cursor_x > 824:
            raise ValueError(f"Tech card {slug} overflowed width: {cursor_x}")

        icons_svg = embed_icon_strip(slug, t.name)
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 92" width="840" height="92" role="img" aria-label="{escape(label)}: {escape(', '.join(items))}">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .tag {{ font-size: 11px; font-weight: 500; fill: {t.text}; }}
  </style>
  <rect x="1" y="1" width="838" height="90" rx="11" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.3" />
  <rect x="1" y="12" width="3.5" height="68" rx="1.75" fill="{accent}" />
  {icons_svg}
  {''.join(pills)}
</svg>
"""
        result[f"tech-{slug}-{t.name}.svg"] = svg
    return result


def build_footer(t: Theme) -> str:
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 68" width="840" height="68" role="img" aria-label="Build. Learn. Create Something Great.">
  <defs>
    <linearGradient id="foot-grad-{t.name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t.mauve}" stop-opacity="0.65" />
      <stop offset="50%" stop-color="{t.blue}" stop-opacity="0.65" />
      <stop offset="100%" stop-color="{t.teal}" stop-opacity="0.65" />
    </linearGradient>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; font-size: 13.5px; font-weight: 600; letter-spacing: 0.4px; fill: {t.text}; }}
    .mono {{ font-family: {FONT_MONO}; font-size: 12px; fill: {t.subtext}; }}
    .slash {{
      fill: {t.mauve}; font-weight: 700;
      animation: blink 1.1s steps(2, start) infinite;
    }}
    .fbar {{
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: feq 1.4s ease-in-out infinite;
    }}
    .fb1 {{ animation-delay: 0.0s; }}
    .fb2 {{ animation-delay: 0.2s; }}
    .fb3 {{ animation-delay: 0.4s; }}
    .fb4 {{ animation-delay: 0.1s; }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.18; }}
    }}
    @keyframes feq {{
      0%, 100% {{ transform: scaleY(0.45); opacity: 0.55; }}
      50% {{ transform: scaleY(1); opacity: 0.95; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .slash, .fbar {{ animation: none; }}
    }}
  </style>

  <rect x="1" y="1" width="838" height="66" rx="12" fill="{t.mantle}" stroke="{t.surface0}" stroke-width="1.2" />
  <rect x="24" y="1" width="792" height="2" rx="1" fill="url(#foot-grad-{t.name})" />

  <g transform="translate(26, 23)">
    <rect x="0"  y="8" width="3" height="14" rx="1.5" fill="{t.mauve}" class="fbar fb1" />
    <rect x="6"  y="3" width="3" height="19" rx="1.5" fill="{t.blue}"  class="fbar fb2" />
    <rect x="12" y="0" width="3" height="22" rx="1.5" fill="{t.teal}"  class="fbar fb3" />
    <rect x="18" y="6" width="3" height="16" rx="1.5" fill="{t.blue}"  class="fbar fb4" />
  </g>

  <text x="420" y="39" text-anchor="middle" class="sans">Build. Learn. Create Something Great.</text>

  <text x="814" y="38" text-anchor="end" class="mono">
    ~/dilruk25 <tspan class="slash">/</tspan>
  </text>
</svg>
"""


def main() -> None:
    for theme in THEMES:
        write_svg(f"hero-{theme.name}.svg", build_hero(theme))
        write_svg(f"terminal-{theme.name}.svg", build_terminal(theme))
        for fname, content in build_workflow_stages(theme).items():
            write_svg(fname, content)
        write_svg(f"wave-{theme.name}.svg", build_wave(theme))
        write_svg(f"interests-{theme.name}.svg", build_interests(theme))
        for fname, content in build_tech_cards(theme).items():
            write_svg(fname, content)
        for fname, content in build_projects(theme).items():
            write_svg(fname, content)
        for fname, content in build_contacts(theme).items():
            write_svg(fname, content)
        write_svg(f"footer-{theme.name}.svg", build_footer(theme))
    print(f"Generated {len(list(ASSETS_DIR.glob('*.svg')))} SVG files in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
