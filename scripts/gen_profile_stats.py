#!/usr/bin/env python3
"""Generate the animated Profile README cards as separate SVG files.

Every section (header, badges, languages, commits, activity, radar) is its own
self-contained, transparent SVG with its own CSS animation, so each can be
edited or restyled independently without touching the others.
"""

from __future__ import annotations

import collections
import datetime
import json
import math
import os
import pathlib
import urllib.request

USER = "verlpro228"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets"
STATS_CACHE = OUT_DIR / "stats.json"
API = "https://api.github.com"
HEADERS = {"User-Agent": "velpro-profile-motion", "Accept": "application/vnd.github+json"}
TOKEN = os.environ.get("GITHUB_TOKEN")
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"
SNAPSHOT = datetime.datetime.now(datetime.timezone.utc).strftime("%Y.%m.%d")

FONT = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans CJK SC',Arial,sans-serif"
MONO = "'DejaVu Sans Mono',Consolas,monospace"

# --- dark palette (aligned with GitHub dark-dimmed surface) -----------------
CARD = "#2d333b"
BORDER = "#444c56"
TEXT = "#cdd9e5"
MUTED = "#8b949e"
GRID = "#373e47"
ACCENT = "#38bdf8"
ACCENT2 = "#6366f1"
ACCENT3 = "#a78bfa"

ICONS = json.loads((OUT_DIR / "icons.json").read_text(encoding="utf-8"))

LANG_COLORS = {
    "Vue": "#34d399", "Python": "#4f9cf9", "C#": "#b388ff",
    "JavaScript": "#facc15", "TypeScript": "#3178c6", "HTML": "#e06c4e",
    "CSS": "#3b9fe0", "Go": "#2bb5a7", "C++": "#8b7cf0",
}

TAGLINE = "Frontend → AI Application → AI Full-Stack"
CHAR_W = 8.4
BADGES = [
    ("Vue", "V", "#2f9e6f", 64),
    ("React", "R", "#087ea4", 72),
    ("TypeScript", "TS", "#3178c6", 108),
    ("Python", "Py", "#3776ab", 88),
    ("FastAPI", "F", "#009688", 100),
    ("Node.js", "N", "#339933", 88),
    ("Docker", "D", "#2496ed", 84),
]
SKILLS = [("Frontend", 5), ("Backend", 4), ("AI / ML", 5), ("Data", 3), ("DevOps", 3), ("Mobile", 2)]

ANIM_BASE = ("animation-duration:12s;animation-iteration-count:infinite;"
             "animation-fill-mode:both;animation-timing-function:linear")
CARD_PAD = 8  # transparent padding baked into each card SVG for uniform grid gaps


def gh(path: str):
    req = urllib.request.Request(API + path, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def esc(value) -> str:
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, value, size=11, fill=TEXT, weight=0, anchor="start", mono=False, preserve=False):
    space = ' xml:space="preserve"' if preserve else ""
    weight_attr = f' font-weight="{weight}"' if weight else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{MONO if mono else FONT}" '
        f'font-size="{size}" fill="{fill}"{weight_attr} text-anchor="{anchor}"{space}>{esc(value)}</text>'
    )


def open_svg(width, height, title, desc):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="ttl dsc">',
        f'<title id="ttl">{esc(title)}</title>',
        f'<desc id="dsc">{esc(desc)}</desc>',
    ]


def base_style():
    return [
        "text{font-family:" + FONT + ";fill:" + TEXT + "}",
        ".muted{fill:" + MUTED + "}",
        ".mono,.letter{font-family:" + MONO + "}",
    ]


def load_cache():
    if STATS_CACHE.exists():
        return json.loads(STATS_CACHE.read_text(encoding="utf-8"))
    return None


def collect():
    """Fetch live stats; fall back to the last good cache on any API failure."""
    dates: list[str] = []
    try:
        repos = [r for r in gh(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
        languages = collections.Counter(r["language"] for r in repos if r["language"])
        for repo in repos:
            commits = gh(f"/repos/{USER}/{repo['name']}/commits?per_page=100")
            if isinstance(commits, list):
                dates.extend(c["commit"]["author"]["date"][:10] for c in commits)
    except Exception:
        cache = load_cache()
        if cache:
            return (cache["languages"], cache["per_month"],
                    cache["total"], cache["active_days"])
        raise

    per_month = collections.Counter(d[:7] for d in dates)
    result = {
        "languages": dict(languages),
        "per_month": dict(per_month),
        "total": len(dates),
        "active_days": len(set(dates)),
    }
    STATS_CACHE.parent.mkdir(exist_ok=True)
    STATS_CACHE.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return languages, per_month, len(dates), len(set(dates))


def month_series(per_month):
    keys_all = sorted(per_month) if per_month else []
    months = []
    if keys_all:
        y0, m0 = map(int, keys_all[0].split("-"))
        y1, m1 = map(int, keys_all[-1].split("-"))
        yr, mo = y0, m0
        while (yr, mo) <= (y1, m1):
            months.append(f"{yr:04d}-{mo:02d}")
            mo += 1
            if mo == 13:
                yr, mo = yr + 1, 1
    values = [int(per_month.get(k, 0)) for k in months]
    return keys_all, months, values


# ============================== HEADER ======================================
def css_header():
    r = base_style()
    r.append(f".letter,.cursor{{{ANIM_BASE}}}")
    for i in range(len(TAGLINE)):
        t = 3.0 + i * 0.26
        r.append(f"@keyframes type{i}{{0%,{t-0.1:.4f}%{{opacity:0}}{t:.4f}%,96%{{opacity:1}}100%{{opacity:0}}}}")
    cx = len(TAGLINE) * CHAR_W
    r.append("@keyframes cursorMove{"
             f"0%,2.9%{{transform:translateX(-{cx:.2f}px);opacity:.7;animation-timing-function:steps({len(TAGLINE)},end)}}"
             "14.5%,16%{transform:translateX(0);opacity:.7}"
             "18%,22%{opacity:0}24%,28%{opacity:.7}30%,34%{opacity:0}36%,40%{opacity:.7}"
             "42%,100%{transform:translateX(0);opacity:0}}")
    r.append("@media(prefers-reduced-motion:reduce){.letter,.cursor{animation:none!important}.cursor{opacity:0}}")
    return "\n".join(r)


def build_header():
    w, h = 800, 122
    p = open_svg(w, h, "Velpro — Frontend to AI Full-Stack",
                 "Animated header: Velpro, tagline Frontend → AI Application → AI Full-Stack, Frontend Engineer and AI application builder lines.")
    p.append("<style>" + css_header() + "</style>")
    p.append(text(0, 31, "Velpro", 25, weight=700))
    p.append(text(798, 29, "velpro.xyz ↗", 12, ACCENT, anchor="end"))
    for i, ch in enumerate(TAGLINE):
        p.append(f'<text class="letter" x="{i*CHAR_W:.2f}" y="58" font-size="14" '
                 f'xml:space="preserve" style="animation-name:type{i}">{esc(ch)}</text>')
    p.append(f'<rect class="cursor" x="{len(TAGLINE)*CHAR_W:.2f}" y="43" width="2" height="18" '
             f'fill="{ACCENT}" opacity=".7"/>')
    p.append(text(0, 86, "Frontend Engineer · Vue 3 / TypeScript / Vite", 12.5))
    p.append(text(0, 108, "AI application builder · FastAPI / RAG / LangGraph / Milvus", 12.5))
    p.append("</svg>")
    return "\n".join(p)


# ============================== BADGES ======================================
def css_badges(count):
    r = base_style()
    r.append(f".icon{{transform-box:fill-box;transform-origin:center;{ANIM_BASE}}}")
    for i in range(count):
        t = 6.0 + i * 1.4
        r.append(f"@keyframes pop{i}{{0%,{t:.4f}%{{opacity:0;transform:translateY(10px) scale(.8)}}"
                 f"{t+5:.4f}%,96%{{opacity:1;transform:none}}100%{{opacity:0}}}}")
    r.append("@media(prefers-reduced-motion:reduce){.icon{animation:none!important}}")
    return "\n".join(r)


def build_badges():
    total_w = sum(w for _, _, _, w in BADGES) + 11 * (len(BADGES) - 1)
    w, h = total_w + 2, 34
    top = 3.0
    p = open_svg(w, h, "Tech stack badges",
                 "Animated badges: Vue, React, TypeScript, Python, FastAPI, Node.js, Docker.")
    p.append("<style>" + css_badges(len(BADGES)) + "</style>")
    badge_x = 0.0
    for i, (label, mark, color, width) in enumerate(BADGES):
        p.append(f'<g class="icon" style="animation-name:pop{i}">')
        p.append(f'<rect x="{badge_x+0.5:.1f}" y="{top:.1f}" width="{width}" height="28" rx="7" '
                 f'fill="{CARD}" stroke="{BORDER}"/>')
        p.append(f'<rect x="{badge_x+7:.1f}" y="{top+3.5:.1f}" width="20" height="20" rx="5" fill="{color}"/>')
        icon = ICONS.get(label)
        if icon:
            scale = 13.0 / 24.0
            ox = badge_x + 7 + (20 - 13) / 2
            oy = top + 3.5 + (20 - 13) / 2
            p.append(f'<g transform="translate({ox:.2f}, {oy:.2f}) scale({scale:.4f})">'
                     f'<path d="{icon["path"]}" fill="#ffffff"/></g>')
        else:
            p.append(text(badge_x + 17, top + 18, mark, 10, "#ffffff", weight=700, anchor="middle"))
        p.append(text(badge_x + 34, top + 18, label, 11.5))
        p.append("</g>")
        badge_x += width + 11
    p.append("</svg>")
    return "\n".join(p)


# ============================== LANGUAGES ===================================
def css_languages(ring_specs):
    r = base_style()
    r.append(f".ring{{{ANIM_BASE}}}")
    for i, (dash, start) in enumerate(ring_specs):
        end = start + 10
        r.append(f"@keyframes ring{i}{{0%,{start:.4f}%{{stroke-dasharray:0 100}}"
                 f"{end:.4f}%,96%{{stroke-dasharray:{dash:.4f} {100-dash:.4f}}}"
                 f"100%{{stroke-dasharray:0 100;opacity:0}}}}")
    r.append("@media(prefers-reduced-motion:reduce){.ring{animation:none!important;stroke-dasharray:var(--d)!important}}")
    return "\n".join(r)


def build_languages(languages):
    languages = collections.Counter(languages)
    total_repos = sum(languages.values())
    lang_items = languages.most_common()
    ring_specs = []
    for _, count in lang_items:
        pct = 100.0 * count / total_repos
        ring_specs.append((pct, 8.0 + len(ring_specs) * 3.0))

    w, h = 392 + 2 * CARD_PAD, 183 + 2 * CARD_PAD
    desc = "Animated donut chart by repository count: " + ", ".join(f"{n} {c}" for n, c in lang_items)
    p = open_svg(w, h, "Primary Languages", desc)
    p.append(f'<defs><radialGradient id="gGlow"><stop offset="0%" stop-color="{ACCENT}" stop-opacity=".55"/>'
             f'<stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient></defs>')
    p.append("<style>" + css_languages(ring_specs) + "</style>")
    p.append(f'<g transform="translate({CARD_PAD},{CARD_PAD})">')
    p.append(f'<rect x="0.5" y="0.5" width="391" height="182" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(18, 27.5, "Primary Languages", 14, weight=650))
    p.append(text(373, 27.5, f"{total_repos} repos", 11, MUTED, anchor="end", mono=True))
    p.append(text(18, 45.5, "By repository count", 10, MUTED))

    rx, ry, rr = 95.0, 112.5, 43.0
    p.append(f'<circle cx="{rx}" cy="{ry}" r="{rr+11}" fill="url(#gGlow)" opacity=".35"/>')
    p.append(f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="none" stroke="{GRID}" stroke-width="14"/>')
    cumulative = 0.0
    for i, ((name, count), (dash, _)) in enumerate(zip(lang_items, ring_specs)):
        color = LANG_COLORS.get(name, ACCENT2)
        p.append(f'<circle class="ring" cx="{rx}" cy="{ry}" r="{rr}" fill="none" stroke="{color}" '
                 f'stroke-width="14" stroke-linecap="butt" pathLength="100" '
                 f'stroke-dasharray="0 100" stroke-dashoffset="{-cumulative:.3f}" '
                 f'transform="rotate(-90 {rx} {ry})" '
                 f'style="--d:{dash:.4f} {100-dash:.4f};animation-name:ring{i}"/>')
        cumulative += dash
    p.append(text(rx, ry + 5, str(total_repos), 20, weight=700, anchor="middle"))
    p.append(text(rx, ry + 21, "repos", 9, MUTED, anchor="middle"))
    for i, (name, count) in enumerate(lang_items):
        ly = 71.5 + i * 23
        color = LANG_COLORS.get(name, ACCENT2)
        p.append(f'<circle cx="181" cy="{ly-4}" r="3.5" fill="{color}"/>')
        p.append(text(192, ly, name, 11))
        p.append(text(373, ly, count, 11, MUTED, anchor="end"))
    p.append(text(18, 171.5, f"{len(lang_items)} labeled · Snapshot {SNAPSHOT}", 9, MUTED))
    p.append("</g></svg>")
    return "\n".join(p)


# ============================== COMMITS TREND ===============================
def css_commits(path_len):
    r = base_style()
    r.append(f".area,.trend,.enddot{{{ANIM_BASE}}}")
    r.append(f"@keyframes draw{{0%,8%{{stroke-dashoffset:{path_len:.3f}}}"
             f"26%,96%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:0;opacity:0}}}}")
    r.append("@keyframes areaFade{0%,8%{opacity:0}26%,96%{opacity:1}100%{opacity:0}}")
    r.append("@keyframes dotFade{0%,22%{opacity:0}30%,96%{opacity:1}100%{opacity:0}}")
    r.append("@keyframes pulse{0%,100%{transform:scale(.7);opacity:.35}50%{transform:scale(1.4);opacity:1}}")
    r.append("@keyframes sweep{0%{transform:translateX(-120px)}100%{transform:translateX(420px)}}")
    r.append(".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-in-out infinite}")
    r.append(".sweep{animation:sweep 5s linear infinite}")
    r.append("@media(prefers-reduced-motion:reduce){.area,.trend,.enddot,.pulse,.sweep{animation:none!important}"
             ".trend{stroke-dashoffset:0!important}.area,.enddot{opacity:1!important}}")
    return "\n".join(r)


def build_commits(per_month, total_commits, active_days):
    keys_all, months, bar_values = month_series(per_month)
    peak = max(bar_values) if bar_values else 1

    chart_x, chart_w, top, bottom = 42.0, 330.0, 60.5, 148.5
    points = []
    for i, v in enumerate(bar_values):
        x = chart_x + (i / max(len(bar_values) - 1, 1)) * chart_w
        y = bottom - (v / peak) * (bottom - top)
        points.append((x, y))
    path_len = sum(math.hypot(points[i+1][0]-points[i][0], points[i+1][1]-points[i][1])
                   for i in range(len(points)-1)) or 1.0

    date_from = f"{keys_all[0][:4]}.{keys_all[0][5:]}.01" if keys_all else "—"
    date_to = f"{keys_all[-1][:4]}.{keys_all[-1][5:]}" if keys_all else "—"
    w, h = 392 + 2 * CARD_PAD, 183 + 2 * CARD_PAD
    p = open_svg(w, h, "Public Commit Trend",
                 f"Animated line chart: {total_commits} commits over {active_days} active days, {date_from} to {date_to}.")
    p.append(f"""<defs>
<linearGradient id="gTrend" x1="0" y1="0" x2="0" y2="1">
<stop offset="0%" stop-color="{ACCENT}" stop-opacity=".48"/>
<stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="gLine" x1="0" y1="0" x2="1" y2="0">
<stop offset="0%" stop-color="{ACCENT}"/><stop offset="100%" stop-color="{ACCENT3}"/>
</linearGradient>
<radialGradient id="gGlow"><stop offset="0%" stop-color="{ACCENT}" stop-opacity=".55"/><stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<linearGradient id="gSweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{ACCENT}" stop-opacity="0"/><stop offset="50%" stop-color="{ACCENT}" stop-opacity=".12"/><stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>
</defs>""")
    p.append("<style>" + css_commits(path_len) + "</style>")
    p.append(f'<g transform="translate({CARD_PAD},{CARD_PAD})">')
    p.append(f'<rect x="0.5" y="0.5" width="391" height="182" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(18, 27.5, "Public Commit Trend", 14, weight=650))
    p.append(text(373, 27.5, f"{total_commits} commits · {active_days} active days", 10, MUTED, anchor="end"))
    p.append(text(18, 45.5, f"{date_from}–{date_to} · Monthly / UTC", 10, MUTED))

    for step, label in ((0, peak), (1, round(peak/2)), (2, 0)):
        y = top + step * (bottom - top) / 2
        p.append(f'<path d="M{chart_x},{y:.2f} H{chart_x+chart_w:.2f}" stroke="{GRID}" stroke-width="1"/>')
        p.append(text(chart_x - 8, y + 3, label, 8.5, MUTED, anchor="end", mono=True))
    p.append(f'<rect class="sweep" x="{chart_x}" y="{top}" width="6" height="{bottom-top}" fill="url(#gSweep)"/>')

    if points:
        line = " L".join(f"{x:.2f},{y:.2f}" for x, y in points)
        area = f"M{points[0][0]:.2f},{bottom:.2f} L{line} L{points[-1][0]:.2f},{bottom:.2f} Z"
        p.append(f'<path class="area" d="{area}" fill="url(#gTrend)" opacity="0" style="animation-name:areaFade"/>')
        p.append(f'<path class="trend" d="M{line}" fill="none" stroke="url(#gLine)" stroke-width="2.2" '
                 f'stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{path_len:.3f}" '
                 f'style="animation-name:draw;stroke-dashoffset:{path_len:.3f}"/>')
        ex, ey = points[-1]
        p.append(f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="10" fill="url(#gGlow)" class="pulse"/>')
        p.append(f'<circle class="enddot" cx="{ex:.2f}" cy="{ey:.2f}" r="3.2" fill="{ACCENT}" opacity="0" style="animation-name:dotFade"/>')
        stride = max(1, (len(months) + 5) // 6)
        for i, key in enumerate(months):
            if i % stride and i != len(months)-1:
                continue
            x = chart_x + (i / max(len(bar_values)-1, 1)) * chart_w
            anchor = "start" if i == 0 else "end" if i == len(months)-1 else "middle"
            p.append(text(x, 163.5, key[5:], 8.5, MUTED, anchor=anchor, mono=True))
    p.append(text(18, 171.5, "Owned public non-fork repos · Default branch · Committer UTC", 8, MUTED))
    p.append("</g></svg>")
    return "\n".join(p)


# ============================== MONTHLY ACTIVITY ============================
def css_activity(count):
    r = base_style()
    r.append(f".bar{{transform-box:fill-box;transform-origin:center bottom;{ANIM_BASE}}}")
    for i in range(count):
        t = 8.0 + i * 1.6
        r.append(f"@keyframes bar{i}{{0%,{t:.4f}%{{transform:scaleY(0)}}"
                 f"{t+10:.4f}%,96%{{transform:scaleY(1)}}100%{{transform:scaleY(1);opacity:0}}}}")
    r.append("@media(prefers-reduced-motion:reduce){.bar{animation:none!important}}")
    return "\n".join(r)


def build_activity(per_month, total_commits):
    _, months, bar_values = month_series(per_month)
    bar_peak = max(bar_values) if bar_values else 1
    bar_count = len(bar_values)

    w, h = 392 + 2 * CARD_PAD, 187 + 2 * CARD_PAD
    p = open_svg(w, h, "Monthly Activity",
                 f"Animated bar chart: commits per month over {len(months)} months, peak {bar_peak}, {total_commits} total.")
    p.append(f'<defs><linearGradient id="gBar" x1="0" y1="1" x2="0" y2="0">'
             f'<stop offset="0%" stop-color="#2563eb"/><stop offset="100%" stop-color="{ACCENT}"/>'
             f'</linearGradient></defs>')
    p.append("<style>" + css_activity(bar_count) + "</style>")
    p.append(f'<g transform="translate({CARD_PAD},{CARD_PAD})">')
    p.append(f'<rect x="0.5" y="0.5" width="391" height="186" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(18, 27.5, "Monthly Activity", 14, weight=650))
    p.append(text(373, 27.5, f"{len(months)} months", 11, MUTED, anchor="end", mono=True))
    p.append(text(18, 45.5, "Commits per month · UTC", 10, MUTED))

    bx0, bx1, btop, bbottom = 34.0, 375.0, 63.5, 154.5
    n = max(len(bar_values), 1)
    slot = (bx1 - bx0) / n
    bw = min(28.0, slot * 0.62)
    for i, v in enumerate(bar_values):
        x = bx0 + i * slot + (slot - bw) / 2
        height = max(2.0, (v / bar_peak) * (bbottom - btop)) if v else 2.0
        y = bbottom - height
        p.append(f'<rect class="bar" x="{x:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{height:.2f}" '
                 f'rx="3" fill="url(#gBar)" style="animation-name:bar{i}"/>')
        if v:
            p.append(text(x + bw/2, y - 5, v, 9, TEXT, anchor="middle", mono=True))
        p.append(text(x + bw/2, 169.5, months[i][5:], 8.5, MUTED, anchor="middle", mono=True))
    p.append(text(18, 181.5, f"Peak {bar_peak} commits · {total_commits} total", 9, MUTED))
    p.append("</g></svg>")
    return "\n".join(p)


# ============================== SKILL RADAR =================================
def css_radar():
    r = base_style()
    r.append(f".radar{{transform-box:fill-box;transform-origin:center;{ANIM_BASE}}}")
    r.append("@keyframes radarIn{0%,8%{transform:scale(0);opacity:0}"
             "24%,96%{transform:scale(1);opacity:1}100%{transform:scale(1);opacity:0}}")
    r.append("@media(prefers-reduced-motion:reduce){.radar{animation:none!important}}")
    return "\n".join(r)


def build_radar():
    w, h = 392 + 2 * CARD_PAD, 187 + 2 * CARD_PAD
    p = open_svg(w, h, "Skill Radar", "Animated radar chart: self-rated core capabilities across six dimensions.")
    p.append(f'<defs><linearGradient id="gRadar" x1="0" y1="0" x2="1" y2="1">'
             f'<stop offset="0%" stop-color="{ACCENT}" stop-opacity=".58"/>'
             f'<stop offset="100%" stop-color="{ACCENT3}" stop-opacity=".26"/></linearGradient></defs>')
    p.append("<style>" + css_radar() + "</style>")
    p.append(f'<g transform="translate({CARD_PAD},{CARD_PAD})">')
    p.append(f'<rect x="0.5" y="0.5" width="391" height="186" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(18, 27.5, "Skill Radar", 14, weight=650))
    p.append(text(373, 27.5, f"{len(SKILLS)} dimensions", 11, MUTED, anchor="end", mono=True))
    p.append(text(18, 45.5, "Self-rated core capabilities", 10, MUTED))

    rcx, rcy, rmax = 196.0, 108.0, 46.0
    for level in (1, 2, 3):
        rad = rmax * level / 3
        pts = " ".join(
            f"{rcx + rad*math.cos(math.radians(-90+i*60)):.2f},{rcy + rad*math.sin(math.radians(-90+i*60)):.2f}"
            for i in range(6)
        )
        p.append(f'<polygon points="{pts}" fill="none" stroke="{GRID}" stroke-width="1"/>')
    for i in range(6):
        a = math.radians(-90 + i * 60)
        p.append(f'<line x1="{rcx}" y1="{rcy}" x2="{rcx + rmax*math.cos(a):.2f}" y2="{rcy + rmax*math.sin(a):.2f}" '
                 f'stroke="{GRID}" stroke-width="1"/>')

    rpts = []
    for i, (_, val) in enumerate(SKILLS):
        a = math.radians(-90 + i * 60)
        r = rmax * val / 5
        rpts.append((rcx + r*math.cos(a), rcy + r*math.sin(a)))
    radar_poly = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in rpts)
    p.append(f'<g class="radar" style="animation-name:radarIn">')
    p.append(f'<path d="{radar_poly} Z" fill="url(#gRadar)" stroke="{ACCENT}" stroke-width="1.8"/>')
    for i, (_, val) in enumerate(SKILLS):
        a = math.radians(-90 + i * 60)
        r = rmax * val / 5
        x = rcx + r*math.cos(a); y = rcy + r*math.sin(a)
        p.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.8" fill="{ACCENT3}"/>')
    p.append("</g>")
    for i, (label, _) in enumerate(SKILLS):
        a = math.radians(-90 + i * 60)
        lx = rcx + 62*math.cos(a); ly = rcy + 62*math.sin(a)
        ca, sa = math.cos(a), math.sin(a)
        anchor = "start" if ca > 0.3 else "end" if ca < -0.3 else "middle"
        dy = 3 if abs(sa) < 0.4 else (9 if sa > 0 else -4)
        p.append(text(lx, ly + dy, label, 9, MUTED, anchor=anchor))
    p.append("</g></svg>")
    return "\n".join(p)


def main():
    languages, per_month, total, active = collect()
    outputs = {
        "header.svg": build_header(),
        "badges.svg": build_badges(),
        "languages-card.svg": build_languages(languages),
        "commits-card.svg": build_commits(per_month, total, active),
        "activity-card.svg": build_activity(per_month, total),
        "radar-card.svg": build_radar(),
    }
    OUT_DIR.mkdir(exist_ok=True)
    for obsolete in ("profile-motion.svg", "languages.svg", "commits.svg",
                     "activity.svg", "radar.svg"):
        old = OUT_DIR / obsolete
        if old.exists():
            old.unlink()
    for name, svg in outputs.items():
        path = OUT_DIR / name
        path.write_text(svg, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({len(svg)} chars)")
    print(f"languages: {dict(languages)}")
    print(f"commits: {total} total, {active} active days")


if __name__ == "__main__":
    main()
