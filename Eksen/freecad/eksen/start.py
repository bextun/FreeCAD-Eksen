"""What one sees while no design is open: three ways to begin and the last files with their pictures."""
import os
import zipfile

from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from . import layouts
from .commands import trigger
from .core import Later, complain, keys, paints, soon, tr
from .events import bus
from .theme import T, elide
from .widgets import draw_icon, draw_text, rounded

WAYS = (("y.sketch", "eskiz", "Yeni tasarım", "Bir düzlem seç ve çizmeye başla."), ("Std_Open", "klasor", "Dosya aç", "FreeCAD tasarımı aç."),
        ("Std_Import", "step", "İçe al", "STEP, STL, DXF, SVG …"))
TILE_W, TILE_H, GAP = 208, 160, 16


class Start(QtWidgets.QWidget):
    def __init__(self, stage, mdi):
        super().__init__(stage)
        self.setObjectName("eksenStart")
        self.mdi, self.files, self.pictures, self.over, self.spots = mdi, [], {}, None, []
        self.setMouseTracking(True)
        self.check = Later(self._check, 0, self)
        for s in (bus.document, bus.view):
            s.connect(self.check)
        mdi.subWindowActivated.connect(self.check)
        bus.theme.connect(self.update)
        bus.keys.connect(self.update)
        self.load = Later(self._load, 30, self)
        self.hide()
        self.check()

    def _check(self):
        empty = not self.mdi.subWindowList()
        if empty and self.isHidden():
            from .sheets import recent_files
            self.files = recent_files()[:8]
            self.place()
            self.show()
            self.raise_()
            self.load()
        elif not empty and not self.isHidden():
            self.hide()

    def _load(self):
        """One picture for each turn of the event loop, so that the window is there at once."""
        for f in self.files:
            key = (f, os.path.getmtime(f) if os.path.exists(f) else 0)
            if key not in self.pictures:
                self.pictures[key] = self._picture(f)
                self.update()
                self.load()
                return

    @staticmethod
    def _picture(f):
        try:
            if f.lower().endswith(".fcstd"):
                with zipfile.ZipFile(f) as z:
                    if "thumbnails/Thumbnail.png" in z.namelist() and z.getinfo("thumbnails/Thumbnail.png").file_size < 8_000_000:
                        im = QtGui.QImage.fromData(z.read("thumbnails/Thumbnail.png"))
                        return None if im.isNull() else im
        except (OSError, zipfile.BadZipFile, KeyError, RuntimeError):
            return None
        except Exception:
            complain("picture of a file")
        return None

    def place(self):
        self.setGeometry(self.parentWidget().rect())
        w, h = self.width(), self.height()
        cols = max(2, min(4, (w - 48 + GAP) // (TILE_W + GAP)))
        wide = cols * (TILE_W + GAP) - GAP
        left = (w - wide) // 2
        rows = min(-(-len(self.files) // cols), max(1, (h - 270) // (TILE_H + GAP)))
        total = 86 + 112 + 56 + (rows * (TILE_H + GAP) if rows else 112)
        top = max(24, (h - total) // 2)
        self.left, self.top, self.wide, self.below = left, top, wide, top + 86 + 112
        self.spots = []
        n = len(WAYS)
        ww = (wide - (n - 1) * GAP) / n
        for i, (id, *_rest) in enumerate(WAYS):
            self.spots.append((QRectF(left + i * (ww + GAP), top + 86, ww, 96), "way", i))
        for i in range(min(len(self.files), rows * cols)):
            self.spots.append((QRectF(left + (i % cols) * (TILE_W + GAP), self.below + 44 + (i // cols) * (TILE_H + GAP), TILE_W, TILE_H), "file", i))
        if not self.files:
            self.spots.append((QRectF(left, self.below + 44, wide, 96), "sample", 0))

    # ---- mouse
    def _at(self, pos):
        return next((s for s in self.spots if s[0].contains(pos)), None)

    def mouseMoveEvent(self, e):
        s = self._at(e.position())
        if s is not self.over:
            self.over = s
            self.setCursor(Qt.CursorShape.PointingHandCursor if s else Qt.CursorShape.ArrowCursor)
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    def mouseReleaseEvent(self, e):
        s = self._at(e.position())
        if s is None or e.button() != Qt.MouseButton.LeftButton:
            return
        if s[1] == "way":
            soon(lambda: trigger(WAYS[s[2]][0]))
        elif s[1] == "sample":
            from .welcome import open_sample
            soon(open_sample)
        else:
            from .sheets import open_file
            soon(lambda: open_file(self.files[s[2]]))

    # ---- painting
    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        g = QtGui.QRadialGradient(self.width() / 2, self.height() * .4, max(self.width(), self.height()) * .7)
        g.setColorAt(0, T.vp0)
        g.setColorAt(1, T.vp1)
        p.fillRect(self.rect(), g)
        p.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform)
        draw_text(p, QRectF(self.left, self.top, self.wide, 40), tr("Ne tasarlıyoruz?"), T.tx, 28, 700)
        draw_text(p, QRectF(self.left, self.top + 42, self.wide, 22), tr("Çiz, uzat, köşeleri yuvarla. Aradığını bulamazsan {} tuşuna bas.").format(keys(layouts.search_key())), T.mu, 14)
        draw_text(p, QRectF(self.left, self.below + 8, self.wide, 24), tr("Son kullanılan dosyalar"), T.tx, 14, 600)
        for s in self.spots:
            r, kind, i = s
            hot = s is self.over
            rounded(p, r, 12, T.hov if hot else T.bar, T.ln)
            if kind == "way":
                _, icon, name, text = WAYS[i]
                draw_icon(p, icon, r.x() + 18, r.y() + 28, 40, self, T.mu)
                draw_text(p, QRectF(r.x() + 72, r.y() + 24, r.width() - 84, 24), tr(name), T.tx, 15, 600)
                draw_text(p, QRectF(r.x() + 72, r.y() + 48, r.width() - 84, 22), elide(tr(text), r.width() - 84, 12), T.mu, 12)
            elif kind == "sample":
                draw_icon(p, "parca", r.x() + 18, r.y() + 28, 40, self)
                draw_text(p, QRectF(r.x() + 72, r.y() + 24, r.width() - 84, 24), tr("Örnek parçayı aç"), T.tx, 15, 600)
                draw_text(p, QRectF(r.x() + 72, r.y() + 48, r.width() - 84, 22), elide(tr("Açtığın ve kaydettiğin dosyalar burada resimleriyle sıralanır."), r.width() - 84, 12), T.mu, 12)
            else:
                self._tile(p, r, self.files[i])

    def _tile(self, p, r, f):
        im = self.pictures.get((f, os.path.getmtime(f) if os.path.exists(f) else 0))
        box = QRectF(r.x() + 8, r.y() + 8, r.width() - 16, r.height() - 54)
        rounded(p, box, 8, T.vp1)
        if im is not None:
            k = min(box.width() / im.width(), box.height() / im.height())
            w, h = im.width() * k, im.height() * k
            p.drawImage(QRectF(box.center().x() - w / 2, box.center().y() - h / 2, w, h), im)
        else:
            draw_icon(p, "parca", box.center().x() - 24, box.center().y() - 24, 48, self)
        info = QtCore.QFileInfo(f)
        draw_text(p, QRectF(r.x() + 12, r.bottom() - 42, r.width() - 24, 20), elide(info.completeBaseName(), r.width() - 24, 13, 600), T.tx, 13, 600)
        when = QtCore.QLocale().toString(info.lastModified().date(), "d MMMM yyyy")
        draw_text(p, QRectF(r.x() + 12, r.bottom() - 24, r.width() - 24, 18), when, T.mu, 11)
