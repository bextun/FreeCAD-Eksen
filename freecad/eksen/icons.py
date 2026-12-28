"""Our icons: drawn once from data/icons.json in the colours of the theme, then kept."""
import json
import re

from PySide6 import QtCore, QtGui, QtSvg

from .core import path
from .theme import SEMANTIC, T

with open(path("data", "icons.json"), encoding="utf-8") as f:
    _data = json.load(f)
TOOLS, LINES = _data["tools"], _data["lines"]
_cache = {}
_slot = re.compile(r"\{(\w+?)(\d?)\}")
_HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'


def has(name):
    return name in TOOLS or name in LINES


def svg(name, color=None, dark=None):
    dark = T.dark if dark is None else dark
    if name in TOOLS:
        c = SEMANTIC[dark]
        return _HEAD + _slot.sub(lambda m: c[m[1]][int(m[2] or 0)], TOOLS[name]) + "</svg>"
    q = QtGui.QColor(color or T.tx)
    return (f'{_HEAD}<path d="{LINES.get(name) or LINES["soru"]}" fill="none" stroke="{q.name()}" stroke-opacity="{q.alphaF():.3f}" '
            f'stroke-width="{2.6 if name == "uc_nokta" else 1.7}" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def pix(name, size, dpr=1.0, color=None):
    """A pixmap of the icon. `color` counts only for line icons."""
    key = (name, size, dpr, T.dark, QtGui.QColor(color).rgba() if color is not None else 0)
    p = _cache.get(key)
    if p is None:
        n, drawing = max(1, round(size * dpr)), QtSvg.QSvgRenderer(svg(name, color).encode())
        p = QtGui.QPixmap(n, n)
        p.fill(QtCore.Qt.GlobalColor.transparent)
        painter = QtGui.QPainter(p)
        drawing.render(painter)
        painter.end()
        p.setDevicePixelRatio(dpr)
        _cache[key] = p
    return p


def icon(name, color=None, sizes=(16, 20, 32)):
    """The same as a QIcon, for menus and FreeCAD's own widgets."""
    q = QtGui.QIcon()
    for s in sizes:
        for d in (1.0, 2.0):
            q.addPixmap(pix(name, s, d, color))
    return q
