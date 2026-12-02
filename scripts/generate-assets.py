"""Build the V2 profile illustrations. Requires only Python 3.10+."""

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "dark": ("#080D16", "#111C2D", "#304057", "#E2E8F0", "#A9B7CC", "#E5CF9D", "#2DD4BF", "#F87171", "#26374D"),
    "light": ("#F8FAFC", "#EDF2F7", "#B7C4D3", "#111C2D", "#43566B", "#74551F", "#0F766E", "#B83B45", "#C9D5E2"),
}
MONO = 'font-family="Consolas, monospace" letter-spacing="1"'
LABEL = 'font-weight="650"'
ICONS = {
    "futures-intelligence": "M4 19h16M7 15V8m5 9V4m5 10V7M5 11h4m1-4h4m1 4h4",
    "ict-research": "M3 16l5-6 5 3 7-8m-4 0h4v4M4 20h16",
    "macro-intelligence": "M3 9l9-5 9 5H3zm2 11h14M7 10v7m5-7v7m5-7v7",
    "market-positioning": "M4 19v-5h4v5m2 0V9h4v10m2 0V5h4v14M3 20h18",
    "strategy-lab": "M4 17l4-5 4 2 6-8m-4 0h4v4M4 20h16",
    "risk-intelligence": "M12 3l7 3v5c0 4-3 7-7 10-4-3-7-6-7-10V6zM9 12l2 2 4-5",
    "software-engineering": "M8 6l-5 6 5 6m8-12 5 6-5 6m-2-14-4 16",
    "trading-education": "M3 5h6l3 3 3-3h6v13h-6l-3 3-3-3H3zm9 3v13",
}
CARDS = {
    "futures-intelligence": ("Futures intelligence", "Contract specs, sessions and expiry"),
    "ict-research": ("ICT & market structure", "Liquidity, displacement and PD arrays"),
    "macro-intelligence": ("Macro intelligence", "Economic releases, rates and energy"),
    "market-positioning": ("Market positioning", "CFTC reports and open interest"),
    "strategy-lab": ("Strategy research", "Historical tests and drawdown"),
    "risk-intelligence": ("Risk analysis", "Futures sizing and loss limits"),
    "software-engineering": ("Software engineering", "Gateway, build and private records"),
    "trading-education": ("Trading education", "Lessons, playbooks and practice"),
}
MARKETS = {
    "NQ": ("E-mini Nasdaq-100", "EQUITY INDEX", [41, 47, 39, 55, 49, 63, 71, 61, 78, 84]),
    "ES": ("E-mini S&P 500", "EQUITY INDEX", [35, 41, 45, 50, 43, 54, 59, 56, 65, 72]),
    "GC": ("Gold", "PRECIOUS METALS", [48, 56, 51, 64, 74, 69, 64, 72, 81, 85]),
    "CL": ("WTI Crude Oil", "ENERGY", [67, 57, 49, 58, 69, 63, 50, 58, 67, 55]),
}
ICT = {
    "market-structure": ("Market structure", "Higher highs and higher lows mark the illustrated sequence.", [28, 43, 33, 57, 48, 68, 56, 78], (2, 4, 36, 53)),
    "liquidity-sweep": ("Liquidity sweep", "A wick crosses a prior low and closes back above it.", [59, 49, 40, 47, 37, 52, 60, 67], (2, 5, 31, 41)),
    "fair-value-gap": ("Fair value gap", "The marked zone sits between non-overlapping outer wicks.", [29, 34, 31, 41, 74, 74, 81, 84], (3, 6, 46, 67)),
    "order-block": ("Order block", "The final opposing candle precedes the illustrated expansion.", [38, 46, 42, 35, 58, 72, 67, 83], (2, 7, 34, 43)),
    "structure-shift": ("Market structure shift", "A strong close breaks the prior swing high in this example.", [67, 57, 63, 46, 54, 43, 73, 80], (2, 7, 63, 68)),
    "premium-discount": ("Premium and discount", "The midpoint divides this illustrative dealing range.", [26, 43, 66, 81, 72, 61, 47, 38], (0, 8, 51, 55)),
    "smt-divergence": ("SMT divergence", "Series A makes a lower low while Series B holds its prior low.", [69, 52, 43, 57, 66, 51, 35, 56], None),
}


def svg(path, width, height, title, body):
    target = ROOT / "assets" / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="title" '
        f'font-family="system-ui, Segoe UI, sans-serif">\n<title id="title">{escape(title)}</title>\n'
        f'{body}\n</svg>\n', encoding="utf-8", newline="\n"
    )


def rect(x, y, w, h, radius, fill, stroke="none", extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" {extra}/>'


def txt(x, y, value, size, color, extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(value)}</text>'


def line(x, y, end_x, end_y, color, extra=""):
    return f'<path d="M{x} {y}L{end_x} {end_y}" fill="none" stroke="{color}" {extra}/>'


def chart(x, y, w, h, values, c, motion=False, zone=None, grid=True, sweep=None):
    step = w / len(values)
    def level(value):
        return round(y + h - h * value / 100, 1)
    parts = [line(x, level(t), x + w, level(t), c[8]) for t in (0, 25, 50, 75, 100)] if grid else []
    if grid:
        parts.extend(line(x + i * w / 8, y, x + i * w / 8, y + h, c[8]) for i in range(9))
    if zone:
        start, end, lo, hi = zone
        parts.append(rect(x + start * step, level(hi), (end - start) * step, level(lo) - level(hi), 2,
                          c[5], extra='fill-opacity=".14"'))
        parts.append(line(x + start * step, level(lo), x + end * step, level(lo), c[5], 'stroke-dasharray="5 4"'))
    for index, close in enumerate(values):
        prior = values[index-1] if index else close-7
        center = round(x + (index + .5) * step, 1)
        top, bottom = level(max(close, prior)), level(min(close, prior))
        color = c[6] if close >= prior else c[7]
        wick_low = sweep[1] if sweep and index == sweep[0] else min(prior, close)-4
        reveal = (f'<animate attributeName="opacity" values=".34;1" begin="{index*.08:.2f}s" '
                  f'dur=".48s" fill="freeze"/>' if motion else "")
        wick = line(center, level(max(prior, close)+5), center, level(wick_low), color, "stroke-width=\'1.8\'")
        parts.append(f'<g>{reveal}{wick}'
                     f'{rect(round(center-step*.21,1), top, round(step*.42,1), max(2, round(bottom-top,1)), 1.5, color)}</g>')
    return "".join(parts)


def monogram(x, y, c):
    return (rect(x, y, 54, 54, 11, c[1], c[2]) +
            f'<path transform="translate({x} {y})" d="M9 16l6 22 12-15 11 15 7-22M27 8v9m-4-4 4 4 4-4" '
            f'fill="none" stroke="{c[5]}" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>')


def hero(theme, compact, motion):
    c = THEMES[theme]
    width, height = (640, 500) if compact else (1200, 348)
    x = 39 if compact else 53
    b = rect(1, 1, width-2, height-2, 22, c[0], c[2])
    b += line(x, 27, x+79, 27, c[5], 'stroke-width="2"')
    b += monogram(x, 48, c) + txt(x+69, 81, "FUTURES RESEARCH", 24 if compact else 20, c[5], MONO)
    b += txt(x, 163 if compact else 174, "WHIZZ444YT", 75 if compact else 93, c[3], 'font-weight="800" letter-spacing="-2"')
    if compact:
        b += txt(x, 207, "Financial Technology", 34, c[3], LABEL)
        b += txt(x, 244, "& Futures Market Intelligence", 31, c[3], LABEL)
        b += txt(x, 281, "Research. Engineer. Validate.", 25, c[5], LABEL)
        cx, cy, cw, ch = 58, 316, 524, 100
    else:
        b += txt(x, 217, "Financial Technology & Futures Market Intelligence", 25, c[3], LABEL)
        b += txt(x, 258, "Research. Engineer. Validate.", 24, c[5], LABEL)
        cx, cy, cw, ch = 720, 73, 418, 184
        b += rect(701, 47, 456, 250, 13, c[1], c[2])
    series = [34, 42, 35, 46, 56, 48, 60, 66, 59, 73, 79, 69, 81, 74, 87]
    b += chart(cx, cy, cw, ch, series, c, motion, (4, 10, 50, 57))
    b += txt(cx+cw, cy+ch+25, "ILLUSTRATIVE CHART", 18 if compact else 13, c[4], MONO + ' text-anchor="end"')
    for index, market in enumerate(MARKETS):
        dx = x + index * (147 if compact else 117)
        b += rect(dx, height-46, 110 if compact else 91, 28, 5, c[1], c[2])
        b += txt(dx+(55 if compact else 45), height-25, market, 22 if compact else 17, c[5], MONO + ' text-anchor="middle"')
    names = {"dark": "mobile", "light": "mobile-light"}
    name = names[theme] if compact else theme
    svg(f"banners/hero-{name}{'-motion' if motion else ''}.svg", width, height,
        "WHIZZ444YT financial technology and futures market intelligence", b)


def cards(theme):
    c = THEMES[theme]
    suffix = "" if theme == "dark" else "-light"
    for key, (title, description) in CARDS.items():
        b = rect(1, 1, 418, 109, 14, c[0], c[2])
        b += rect(18, 22, 61, 65, 9, c[1], c[2])
        b += f'<path transform="translate(31 37) scale(1.45)" d="{ICONS[key]}" fill="none" stroke="{c[5]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        b += txt(98, 49, title, 26, c[3], LABEL)
        b += txt(98, 77, description, 18, c[4])
        svg(f"cards/{key}{suffix}.svg", 420, 111, title, b)
    for ticker, (name, category, values) in MARKETS.items():
        b = rect(1, 1, 390, 150, 14, c[0], c[2])
        b += txt(19, 31, category, 14, c[4], MONO) + txt(19, 79, ticker, 43, c[5], LABEL)
        b += txt(19, 108, name, 22, c[3], LABEL)
        b += txt(19, 132, "FUTURES RESEARCH", 12, c[4], MONO)
        b += chart(240, 41, 127, 66, values, c)
        b += txt(367, 132, "ILLUSTRATIVE", 10, c[4], MONO + ' text-anchor="end"')
        svg(f"markets/{ticker.lower()}{suffix}.svg", 392, 152, f"{ticker} {name} futures", b)


def educational_charts():
    c = THEMES["dark"]
    for key, (title, description, values, zone) in ICT.items():
        b = rect(1, 1, 678, 266, 16, c[0], c[2])
        b += txt(27, 43, title, 29, c[3], LABEL)
        b += txt(650, 41, "SYNTHETIC EXAMPLE", 15, c[5], MONO + ' text-anchor="end"')
        if key == "smt-divergence":
            b += chart(29, 78, 297, 125, values, c, zone=(2, 8, 39, 44))
            b += chart(353, 78, 297, 125, [65, 55, 39, 59, 63, 55, 47, 62], c, zone=(2, 8, 39, 44))
            b += txt(38, 97, "SERIES A", 15, c[5], MONO) + txt(362, 97, "SERIES B", 15, c[5], MONO)
        else:
            b += chart(29, 72, 621, 134, values, c, zone=zone,
                       sweep=(4, 23) if key == "liquidity-sweep" else None)
        b += txt(29, 246, description, 17, c[4])
        svg(f"ict/{key}.svg", 680, 268, f"{title}. {description}", b)


def steps(path, title, labels, c):
    height = 77 + len(labels)*55
    b = rect(1, 1, 628, height-2, 17, c[0], c[2]) + txt(28, 47, title, 33, c[3], LABEL)
    b += line(49, 86, 49, 86 + (len(labels)-1)*55, c[5], 'stroke-width="2"')
    for i, title_line in enumerate(labels):
        y = 66 + i*55
        b += rect(28, y, 42, 42, 9, c[1], c[2])
        b += txt(49, y+28, str(i+1).zfill(2), 17, c[5], MONO + ' text-anchor="middle"')
        b += txt(91, y+29, title_line, 27, c[3], LABEL)
    svg(path, 630, height, title, b)


def architecture(theme):
    c = THEMES[theme]
    b = rect(1, 1, 678, 452, 17, c[0], c[2]) + txt(25, 46, "Finance Intelligence OS", 34, c[3], LABEL)
    for x, y, w, name, description in [
        (25, 69, 630, "Source and build", "GitHub → Python route build → Vercel"),
        (25, 161, 630, "Browser workspace", "Futures research, ICT learning and strategy tools"),
        (25, 263, 304, "Public research data", "Browser → Cloudflare gateway"),
        (351, 263, 304, "Private workspace", "Browser → Supabase Auth"),
        (25, 357, 304, "Providers and KV", "Source adapters and snapshots"),
        (351, 357, 304, "PostgreSQL records", "Owner-scoped notes and journals"),
    ]:
        b += rect(x, y, w, 72, 10, c[1], c[2]) + txt(x+15, y+28, name, 24, c[3], LABEL)
        b += txt(x+15, y+54, description, 17, c[4])
    for x, y, ex, ey in [(340,141,340,161),(340,233,177,263),(340,233,503,263),(177,335,177,357),(503,335,503,357)]:
        b += line(x,y,ex,ey,c[5],'stroke-width="1.8"') + f'<circle cx="{ex}" cy="{ey-3}" r="3" fill="{c[5]}"/>'
    svg(f"diagrams/system-architecture-{theme}.svg",680,454,"Finance Intelligence OS architecture",b)


def languages(theme):
    c = THEMES[theme]
    b = rect(1, 1, 658, 182, 15, c[0], c[2])
    for i, (name, mark) in enumerate([("Python", "PY"), ("JavaScript", "JS"), ("TypeScript", "TS"), ("SQL", "DB"), ("HTML", "<>"), ("CSS", "{}")]):
        x, y = 16+217*(i%3), 16+80*(i//3)
        b += rect(x, y, 200, 70, 9, c[1], c[2]) + rect(x+9, y+16, 39, 39, 6, c[0], c[2])
        b += txt(x+29, y+42, mark, 17, c[5], MONO + ' text-anchor="middle"')
        b += txt(x+57,y+44,name,23,c[3],LABEL)
    svg(f"technology/languages{'-light' if theme == 'light' else ''}.svg",660,184,"Languages and web tools",b)


def main():
    for theme, c in THEMES.items():
        for compact in (False, True):
            for motion in (False, True):
                hero(theme, compact, motion)
        cards(theme)
        architecture(theme)
        languages(theme)
        steps(f"diagrams/research-workflow-{theme}.svg", "Futures research workflow",
              ["Observe the market", "Analyze context and liquidity", "Form a testable hypothesis",
               "Test with historical data", "Evaluate risk", "Journal and review"], c)
        steps(f"diagrams/learning-pathway{'-light' if theme == 'light' else ''}.svg", "ICT learning pathway",
              ["Market structure and liquidity", "PD arrays and session context", "Entry models and practice",
               "Strategy evaluation and risk"], c)
    educational_charts()


if __name__ == "__main__":
    main()
