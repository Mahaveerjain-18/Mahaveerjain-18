"""Build self-contained profile graphs from GitHub's public activity counts."""

from datetime import date
from pathlib import Path

import garden
from activity import latest


HERE = Path(__file__).resolve().parent
PAPER = "#fffdf5"
GOLD = "#ffda48"
MUTED = "#c1c9dc"
BLUE = "#8ab5ff"
GREEN = "#74e7bb"
CORAL = "#ff967d"
ICONS = [
    '<path d="M4 32V8Q4 4 9 4L19 4L24 10L40 10Q44 10 44 14V33Z"/>'
    '<path d="M5 40L2 18Q2 16 5 16H44Q48 16 47 20L44 40Z"/>'
    '<path d="M11 24H23" fill="none"/>',
    '<path d="M10 9V36M38 36V14Q38 9 32 9H23M28 2L21 9L28 16" fill="none"/>'
    '<circle cx="10" cy="7" r="5"/><circle cx="10" cy="39" r="5"/><circle cx="38" cy="39" r="5"/>',
    '<path d="M10 10V36M10 13Q14 31 32 31" fill="none"/>'
    '<circle cx="10" cy="7" r="5"/><circle cx="10" cy="39" r="5"/><circle cx="37" cy="31" r="5"/>'
    '<path d="M26 10L32 16L43 3" fill="none"/>',
]


def label(x, y, text, size, color=PAPER, weight=650, align="middle"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{align}">{text}</text>')


def metric(index, x, y, count, title):
    color = [BLUE, CORAL, GREEN][index]
    return (
        f'<g transform="translate({x} {y})">'
        f'<g transform="translate(-24 0) rotate({[-7, 5, -4][index]} 24 24)" '
        f'stroke="{color}" stroke-width="4" fill="#172037" stroke-linejoin="round" '
        f'stroke-linecap="round">{ICONS[index]}</g>'
        + label(0, 115, count, 55 if count < 1000 else 40, weight=800)
        + label(0, 150, title, 20, MUTED)
        + '</g>'
    )


def stamp(iso, year=False):
    day = date.fromisoformat(iso)
    return f"{day.day} {day:%b}" + (f" {day.year}" if year else "")


def chart(days, x, y):
    weeks = [sum(n for _, n in days[i:i + 7]) for i in range(0, 84, 7)]
    high = max(max(weeks), 1)
    parts = [
        f'<g transform="translate({x} {y})">',
        label(0, 0, f"{sum(weeks):,} contributions", 23, PAPER, 750, "start"),
        label(436, 0, "Last 12 weeks", 19, MUTED, 550, "end"),
        '<path d="M0 139H436 M0 95H436 M0 51H436" stroke="#43506a" stroke-dasharray="3 6"/>',
    ]
    for i, value in enumerate(weeks):
        height = round(87 * value / high)
        left = 2 + i * 37
        color = GOLD if i == len(weeks) - 1 else BLUE
        if value:
            parts.append(f'<rect x="{left}" y="{139-height}" width="25" height="{height}" rx="5" fill="{color}"/>')
        else:
            parts.append(f'<path d="M{left} 139h25" stroke="#7584a0" stroke-width="3"/>')
        parts.append(label(left + 12.5, 130 - height, value, 16, color if value else MUTED, 700))
    parts += [
        label(0, 168, stamp(days[0][0]), 18, MUTED, 550, "start"),
        label(218, 168, "Per week", 18, MUTED, 550),
        label(436, 168, stamp(days[-1][0]), 18, MUTED, 550, "end"),
        '</g>',
    ]
    return "\n".join(parts)


def render(stats, mobile=False):
    w, h = (530, 555) if mobile else (1000, 325)
    heading = (HERE / "heading.svg").read_text(encoding="utf-8")
    days = stats["days"]
    updated = stamp(days[-1][0], year=True)
    summary = (f'{stats["repos"]} public repositories, {stats["prs"]} public pull requests, '
               f'{stats["merged"]} merged. {sum(n for _, n in days)} contributions over 12 weeks.')
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        'font-family="system-ui, -apple-system, Segoe UI, sans-serif" role="img">',
        f'<title>GitHub activity as of {updated}</title><desc>{summary}</desc>',
        '<defs><pattern id="dots" patternUnits="userSpaceOnUse" width="23" height="23">'
        '<circle cx="5" cy="5" r="1.15" fill="#303a52"/></pattern></defs>',
        f'<rect width="{w}" height="{h}" rx="23" fill="#141c32"/>',
        f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="21" fill="url(#dots)" stroke="#374259" stroke-width="2"/>',
        f'<g transform="translate({24 if mobile else 32} 21) scale({0.75 if mobile else 1})">{heading}</g>',
        label(w - 32, 54 if mobile else 61, updated, 19 if mobile else 20, MUTED, 600, "end"),
        f'<circle cx="{w - 155}" cy="{47 if mobile else 54}" r="6" fill="{GREEN}"/>',
        f'<path d="M30 {87 if mobile else 100}H{w-30}" stroke="#3f4c68" stroke-width="1.5"/>',
        '<path d="M35 292H495" stroke="#3f4c68" stroke-width="1.5"/>' if mobile else
        '<path d="M503 123V278" stroke="#53607a" stroke-width="2" stroke-dasharray="6 8"/>',
    ]
    for i, (key, title) in enumerate([("repos", "Public repos"), ("prs", "Pull requests"), ("merged", "Merged PRs")]):
        parts.append(metric(i, (100 if mobile else 96) + i * (165 if mobile else 157),
                            114 if mobile else 133, stats[key], title))
    parts.append(chart(days, 47 if mobile else 531, 342 if mobile else 141))
    return "\n".join(parts + ["</svg>", ""])


if __name__ == "__main__":
    data = latest()
    output = HERE.parent / "assets"
    output.mkdir(exist_ok=True)
    for narrow in (False, True):
        suffix = "-mobile.svg" if narrow else ".svg"
        (output / ("dashboard" + suffix)).write_text(render(data, narrow), encoding="utf-8")
        (output / ("garden" + suffix)).write_text(garden.render(data["year"], narrow), encoding="utf-8")
