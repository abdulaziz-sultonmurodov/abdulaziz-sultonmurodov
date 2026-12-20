"""Draws the pictures on the profile page: python make/make.py

activity.json holds the number of commits per day. Change it and run this again to refresh the graph.
"""
import json
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "images"
FONT = 'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"'


def save(name, svg):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")


# ---------- banner ----------

def wave(y, height, length, shift=0):
    """A wave line two pictures wide, so it can slide sideways without a visible jump."""
    d = f"M{-shift} {y}"
    for i in range(int(2000 / length) + 3):
        x = i * length - shift
        d += f"C{x + length * .25:.0f} {y - height} {x + length * .25:.0f} {y - height} {x + length * .5:.0f} {y}"
        d += f"S{x + length * .75:.0f} {y + height} {x + length:.0f} {y}"
    return d + "V260H-400Z"


def banner():
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 240" role="img" '
        f'aria-label="Abdulaziz Sultonmurodov, full-stack engineer" {FONT}>'
        "<style>.w{animation:slide linear infinite}.a{animation-duration:26s}.b{animation-duration:18s;animation-direction:reverse}"
        ".c{animation-duration:12s}.sun{animation:rise 1.6s ease-out both}"
        "@keyframes slide{to{transform:translateX(-400px)}}@keyframes rise{from{transform:translateY(70px)}}"
        "@media(prefers-reduced-motion:reduce){.w,.sun{animation:none}}</style>"
        '<defs><linearGradient id="s" x2="1" y2=".35"><stop stop-color="#0B2B3C"/><stop offset=".55" stop-color="#155E6B"/>'
        '<stop offset="1" stop-color="#F0A667"/></linearGradient><clipPath id="r"><rect width="1000" height="240" rx="12"/></clipPath></defs>'
        '<g clip-path="url(#r)"><rect width="1000" height="240" fill="url(#s)"/>'
        '<g class="sun"><circle cx="850" cy="150" r="78" fill="#FFD9A0" opacity=".28"/><circle cx="850" cy="150" r="54" fill="#FFE3B3"/></g>'
        f'<path class="w a" d="{wave(176, 16, 400)}" fill="#1F7F86" opacity=".75"/>'
        f'<path class="w b" d="{wave(194, 14, 400, 400)}" fill="#14606C" opacity=".85"/>'
        f'<path class="w c" d="{wave(214, 11, 200)}" fill="#0B3A4A"/>'
        '<text x="48" y="92" font-size="54" font-weight="700" fill="#fff">Abdulaziz Sultonmurodov</text>'
        '<text x="50" y="134" font-size="27" font-weight="500" fill="#DDF3F1">Full-stack engineer at StudySpaces</text>'
        "</g></svg>")


# ---------- buttons ----------

def button(label, colour):
    w = round(len(label) * 8.6 + 36)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="34" viewBox="0 0 {w} 34" role="img" aria-label="{label}">'
            f'<rect width="{w}" height="34" rx="6" fill="{colour}"/><text x="{w / 2}" y="22" font-size="14" font-weight="600" '
            f'text-anchor="middle" fill="#fff" {FONT}>{label}</text></svg>')


# ---------- activity graph with a snake ----------

THEMES = {
    "light": dict(empty="#EBEDF0", levels=("#B5E0DA", "#66BFB5", "#2A938B", "#155E6B"), snake="#E8743B", text="#59636E"),
    "dark": dict(empty="#1B222C", levels=("#134349", "#1B6B70", "#2FA39A", "#86E0D2"), snake="#FF9A5C", text="#9198A1"),
}
STEP, CELL, LEFT, TOP, SECONDS = 18, 14, 4, 26, 0.085


def graph(theme):
    t = THEMES[theme]
    days = {date.fromisoformat(k): v for k, v in json.loads((HERE / "activity.json").read_text()).items()}
    last = max(days)
    start = last - timedelta(days=(last.weekday() + 1) % 7 + 52 * 7)  # a Sunday, 53 columns
    days = {d: n for d, n in days.items() if d >= start}
    cells = {((d - start).days // 7, (d - start).days % 7): n for d, n in days.items()}

    # The snake always goes to the nearest square that is still full, then leaves and comes back in.
    path, left, pos = [(-6, 3)], set(cells), (-6, 3)
    eaten = {}

    def walk(to):
        nonlocal pos
        while pos != to:
            x, y = pos
            pos = (x + (to[0] > x) - (to[0] < x), y) if x != to[0] else (x, y + (to[1] > y) - (to[1] < y))
            path.append(pos)
            if pos in left:
                left.discard(pos)
                eaten[pos] = len(path) - 1
    while left:
        walk(min(left, key=lambda c: (abs(c[0] - pos[0]) + abs(c[1] - pos[1]), c)))
    walk((58, pos[1]))
    path += [pos] * 30  # a short rest before the graph fills up again
    n = len(path) - 1
    total = n * SECONDS

    def at(c):
        return f"translate({c[0] * STEP}px,{c[1] * STEP}px)"
    frames = []
    for i, c in enumerate(path):  # keep only the corners
        if 0 < i < n and (c[0] - path[i - 1][0], c[1] - path[i - 1][1]) == (path[i + 1][0] - c[0], path[i + 1][1] - c[1]):
            continue
        frames.append(f"{i / n * 100:.2f}%{{transform:{at(c)}}}")
    css = ["@keyframes m{" + "".join(frames) + "}",
           f".s{{fill:{t['snake']};animation:m {total:.1f}s linear infinite both}}.d{{animation:{total:.1f}s linear infinite}}"]
    top = sorted(cells.values())
    cuts = [top[int(len(top) * q)] for q in (0.35, 0.65, 0.88)]
    body = []
    end = (last - start).days
    for i in range(end + 1):
        x, y = i // 7, i % 7
        rect = f'x="{LEFT + x * STEP}" y="{TOP + y * STEP}" width="{CELL}" height="{CELL}" rx="3"'
        count = cells.get((x, y), 0)
        if not count:
            body.append(f'<rect {rect} fill="{t["empty"]}"/>')
            continue
        colour = t["levels"][sum(count > c for c in cuts)]
        p = eaten[(x, y)] / n * 100
        css.append(f"@keyframes e{i}{{0%,{p:.2f}%{{fill:{colour}}}{p + .01:.2f}%,99.9%{{fill:{t['empty']}}}100%{{fill:{colour}}}}}")
        body.append(f'<rect {rect} class="d" style="animation-name:e{i}" fill="{colour}"/>')
    months, m, seen = [], None, -9
    for x in range(53):
        d = start + timedelta(days=x * 7 + 6)
        if d.month != m and d <= last + timedelta(days=6):
            if m is not None and x - seen > 2:
                months.append(f'<text x="{LEFT + x * STEP}" y="14">{d:%b}</text>')
                seen = x
            m = d.month
    snake = []
    for i in range(5):
        size = CELL - i * 1.6
        o = (CELL - size) / 2
        snake.append(f'<rect class="s" style="animation-delay:{i * SECONDS * .8:.3f}s" x="{LEFT + o:.1f}" y="{TOP + o:.1f}" '
                     f'width="{size:.1f}" height="{size:.1f}" rx="4"/>')
    w, h = LEFT * 2 + 53 * STEP - (STEP - CELL), TOP + 7 * STEP + 2
    total_commits = sum(days.values())
    css.append("@media(prefers-reduced-motion:reduce){.s{animation:none;display:none}.d{animation:none}}")
    return total_commits, len(days), start, last, (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{total_commits} commits on {len(days)} days in the past year, with a snake eating the squares">'
        f'<style>{"".join(css)}</style><g fill="{t["text"]}" font-size="12" {FONT}>{"".join(months)}</g>'
        f'{"".join(body)}{"".join(reversed(snake))}</svg>')


save("banner.svg", banner())
for name, label, colour in (("email", "Email", "#155E6B"), ("x", "X", "#24292F"), ("studyspaces", "StudySpaces", "#C85A26")):
    save(f"button-{name}.svg", button(label, colour))
for theme in THEMES:
    commits, active, start, last, svg = graph(theme)
    save(f"activity-{theme}.svg", svg)
print(f"{commits} commits on {active} days, {start} to {last}")
