"""Draws the buttons of the READMEs and the QR codes for site/support.json into site/img/support, and reads every QR code back.   buttons.py
Needs fonttools, brotli, segno, opencv-python-headless and cairosvg. The symbols coin-*.svg are there already (NOTICE.md)."""
import json
import os
import re
import xml.sax.saxutils as xml

import cairosvg
import cv2
import numpy
import segno
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

import logo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "img", "support")
CUP = "M5 10h12v5a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5zM17 11h1.500a2.500 2.500 0 0 1 0 5H17M9 3v3M13 3v3"
LOGOS = json.load(open(os.path.join(ROOT, "site", "logos.json"), encoding="utf-8"))
FONT = TTFont(os.path.join(ROOT, "site", "fonts", "latin-600.woff2"))


def words(text, x, y, size, colour):
    """Letters as shapes: a picture in a README cannot bring a typeface along."""
    glyphs, names, scale, out, at = FONT.getGlyphSet(), FONT.getBestCmap(), size / FONT["head"].unitsPerEm, "", 0
    for c in text:
        g, pen = glyphs[names[ord(c)]], SVGPathPen(glyphs, ntos=lambda v: f"{v:.0f}")
        g.draw(pen)
        if pen.getCommands():
            out += f'<path transform="translate({at})" d="{pen.getCommands()}"/>'
        at += g.width
    return f'<g fill="{colour}" transform="translate({x:g} {y:g}) scale({scale:.5f} -{scale:.5f})">{out}</g>', at * scale


def button(name, text, sign, high, size, ground, ink, edge, wide=0, under=""):
    gap, side = high * .24, high * .4
    s = high * .5
    letters, long = words(text, 0, 0, size, ink)
    below, longer = words(under, 0, 0, size * .62, ink) if under else ("", 0)
    w = wide or round(side + s + gap + max(long, longer) + side + high * .06)
    side = (w - s - gap - max(long, longer)) / 2
    x, y = side + s + gap, high / 2 + size * .364 - (size * .42 if under else 0)
    letters = f'<g transform="translate({x:.1f} {y:.1f})">{letters}<g opacity=".72" transform="translate(0 {size * .98:.1f})">{below}</g></g>'
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{high}" viewBox="0 0 {w} {high}" role="img"><title>{xml.escape(text)}</title>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{high - 1}" rx="{high * .22:g}" fill="{ground}" stroke="{edge}"/>{sign(side, (high - s) / 2, s)}{letters}</svg>\n')


def drawn(path, colour):
    return lambda x, y, s: f'<path transform="translate({x:g} {y:g}) scale({s / 24:.4f})" d="{path}" fill="none" stroke="{colour}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'


def filled(path, colour):
    return lambda x, y, s: f'<path transform="translate({x:g} {y:g}) scale({s / 24:.4f})" d="{path}" fill="{colour}"/>'


def coin(id):
    text = open(os.path.join(OUT, f"coin-{id}.svg"), encoding="utf-8").read()
    size, inside = re.search(r'viewBox="0 0 (\d+) ', text)[1], text[text.index(">") + 1:text.rindex("</svg>")]
    return lambda x, y, s: f'<g transform="translate({x - 1:g} {y - 1:g}) scale({(s + 2) / int(size):.4f})">{inside}</g>'


def eksen(x, y, s):
    """Our own sign, on a dark ground."""
    text = logo.mark(id="get")
    a, b, w, h = map(float, re.search(r'viewBox="([^"]+)"', text)[1].split())
    k = (s + 4) / h
    return f'<g transform="translate({x + (s - w * k) / 2 - a * k:.2f} {y - 2 - b * k:.2f}) scale({k:.4f})">{text[text.index(">") + 1:text.rindex("</svg>")]}</g>'


def main():
    data = json.load(open(os.path.join(ROOT, "site", "support.json"), encoding="utf-8"))
    button("coffee", "Buy me a coffee", drawn(CUP, "#111"), 52, 19, "#FFDD00", "#111", "#E3C400")
    for id, name, under, ground, ink, edge, sign in (("windows", "Windows", "10, 11", "#0067C0", "#FFF", "#0A5AA3", "#FFF"), ("mac", "macOS", "11+", "#F5F5F7", "#1D1D1F", "#C7C7CC", "#1D1D1F"),
                                                     ("linux", "Linux", "x86-64, ARM64", "#23272E", "#FFF", "#4A525E", "#FCC624")):
        button("get-" + id, name, filled(LOGOS[id], sign), 56, 19, ground, ink, edge, 200, under)
    button("get-addon", "Add-on", eksen, 56, 19, "#14171A", "#FFF", "#4A525E", 200, "FreeCAD 26.3")
    for c in data["coins"]:
        button("button-" + c["id"], c["button"], coin(c["id"]), 36, 14, "#1B2026", "#F2F4F6", "#39414B", 148)
        f = os.path.join(OUT, f"qr-{c['id']}.svg")
        segno.make(c["address"], error="m", micro=False).save(f, border=3, xmldecl=False, svgns=True, omitsize=True, dark="#111", light="#fff")
        png = numpy.frombuffer(cairosvg.svg2png(url=f, output_width=640, output_height=640), numpy.uint8)
        back, *_ = cv2.QRCodeDetector().detectAndDecode(cv2.imdecode(png, 1))
        print("ok   " if back == c["address"] else "WRONG", c["name"], back)
        if back != c["address"]:
            os.remove(f)


if __name__ == "__main__":
    main()
