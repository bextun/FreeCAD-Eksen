"""The top line: menu, save, undo, open designs as tabs, search, theme, settings."""
import re

import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, QSize, Qt

from . import layouts, state, updates
from .commands import trigger
from .core import Later, guard, paints, tr
from .events import bus
from .theme import T, elide, text_width
from .widgets import Button, Hinted, TipCard, draw_icon, draw_keycap, draw_text, rounded

HEIGHT = 44


class DocTabs(Hinted, QtWidgets.QWidget):
    """One tab for each open window: model, drawing page, table."""

    def __init__(self, mdi, parent=None):
        super().__init__(parent)
        self.mdi, self.tabs, self.over, self.over_close = mdi, [], -1, False
        self.setMouseTracking(True)
        self.setFixedHeight(HEIGHT)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        self.refresh = Later(self._read, 0, self)
        mdi.subWindowActivated.connect(self.refresh)
        bus.title.connect(self.refresh)
        bus.document.connect(self.refresh)
        bus.theme.connect(self.update)

    def _read(self):
        active = self.mdi.currentSubWindow()
        old = {s for s, *_ in self.tabs}
        self.tabs = []
        for s in self.mdi.subWindowList():
            w = s.widget()
            if w is None or s.isHidden() and s is not active:
                continue
            if s not in old:
                w.windowTitleChanged.connect(self.refresh)
            kind = w.metaObject().className()
            title = re.sub(r"( : \d+)?(\[\*\]|\*)*$", "", w.windowTitle()).strip() or tr("Adsız")
            icon = "parca" if "View3D" in kind else "cizim" if "Page" in kind else "tablo" if "Sheet" in kind else "belge"
            if icon == "parca" and self._assembly(title):
                icon = "montaj"
            self.tabs.append((s, title, icon, s is active, w.isWindowModified()))
        self._place()
        self.update()

    @staticmethod
    def _assembly(label):
        for d in App.listDocuments().values():
            if d.Label == label:
                return any(o.TypeId == "Assembly::AssemblyObject" for o in d.RootObjects)
        return False

    def _place(self):
        """Widths: natural while there is room, then all shrink together."""
        want = [min(240, text_width(t, 13, 600 if a else 400) + 20 + 8 + 46) for _, t, _, a, _ in self.tabs]
        room = self.width() - 40
        if want and sum(want) + 4 * len(want) > room:
            f = max(64, room / len(want) - 4)
            want = [min(w, f) for w in want]
        x, self.rects = 0.0, []
        for w in want:
            self.rects.append(QRectF(x, 6, w, 38))
            x += w + 4
        self.plus_x = x

    def resizeEvent(self, _):
        self._place()

    def _hit(self, pos):
        for i, r in enumerate(self.rects):
            if r.contains(pos):
                return i, pos.x() > r.right() - 32
        if QRectF(self.plus_x, 6, 34, 34).contains(pos):
            return -2, False
        return -1, False

    def mouseMoveEvent(self, e):
        hit = self._hit(e.position())
        if hit != (self.over, self.over_close):
            self.over, self.over_close = hit
            self.tip = (tr("Yeni tasarım"), tr("Boş bir tasarım açar."), "Ctrl+N") if hit[0] == -2 else ("", "", "")
            TipCard.gone()
            self.update()

    def leaveEvent(self, _):
        self.over = -1
        self.update()

    @guard
    def mousePressEvent(self, e):
        i, close = self._hit(e.position())
        if i == -2:
            trigger("Std_New")
        elif i >= 0:
            sub = self.tabs[i][0]
            if e.button() == Qt.MouseButton.MiddleButton or (close and e.button() == Qt.MouseButton.LeftButton):
                sub.close()
                self.refresh()
            elif e.button() == Qt.MouseButton.LeftButton:
                self.mdi.setActiveSubWindow(sub)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        for i, ((_, title, icon, active, dirty), r) in enumerate(zip(self.tabs, self.rects)):
            over = i == self.over
            if active:
                path = QtGui.QPainterPath()
                path.moveTo(r.left() - 8, r.bottom() + 1)
                path.arcTo(QRectF(r.left() - 16, r.bottom() - 15, 16, 16), 270, 90)
                path.lineTo(r.left(), r.top() + 10)
                path.arcTo(QRectF(r.left(), r.top(), 20, 20), 180, -90)
                path.arcTo(QRectF(r.right() - 20, r.top(), 20, 20), 90, -90)
                path.lineTo(r.right(), r.bottom() - 7)
                path.arcTo(QRectF(r.right(), r.bottom() - 15, 16, 16), 180, 90)
                p.fillPath(path, T.bar)
            elif over:
                rounded(p, r.adjusted(0, 0, 0, -5), 9, T.soft("hov", .7))
            ink = T.tx if active or over else T.mu
            draw_icon(p, icon, r.left() + 13, r.center().y() - 11, 18 if icon != "belge" else 17, self, T.mu)
            room = r.width() - 40 - (30 if active or over or dirty else 10)
            draw_text(p, QRectF(r.left() + 39, r.top(), room + 4, r.height() - 3), elide(title, room, 13, 600 if active else 400), ink, 13, 600 if active else 400)
            if over or (active and not dirty):
                if over and self.over_close:
                    rounded(p, QRectF(r.right() - 32, r.center().y() - 13, 22, 22), 6, T.hov)
                draw_icon(p, "carpi", r.right() - 27, r.center().y() - 8, 12, self, T.tx if over else T.mu)
            elif dirty:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(T.mu)
                p.drawEllipse(QRectF(r.right() - 24, r.center().y() - 5, 6, 6))
        if self.over == -2:
            rounded(p, QRectF(self.plus_x + 1, 8, 30, 28), 8, T.hov)
        draw_icon(p, "arti", self.plus_x + 8, 14, 16, self, T.tx if self.over == -2 else T.mu)


class SearchBox(Hinted, QtWidgets.QAbstractButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("eksenSearch")
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setCursor(Qt.CursorShape.IBeamCursor)
        self.setAccessibleName(tr("Komut ya da parça ara"))

    def sizeHint(self):
        return QSize(260, 30)

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        rounded(p, self.rect(), 9, T.hov if self.underMouse() else T.fld, T.ln)
        draw_icon(p, "ara", 11, 7.5, 15, self, T.mu)
        room = self.width() - 34 - 34
        draw_text(p, QRectF(34, 0, room, self.height()), elide(tr("Komut ya da parça ara"), room), T.mu)
        draw_keycap(p, self.width() - 8, self.height() / 2, layouts.search_key(state.in_sketch() or layouts.gives_way("S", state.in_assembly())))


class SaveButton(Button):
    """Shows a dot while there is something to save."""

    @paints
    def paintEvent(self, e):
        super().paintEvent(e)
        g = Gui.ActiveDocument
        if g is not None and g.Modified:
            p = QtGui.QPainter(self)
            p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
            p.setPen(QtGui.QPen(T.bg, 2))
            p.setBrush(T.focus)
            p.drawEllipse(QRectF(self.width() - 14, 6, 9, 9))


class NewsButton(Button):
    """There only while a new version waits."""

    def __init__(self):
        super().__init__(icon="yenile", tip=tr("Yeni sürüm var"), body=tr("Ne geldiğini gör, tek tıkla geç."), name="eksenUpdate", clicked=lambda: trigger("y.update"))
        self.updates = updates.updates
        self.updates.changed.connect(Later(self.tell, 0, self))
        self.tell()

    def tell(self):
        self.setVisible(self.updates.state in ("new", "fetching", "ready"))

    @paints
    def paintEvent(self, e):
        super().paintEvent(e)
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        p.setPen(QtGui.QPen(T.bg, 2))
        p.setBrush(T.focus)
        p.drawEllipse(QRectF(self.width() - 14, 6, 9, 9))


class Header(QtWidgets.QWidget):
    menu_wanted = QtCore.Signal(object)
    search_wanted = QtCore.Signal(object)

    def __init__(self, mdi, parent=None):
        super().__init__(parent)
        self.setFixedHeight(HEIGHT)
        row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(8, 0, 8, 0)
        row.setSpacing(6)
        self.menu = Button(icon="menu", tip=tr("Menü"), body=tr("Dosya işleri ve FreeCAD'in bütün menüleri."), name="eksenMenu", clicked=lambda: self.menu_wanted.emit(self.menu))
        self.save = SaveButton(icon="kaydet", tip=tr("Kaydet"), key="Ctrl+S", name="eksenSave", clicked=lambda: trigger("Std_Save"))
        self.undo = Button(icon="geri", tip=tr("Geri al"), key="Ctrl+Z", name="eksenUndo", clicked=lambda: trigger("Std_Undo"))
        self.redo = Button(icon="ileri", tip=tr("Yinele"), key="Ctrl+Y", name="eksenRedo", clicked=lambda: trigger("Std_Redo"))
        self.tabs = DocTabs(mdi)
        self.search = SearchBox()
        self.search.setFixedSize(260, 30)
        self.search.clicked.connect(guard(lambda *_: self.search_wanted.emit(self.search)))
        self.theme = Button(icon="gunes" if T.dark else "ay", tip=tr("Açık ya da koyu tema"), name="eksenTheme", clicked=lambda: trigger("y.theme"))
        self.settings = Button(icon="ayar", tip=tr("Ayarlar"), body=tr("Tema, fare, ızgara ve kısayollar."), name="eksenSettings", clicked=lambda: trigger("y.settings"))
        for w in (self.menu, self.save, self.undo, self.redo):
            row.addWidget(w)
        row.addSpacing(12)
        row.addWidget(self.tabs, 1)
        row.addSpacing(8)
        self.news = NewsButton()
        for w in (self.search, self.news, self.theme, self.settings):
            row.addWidget(w)
        self._state = Later(self._undo_state, 40, self)
        for s in (bus.title, bus.document, bus.recomputed, bus.structure, bus.editing):
            s.connect(self._state)
        bus.theme.connect(self._theme)
        bus.keys.connect(self.search.update)
        self._undo_state()

    def _undo_state(self):
        d = App.ActiveDocument
        self.undo.setEnabled(bool(d and d.UndoCount))
        self.redo.setEnabled(bool(d and d.RedoCount))
        self.save.setEnabled(d is not None)
        self.save.update()

    def _theme(self):
        self.theme.set_icon("gunes" if T.dark else "ay")
        self.update()

    def resizeEvent(self, _):
        self.search.setFixedWidth(260 if self.width() > 1180 else 200 if self.width() > 980 else 40)

    @paints
    def paintEvent(self, _):
        QtGui.QPainter(self).fillRect(self.rect(), T.bg)
