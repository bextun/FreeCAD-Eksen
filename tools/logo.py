"""Draws the logo: the letter E as a solid part, with its axis (long, dot, long, as on a drawing) running through it.
Eksen is Turkish for axis.   logo.py FOLDER  writes icon.svg, icon-small.svg (for 16 to 24 pixels), mark.svg (no background)."""
import math
import sys

COS, SIN = math.cos(math.radians(30)), .5
AXIS = "#FFFFFF"
D, ARM, H, T, SPINE = 2.3, 4.5, 5.7, 1.35, 1.5     # depth, length of the arms, height, thickness of the arms and of the back


def at(x, y, z):
    return (x - y) * COS, (x + y) * SIN - z


def face(points, fill):
    return "face", [at(*p) for p in points], fill


def rod(x0, x1, width):
    return "rod", [at(x0, D / 2, H / 2), at(x1, D / 2, H / 2)], width


def parts(width=.86, left=1.9, dashes=((SPINE + .15, 3.75), (4.95, 4.951), (6.15, 7.0))):
    m = H - T
    yield rod(-left, .4, width)
    yield face([(SPINE, 0, T), (SPINE, D, T), (SPINE, D, m), (SPINE, 0, m)], "url(#s)")
    yield face([(SPINE, 0, T), (ARM, 0, T), (ARM, D, T), (SPINE, D, T)], "url(#t)")
    yield face([(ARM, 0, 0), (ARM, D, 0), (ARM, D, T), (ARM, 0, T)], "url(#s)")
    for a, b in dashes:
        yield rod(a, b, width)
    yield face([(ARM, 0, m), (ARM, D, m), (ARM, D, H), (ARM, 0, H)], "url(#s)")
    yield face([(0, D, 0), (ARM, D, 0), (ARM, D, T), (SPINE, D, T), (SPINE, D, m), (ARM, D, m), (ARM, D, H), (0, D, H)], "url(#f)")
    yield face([(0, 0, H), (ARM, 0, H), (ARM, D, H), (0, D, H)], "url(#t)")


def shade(id, a, b, x2=0, y2=1):
    return f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'


SHADES = shade("t", "#A3CAFF", "#7CB1FF", 1) + shade("f", "#4C8CFA", "#3472E6") + shade("s", "#2A62D2", "#1A47A6")


def draw(items, size, middle=(32, 32), ground=True, axis=AXIS):
    items = list(items)
    xs, ys = zip(*(p for i in items if i[0] == "face" for p in i[1]))
    k = size / (max(ys) - min(ys))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    q = lambda p: f"{middle[0] + (p[0] - cx) * k:.2f} {middle[1] + (p[1] - cy) * k:.2f}"
    out = []
    for i in items:
        if i[0] == "face":
            out.append(f'<path d="M{"L".join(q(p) for p in i[1])}Z" fill="{i[2]}" stroke="{i[2]}" stroke-width=".7" stroke-linejoin="round"/>')
        else:
            out.append(f'<path d="M{q(i[1][0])}L{q(i[1][1])}" fill="none" stroke="{axis}" stroke-width="{i[2] * k:.2f}" stroke-linecap="round"/>')
    defs = SHADES
    back = ""
    if ground:
        defs += shade("g", "#2C3237", "#0D0F11")
        back = '<rect x="1" y="1" width="62" height="62" rx="15" fill="url(#g)"/><rect x="1.500" y="1.500" width="61" height="61" rx="14.500" fill="none" stroke="#fff" stroke-opacity=".07"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{defs}</defs>{back}{"".join(out)}</svg>\n'


def scene(width, height, unit, middle, axis=AXIS, reach=6, faint=.12):
    """The part with its axis running on through the whole picture, fainter with every dash."""
    dashes = [(SPINE + .15 + 4.5 * n + a, SPINE + .15 + 4.5 * n + b, n) for n in range(-reach, reach + 1) for a, b in ((0, 2.1), (3.3, 3.301))]
    cx, cy = at(ARM / 2, D / 2, H / 2)
    q = lambda p: f"{middle[0] + (p[0] - cx) * unit:.2f} {middle[1] + (p[1] - cy) * unit:.2f}"
    line = lambda a, b, o: f'<path d="M{q(at(a, D / 2, H / 2))}L{q(at(b, D / 2, H / 2))}" stroke="{axis}" stroke-opacity="{o:.2f}" stroke-width="{.86 * unit:.2f}" stroke-linecap="round"/>'
    far = lambda n: 1 if n in (0, 1) else max(faint, 1 - .17 * abs(n - .5))
    behind, front = "".join(line(a, b, far(n)) for a, b, n in dashes if n < 0), "".join(line(a, b, far(n)) for a, b, n in dashes if n >= 0)
    solid = [f'<path d="M{"L".join(q(p) for p in i[1])}Z" fill="{i[2]}" stroke="{i[2]}" stroke-width="{unit * .085:.2f}" stroke-linejoin="round"/>' for i in parts() if i[0] == "face"]
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none"><defs>{SHADES}</defs>{behind}{"".join(solid[:3])}{front}{"".join(solid[3:])}</svg>\n'


def icon():
    return draw(parts(), 46.5, (31, 31.6))


def small():
    """For 16 to 24 pixels: bigger, and the axis is one line."""
    return draw(parts(1.15, 1.7, ((SPINE + .2, 5.9),)), 53, (30.5, 31.6))


def mark(axis=AXIS):
    return draw(parts(), 54, (29.5, 32), False, axis)


if __name__ == "__main__":
    for name, text in (("icon", icon()), ("icon-small", small()), ("mark", mark()), ("mark-ink", mark("#14171A"))):
        with open(f"{sys.argv[1]}/{name}.svg", "w", encoding="utf-8") as f:
            f.write(text)
