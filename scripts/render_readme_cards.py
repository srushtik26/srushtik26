"""
Render all animated SVG cards for Srushti Kadam's GitHub Profile README.

Reads:
  - data/contributions.json (real GitHub contributions & streaks)
  - data/projects.json (verified projects, achievements, tech stack, profile)

Writes:
  - cards/*.svg

Supports STATIC=1 environment variable to render the final static frame
(ideal for screenshots or reduced-motion testing).
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from theme import (  # noqa: E402
    BTN_HEIGHT,
    BTN_WIDTH,
    CARD_WIDTH,
    PALETTE,
    TILE_HEIGHT,
    TILE_WIDTH,
    TIMELINE,
    card_backdrop_defs,
    card_frame,
    esc,
    is_static_mode,
    render_pills,
    section_eyebrow,
    smil_count_up,
    svg_document,
    wrap_text,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("render_readme_cards")

DATA_DIR = ROOT / "data"
CARDS_DIR = ROOT / "cards"


def _fmt_date(iso_str: str) -> str:
    if not iso_str:
        return "—"
    try:
        return datetime.strptime(iso_str, "%Y-%m-%d").strftime("%b %d, %Y")
    except ValueError:
        return iso_str


def _accent_color(name: str) -> str:
    return {
        "pink": PALETTE["pink"],
        "lavender": PALETTE["lavender"],
        "purple": PALETTE["purple"],
    }.get(name, PALETTE["pink"])


# ---------------------------------------------------------------------------
# 1. Hero Card
# ---------------------------------------------------------------------------
def render_hero(profile: dict, contrib: dict) -> str:
    w, h = CARD_WIDTH, 292
    t = TIMELINE.hero
    static = is_static_mode()

    shine_anim = (
        ""
        if static
        else '<animateTransform attributeName="gradientTransform" type="translate" '
        'from="-1 0" to="1 0" dur="5.2s" repeatCount="indefinite" />'
    )

    defs = card_backdrop_defs("hero") + f"""
    <linearGradient id="hero-name-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PALETTE['white']}" />
      <stop offset="35%" stop-color="{PALETTE['lavender']}" />
      <stop offset="50%" stop-color="{PALETTE['pink']}" />
      <stop offset="65%" stop-color="{PALETTE['lavender']}" />
      <stop offset="100%" stop-color="{PALETTE['white']}" />
      {shine_anim}
    </linearGradient>
    <pattern id="hero-grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{PALETTE['border_subtle']}" stroke-width="0.6" />
    </pattern>
    """

    repos_n = contrib.get("public_repos", 20)
    total_c = contrib.get("total_contributions", 0)

    body = (
        card_frame(w, h, "hero")
        + f"""
  <!-- Subtle technical dot/grid texture -->
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="url(#hero-grid)" opacity="0.42" />

  <!-- Top status prompt -->
  <g class="reveal" style="animation-delay:{t + 0.05:.2f}s">
    <circle cx="40" cy="40" r="4.5" fill="{PALETTE['pink']}" class="pulse" />
    <text x="54" y="44" class="mono" font-size="12" fill="{PALETTE['lavender']}">~/srushtik26</text>
    <text x="150" y="44" class="mono" font-size="11" fill="{PALETTE['dim']}">·</text>
    <text x="164" y="44" class="mono" font-size="11.5" fill="{PALETTE['muted']}">Electronics &amp; CS · AI/ML Specialization</text>
  </g>

  <!-- Main Name Wordmark -->
  <g class="reveal" style="animation-delay:{t + 0.16:.2f}s">
    <text x="36" y="106" class="sans" font-size="44" font-weight="800" letter-spacing="-0.8" fill="url(#hero-name-grad)">SRUSHTI KADAM</text>
  </g>

  <!-- Role Positioning -->
  <g class="reveal" style="animation-delay:{t + 0.28:.2f}s">
    <text x="38" y="136" class="mono" font-size="13.5" font-weight="600" fill="{PALETTE['pink']}">AI Engineer</text>
    <text x="135" y="136" class="mono" font-size="13.5" fill="{PALETTE['dim']}">|</text>
    <text x="150" y="136" class="mono" font-size="13.5" font-weight="600" fill="{PALETTE['lavender']}">Software Developer</text>
    <text x="307" y="136" class="mono" font-size="13.5" fill="{PALETTE['dim']}">|</text>
    <text x="322" y="136" class="mono" font-size="13.5" font-weight="600" fill="{PALETTE['white']}">FinTech Builder</text>
  </g>

  <!-- Animated Accent Line -->
  <line x1="38" y1="156" x2="288" y2="156" stroke="url(#hero-accent)" stroke-width="2.2"
        stroke-linecap="round" stroke-dasharray="320" stroke-dashoffset="0"
        style="animation: drawLine 0.9s cubic-bezier(0.22,1,0.36,1) {t + 0.32:.2f}s both;" />

  <!-- Tagline -->
  <g class="reveal" style="animation-delay:{t + 0.42:.2f}s">
    <text x="38" y="190" class="sans" font-size="15" fill="{PALETTE['muted']}">Building intelligent products that turn complex ideas</text>
    <text x="38" y="212" class="sans" font-size="15" fill="{PALETTE['muted']}">into measurable real-world solutions.</text>
  </g>

  <!-- Footer quick-link pills inside hero -->
  <g class="reveal" style="animation-delay:{t + 0.54:.2f}s">
    <rect x="38" y="236" width="178" height="30" rx="15" fill="{PALETTE['surface_2']}" stroke="{PALETTE['pink']}" stroke-opacity="0.65" stroke-width="1" />
    <text x="127" y="255" class="mono" font-size="11.5" fill="{PALETTE['pink']}" text-anchor="middle">srushti26.vercel.app ↗</text>

    <rect x="226" y="236" width="154" height="30" rx="15" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1" />
    <text x="303" y="255" class="mono" font-size="11.5" fill="{PALETTE['white']}" text-anchor="middle">github/srushtik26</text>
  </g>

  <!-- Right-side Terminal Profile Card (abstract developer dossier, no AI portrait) -->
  <g class="reveal" style="animation-delay:{t + 0.36:.2f}s">
    <rect x="536" y="32" width="292" height="228" rx="14" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1" />
    <line x1="536" y1="64" x2="828" y2="64" stroke="{PALETTE['border']}" stroke-width="1" />
    <circle cx="556" cy="48" r="4.2" fill="{PALETTE['pink']}" />
    <circle cx="571" cy="48" r="4.2" fill="{PALETTE['lavender']}" />
    <circle cx="586" cy="48" r="4.2" fill="{PALETTE['purple']}" />
    <text x="812" y="52" class="mono" font-size="10.5" fill="{PALETTE['dim']}" text-anchor="end">profile.yml</text>

    <text x="554" y="92" class="mono" font-size="11.5" fill="{PALETTE['lavender']}">current:</text>
    <text x="618" y="92" class="mono" font-size="11.5" fill="{PALETTE['white']}">AI Automation @ Plutus</text>

    <text x="554" y="118" class="mono" font-size="11.5" fill="{PALETTE['lavender']}">prev:</text>
    <text x="618" y="118" class="mono" font-size="11.5" fill="{PALETTE['white']}">Java Intern @ BSE India</text>

    <text x="554" y="144" class="mono" font-size="11.5" fill="{PALETTE['lavender']}">awards:</text>
    <text x="618" y="144" class="mono" font-size="11.5" fill="{PALETTE['pink']}">4× Hackathon Winner</text>

    <text x="554" y="170" class="mono" font-size="11.5" fill="{PALETTE['lavender']}">focus:</text>
    <text x="618" y="170" class="mono" font-size="11.5" fill="{PALETTE['muted']}">AI · FinTech · Backend</text>

    <line x1="554" y1="192" x2="810" y2="192" stroke="{PALETTE['border_subtle']}" stroke-width="1" />

    <text x="554" y="218" class="mono" font-size="10.5" fill="{PALETTE['dim']}">PUBLIC REPOS</text>
    <text x="554" y="240" class="sans" font-size="20" font-weight="700" fill="{PALETTE['white']}">{repos_n}</text>

    <text x="688" y="218" class="mono" font-size="10.5" fill="{PALETTE['dim']}">12M CONTRIBS</text>
    <text x="688" y="240" class="sans" font-size="20" font-weight="700" fill="{PALETTE['pink']}">{total_c}</text>
  </g>
"""
    )
    return svg_document(w, h, "Srushti Kadam — AI Engineer, Software Developer, FinTech Builder", defs, body)


# ---------------------------------------------------------------------------
# 2. Developer Introduction Card
# ---------------------------------------------------------------------------
def render_intro() -> str:
    w, h = CARD_WIDTH, 206
    t = TIMELINE.intro
    defs = card_backdrop_defs("intro")

    pillars = [
        ("AI & Automation", "Production news pipelines & workflows", PALETTE["pink"]),
        ("Backend Engineering", "Java, Spring Boot, FastAPI & Django", PALETTE["lavender"]),
        ("AI/ML & LLMs", "RAG, Gemini AI, NLP & AI agents", PALETTE["purple"]),
        ("FinTech Systems", "Market intelligence & equity alerts", PALETTE["pink"]),
        ("Product Development", "End-to-end full-stack architecture", PALETTE["lavender"]),
        ("Hackathon Innovation", "4× winner building under pressure", PALETTE["purple"]),
    ]

    cells = []
    col_w = 256
    row_h = 54
    start_x, start_y = 32, 82
    gap_x, gap_y = 14, 12

    for idx, (title, desc, color) in enumerate(pillars):
        col = idx % 3
        row = idx // 3
        cx = start_x + col * (col_w + gap_x)
        cy = start_y + row * (row_h + gap_y)
        delay = t + 0.14 + idx * 0.07
        cells.append(
            f"""
  <g class="reveal" style="animation-delay:{delay:.2f}s">
    <rect x="{cx}" y="{cy}" width="{col_w}" height="{row_h}" rx="10"
          fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1" />
    <rect x="{cx}" y="{cy + 11}" width="3" height="{row_h - 22}" rx="1.5" fill="{color}" />
    <text x="{cx + 15}" y="{cy + 23}" class="sans" font-size="13" font-weight="600" fill="{PALETTE['white']}">{esc(title)}</text>
    <text x="{cx + 15}" y="{cy + 41}" class="mono" font-size="10.5" fill="{PALETTE['muted']}">{esc(desc)}</text>
  </g>"""
        )

    body = (
        card_frame(w, h, "intro")
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    {section_eyebrow(32, 34, "About & Engineering Focus", "AI · BACKEND · FINTECH")}
    <text x="32" y="61" class="sans" font-size="14" fill="{PALETTE['muted']}">I design and ship applications spanning AI engineering, backend systems, automation, and financial technology.</text>
  </g>
"""
        + "".join(cells)
    )
    return svg_document(w, h, "Developer Introduction — Srushti Kadam", defs, body)


# ---------------------------------------------------------------------------
# 3. Contribution Analytics Telemetry Card (activity.svg)
# ---------------------------------------------------------------------------
def render_activity(contrib: dict) -> str:
    w, h = CARD_WIDTH, 160
    t = TIMELINE.activity
    defs = card_backdrop_defs("act")

    total = int(contrib.get("total_contributions", 0))
    active = int(contrib.get("active_days", 0))
    cur_streak = int(contrib.get("current_streak", 0))
    long_streak = int(contrib.get("longest_streak", 0))
    busiest_cnt = int(contrib.get("busiest_day", {}).get("count", 0))
    busiest_date = _fmt_date(contrib.get("busiest_day", {}).get("date", ""))
    dr = contrib.get("date_range", {})
    range_label = f"{_fmt_date(dr.get('start', ''))} – {_fmt_date(dr.get('end', ''))}"

    metrics = [
        ("TOTAL (12M)", total, "", "verified commits & PRs", PALETTE["pink"]),
        ("CURRENT STREAK", cur_streak, "d", "consecutive active days", PALETTE["lavender"]),
        ("LONGEST STREAK", long_streak, "d", "best unbroken run", PALETTE["purple"]),
        ("ACTIVE DAYS", active, "", "days with contributions", PALETTE["lavender"]),
        ("BUSIEST DAY", busiest_cnt, "", busiest_date, PALETTE["pink"]),
    ]

    box_w = 150
    gap = 12
    start_x = 32
    y = 54
    box_h = 84

    boxes = []
    for idx, (label, val, suffix, sub, accent) in enumerate(metrics):
        bx = start_x + idx * (box_w + gap)
        delay = t + 0.1 + idx * 0.08
        boxes.append(
            f"""
  <g class="reveal" style="animation-delay:{delay:.2f}s">
    <rect x="{bx}" y="{y}" width="{box_w}" height="{box_h}" rx="12"
          fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1" />
    <rect x="{bx + 14}" y="{y}" width="32" height="2.4" rx="1.2" fill="{accent}" />
    <text x="{bx + 14}" y="{y + 23}" class="mono" font-size="9.5" font-weight="600" letter-spacing="0.8" fill="{PALETTE['muted']}">{esc(label)}</text>
    {smil_count_up(bx + 14, y + 56, val, suffix=suffix, start_s=delay + 0.15, duration_s=0.75, font_size=27, fill=PALETTE['white'])}
    <text x="{bx + 14}" y="{y + 73}" class="mono" font-size="9.5" fill="{PALETTE['dim']}">{esc(sub)}</text>
  </g>"""
        )

    body = (
        card_frame(w, h, "act")
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    {section_eyebrow(32, 34, "GitHub Activity Telemetry", range_label)}
  </g>
"""
        + "".join(boxes)
    )
    return svg_document(w, h, f"GitHub Activity — {total} contributions in the last year", defs, body)


# ---------------------------------------------------------------------------
# 4. Annual Contribution Graph (contributions.svg)
# ---------------------------------------------------------------------------
def render_contributions_graph(contrib: dict) -> str:
    w, h = CARD_WIDTH, 206
    t = TIMELINE.contributions
    defs = card_backdrop_defs("cal")

    days = contrib.get("days", [])
    total = int(contrib.get("total_contributions", 0))
    level_colors = [
        PALETTE["heat_0"],
        PALETTE["heat_1"],
        PALETTE["heat_2"],
        PALETTE["heat_3"],
        PALETTE["heat_4"],
    ]

    # Organize into Sunday-start weeks (7 rows x ~53 columns)
    if days:
        first_dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
        # GitHub Sunday=0 ... Saturday=6
        first_wd = (first_dt.weekday() + 1) % 7
    else:
        first_wd = 0

    cell = 11.4
    gap = 3.2
    step = cell + gap
    origin_x = 58
    origin_y = 66

    rects = []
    month_labels = []
    seen_months: set[tuple[int, int]] = set()

    for idx, d in enumerate(days):
        pos = idx + first_wd
        col = pos // 7
        row = pos % 7
        if col >= 53:
            continue
        cx = origin_x + col * step
        cy = origin_y + row * step
        lvl = max(0, min(4, int(d.get("level", 0))))
        fill = level_colors[lvl]
        dt_obj = datetime.strptime(d["date"], "%Y-%m-%d")
        ym_key = (dt_obj.year, dt_obj.month)
        if ym_key not in seen_months and (dt_obj.day <= 7 or idx == 0):
            seen_months.add(ym_key)
            month_labels.append(
                f'  <text x="{cx:.1f}" y="{origin_y - 10}" class="mono" font-size="9.5" fill="{PALETTE["muted"]}">{dt_obj.strftime("%b")}</text>'
            )

        delay = t + 0.08 + col * 0.018
        stroke_attr = f' stroke="{PALETTE["pink"]}" stroke-opacity="0.35" stroke-width="0.6"' if lvl == 4 else ""
        rects.append(
            f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.5" '
            f'fill="{fill}"{stroke_attr} style="transform-box:fill-box;transform-origin:center;'
            f'opacity:0;animation:popCell 0.35s ease-out {delay:.2f}s forwards;" />'
        )

    day_labels = [
        (1, "Mon"),
        (3, "Wed"),
        (5, "Fri"),
    ]
    day_label_nodes = [
        f'  <text x="{origin_x - 10}" y="{origin_y + r * step + 9:.1f}" class="mono" font-size="9.5" '
        f'fill="{PALETTE["dim"]}" text-anchor="end">{lbl}</text>'
        for r, lbl in day_labels
    ]

    # Legend
    legend_x = 690
    legend_y = 180
    legend = [
        f'  <text x="{legend_x - 8}" y="{legend_y + 9}" class="mono" font-size="9.5" fill="{PALETTE["dim"]}" text-anchor="end">Less</text>'
    ]
    for i, col_hex in enumerate(level_colors):
        legend.append(
            f'  <rect x="{legend_x + i * 15}" y="{legend_y}" width="11" height="11" rx="2.5" fill="{col_hex}" />'
        )
    legend.append(
        f'  <text x="{legend_x + 5 * 15 + 4}" y="{legend_y + 9}" class="mono" font-size="9.5" fill="{PALETTE["dim"]}">More</text>'
    )

    body = (
        card_frame(w, h, "cal")
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    {section_eyebrow(32, 34, "Annual Contribution Graph", f"{total} contributions · midnight plum heatmap")}
  </g>
"""
        + "\n".join(month_labels)
        + "\n"
        + "\n".join(day_label_nodes)
        + "\n"
        + "\n".join(rects)
        + "\n"
        + "\n".join(legend)
        + f'\n  <text x="58" y="189" class="mono" font-size="10" fill="{PALETTE["dim"]}">Auto-synced daily from github.com/srushtik26</text>'
    )
    return svg_document(w, h, "Annual GitHub Contribution Graph", defs, body)


# ---------------------------------------------------------------------------
# 5. Monthly Contributions Bar Chart (monthly.svg)
# ---------------------------------------------------------------------------
def render_monthly_chart(contrib: dict) -> str:
    w, h = CARD_WIDTH, 224
    t = TIMELINE.monthly
    defs = card_backdrop_defs("mon") + f"""
    <linearGradient id="bar-normal" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{PALETTE['lavender']}" />
      <stop offset="100%" stop-color="{PALETTE['purple']}" stop-opacity="0.75" />
    </linearGradient>
    <linearGradient id="bar-peak" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{PALETTE['pink']}" />
      <stop offset="100%" stop-color="{PALETTE['purple']}" />
    </linearGradient>
    """

    monthly = contrib.get("monthly", [])[-12:]
    max_val = max((m["count"] for m in monthly), default=1) or 1
    peak_m = contrib.get("busiest_month", {})
    peak_label = f"Peak: {peak_m.get('label', '')} ({peak_m.get('count', 0)})" if peak_m else ""

    chart_x = 56
    chart_y = 62
    chart_w = 768
    chart_h = 114
    baseline_y = chart_y + chart_h

    # Subtle horizontal guide lines
    guides = []
    for frac in (0.0, 0.5, 1.0):
        gy = baseline_y - frac * chart_h
        gval = int(round(max_val * frac))
        guides.append(
            f'  <line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x + chart_w}" y2="{gy:.1f}" '
            f'stroke="{PALETTE["border_subtle"]}" stroke-width="1" stroke-dasharray="3 4" />'
        )
        guides.append(
            f'  <text x="{chart_x - 10}" y="{gy + 3:.1f}" class="mono" font-size="9.5" '
            f'fill="{PALETTE["dim"]}" text-anchor="end">{gval}</text>'
        )

    bars = []
    n = max(1, len(monthly))
    slot_w = chart_w / n
    bar_w = min(38, slot_w * 0.56)

    for idx, m in enumerate(monthly):
        cnt = int(m["count"])
        is_peak = cnt == max_val and cnt > 0
        bh = max(4.0, (cnt / max_val) * chart_h) if cnt > 0 else 2.5
        bx = chart_x + idx * slot_w + (slot_w - bar_w) / 2
        by = baseline_y - bh
        fill = "url(#bar-peak)" if is_peak else ("url(#bar-normal)" if cnt > 0 else PALETTE["heat_0"])
        delay = t + 0.1 + idx * 0.055

        bars.append(
            f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="5" fill="{fill}" '
            f'style="transform-box:fill-box;transform-origin:bottom;opacity:0;'
            f'animation:growBar 0.65s cubic-bezier(0.22,1,0.36,1) {delay:.2f}s forwards;" />'
        )
        if cnt > 0:
            val_color = PALETTE["pink"] if is_peak else PALETTE["muted"]
            val_weight = "700" if is_peak else "500"
            bars.append(
                f'  <text x="{bx + bar_w / 2:.1f}" y="{by - 7:.1f}" class="mono" font-size="10.5" '
                f'font-weight="{val_weight}" fill="{val_color}" text-anchor="middle" '
                f'style="opacity:0;animation:fadeIn 0.4s ease-out {delay + 0.35:.2f}s forwards;">{cnt}</text>'
            )
        bars.append(
            f'  <text x="{bx + bar_w / 2:.1f}" y="{baseline_y + 20:.1f}" class="mono" font-size="10.5" '
            f'fill="{PALETTE["white"] if is_peak else PALETTE["muted"]}" text-anchor="middle">{esc(m["label"])}</text>'
        )

    body = (
        card_frame(w, h, "mon")
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    {section_eyebrow(32, 34, "Monthly Contribution Cadence", peak_label)}
  </g>
"""
        + "\n".join(guides)
        + "\n"
        + "\n".join(bars)
    )
    return svg_document(w, h, "Monthly GitHub Contributions Chart", defs, body)


# ---------------------------------------------------------------------------
# 6. Three Clickable Animated Tiles (build.svg, innovate.svg, learn.svg)
# ---------------------------------------------------------------------------
def render_tile(
    slug: str,
    index: str,
    title: str,
    metric_val: int,
    metric_suffix: str,
    subtitle: str,
    desc_lines: tuple[str, str],
    accent_key: str,
    delay_offset: float,
    motif_svg: str,
) -> str:
    w, h = TILE_WIDTH, TILE_HEIGHT
    t = TIMELINE.tiles + delay_offset
    accent = _accent_color(accent_key)
    static = is_static_mode()

    shine_anim = (
        ""
        if static
        else f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'from="-1.5 0" to="2.5 0" dur="5.8s" begin="{t + 1.0:.2f}s" repeatCount="indefinite" />'
    )

    defs = card_backdrop_defs(slug) + f"""
    <linearGradient id="{slug}-shine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0" />
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.16" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0" />
      {shine_anim}
    </linearGradient>
    """

    body = f"""
  <g style="opacity:0;transform-box:fill-box;transform-origin:center bottom;animation:tileRise 0.72s cubic-bezier(0.22,1,0.36,1) {t:.2f}s forwards;">
    {card_frame(w, h, slug, radius=14)}
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13" fill="url(#{slug}-shine)" />
    <rect x="20" y="0.5" width="56" height="2.6" rx="1.3" fill="{accent}" />

    <!-- Top kicker + nudging arrow -->
    <text x="20" y="31" class="mono" font-size="11" font-weight="600" letter-spacing="1.4" fill="{accent}">{esc(index)} / {esc(title)}</text>
    <text x="{w - 20}" y="31" class="mono arrow-nudge" font-size="14" fill="{PALETTE['lavender']}" text-anchor="end">↗</text>

    <!-- Unique motif graphic -->
    {motif_svg}

    <!-- Count-up verified metric -->
    {smil_count_up(20, 96, metric_val, suffix=metric_suffix, start_s=t + 0.25, duration_s=0.75, font_size=38, fill=PALETTE['white'])}
    <text x="20" y="116" class="mono" font-size="10.5" fill="{accent}">{esc(subtitle)}</text>

    <line x1="20" y1="130" x2="{w - 20}" y2="130" stroke="{PALETTE['border_subtle']}" stroke-width="1" />
    <text x="20" y="150" class="sans" font-size="12" fill="{PALETTE['muted']}">{esc(desc_lines[0])}</text>
    <text x="20" y="167" class="sans" font-size="12" fill="{PALETTE['muted']}">{esc(desc_lines[1])}</text>
  </g>
"""
    return svg_document(w, h, f"{title} — {subtitle}", defs, body)


def render_three_tiles(contrib: dict) -> dict[str, str]:
    repos_n = int(contrib.get("public_repos", 20))
    active_days = int(contrib.get("active_days", 60))

    # Motif 1: Animated rising code/architecture bars for BUILD
    build_motif = f"""
    <g transform="translate(198, 56)">
      <rect x="0" y="22" width="9" height="22" rx="3" fill="{PALETTE['purple']}" style="transform-box:fill-box;transform-origin:bottom;animation:growBar 0.7s ease-out 2.55s both;" />
      <rect x="14" y="10" width="9" height="34" rx="3" fill="{PALETTE['lavender']}" style="transform-box:fill-box;transform-origin:bottom;animation:growBar 0.7s ease-out 2.68s both;" />
      <rect x="28" y="0" width="9" height="44" rx="3" fill="{PALETTE['pink']}" style="transform-box:fill-box;transform-origin:bottom;animation:growBar 0.7s ease-out 2.80s both;" />
      <rect x="42" y="16" width="9" height="28" rx="3" fill="{PALETTE['purple']}" style="transform-box:fill-box;transform-origin:bottom;animation:growBar 0.7s ease-out 2.92s both;" />
    </g>"""

    # Motif 2: Pulsing orbital rings for INNOVATE
    innovate_motif = f"""
    <g transform="translate(226, 78)">
      <circle cx="0" cy="0" r="18" fill="none" stroke="{PALETTE['pink']}" stroke-width="1.4"
              style="transform-box:fill-box;transform-origin:center;animation:ringPulse 2.8s ease-out infinite;" />
      <circle cx="0" cy="0" r="12" fill="{PALETTE['surface_2']}" stroke="{PALETTE['lavender']}" stroke-width="1.4" />
      <circle cx="0" cy="0" r="4.5" fill="{PALETTE['pink']}" class="pulse" />
    </g>"""

    # Motif 3: Animated neural/learning wave path for LEARN
    learn_motif = f"""
    <g transform="translate(188, 60)">
      <path d="M 0 28 C 12 28, 14 6, 26 6 C 38 6, 40 28, 52 20 C 60 15, 64 4, 70 4"
            fill="none" stroke="{PALETTE['lavender']}" stroke-width="2.2" stroke-linecap="round"
            stroke-dasharray="140" stroke-dashoffset="0"
            style="animation: drawLine 1.1s ease-out 2.85s both;" />
      <circle cx="70" cy="4" r="3.8" fill="{PALETTE['pink']}" class="pulse" />
    </g>"""

    return {
        "build.svg": render_tile(
            slug="tile-build",
            index="01",
            title="BUILD",
            metric_val=repos_n,
            metric_suffix="",
            subtitle="public repositories",
            desc_lines=("AI pipelines, FinTech terminals,", "Java backends & full-stack apps."),
            accent_key="pink",
            delay_offset=0.0,
            motif_svg=build_motif,
        ),
        "innovate.svg": render_tile(
            slug="tile-innovate",
            index="02",
            title="INNOVATE",
            metric_val=4,
            metric_suffix="×",
            subtitle="hackathon victories",
            desc_lines=("National & collegiate wins in", "AI STEM, ED triage & voice tech."),
            accent_key="lavender",
            delay_offset=0.14,
            motif_svg=innovate_motif,
        ),
        "learn.svg": render_tile(
            slug="tile-learn",
            index="03",
            title="LEARN",
            metric_val=active_days,
            metric_suffix="d",
            subtitle="active shipping days",
            desc_lines=("Exploring LLMs, RAG, agentic AI,", "Spring Boot & system design."),
            accent_key="purple",
            delay_offset=0.28,
            motif_svg=learn_motif,
        ),
    }


# ---------------------------------------------------------------------------
# 7. Data-Driven Featured Project Card
# ---------------------------------------------------------------------------
def render_project_card(proj: dict, index: int) -> str:
    w, h = CARD_WIDTH, 174
    t = TIMELINE.projects + index * 0.12
    accent = _accent_color(proj.get("accent", "pink"))
    prefix = f"proj-{proj['id']}"
    defs = card_backdrop_defs(prefix)

    idx_label = f"{index + 1:02d}"
    badge = proj.get("badge", "")
    badge_w = max(84, int(len(badge) * 6.9 + 24))
    badge_x = w - 32 - badge_w

    problem_lines = wrap_text(proj.get("problem", ""), max_chars=96, max_lines=2)
    stack = proj.get("stack", [])
    has_demo = bool(proj.get("demo"))
    link_hint = "GitHub Repo + Live Demo ↗" if has_demo else "Inspect Repository on GitHub ↗"

    body = (
        card_frame(w, h, prefix, radius=14)
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    <!-- Left accent indicator -->
    <rect x="0.5" y="24" width="3.5" height="{h - 48}" rx="1.8" fill="{accent}" />

    <!-- Header row: index + category + verified badge -->
    <text x="30" y="34" class="mono" font-size="11" font-weight="600" fill="{accent}">{idx_label}</text>
    <text x="54" y="34" class="mono" font-size="10.5" letter-spacing="1.4" fill="{PALETTE['muted']}">{esc(proj.get('category', ''))}</text>

    <rect x="{badge_x}" y="19" width="{badge_w}" height="22" rx="11"
          fill="{PALETTE['surface_2']}" stroke="{accent}" stroke-opacity="0.55" stroke-width="0.9" />
    <text x="{badge_x + badge_w / 2}" y="33.5" class="mono" font-size="10" font-weight="600"
          fill="{accent}" text-anchor="middle">{esc(badge)}</text>

    <!-- Project Title + One-line Tagline -->
    <text x="30" y="66" class="sans" font-size="22" font-weight="700" fill="{PALETTE['white']}">{esc(proj['name'])}</text>
    <text x="30" y="88" class="sans" font-size="13.5" font-weight="500" fill="{PALETTE['lavender']}">{esc(proj.get('tagline', ''))}</text>

    <!-- Problem solved -->
    <text x="30" y="110" class="sans" font-size="12.5" fill="{PALETTE['muted']}">{esc(problem_lines[0] if problem_lines else '')}</text>
    <text x="30" y="126" class="sans" font-size="12.5" fill="{PALETTE['muted']}">{esc(problem_lines[1] if len(problem_lines) > 1 else '')}</text>

    <!-- Tech Stack Pills + Link CTA -->
    {render_pills(stack, x=30, y=139, bg=PALETTE['surface_2'], fg=PALETTE['white'], border=PALETTE['border'], font_size=10.5, gap=7, height=22)}
    <text x="{w - 32}" y="154" class="mono arrow-nudge" font-size="11" fill="{accent}" text-anchor="end">{esc(link_hint)}</text>
  </g>
"""
    )
    return svg_document(w, h, f"{proj['name']} — {proj.get('tagline', '')}", defs, body)


# ---------------------------------------------------------------------------
# 8. Tech Stack Card
# ---------------------------------------------------------------------------
def render_tech_stack(categories: list[dict]) -> str:
    w, h = CARD_WIDTH, 266
    t = TIMELINE.tech_stack
    defs = card_backdrop_defs("stack")

    accents = [PALETTE["pink"], PALETTE["lavender"], PALETTE["purple"]]
    col_w = 392
    row_h = 60
    start_x, start_y = 32, 56
    gap_x, gap_y = 12, 12

    cells = []
    for idx, cat in enumerate(categories[:6]):
        col = idx % 2
        row = idx // 2
        cx = start_x + col * (col_w + gap_x)
        cy = start_y + row * (row_h + gap_y)
        accent = accents[idx % len(accents)]
        delay = t + 0.08 + idx * 0.07
        pills = render_pills(
            cat["items"],
            x=cx + 14,
            y=cy + 29,
            bg=PALETTE["surface_2"],
            fg=PALETTE["white"],
            border=PALETTE["border"],
            font_size=10,
            gap=6,
            height=21,
        )
        cells.append(
            f"""
  <g class="reveal" style="animation-delay:{delay:.2f}s">
    <rect x="{cx}" y="{cy}" width="{col_w}" height="{row_h}" rx="11"
          fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1" />
    <circle cx="{cx + 18}" cy="{cy + 16}" r="3" fill="{accent}" />
    <text x="{cx + 28}" y="{cy + 20}" class="mono" font-size="10.5" font-weight="600" letter-spacing="1.1" fill="{accent}">{esc(cat['category'].upper())}</text>
    {pills}
  </g>"""
        )

    body = (
        card_frame(w, h, "stack")
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    {section_eyebrow(32, 34, "Verified Technology Stack", "PRODUCTION · INTERNSHIPS · REPOS")}
  </g>
"""
        + "".join(cells)
    )
    return svg_document(w, h, "Srushti Kadam — Verified Tech Stack", defs, body)


# ---------------------------------------------------------------------------
# 9. Achievements Card (4x Hackathon Winner)
# ---------------------------------------------------------------------------
def render_achievements(achievements: list[dict]) -> str:
    w, h = CARD_WIDTH, 246
    t = TIMELINE.achievements
    defs = card_backdrop_defs("ach")

    col_w = 392
    row_h = 82
    start_x, start_y = 32, 56
    gap_x, gap_y = 12, 12

    cards = []
    for idx, ach in enumerate(achievements[:4]):
        col = idx % 2
        row = idx // 2
        cx = start_x + col * (col_w + gap_x)
        cy = start_y + row * (row_h + gap_y)
        accent = _accent_color(ach.get("accent", "pink"))
        delay = t + 0.1 + idx * 0.09
        tag = ach.get("tag", "")
        tag_w = max(62, int(len(tag) * 6.8 + 18))
        cards.append(
            f"""
  <g class="reveal" style="animation-delay:{delay:.2f}s">
    <rect x="{cx}" y="{cy}" width="{col_w}" height="{row_h}" rx="12"
          fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" stroke-width="1" />
    <rect x="{cx}" y="{cy + 14}" width="3.5" height="{row_h - 28}" rx="1.8" fill="{accent}" />

    <text x="{cx + 16}" y="{cy + 27}" class="sans" font-size="16" font-weight="700" fill="{PALETTE['white']}">{esc(ach['placement'])} · {esc(ach['event'])}</text>
    <rect x="{cx + col_w - tag_w - 14}" y="{cy + 13}" width="{tag_w}" height="20" rx="10"
          fill="{PALETTE['surface_2']}" stroke="{accent}" stroke-opacity="0.5" stroke-width="0.9" />
    <text x="{cx + col_w - tag_w / 2 - 14}" y="{cy + 26.5}" class="mono" font-size="9.5" font-weight="600"
          fill="{accent}" text-anchor="middle">{esc(tag)}</text>

    <text x="{cx + 16}" y="{cy + 49}" class="mono" font-size="11.5" fill="{accent}">{esc(ach['project'])}</text>
    <text x="{cx + 16}" y="{cy + 68}" class="sans" font-size="11.5" fill="{PALETTE['muted']}">{esc(ach['detail'])}</text>
  </g>"""
        )

    body = (
        card_frame(w, h, "ach")
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    {section_eyebrow(32, 34, "Verified Hackathon Achievements", "4× HACKATHON WINNER")}
  </g>
"""
        + "".join(cards)
    )
    return svg_document(w, h, "Verified Hackathon Achievements — 4x Winner", defs, body)


# ---------------------------------------------------------------------------
# 10. Connect Banner + Individual Clickable SVG Action Buttons
# ---------------------------------------------------------------------------
def render_connect_banner() -> str:
    w, h = CARD_WIDTH, 142
    t = TIMELINE.connect
    static = is_static_mode()
    shine_anim = (
        ""
        if static
        else '<animateTransform attributeName="gradientTransform" type="translate" '
        'from="-1 0" to="1 0" dur="4.8s" repeatCount="indefinite" />'
    )
    defs = card_backdrop_defs("cta") + f"""
    <linearGradient id="cta-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PALETTE['white']}" />
      <stop offset="45%" stop-color="{PALETTE['pink']}" />
      <stop offset="75%" stop-color="{PALETTE['lavender']}" />
      <stop offset="100%" stop-color="{PALETTE['white']}" />
      {shine_anim}
    </linearGradient>
    """

    body = (
        card_frame(w, h, "cta")
        + f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    <text x="{w / 2}" y="38" class="mono" font-size="11" letter-spacing="2" fill="{PALETTE['lavender']}" text-anchor="middle">OPEN TO COLLABORATION · AI · BACKEND · FINTECH</text>
    <text x="{w / 2}" y="84" class="sans" font-size="32" font-weight="800" fill="url(#cta-grad)" text-anchor="middle">Let's build something intelligent.</text>
    <text x="{w / 2}" y="114" class="sans" font-size="13.5" fill="{PALETTE['muted']}" text-anchor="middle">Explore my work, connect on LinkedIn, or reach out directly for engineering &amp; AI opportunities.</text>
  </g>
"""
    )
    return svg_document(w, h, "Let's build something intelligent.", defs, body)


def render_connect_button(slug: str, label: str, sub: str, accent_key: str, delay_offset: float) -> str:
    w, h = BTN_WIDTH, BTN_HEIGHT
    t = TIMELINE.connect + 0.15 + delay_offset
    accent = _accent_color(accent_key)
    defs = card_backdrop_defs(slug)

    body = f"""
  <g class="reveal" style="animation-delay:{t:.2f}s">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="11"
          fill="{PALETTE['surface']}" stroke="{accent}" stroke-opacity="0.55" stroke-width="1" />
    <circle cx="18" cy="{h / 2}" r="3.5" fill="{accent}" />
    <text x="30" y="20" class="sans" font-size="12.5" font-weight="700" fill="{PALETTE['white']}">{esc(label)}</text>
    <text x="30" y="34" class="mono" font-size="9.5" fill="{PALETTE['muted']}">{esc(sub)}</text>
    <text x="{w - 14}" y="26" class="mono arrow-nudge" font-size="12" fill="{accent}" text-anchor="end">↗</text>
  </g>
"""
    return svg_document(w, h, f"{label} — {sub}", defs, body)


# ---------------------------------------------------------------------------
# Main Orchestrator
# ---------------------------------------------------------------------------
def main() -> None:
    contrib_path = DATA_DIR / "contributions.json"
    projects_path = DATA_DIR / "projects.json"

    if not contrib_path.exists():
        raise FileNotFoundError(f"Missing {contrib_path}. Run scripts/fetch_contributions.py first.")
    if not projects_path.exists():
        raise FileNotFoundError(f"Missing {projects_path}. Run scripts/generate_project_data.py first.")

    contrib = json.loads(contrib_path.read_text(encoding="utf-8"))
    project_data = json.loads(projects_path.read_text(encoding="utf-8"))

    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    mode = "STATIC" if is_static_mode() else "ANIMATED"
    logger.info("Rendering SVG cards in %s mode -> %s", mode, CARDS_DIR)

    outputs: dict[str, str] = {
        "hero.svg": render_hero(project_data["profile"], contrib),
        "intro.svg": render_intro(),
        "activity.svg": render_activity(contrib),
        "contributions.svg": render_contributions_graph(contrib),
        "monthly.svg": render_monthly_chart(contrib),
        "tech_stack.svg": render_tech_stack(project_data["tech_stack"]),
        "achievements.svg": render_achievements(project_data["achievements"]),
        "connect.svg": render_connect_banner(),
    }

    outputs.update(render_three_tiles(contrib))

    for idx, proj in enumerate(project_data["projects"]):
        outputs[proj["card_file"]] = render_project_card(proj, idx)

    buttons = [
        ("btn_portfolio.svg", "Portfolio", "srushti26.vercel.app", "pink", 0.00),
        ("btn_github.svg", "GitHub", "@srushtik26", "lavender", 0.06),
        ("btn_linkedin.svg", "LinkedIn", "Srushti Kadam", "purple", 0.12),
        ("btn_leetcode.svg", "LeetCode", "Srushtikadam26", "lavender", 0.18),
        ("btn_email.svg", "Email", "srushtikadam26.sk", "pink", 0.24),
    ]
    for fname, lbl, sub, acc, delay_off in buttons:
        outputs[fname] = render_connect_button(fname.replace(".svg", ""), lbl, sub, acc, delay_off)

    for filename, svg_content in outputs.items():
        out_path = CARDS_DIR / filename
        out_path.write_text(svg_content, encoding="utf-8")

    logger.info("Successfully rendered %d SVG cards.", len(outputs))


if __name__ == "__main__":
    main()
