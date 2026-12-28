"""The logo: a cube whose three white edges are the three axes. Eksen is Turkish for axis.
logo.py FOLDER  writes icon.svg, mark.svg (without the dark plate) and mark-light.svg (the edges are gaps, for white paper).
Only filled shapes and plain gradients: Qt, browsers and icon themes all draw them the same."""
import math
import sys

SHADE = '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A2F34"/><stop offset="1" stop-color="#101214"/></linearGradient>'
MID, TO_L, TO_R, DOWN = (32, 34.4), (6, 19.8), (58, 19.8), (32, 62)     # where the axes meet, and where they go
TINTS = (("t", 8, 34.4, "#A9CFFF", "#5B9BFF"), ("l", 21, 60, "#4E92FF", "#1F56C8"), ("r", 21, 60, "#2C66DB", "#123A8F"))
VIEW = (10.4, 9.4, 43.2, 48.6)      # left, top, width, height of the cube


def outline():
    """The cube from outside: a hexagon with round corners, as points."""
    corners = [((31, 9.8), (32, 9.2), (33, 9.8)), ((52.6, 21), (53.6, 21.6), (53.6, 22.8)), ((53.6, 44.6), (53.6, 45.8), (52.6, 46.4)),
               ((33, 57.6), (32, 58.2), (31, 57.6)), ((11.4, 46.4), (10.4, 45.8), (10.4, 44.6)), ((10.4, 22.8), (10.4, 21.6), (11.4, 21))]
    return [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(*q)) for q in corners for t in (i / 6 for i in range(7))]


def beside(points, a, b, width):
    """The part of a shape that lies at least `width` to the right of the line from a to b, as one sees it on the screen."""
    n = math.dist(a, b)
    far = lambda p: ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / n - width
    out = []
    for p, q in zip(points, points[1:] + points[:1]):
        d, e = far(p), far(q)
        if d >= 0:
            out.append(p)
        if d * e < 0:
            out.append((p[0] + (q[0] - p[0]) * d / (d - e), p[1] + (q[1] - p[1]) * d / (d - e)))
    return out


def path(points, fill):
    return '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + f'Z" fill="{fill}"/>'


def cube(width=5.0, gaps=False, id="c"):
    """The edges are white, or with `gaps` left open. `id` begins the names of the gradients: pages hold more than one cube."""
    tints = "".join(f'<linearGradient id="{id}{n}" gradientUnits="userSpaceOnUse" x1="0" y1="{a}" x2="0" y2="{b}"><stop offset="0" stop-color="{p}"/><stop offset="1" stop-color="{q}"/></linearGradient>' for n, a, b, p, q in TINTS)
    half, all_ = width / 2, outline()
    near = half if gaps else 0
    faces = ("t", (MID, TO_L), (TO_R, MID)), ("l", (TO_L, MID), (MID, DOWN)), ("r", (DOWN, MID), (MID, TO_R))
    out = f"<defs>{tints}</defs>"
    for n, one, two in faces:
        out += path(beside(beside(all_, *one, near), *two, near), f"url(#{id}{n})")
    rim = '<path d="M{} {}L32 10L{} {}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".8" stroke-linejoin="round"/>'
    out += rim.format(12.6, 21.09, 51.4, 21.09) if not gaps else ""
    if not gaps:
        for end in (TO_L, TO_R, DOWN):
            ux, uy = ((end[i] - MID[i]) / math.dist(end, MID) for i in (0, 1))
            across = (MID[0] - uy, MID[1] + ux), (MID[0] + uy, MID[1] - ux)      # an edge begins where the three meet
            band = beside(beside(all_, MID, end, -half), end, MID, -half)
            sides = (beside(band, *way, -half * .58) for way in (across, across[::-1]))
            out += path(max(sides, key=lambda q: max((x - MID[0]) * ux + (y - MID[1]) * uy for x, y in q)), "#fff")
    return out


def icon():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{SHADE}</defs>'
            f'<rect x="2" y="2" width="60" height="60" rx="14" fill="url(#g)"/><g transform="translate(3.2 1.7) scale(.9)">{cube()}</g></svg>\n')


def mark(width=5.0, id="c"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, VIEW))}">{cube(width, id=id)}</svg>\n'


def mark_light(width=5.0, id="d"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, VIEW))}">{cube(width, True, id)}</svg>\n'


if __name__ == "__main__":
    for name, text in (("icon", icon()), ("mark", mark()), ("mark-light", mark_light())):
        with open(f"{sys.argv[1]}/{name}.svg", "w", encoding="utf-8") as f:
            f.write(text)
