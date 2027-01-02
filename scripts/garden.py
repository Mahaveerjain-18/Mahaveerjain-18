"""Illustrate GitHub's rolling contribution calendar at two reading sizes."""

from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Each glyph is centred on a 17-unit tile. Shape and colour both encode activity.
LEVELS = [(0, "0"), (1, "1"), (2, "2–3"), (4, "4–9"), (10, "10+")]
SYMBOLS = """
<defs>
  <linearGradient id="sky" x1="0" x2="1" y1="0" y2=".25">
    <stop stop-color="#fffcec"/><stop offset=".46" stop-color="#ecfbf7"/><stop offset="1" stop-color="#abe5ff"/>
  </linearGradient>
  <rect id="day0" width="13.7" height="13.7" x="-6.85" y="-6.85" rx="3.4" fill="#285048"/>
  <g id="day1" fill="#83e2b8">
    <use href="#day0"/>
    <path d="M-.8 5Q.1 -6 7 -5Q6 2 .7 2L.8 6H-1Q-.6 1 -6 -1Q-1 -3 -.8 5Z"/>
    <path d="M0 2Q-6 4-7-3Q-1-4 0 2"/>
  </g>
  <g id="day2" fill="#b8ef60">
    <use href="#day0"/>
    <path d="M0-7Q5-3 .8 1L.8 3Q2-2 7-2Q7 5 1 5V7H-1V5Q-7 5-7-2Q-2-2-.8 3V1Q-5-3 0-7Z"/>
  </g>
  <g id="day3">
    <use href="#day0"/>
    <path d="M0-4C3-10 8-4 4-1C11 1 6 7 2 4C1 11-6 7-4 3C-11 4-8-4-4-2C-7-8-1-9 0-4Z" fill="#ffdb47"/>
    <circle r="2.4" fill="#aa551d"/>
  </g>
  <g id="day4">
    <use href="#day0"/>
    <path d="M0-5C5-11 9-4 5 0C11 5 4 9 0 5C-5 11-9 4-5 0C-11-5-4-9 0-5Z" fill="#ff8bb3"/>
    <circle r="3.2" fill="#fff4c1"/>
  </g>
</defs>
<style>
  .tile:hover { outline: 1.5px solid #fffde8 }
  @media (prefers-reduced-motion: no-preference) {
    .hover { animation: hover 4.8s ease-in-out infinite }
    .wings { animation: flap .19s ease-in-out infinite alternate }
    .blink { animation: blink 5.4s linear infinite; transform-origin: 0 -7px }
    .peek { animation: peek 8s ease-in-out infinite }
    .drift { animation: drift 11s ease-in-out infinite alternate }
    .sun-rays { animation: turn 48s linear infinite }
    .bloom { animation: bloom 7s ease-in-out infinite }
  }
  @keyframes hover {
    0%,100% {transform:translate(0,0)}
    28% {transform:translate(13px,-9px)}
    62% {transform:translate(24px,6px)}
    86% {transform:translate(4px,9px)}
  }
  @keyframes flap { to { transform:scaleY(.62) } }
  @keyframes blink { 0%,42%,46%,100% {transform:scaleY(1)} 44% {transform:scaleY(.08)} }
  @keyframes peek { 0%,62%,90%,100% {transform:translateY(0)} 71%,80% {transform:translateY(19px)} }
  @keyframes drift { to {transform:translateX(-17px)} }
  @keyframes turn { to {transform:rotate(360deg)} }
  @keyframes bloom { 0%,86%,100% {transform:scale(1)} 93% {transform:scale(1.13)} }
</style>
"""


def text(x, y, value, size, color="#d6f3df", weight=600, anchor="start"):
    return (f'<text x="{x:g}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{value}</text>')


def plot(days, width, top, columns):
    """Lay out a continuous row of weeks, Sunday first, with partial weeks left unfilled."""
    pitch = (width - 106) / columns
    left = 71 + pitch / 2
    elements = []
    # Put each month over the week containing its first day. Skip short fragments
    # at the edges so a few days in December don't crowd out all of January.
    previous_label = -3
    for i, (iso, _) in enumerate(days):
        d = date.fromisoformat(iso)
        if i and d.day != 1:
            continue
        if i == 0 and days[17][0][:7] != iso[:7]:
            continue
        col = i // 7
        if col - previous_label >= 3 and col <= columns - 3:
            elements.append(text(left + col * pitch - 6, top - 21, d.strftime("%b"), 17))
            previous_label = col
    for row, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        elements.append(text(58, top + row * pitch + 5.5, name, 16, "#acd3c5", 550, "end"))
    for i, (iso, count) in enumerate(days):
        col, row = divmod(i, 7)
        x, y = left + col * pitch, top + row * pitch
        level = max(j for j, (low, _) in enumerate(LEVELS) if count >= low)
        tile = f'<use href="#day{level}"/>'
        if level >= 3:
            tile = f'<g class="bloom" style="animation-delay:-{col * 0.08:.2f}s">{tile}</g>'
        noun = 'contribution' if count == 1 else 'contributions'
        elements.append(f'<g class="tile" transform="translate({x:.2f} {y:.2f}) scale({pitch / 17:.3f})">'
                        f'<title>{iso} · {count} {noun}</title>{tile}</g>')
    return "\n".join(elements)


def render(days, mobile=False):
    width, height = (550, 683) if mobile else (1000, 395)
    horizon = 254 if mobile else 146
    total = sum(n for _, n in days)
    active = sum(n > 0 for _, n in days)
    start, end = (date.fromisoformat(days[i][0]) for i in (0, -1))
    period = f"{start.day} {start:%b %Y} – {end.day} {end:%b %Y}"
    heading = (HERE / "garden-title.svg").read_text(encoding="utf-8")
    scene = (HERE / "garden-art.svg").read_text(encoding="utf-8")
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
        f'<title>Contribution garden · {total:,} contributions across {active} days</title>',
        f'<desc>{period}. Each tile is a day, from Sunday to Saturday. '
        'Sprouts indicate one to three contributions, yellow flowers four to nine, and pink flowers ten or more.</desc>',
        SYMBOLS,
        f'<clipPath id="frame"><rect x="2" y="2" width="{width - 6}" height="{height - 6}" rx="24"/></clipPath>',
        '<g clip-path="url(#frame)">',
        f'<rect width="{width}" height="{horizon + 10}" fill="url(#sky)"/>',
        f'<g transform="translate({width - 550} {horizon - 146})">{scene}</g>',
        f'<g transform="translate({40 if mobile else 31} {6 if mobile else 16})">{heading}</g>',
        text(41 if mobile else 38, 101 if mobile else 116, f"{total:,} contributions",
             23 if total < 1000 else 20, "#193737", 800),
        text(273 if mobile else 270, 101 if mobile else 116, f"·  {active} active days", 22, "#24604e", 650),
        f'<rect y="{horizon}" width="{width}" height="{height - horizon}" fill="#102f2b"/>',
        f'<path d="M0 {horizon}H{width}" stroke="#141925" stroke-width="3"/>',
    ]
    for x in (width - 310, width - 230):
        parts.append(f'<g transform="translate({x} {horizon})" stroke="#141925" stroke-width="2.8">'
                     '<path d="M-14 2C-14-15 14-15 14 2Q14 10 6 8Q0 12-6 8Q-14 10-14 2Z" fill="#fffbed"/>'
                     '<path d="M-5 8V2M5 8V2" stroke-linecap="round"/></g>')

    columns = (len(days) + 6) // 7
    if mobile:
        columns = (columns + 1) // 2
        parts.append(plot(days[:columns * 7], width, horizon + 53, columns))
        parts.append(plot(days[columns * 7:], width, horizon + 216, columns))
    else:
        parts.append(plot(days, width, horizon + 56, columns))

    y = height - (65 if mobile else 38)
    parts.append(f'<path d="M31 {y - 28}H{width - 31}" stroke="#31584e" stroke-width="1.5"/>')
    for j, (x, (_, desc)) in enumerate(zip((44, 117, 190, 303, 417), LEVELS)):
        parts.append(f'<use transform="translate({x + (6 if mobile else 0)} {y}) scale(1.42)" href="#day{j}"/>')
        parts.append(text(x + (25 if mobile else 19), y + 6, desc, 18))
    if mobile:
        parts.append(text(width / 2, y + 40, period, 18, "#bcdbd2", 550, "middle"))
    else:
        parts.append(text(width - 36, y + 6, period, 18, "#bcdbd2", 550, "end"))
    parts += ['</g>', f'<rect x="2" y="2" width="{width - 6}" height="{height - 6}" rx="24" '
              'fill="none" stroke="#141925" stroke-width="4"/>', '</svg>']
    return "\n".join(parts) + "\n"
