"""
Centralized design tokens, layout geometry, animation timing, and reusable SVG primitives
for Srushti Kadam's GitHub Profile README (Midnight Plum x Electric Pink x Lavender).
"""

from __future__ import annotations

import html
import os
from dataclasses import dataclass
from typing import Iterable, Sequence

# ---------------------------------------------------------------------------
# Color Palette — Midnight Plum x Electric Pink x Lavender
# ---------------------------------------------------------------------------
PALETTE = {
    "bg": "#0D0A12",
    "surface": "#17111F",
    "surface_2": "#21172C",
    "border": "#2E2140",
    "border_subtle": "#241933",
    "pink": "#FF4FA3",
    "pink_soft": "#FF7BC0",
    "lavender": "#C084FC",
    "purple": "#8B5CF6",
    "purple_deep": "#5B3499",
    "white": "#F8F5FC",
    "muted": "#AAA1B8",
    "dim": "#6F6482",
    # 5-level GitHub contribution heatmap ramp (level 0 -> 4)
    "heat_0": "#1B1426",
    "heat_1": "#4B2673",
    "heat_2": "#7C3AED",
    "heat_3": "#C084FC",
    "heat_4": "#FF4FA3",
}

# ---------------------------------------------------------------------------
# Card Dimensions (aligned to GitHub's ~860px README content column)
# ---------------------------------------------------------------------------
CARD_WIDTH = 860
TILE_WIDTH = 278
TILE_HEIGHT = 186
BTN_WIDTH = 164
BTN_HEIGHT = 44
CORNER_RADIUS = 16

# ---------------------------------------------------------------------------
# Typography (safe cross-platform stacks inside sandboxed GitHub <img> SVGs)
# ---------------------------------------------------------------------------
FONT_SANS = (
    "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', 'Helvetica Neue', Arial, sans-serif"
)
FONT_MONO = (
    "'Cascadia Code', 'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
)

# ---------------------------------------------------------------------------
# Coordinated Top-to-Bottom Animation Timeline (seconds)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Timeline:
    hero: float = 0.0
    intro: float = 0.55
    activity: float = 1.05
    contributions: float = 1.45
    monthly: float = 1.95
    tiles: float = 2.35
    projects: float = 2.85
    tech_stack: float = 3.65
    achievements: float = 4.05
    connect: float = 4.45


TIMELINE = Timeline()


def is_static_mode() -> bool:
    """Return True when STATIC=1 is set (renders final frame with animations off)."""
    return os.environ.get("STATIC", "").strip().lower() in {"1", "true", "yes"}


def esc(text: str) -> str:
    """XML/HTML-escape text safely for SVG nodes."""
    return html.escape(str(text), quote=True)


def wrap_text(text: str, max_chars: int, max_lines: int = 2) -> list[str]:
    """Deterministically wrap prose into lines that fit inside fixed SVG cards."""
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) >= max_lines - 1:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    # Append ellipsis if truncated
    joined = " ".join(lines)
    if len(joined) < len(" ".join(words)) and lines:
        if len(lines[-1]) > max_chars - 3:
            lines[-1] = lines[-1][: max_chars - 3].rstrip() + "..."
        elif not lines[-1].endswith("..."):
            lines[-1] = lines[-1].rstrip(".,;:") + "..."
    return lines


def base_css(extra_css: str = "") -> str:
    """Shared animation keyframes & prefers-reduced-motion safety rules."""
    static = is_static_mode()
    static_override = (
        """
        *, *::before, *::after {
          animation: none !important;
          transition: none !important;
          opacity: 1 !important;
          transform: none !important;
        }
        """
        if static
        else ""
    )
    return f"""
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      @keyframes fadeUp {{
        0% {{ opacity: 0; transform: translateY(12px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
      }}
      @keyframes fadeIn {{
        0% {{ opacity: 0; }}
        100% {{ opacity: 1; }}
      }}
      @keyframes drawLine {{
        0% {{ stroke-dashoffset: 320; opacity: 0.2; }}
        100% {{ stroke-dashoffset: 0; opacity: 1; }}
      }}
      @keyframes growBar {{
        0% {{ transform: scaleY(0.02); opacity: 0; }}
        100% {{ transform: scaleY(1); opacity: 1; }}
      }}
      @keyframes popCell {{
        0% {{ opacity: 0; transform: scale(0.5); }}
        70% {{ opacity: 1; transform: scale(1.12); }}
        100% {{ opacity: 1; transform: scale(1); }}
      }}
      @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50% {{ opacity: 0.45; transform: scale(0.86); }}
      }}
      @keyframes nudgeArrow {{
        0%, 100% {{ transform: translate(0, 0); }}
        50% {{ transform: translate(3px, -3px); }}
      }}
      @keyframes ringPulse {{
        0% {{ opacity: 0.65; transform: scale(0.85); }}
        70% {{ opacity: 0; transform: scale(1.65); }}
        100% {{ opacity: 0; transform: scale(1.65); }}
      }}
      @keyframes tileRise {{
        0% {{ opacity: 0; transform: translateY(16px) rotate(-1.2deg); }}
        72% {{ opacity: 1; transform: translateY(-2px) rotate(0.3deg); }}
        100% {{ opacity: 1; transform: translateY(0) rotate(0deg); }}
      }}
      .reveal {{
        opacity: 0;
        animation: fadeUp 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      .fade {{
        opacity: 0;
        animation: fadeIn 0.55s ease-out forwards;
      }}
      .pulse {{
        transform-box: fill-box;
        transform-origin: center;
        animation: pulseDot 2.4s ease-in-out infinite;
      }}
      .arrow-nudge {{
        transform-box: fill-box;
        transform-origin: center;
        animation: nudgeArrow 2.8s ease-in-out infinite;
      }}
      {extra_css}
      @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{
          animation: none !important;
          transition: none !important;
          opacity: 1 !important;
          transform: none !important;
        }}
      }}
      {static_override}
    </style>
    """


def svg_document(
    width: int,
    height: int,
    title: str,
    defs: str,
    body: str,
    extra_css: str = "",
) -> str:
    """Wrap defs, styles, and body into a self-contained accessible SVG document."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">\n'
        f"  <title>{esc(title)}</title>\n"
        f"  <defs>\n{defs}\n  </defs>\n"
        f"{base_css(extra_css)}\n"
        f"{body}\n"
        f"</svg>\n"
    )


def card_backdrop_defs(prefix: str) -> str:
    """Reusable Midnight Plum card gradients and subtle ambient glow."""
    return f"""
    <linearGradient id="{prefix}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{PALETTE['bg']}" />
      <stop offset="55%" stop-color="#120D1A" />
      <stop offset="100%" stop-color="{PALETTE['surface']}" />
    </linearGradient>
    <radialGradient id="{prefix}-glow-pink" cx="88%" cy="8%" r="55%">
      <stop offset="0%" stop-color="{PALETTE['pink']}" stop-opacity="0.16" />
      <stop offset="100%" stop-color="{PALETTE['pink']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="{prefix}-glow-purple" cx="12%" cy="95%" r="50%">
      <stop offset="0%" stop-color="{PALETTE['purple']}" stop-opacity="0.14" />
      <stop offset="100%" stop-color="{PALETTE['purple']}" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="{prefix}-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PALETTE['pink']}" />
      <stop offset="55%" stop-color="{PALETTE['lavender']}" />
      <stop offset="100%" stop-color="{PALETTE['purple']}" />
    </linearGradient>
    """


def card_frame(width: int, height: int, prefix: str, radius: int = CORNER_RADIUS) -> str:
    """Render standard dark-plum rounded card surface + dual subtle glows + 1px border."""
    return (
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" '
        f'fill="url(#{prefix}-bg)" stroke="{PALETTE["border"]}" stroke-width="1" />\n'
        f'  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="{radius - 1}" '
        f'fill="url(#{prefix}-glow-pink)" />\n'
        f'  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="{radius - 1}" '
        f'fill="url(#{prefix}-glow-purple)" />\n'
    )


def smil_count_up(
    x: float,
    y: float,
    target: int,
    suffix: str = "",
    start_s: float = 0.6,
    duration_s: float = 0.85,
    font_size: int = 34,
    fill: str = PALETTE["white"],
    anchor: str = "start",
    steps: int = 14,
) -> str:
    """
    Pure-SMIL count-up number animation (works inside GitHub <img> SVGs without JS).
    In STATIC=1 mode or reduced-motion fallback, displays the final verified value cleanly.
    """
    final_label = f"{target}{suffix}"
    if is_static_mode() or target <= 1:
        return (
            f'  <text x="{x}" y="{y}" class="sans" font-size="{font_size}" font-weight="700" '
            f'fill="{fill}" text-anchor="{anchor}">{esc(final_label)}</text>'
        )

    # Build monotonic sequence of unique integer frames ending at target
    vals = sorted({max(0, round(target * (i / steps))) for i in range(1, steps + 1)})
    if vals[-1] != target:
        vals.append(target)

    frame_dt = duration_s / max(1, len(vals))
    nodes: list[str] = []
    for idx, val in enumerate(vals):
        t_begin = start_s + idx * frame_dt
        is_last = idx == len(vals) - 1
        label = f"{val}{suffix}"
        if is_last:
            # Final value stays visible indefinitely
            nodes.append(
                f'  <text x="{x}" y="{y}" class="sans" font-size="{font_size}" font-weight="700" '
                f'fill="{fill}" text-anchor="{anchor}" opacity="0">{esc(label)}'
                f'<set attributeName="opacity" to="1" begin="{t_begin:.2f}s" fill="freeze" />'
                f"</text>"
            )
        else:
            nodes.append(
                f'  <text x="{x}" y="{y}" class="sans" font-size="{font_size}" font-weight="700" '
                f'fill="{fill}" text-anchor="{anchor}" opacity="0">{esc(label)}'
                f'<set attributeName="opacity" to="1" begin="{t_begin:.2f}s" dur="{frame_dt + 0.01:.2f}s" />'
                f"</text>"
            )
    return "\n".join(nodes)


def render_pills(
    items: Sequence[str],
    x: float,
    y: float,
    bg: str = PALETTE["surface_2"],
    fg: str = PALETTE["lavender"],
    border: str = PALETTE["border"],
    font_size: int = 11,
    gap: int = 8,
    height: int = 24,
) -> str:
    """Render a horizontal row of crisp rounded monospace pills."""
    out: list[str] = []
    cx = x
    for item in items:
        pill_w = max(46, int(len(item) * (font_size * 0.62) + 20))
        out.append(
            f'  <rect x="{cx:.1f}" y="{y:.1f}" width="{pill_w}" height="{height}" rx="6" '
            f'fill="{bg}" stroke="{border}" stroke-width="0.9" />'
        )
        out.append(
            f'  <text x="{cx + pill_w / 2:.1f}" y="{y + height * 0.68:.1f}" class="mono" '
            f'font-size="{font_size}" fill="{fg}" text-anchor="middle">{esc(item)}</text>'
        )
        cx += pill_w + gap
    return "\n".join(out)


def section_eyebrow(x: float, y: float, label: str, right_label: str = "", right_x: float = 830) -> str:
    """Consistent section header kicker with subtle pink dot."""
    parts = [
        f'  <circle cx="{x + 4}" cy="{y - 4}" r="3.2" fill="{PALETTE["pink"]}" />',
        f'  <text x="{x + 15}" y="{y}" class="mono" font-size="11" font-weight="600" '
        f'letter-spacing="1.6" fill="{PALETTE["lavender"]}">{esc(label.upper())}</text>',
    ]
    if right_label:
        parts.append(
            f'  <text x="{right_x}" y="{y}" class="mono" font-size="11" '
            f'fill="{PALETTE["muted"]}" text-anchor="end">{esc(right_label)}</text>'
        )
    return "\n".join(parts)
