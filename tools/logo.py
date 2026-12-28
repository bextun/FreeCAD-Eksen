"""The logo: a cube whose three white edges are the three axes. Eksen is Turkish for axis.
logo.py FOLDER  writes icon.svg, mark.svg (without the dark plate) and mark-light.svg (the edges are gaps, for white paper)."""
import math
import sys

SHADE = '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A2F34"/><stop offset="1" stop-color="#101214"/></linearGradient>'
CLIP = '<clipPath id="c"><path d="M32 13 51.5 24.2V44.8L32 56 12.5 44.8V24.2Z"/></clipPath>'
CUBE = ('<path d="M32 13 51.5 24.2 32 35.4 12.5 24.2Z" fill="#6AA5FF"/><path d="M12.5 24.2 32 35.4V56L12.5 44.8Z" fill="#2F6FE4"/><path d="M51.5 24.2 32 35.4V56L51.5 44.8Z" fill="#1C4DB0"/>'
        '<path clip-path="url(#c)" d="M8.5 21.9 32 35.4 55.5 21.9M32 35.4V60" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')


def icon():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>{SHADE}{CLIP}</defs>'
            f'<rect x="2" y="2" width="60" height="60" rx="14" fill="url(#g)"/><g transform="translate(0 -2.5)">{CUBE}</g></svg>\n')


def mark():
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="12.5 13 39 43"><defs>{CLIP}</defs>{CUBE}</svg>\n'


def beside(points, a, b, width):
    """The part of a shape that lies at least `width` to the left of the line from a to b."""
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


def mark_light():
    top, right, left, mid, low_r, low_l, low = (32, 13), (51.5, 24.2), (12.5, 24.2), (32, 35.4), (51.5, 44.8), (12.5, 44.8), (32, 56)
    to_r, to_l, down = (55.5, 21.9), (8.5, 21.9), (32, 60)
    faces = (([top, right, mid, left], ((mid, to_l), (to_r, mid)), "#6AA5FF"), ([left, mid, low, low_l], ((to_l, mid), (mid, down)), "#2F6FE4"), ([right, low_r, low, mid], ((mid, to_r), (down, mid)), "#1C4DB0"))
    out = ""
    for points, lines, color in faces:
        for a, b in lines:
            points = max((beside(points, a, b, 2.5), beside(points, b, a, 2.5)), key=len)
        out += '<path d="M' + "L".join(f"{x:.2f} {y:.2f}" for x, y in points) + f'Z" fill="{color}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="12.5 13 39 43">{out}</svg>\n'


if __name__ == "__main__":
    for name, text in (("icon", icon()), ("mark", mark()), ("mark-light", mark_light())):
        with open(f"{sys.argv[1]}/{name}.svg", "w", encoding="utf-8") as f:
            f.write(text)
