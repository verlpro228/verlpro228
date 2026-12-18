#!/usr/bin/env python3
"""Generate assets/profile-motion.svg — the animated dark-theme Profile card.

Renders one self-contained SVG (800x562) with a 12s CSS animation loop:
typewriter, cursor, badge pops, ring draw, line draw, bar rise and radar grow.
Palette is a dark navy/sky theme; layout follows a 2x2 stat-card grid.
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
OUT = ROOT / "assets" / "profile-motion.svg"
STATS_CACHE = ROOT / "assets" / "stats.json"
API = "https://api.github.com"
HEADERS = {"User-Agent": "velpro-profile-motion", "Accept": "application/vnd.github+json"}
TOKEN = os.environ.get("GITHUB_TOKEN")
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"
SNAPSHOT = datetime.datetime.now(datetime.timezone.utc).strftime("%Y.%m.%d")

FONT = "Inter,-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans CJK SC',Arial,sans-serif"
MONO = "'DejaVu Sans Mono',Consolas,monospace"

# --- dark palette (aligned with GitHub dark-dimmed surface) -----------------
BG = "#22272e"  # GitHub dark-dimmed canvas; also the self-contained panel base
CARD = "#2d333b"
BORDER = "#444c56"
TEXT = "#cdd9e5"
MUTED = "#8b949e"
GRID = "#373e47"
ACCENT = "#38bdf8"
ACCENT2 = "#6366f1"
ACCENT3 = "#a78bfa"

ICONS = json.loads((ROOT / "assets" / "icons.json").read_text(encoding="utf-8"))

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


def build_css(letters, badges, rings, bars, path_len):
    """All keyframes. Rings = [(dash_pct, start_pct), ...], bars = count."""
    r = []
    r.append("text{font-family:" + FONT + ";fill:" + TEXT + "}")
    r.append(".muted{fill:" + MUTED + "}")
    r.append(".mono,.letter{font-family:" + MONO + "}")
    r.append(".letter,.icon,.segment,.trend,.area,.enddot,.cursor,.ring,.bar,.radar{"
             "animation-duration:12s;animation-iteration-count:infinite;"
             "animation-fill-mode:both;animation-timing-function:linear}")
    r.append(".icon,.segment,.bar,.radar,.pulse{transform-box:fill-box;transform-origin:center}")
    r.append(".bar{transform-origin:center bottom}")

    for i in range(letters):
        t = 3.0 + i * 0.26
        r.append(f"@keyframes type{i}{{0%,{t-0.1:.4f}%{{opacity:0}}{t:.4f}%,96%{{opacity:1}}100%{{opacity:0}}}}")

    cx = letters * CHAR_W
    r.append("@keyframes cursorMove{"
             f"0%,2.9%{{transform:translateX(-{cx:.2f}px);opacity:.7;animation-timing-function:steps({letters},end)}}"
             "14.5%,16%{transform:translateX(0);opacity:.7}"
             "18%,22%{opacity:0}24%,28%{opacity:.7}30%,34%{opacity:0}36%,40%{opacity:.7}"
             "42%,100%{transform:translateX(0);opacity:0}}")

    for i in range(badges):
        t = 16.0 + i * 1.6
        r.append(f"@keyframes pop{i}{{0%,{t:.4f}%{{opacity:0;transform:translateY(10px) scale(.8)}}"
                 f"{t+5:.4f}%,96%{{opacity:1;transform:none}}100%{{opacity:0}}}}")

    for i, (dash, start) in enumerate(rings):
        end = start + 10
        r.append(f"@keyframes ring{i}{{0%,{start:.4f}%{{stroke-dasharray:0 100}}"
                 f"{end:.4f}%,96%{{stroke-dasharray:{dash:.4f} {100-dash:.4f}}}"
                 f"100%{{stroke-dasharray:0 100;opacity:0}}}}")

    r.append(f"@keyframes draw{{0%,26%{{stroke-dashoffset:{path_len:.3f}}}"
             f"40%,96%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:0;opacity:0}}}}")
    r.append("@keyframes areaFade{0%,26%{opacity:0}40%,96%{opacity:1}100%{opacity:0}}")
    r.append("@keyframes dotFade{0%,38%{opacity:0}46%,96%{opacity:1}100%{opacity:0}}")

    for i in range(bars):
        t = 30.0 + i * 1.8
        r.append(f"@keyframes bar{i}{{0%,{t:.4f}%{{transform:scaleY(0)}}"
                 f"{t+10:.4f}%,96%{{transform:scaleY(1)}}100%{{transform:scaleY(1);opacity:0}}}}")

    r.append("@keyframes radarIn{0%,36%{transform:scale(0);opacity:0}"
             "50%,96%{transform:scale(1);opacity:1}100%{transform:scale(1);opacity:0}}")
    r.append("@keyframes pulse{0%,100%{transform:scale(.7);opacity:.35}50%{transform:scale(1.4);opacity:1}}")
    r.append("@keyframes sweep{0%{transform:translateX(-120px)}100%{transform:translateX(420px)}}")
    r.append(".pulse{animation:pulse 2.4s ease-in-out infinite}")
    r.append("@media(prefers-reduced-motion:reduce){"
             ".letter,.icon,.segment,.trend,.area,.enddot,.cursor,.ring,.bar,.radar,.pulse{animation:none!important}"
             ".cursor{opacity:0}}")
    return "\n".join(r)


def build_svg(languages, per_month, total_commits, active_days):
    languages = collections.Counter(languages)
    p = []

    defs = f"""<defs>
<linearGradient id="gTrend" x1="0" y1="0" x2="0" y2="1">
<stop offset="0%" stop-color="{ACCENT}" stop-opacity=".48"/>
<stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="gLine" x1="0" y1="0" x2="1" y2="0">
<stop offset="0%" stop-color="{ACCENT}"/><stop offset="100%" stop-color="{ACCENT3}"/>
</linearGradient>
<linearGradient id="gBar" x1="0" y1="1" x2="0" y2="0">
<stop offset="0%" stop-color="#2563eb"/><stop offset="100%" stop-color="{ACCENT}"/>
</linearGradient>
<linearGradient id="gRadar" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="{ACCENT}" stop-opacity=".58"/><stop offset="100%" stop-color="{ACCENT3}" stop-opacity=".26"/>
</linearGradient>
<radialGradient id="gGlow"><stop offset="0%" stop-color="{ACCENT}" stop-opacity=".55"/><stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<linearGradient id="gSweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{ACCENT}" stop-opacity="0"/><stop offset="50%" stop-color="{ACCENT}" stop-opacity=".12"/><stop offset="100%" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>
</defs>"""

    # --- language ring geometry (computed before CSS) -----------------------
    total_repos = sum(languages.values())
    lang_items = languages.most_common()
    ring_specs = []
    cumulative = 0.0
    for _, count in lang_items:
        pct = 100.0 * count / total_repos
        ring_specs.append((pct, 20.0 + len(ring_specs) * 3.0))
        cumulative += pct

    # --- monthly bars geometry ---------------------------------------------
    if per_month:
        keys_all = sorted(per_month)
        y0, m0 = map(int, keys_all[0].split("-"))
        y1, m1 = map(int, keys_all[-1].split("-"))
        months = []
        yr, mo = y0, m0
        while (yr, mo) <= (y1, m1):
            months.append(f"{yr:04d}-{mo:02d}")
            mo += 1
            if mo == 13:
                yr, mo = yr + 1, 1
    else:
        months = []
    bar_values = [int(per_month.get(k, 0)) for k in months]
    bar_peak = max(bar_values) if bar_values else 1
    bar_count = len(bar_values)

    # --- trend line geometry ------------------------------------------------
    chart_x, chart_w, top, bottom = 450.0, 330.0, 228.0, 316.0
    peak = bar_peak
    points = []
    for i, v in enumerate(bar_values):
        x = chart_x + (i / max(len(bar_values) - 1, 1)) * chart_w
        y = bottom - (v / peak) * (bottom - top)
        points.append((x, y))
    path_len = sum(math.hypot(points[i+1][0]-points[i][0], points[i+1][1]-points[i][1])
                   for i in range(len(points)-1)) or 1.0

    css = build_css(len(TAGLINE), len(BADGES), ring_specs, bar_count, path_len)

    p.append('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="562" viewBox="0 0 800 562" role="img" aria-labelledby="ttl dsc">')
    p.append('<title id="ttl">Velpro — Frontend to AI Full-Stack</title>')
    p.append(f'<desc id="dsc">Animated dark profile card with language distribution, commit trend, monthly activity and skill radar. Snapshot {SNAPSHOT}.</desc>')
    p.append(defs)
    p.append("<style>" + css + "</style>")
    # Self-contained rounded panel in GitHub's dark-dimmed canvas colour:
    # seamless on dark-dimmed, and a readable dark card on light theme.
    p.append(f'<rect width="800" height="562" rx="14" fill="{BG}"/>')

    # --- header -------------------------------------------------------------
    p.append(text(0, 31, "Velpro", 25, weight=700))
    p.append(text(798, 29, "velpro.xyz ↗", 12, ACCENT, anchor="end"))
    for i, ch in enumerate(TAGLINE):
        p.append(f'<text class="letter" x="{i*CHAR_W:.2f}" y="58" font-size="14" xml:space="preserve" style="animation-name:type{i}">{esc(ch)}</text>')
    p.append(f'<rect class="cursor" x="{len(TAGLINE)*CHAR_W:.2f}" y="43" width="2" height="18" fill="{ACCENT}" opacity=".7"/>')
    p.append(text(0, 86, "Frontend Engineer · Vue 3 / TypeScript / Vite", 12.5))
    p.append(text(0, 108, "AI application builder · FastAPI / RAG / LangGraph / Milvus", 12.5))

    badge_x = 0.0
    for i, (label, mark, color, width) in enumerate(BADGES):
        p.append(f'<g class="icon" style="animation-name:pop{i}">')
        p.append(f'<rect x="{badge_x+0.5:.1f}" y="125.5" width="{width}" height="28" rx="7" fill="{CARD}" stroke="{BORDER}"/>')
        p.append(f'<rect x="{badge_x+7:.1f}" y="129" width="20" height="20" rx="5" fill="{color}"/>')
        icon = ICONS.get(label)
        if icon:
            scale = 13.0 / 24.0
            ox = badge_x + 7 + (20 - 13) / 2
            oy = 129 + (20 - 13) / 2
            p.append(f'<g transform="translate({ox:.2f}, {oy:.2f}) scale({scale:.4f})">'
                     f'<path d="{icon["path"]}" fill="#ffffff"/></g>')
        else:
            p.append(text(badge_x + 17, 143, mark, 10, "#ffffff", weight=700, anchor="middle"))
        p.append(text(badge_x + 34, 143.5, label, 11.5))
        p.append("</g>")
        badge_x += width + 11

    # ============ CARD 1: Primary Languages (ring) ==========================
    c1x, c1y, cw, ch = 0.5, 168.0, 391.0, 182.0
    p.append(f'<rect x="{c1x}" y="{c1y}" width="{cw}" height="{ch}" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(18, 195, "Primary Languages", 14, weight=650))
    p.append(text(373, 195, f"{total_repos} repos", 11, MUTED, anchor="end", mono=True))
    p.append(text(18, 213, "By repository count", 10, MUTED))

    rx, ry, rr = 95.0, 280.0, 43.0
    p.append(f'<circle cx="{rx}" cy="{ry}" r="{rr+11}" fill="url(#gGlow)" opacity=".35"/>')
    p.append(f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="none" stroke="{GRID}" stroke-width="14"/>')
    cumulative = 0.0
    for i, ((name, count), (dash, _)) in enumerate(zip(lang_items, ring_specs)):
        color = LANG_COLORS.get(name, ACCENT2)
        p.append(f'<circle class="ring" cx="{rx}" cy="{ry}" r="{rr}" fill="none" stroke="{color}" '
                 f'stroke-width="14" stroke-linecap="butt" pathLength="100" '
                 f'stroke-dasharray="0 100" stroke-dashoffset="{-cumulative:.3f}" '
                 f'transform="rotate(-90 {rx} {ry})" style="animation-name:ring{i}"/>')
        cumulative += dash
    p.append(text(rx, ry + 5, str(total_repos), 20, weight=700, anchor="middle"))
    p.append(text(rx, ry + 21, "repos", 9, MUTED, anchor="middle"))
    for i, (name, count) in enumerate(lang_items):
        ly = 239 + i * 23
        color = LANG_COLORS.get(name, ACCENT2)
        p.append(f'<circle cx="181" cy="{ly-4}" r="3.5" fill="{color}"/>')
        p.append(text(192, ly, name, 11))
        p.append(text(373, ly, count, 11, MUTED, anchor="end"))
    p.append(text(18, 339, f"{len(lang_items)} labeled · Snapshot {SNAPSHOT}", 9, MUTED))

    # ============ CARD 2: Public Commit Trend (line + fill) =================
    p.append(f'<rect x="408.5" y="{c1y}" width="{cw}" height="{ch}" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(426, 195, "Public Commit Trend", 14, weight=650))
    p.append(text(781, 195, f"{total_commits} commits · {active_days} active days", 10, MUTED, anchor="end"))
    date_from = f"{keys_all[0][:4]}.{keys_all[0][5:]}.01" if keys_all else "—"
    date_to = f"{keys_all[-1][:4]}.{keys_all[-1][5:]}" if keys_all else "—"
    p.append(text(426, 213, f"{date_from}–{date_to} · Monthly / UTC", 10, MUTED))

    for step, label in ((0, peak), (1, round(peak/2)), (2, 0)):
        y = top + step * (bottom - top) / 2
        p.append(f'<path d="M{chart_x},{y:.2f} H{chart_x+chart_w:.2f}" stroke="{GRID}" stroke-width="1"/>')
        p.append(text(chart_x - 8, y + 3, label, 8.5, MUTED, anchor="end", mono=True))
    p.append(f'<rect x="{chart_x}" y="{top}" width="6" height="{bottom-top}" fill="url(#gSweep)" style="animation:sweep 5s linear infinite"/>')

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
            p.append(text(x, 331, key[5:], 8.5, MUTED, anchor=anchor, mono=True))
    p.append(text(426, 339, "Owned public non-fork repos · Default branch · Committer UTC", 8, MUTED))

    # ============ CARD 3: Monthly Activity (rising bars) ====================
    c3y = 364.0
    p.append(f'<rect x="{c1x}" y="{c3y}" width="{cw}" height="186" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(18, 391, "Monthly Activity", 14, weight=650))
    p.append(text(373, 391, f"{len(months)} months", 11, MUTED, anchor="end", mono=True))
    p.append(text(18, 409, "Commits per month · UTC", 10, MUTED))

    bx0, bx1, btop, bbottom = 34.0, 375.0, 427.0, 518.0
    n = max(len(bar_values), 1)
    slot = (bx1 - bx0) / n
    bw = min(28.0, slot * 0.62)
    for i, v in enumerate(bar_values):
        x = bx0 + i * slot + (slot - bw) / 2
        h = max(2.0, (v / bar_peak) * (bbottom - btop)) if v else 2.0
        y = bbottom - h
        p.append(f'<rect class="bar" x="{x:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{h:.2f}" '
                 f'rx="3" fill="url(#gBar)" style="animation-name:bar{i}"/>')
        if v:
            p.append(text(x + bw/2, y - 5, v, 9, TEXT, anchor="middle", mono=True))
        p.append(text(x + bw/2, 533, months[i][5:], 8.5, MUTED, anchor="middle", mono=True))
    p.append(text(18, 545, "Peak " + str(bar_peak) + " commits · " + f"{total_commits} total", 9, MUTED))

    # ============ CARD 4: Skill Radar (growing polygon) =====================
    p.append(f'<rect x="408.5" y="{c3y}" width="{cw}" height="186" rx="12" fill="{CARD}" stroke="{BORDER}"/>')
    p.append(text(426, 391, "Skill Radar", 14, weight=650))
    p.append(text(781, 391, f"{len(SKILLS)} dimensions", 11, MUTED, anchor="end", mono=True))
    p.append(text(426, 409, "Self-rated core capabilities", 10, MUTED))

    rcx, rcy, rmax = 604.0, 478.0, 48.0
    for level in (1, 2, 3):
        rad = rmax * level / 3
        pts = " ".join(
            f"{rcx + rad*math.cos(math.radians(-90+i*60)):.2f},{rcy + rad*math.sin(math.radians(-90+i*60)):.2f}"
            for i in range(6)
        )
        p.append(f'<polygon points="{pts}" fill="none" stroke="{GRID}" stroke-width="1"/>')
    for i in range(6):
        a = math.radians(-90 + i * 60)
        p.append(f'<line x1="{rcx}" y1="{rcy}" x2="{rcx + rmax*math.cos(a):.2f}" y2="{rcy + rmax*math.sin(a):.2f}" stroke="{GRID}" stroke-width="1"/>')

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
        lx = rcx + 66*math.cos(a); ly = rcy + 66*math.sin(a)
        ca, sa = math.cos(a), math.sin(a)
        anchor = "start" if ca > 0.3 else "end" if ca < -0.3 else "middle"
        dy = 3 if abs(sa) < 0.4 else (9 if sa > 0 else -4)
        p.append(text(lx, ly + dy, label, 9, MUTED, anchor=anchor))

    p.append("</svg>")
    return "\n".join(p)


def main():
    languages, per_month, total, active = collect()
    svg = build_svg(languages, per_month, total, active)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(svg)} chars)")
    print(f"languages: {dict(languages)}")
    print(f"commits: {total} total, {active} active days")


if __name__ == "__main__":
    main()
