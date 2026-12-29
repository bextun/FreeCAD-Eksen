"""The first minute: how it looks, which program one comes from, what one makes. Three clicks, or none at all: everything has a good beginning."""
import math

import FreeCAD as App
from PySide6 import QtGui, QtSvg, QtWidgets
from PySide6.QtCore import QPointF, QRectF, QSize, Qt

from . import guest, measures, purpose, theme
from .core import Later, guard, keys, paints, params, path, pref, set_pref, soon, tr
from .credit import Credit
from .events import bus
from .mice import draw_mouse
from .pages import Bare, Choice, Frame, Page, Programs, Purposes, Row, printer_combo, stuff_combo
from .presets import DARK, LIGHT, SEMANTIC
from .theme import T, text_width
from .widgets import Button, Label, Paragraph, draw_icon, draw_keycap, draw_text, rounded


# ---------------------------------------------------------------- small pictures
def cube(p, x, y, s, tones, line=None):
    """A cube seen from the corner: tones for top, left and right."""
    k, h = s * .866, s * .5
    p.setPen(QtGui.QPen(QtGui.QColor(line), 1) if line else Qt.PenStyle.NoPen)
    for c, pts in zip(tones, (((0, -s), (k, -h), (0, 0), (-k, -h)), ((-k, -h), (0, 0), (0, s), (-k, h)), ((k, -h), (0, 0), (0, s), (k, h)))):
        p.setBrush(QtGui.QColor(c))
        p.drawPolygon([QPointF(x + a, y + b) for a, b in pts])


def window(p, r, dark):
    """The program in small."""
    c, k = (DARK if dark else LIGHT), SEMANTIC[dark]
    p.save()
    p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    shape = QtGui.QPainterPath()
    shape.addRoundedRect(r, 8, 8)
    p.setClipPath(shape, Qt.ClipOperation.IntersectClip)
    p.fillRect(r, QtGui.QColor(c["vp0"]))
    p.fillRect(QRectF(r.x(), r.y(), r.width(), 34), QtGui.QColor(c["bar"]))
    p.fillRect(QRectF(r.x(), r.y() + 34, r.width() * .22, r.height()), QtGui.QColor(c["bar"]))
    p.fillRect(QRectF(r.x(), r.bottom() - 12, r.width(), 12), QtGui.QColor(c["bar"]))
    p.setPen(QtGui.QPen(QtGui.QColor(c["ln"]), 1))
    p.drawLine(QPointF(r.x(), r.y() + 34), QPointF(r.right(), r.y() + 34))
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(4):
        p.setBrush(QtGui.QColor(c["tx"] if i == 1 else c["ln"]))
        p.drawRoundedRect(QRectF(r.x() + 10 + i * 24, r.y() + 7, 17, 3), 1.5, 1.5)
    for i, tone in enumerate(("ref", "add", "add", "cut", "mod", "mod", "n", "ref")):
        p.setBrush(QtGui.QColor(k[tone][1]))
        p.drawRoundedRect(QRectF(r.x() + 10 + i * 17, r.y() + 17, 11, 11), 3, 3)
    for i, w in enumerate((.72, .5, .6, .42)):
        p.setBrush(QtGui.QColor(c["ln"]))
        p.drawRoundedRect(QRectF(r.x() + 8 + (4 if i else 0), r.y() + 44 + i * 10, r.width() * .16 * w * 1.3, 3), 1.5, 1.5)
    for i, tone in enumerate(("ref", "add", "mod", "ref", "add", "cut")):
        p.setBrush(QtGui.QColor(k[tone][1]))
        p.drawEllipse(QPointF(r.x() + 14 + i * 12, r.bottom() - 6), 2.4, 2.4)
    cube(p, r.x() + r.width() * .61, r.y() + r.height() * .59, r.height() * .215, k["n"], "#30363C" if dark else "#4A5665")
    p.restore()


def both(p, r):
    """Half light, half dark, as the computer has it."""
    window(p, r, False)
    half = QtGui.QPainterPath()
    half.addPolygon(QtGui.QPolygonF([QPointF(r.right(), r.y()), QPointF(r.right(), r.bottom()), QPointF(r.x(), r.bottom())]))
    p.save()
    p.setClipPath(half)
    window(p, r, True)
    p.restore()


class Tile(QtWidgets.QWidget):
    """One thing worth knowing, with a picture that shows it."""

    def __init__(self, title, text, draw):
        super().__init__()
        self.draw = draw
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(18, 204, 18, 16)
        box.setSpacing(4)
        box.addWidget(Label(title, "tx", 14.5, 600))
        box.addWidget(Paragraph(text, 12.5))
        box.addStretch(1)
        self.setFixedHeight(300)
        self.setMinimumWidth(120)
        self.setAccessibleName(f"{title}. {text}")

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        rounded(p, self.rect(), 14, T.soft("fld", .55), T.ln)
        self.draw(p, QRectF(14, 27, self.width() - 28, 150), self)


def draw_search(p, r, w):
    from . import commands, layouts
    rounded(p, QRectF(r.x() + 10, r.y() + 16, r.width() - 20, 118), 12, T.pan, T.ln)
    draw_icon(p, "ara", r.x() + 24, r.y() + 30, 16, w, T.mu)
    draw_text(p, QRectF(r.x() + 48, r.y() + 24, 120, 28), tr("yuv"), T.tx, 14, 500)
    x = r.x() + 49 + text_width(tr("yuv"), 14, 500)
    p.fillRect(QRectF(x + 1, r.y() + 30, 1.5, 16), T.focus)
    draw_keycap(p, r.right() - 22, r.y() + 38, layouts.search_key())
    for i, id in enumerate(("PartDesign_Fillet", "Sketcher_CreateFillet")):
        c, y = commands.get(id), r.y() + 58 + i * 34
        if i == 0:
            rounded(p, QRectF(r.x() + 16, y, r.width() - 32, 32), 8, T.sel)
        draw_icon(p, c.icon, r.x() + 24, y + 5, 22, w)
        draw_text(p, QRectF(r.x() + 54, y, r.width() - 110, 32), c.name, T.tx if i == 0 else T.mu, 13, 500)
        if c.key:
            draw_keycap(p, r.right() - 26, y + 16, c.key)


def draw_ring(p, r, w):
    c = QPointF(r.center().x() - 8, r.center().y() + 1)
    p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    ring = QtGui.QPainterPath()
    ring.addEllipse(c, 70, 70)
    hole = QtGui.QPainterPath()
    hole.addEllipse(c, 27, 27)
    p.setPen(QtGui.QPen(T.ln, 1))
    p.setBrush(T.pan)
    p.drawPath(ring.subtracted(hole))
    wedge = QtGui.QPainterPath()
    wedge.moveTo(c)
    wedge.arcTo(QRectF(c.x() - 70, c.y() - 70, 140, 140), -22.5, 45)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(T.sel)
    p.drawPath(wedge.subtracted(hole))
    for i, name in enumerate(("uzat", "yuvarla", "eskiz", "olc", "kabuk", "tasi", "delik", "pah")):
        a = i * math.pi / 4
        draw_icon(p, name, c.x() + 48.5 * math.cos(a) - 11, c.y() - 48.5 * math.sin(a) - 11, 22, w)
    draw_mouse(p, c.x() + 92, c.y() + 14, 44, "R")


def draw_pull(p, r, w):
    k, x, y, s = SEMANTIC[T.dark], r.center().x() - 34, r.center().y() + 28, 40
    q, h = s * .866, s * .5
    p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    cube(p, x, y, s, k["n"])
    top = [QPointF(x, y - s), QPointF(x + q, y - h), QPointF(x, y), QPointF(x - q, y - h)]
    up = 34
    high = [t - QPointF(0, up) for t in top]
    blue = [QtGui.QColor(c) for c in k["add"]]
    p.setPen(Qt.PenStyle.NoPen)
    p.setOpacity(.72)
    for c, pts in ((blue[1], (top[3], top[2], high[2], high[3])), (blue[2], (top[1], top[2], high[2], high[1])), (blue[0], high)):
        p.setBrush(c)
        p.drawPolygon(list(pts))
    p.setOpacity(1)
    p.setPen(QtGui.QPen(T.tx, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    tip = y - h - up - 26
    p.drawLine(QPointF(x, y - h - up), QPointF(x, tip + 4))
    p.setBrush(T.tx)
    p.setPen(Qt.PenStyle.NoPen)
    p.drawPolygon([QPointF(x, tip - 6), QPointF(x + 6, tip + 6), QPointF(x - 6, tip + 6)])
    box = QRectF(x + 52, y - h - up - 20, 92, 34)
    rounded(p, box, 9, T.pan, T.focus, 1.5)
    draw_text(p, QRectF(box.x() + 12, box.y(), 40, 34), measures.length(measures.rounded(20), 1, unit=False), T.tx, 15, 600)
    draw_text(p, QRectF(box.x(), box.y(), box.width() - 12, 34), measures.now().name, T.mu, 12, 500, Qt.AlignmentFlag.AlignRight)


class Mark(QtWidgets.QWidget):
    """The cube of the program."""

    def __init__(self, size=40):
        super().__init__()
        self.setFixedSize(size, size)
        self.drawing = {d: QtSvg.QSvgRenderer(path("brand", f), self) for d, f in ((True, "mark.svg"), (False, "mark-light.svg"))}
        for r in self.drawing.values():
            r.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)

    @paints
    def paintEvent(self, _):
        self.drawing[T.dark].render(QtGui.QPainter(self), QRectF(self.rect()))


class Dots(QtWidgets.QWidget):
    def __init__(self, n):
        super().__init__()
        self.n, self.at = n, 0
        self.setFixedSize(n * 18 + 16, 12)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        x = 0
        for i in range(self.n):
            w = 24 if i == self.at else 8
            rounded(p, QRectF(x, 2, w, 8), 4, T.tx if i == self.at else T.soft("mu", .35))
            x += w + 8


# ---------------------------------------------------------------- the page
class Welcome(Page):
    SIZE = QSize(1010, 636)

    def __init__(self, host):
        super().__init__(host, "eksenWelcome")
        self.makers, self.made, self.at = (self._look, self._habit, self._work, self._ready), {}, 0
        self.stack = QtWidgets.QStackedWidget()
        self.back = Button(tr("Geri"), None, "plain", 38, radius=10, clicked=lambda: self.go(self.at - 1), name="welcomeBack")
        self.next = Button(tr("Devam"), None, "primary", 38, radius=10, weight=600, clicked=lambda: self.go(self.at + 1), name="welcomeNext")
        self.skip = Button(tr("Bunları atla"), None, "ghost", 34, px=12.5, radius=9, clicked=self.shut, name="welcomeSkip")
        self.empty = Button(tr("Boş başla"), None, "plain", 38, radius=10, clicked=self.shut, name="welcomeEmpty")
        self.sample = Button(tr("Örnek parçayı aç"), None, "primary", 38, radius=10, weight=600, clicked=self._sample, name="welcomeSample")
        self.dots = Dots(len(self.makers))
        foot = QtWidgets.QHBoxLayout()
        foot.setContentsMargins(20, 0, 28, 0)
        foot.setSpacing(10)
        foot.addWidget(self.skip)
        foot.addStretch(1)
        foot.addWidget(self.dots)
        foot.addStretch(1)
        for w in (self.back, self.next, self.empty, self.sample):
            w.setMinimumWidth(96)
            foot.addWidget(w)
        box = QtWidgets.QVBoxLayout(self.sheet)
        box.setContentsMargins(0, 26, 0, 20)
        box.setSpacing(14)
        box.addWidget(self.stack, 1)
        box.addLayout(foot)
        self.go(0)

    def go(self, i):
        if not 0 <= i < len(self.makers):
            return
        self.at = i
        if self.makers[i] == self._ready and i in self.made:       # it speaks of the mouse, and that may be another one now
            old = self.made.pop(i)
            self.stack.removeWidget(old)
            old.deleteLater()
        if i not in self.made:
            self.made[i] = self.makers[i]()
            self.stack.addWidget(self.made[i])
        self.stack.setCurrentWidget(self.made[i])
        self.dots.at = i
        self.dots.update()
        last = i == len(self.makers) - 1
        self.back.setVisible(i > 0)
        self.next.setVisible(not last)
        self.skip.setVisible(not last)
        self.empty.setVisible(last)
        self.sample.setVisible(last)
        self.setFocus()

    def _page(self, title, text, mark=False):
        w = QtWidgets.QWidget()
        box = QtWidgets.QVBoxLayout(w)
        box.setContentsMargins(34, 0, 34, 0)
        box.setSpacing(6)
        if mark:
            row = QtWidgets.QHBoxLayout()
            row.addWidget(Mark(46))
            row.addStretch(1)
            row.addWidget(Credit())
            box.addLayout(row)
            box.addSpacing(4)
        box.addWidget(Label(title, "tx", 25, 700))
        box.addWidget(Paragraph(text, 14))
        box.addSpacing(16)
        return w, box

    def _look(self):
        from .settings import choose_language, combo, languages
        text = tr("Üç kısa seçimle sana göre kuralım. Hepsi sonradan Ayarlar'da da duruyor.")
        if guest.here:
            text += "\n" + tr("Kendi FreeCAD'in yerinde duruyor: sol üstteki ≡ menüsünden tek tıkla dönersin, ayarların da aynen geri gelir.")
        w, box = self._page(tr("FreeCAD Eksen'e hoş geldin"), text, mark=True)
        line = QtWidgets.QHBoxLayout()
        line.setSpacing(12)
        self.looks = {}
        for id, name, draw in (("dark", tr("Koyu"), lambda p, r: window(p, r, True)), ("light", tr("Açık"), lambda p, r: window(p, r, False)), ("system", tr("Bilgisayarım gibi"), both)):
            c = self.looks[id] = Choice(name, "", draw=draw, height=256, objectname="look_" + id)
            c.setChecked(id == theme.choice())
            c.clicked.connect(guard(lambda *_, id=id: theme.choose(id)))
            line.addWidget(c)
        box.addLayout(line)
        box.addSpacing(14)
        unit = combo([(n, tr(t)) for n, t in measures.COMMON], App.Units.getSchema(), measures.choose, "welcomeUnit")
        row = Row(tr("Dil"), None)

        def pick(name):
            choose_language(name, quiet=True)
            self.again.setVisible(params("General").GetString("Language", "") != before)
        before = params("General").GetString("Language", "")
        lang = combo(languages(), before, pick, "welcomeLanguage")
        lang.setFixedWidth(210)
        self.again = Button(tr("Yeniden başlat"), "yenile", "plain", 32, 14, px=12, radius=8, clicked=self._again, name="welcomeRestart")
        self.again.hide()
        row.layout().addWidget(self.again)
        row.layout().addWidget(lang)
        box.addWidget(Frame([row, Row(tr("Ölçü birimi"), unit, tr("Kutulara her zaman başka birimle de yazabilirsin."), wide=210)]))
        box.addStretch(1)
        return w

    def _habit(self):
        w, box = self._page(tr("Hangi programa alışıksın?"), tr("Fare, tekerlek ve kısayollar birlikte değişir. Sağdaki küpte hemen deneyebilirsin."))
        box.addWidget(Programs(room=8))
        box.addStretch(1)
        return w

    def _work(self):
        w, box = self._page(tr("Ne yapıyorsun?"), tr("İlgili sekmeler ve araçlar öne gelir; hiçbiri kaybolmaz."))
        self.cards = Purposes(5, 208)
        box.addWidget(self.cards)
        box.addSpacing(16)
        printer = Row(tr("Yazıcı"), printer_combo(), tr("Tablası yerde görünür; tasarım büyük gelirse kırmızı olur."), wide=250)
        stuff = Row(tr("Malzeme"), stuff_combo(), tr("Bir gövde seçince altta ağırlığı da yazar."), wide=250)
        self.more = Frame([printer, stuff])
        box.addWidget(self.more)
        box.addStretch(1)

        def show():
            printer.setVisible(purpose.current().id in ("print", "all"))
            self.more.update()
        bus.purpose.connect(Later(show, 0, printer))
        show()
        return w

    def _ready(self):
        w, box = self._page(tr("Hazırsın"), tr("Aklında üç şey kalsın; gerisini ekranda görürsün."))
        from . import layouts
        line = QtWidgets.QHBoxLayout()
        line.setSpacing(12)
        for x in (Tile(tr("Aradığını yaz"), tr("{} tuşuna bas, adını yazmaya başla: her komut bir satır uzakta.").format(keys(layouts.search_key())), draw_search),
                  Tile(tr("Sağ tuşu basılı tut"), tr("En çok gerekenler imlecin çevresinde açılır; istediğine doğru kaydırıp bırak."), draw_ring) if layouts.mouse()["R"] == "ring" else
                  Tile(tr("Sağ tıkla"), tr("En çok gerekenler imlecin çevresinde açılır; istediğine tıkla."), draw_ring),
                  Tile(tr("Oku çek ya da sayıyı yaz"), tr("Ölçü modelin yanında durur. 3/4 in ya da 2*12+3 de yazabilirsin."), draw_pull)):
            line.addWidget(x, 1)
        box.addLayout(line)
        box.addSpacing(14)
        box.addWidget(Frame([Row(tr("Yeni sürüm çıkınca haber ver"), Bare(pref("UpdateCheck", True), lambda on: set_pref("UpdateCheck", on), name="welcomeUpdates"),
                                 tr("Günde bir kez GitHub'a sorar. Senden ya da tasarımlarından hiçbir şey göndermez."))]))
        box.addStretch(1)
        return w

    def _again(self):
        from .updates import restart
        restart()

    def _sample(self):
        self.shut()
        soon(open_sample, 30)

    def _theme(self):
        super()._theme()
        for id, c in getattr(self, "looks", {}).items():
            c.setChecked(id == theme.choice())

    def gone(self):
        set_pref("Welcomed", True)
        _open.clear()

    def open(self):
        _open[:] = [self]
        super().open()

    def mousePressEvent(self, e):
        pass        # a stray click beside it must not take the page away

    def keyPressEvent(self, e):
        k = e.key()
        if k in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self._sample() if self.at == len(self.makers) - 1 else self.go(self.at + 1)
        elif k == Qt.Key.Key_Right:
            self.go(self.at + 1)
        elif k == Qt.Key.Key_Left:
            self.go(self.at - 1)
        else:
            super().keyPressEvent(e)


_open = []


def show():
    from .shell import shell
    if not _open:
        Welcome(shell.box).open()


def first():
    """Once, when the program starts for the first time."""
    if not pref("Welcomed", False):
        show()


def open_sample():
    from . import sample
    from .camera import camera
    from .shell import shell
    sample.build(tr=tr)
    camera.follow()
    camera.home(0)
    shell.say(tr("Aşağıdaki adımlardan birine çift tıkla ve ölçüsünü değiştir."), "ipucu", ms=9000)
