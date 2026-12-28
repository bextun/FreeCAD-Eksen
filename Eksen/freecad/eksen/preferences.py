"""FreeCAD's own settings window in our look, and a guard: its OK must not take our style away."""
import FreeCADGui as Gui
import shiboken6
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from .commands import icons
from .core import Later, complain, guard, paints, params, path, soon
from .theme import T, elide
from .widgets import draw_icon, draw_text, rounded

NAME = "Gui__Dialog__DlgPreferences"
# What belongs to us in FreeCAD's settings; its window would write an empty name for a style it does not know.
OURS = {"MainWindow": ("StyleSheet", "Theme", "ThemeStyleParametersFile", "QtStyle", "OverlayActiveStyleSheet")}
# Subjects have line drawings, workbenches those of their tools.
ICONS = {"General": "ayar", "Display": "ekran", "Workbenches": "satirlar", "Import-Export": "disari", "Python": "klavye", "Addon Manager": "arti", "Measure": "olc", "Start": "ev",
         "Material": "malzeme", "Part/Part Design": "govde", "Sketcher": "eskiz", "TechDraw": "cizim", "CAM": "uretim", "Spreadsheet": "tablo", "Assembly": "montaj", "BIM": "katman",
         "Draft": "kalem", "FEM": "izgara", "Mesh": "stl", "OpenSCAD": "belge", "Robot": "dizi", "Points": "nokta_dizi"}
GROUP, PAGE = Qt.ItemDataRole.UserRole + 1, Qt.ItemDataRole.UserRole + 2


class Subjects(QtWidgets.QWidget):
    """The list at the left. FreeCAD's own stays behind it and does the work: we only choose in it."""
    HEAD, LINE = 36, 31

    def __init__(self, tree, *above):
        super().__init__()
        self.above = above      # Python gives up the shell of a part as soon as nobody holds that of its window any more
        self.tree, self.lines, self.over, self.unfolded = tree, [], None, None
        self.setMouseTracking(True)
        self.setObjectName("eksenSubjects")
        self.again = Later(self._fill, 0, self)
        m = tree.model()
        for s in (m.rowsInserted, m.rowsRemoved, m.modelReset, m.dataChanged):
            s.connect(self.again)
        tree.selectionModel().currentChanged.connect(guard(self._chosen))
        self._chosen()

    def _chosen(self, *_):
        i = self.tree.currentIndex()
        self.unfolded = (i.parent() if i.parent().isValid() else i).row() if i.isValid() else 0
        self._fill()

    def _fill(self):
        if not shiboken6.isValid(self.tree):
            return
        m, y, self.lines = self.tree.model(), 6, []
        for g in range(m.rowCount()):
            head = m.index(g, 0)
            n = m.rowCount(head)
            self.lines.append((y, self.HEAD, QtCore.QPersistentModelIndex(head), True, n > 1))
            y += self.HEAD
            if g == self.unfolded and n > 1:
                for i in range(n):
                    self.lines.append((y, self.LINE, QtCore.QPersistentModelIndex(m.index(i, 0, head)), False, False))
                    y += self.LINE
                y += 6
        self.setFixedHeight(y + 6)
        self.update()

    def _at(self, y):
        return next((x for x in self.lines if x[0] <= y < x[0] + x[1]), None)

    def mouseMoveEvent(self, e):
        o = self._at(e.position().y())
        if o is not self.over:
            self.over = o
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    def mousePressEvent(self, e):
        x = self._at(e.position().y())
        if x is None or not x[2].isValid():
            return
        i = QtCore.QModelIndex(x[2])
        m = self.tree.model()
        if x[3] and i.row() == self.unfolded and x[4]:       # a second click on the heading folds it again
            self.unfolded = None if self.unfolded == i.row() and self.over is x and self._folds(i) else i.row()
            return self._fill()
        self.tree.setCurrentIndex(m.index(0, 0, i) if x[3] and m.rowCount(i) else i)

    def _folds(self, head):
        return self.tree.currentIndex().parent() != head

    @paints
    def paintEvent(self, _):
        if not shiboken6.isValid(self.tree):       # the window is closing
            return
        p = QtGui.QPainter(self)
        now = self.tree.currentIndex()
        w = self.width()
        for x in self.lines:
            y, h, i, head, more = x
            if not i.isValid():
                continue
            i = QtCore.QModelIndex(i)
            on = i == now or head and not more and now.parent() == i
            r = QRectF(8, y + 1, w - 16, h - 2)
            if on or x is self.over:
                rounded(p, r, 9, T.sel if on else T.hov)
            text = str(i.data() or "")
            if head:
                name, here = ICONS.get(str(i.data(GROUP)), None), now.parent() == i
                if name and icons.has(name):
                    draw_icon(p, name, 18, y + (h - 18) / 2, 18, self, T.tx if here else T.mu)
                else:
                    own = i.data(Qt.ItemDataRole.DecorationRole)
                    if isinstance(own, QtGui.QIcon):
                        own.paint(p, QtCore.QRect(18, y + (h - 18) // 2, 18, 18))
                draw_text(p, QRectF(46, y, w - 80, h), elide(text, w - 82, 13, 600 if here else 500), T.tx if here or on else T.mu, 13, 600 if here else 500)
                if more:
                    draw_icon(p, "asagi" if i.row() == self.unfolded else "sag", w - 34, y + (h - 12) / 2, 12, self, T.mu)
            else:
                draw_text(p, QRectF(46, y, w - 62, h), elide(text, w - 64, 13), T.tx if on else T.mu, 13, 500 if on else 400)


def dress(d):
    """Our list at the left, and nothing in it that would break our own look."""
    d.setProperty("eksen", True)
    kept = {(g, n): params(g).GetString(n, "") for g, names in OURS.items() for n in names}
    d.finished.connect(guard(lambda _: _give_back(kept)))
    side, tree = d.findChild(QtWidgets.QFrame, "sidebar"), d.findChild(QtWidgets.QTreeView, "groupsTreeView")
    room = side.layout() if side is not None else None
    if tree is not None and isinstance(room, QtWidgets.QBoxLayout):
        from .pages import Scroll
        box = Scroll(Subjects(tree, d, side), "eksenSubjectScroll")
        box.setMinimumWidth(tree.minimumWidth())
        room.insertWidget(room.indexOf(tree), box, 1)
        tree.hide()
        room.setContentsMargins(0, 8, 0, 12)
        b = d.findChild(QtWidgets.QPushButton, "buttonReset")
        if b is not None:
            b.setFlat(True)
    d.setStyleSheet("")      # FreeCAD darkens the side with a style of its own
    box = d.findChild(QtWidgets.QDialogButtonBox)
    for b in box.buttons() if box is not None else ():
        b.setIcon(QtGui.QIcon())
    styles = d.findChild(QtWidgets.QComboBox, "StyleSheets")
    if styles is not None:
        i = styles.findText("eksen", Qt.MatchFlag.MatchStartsWith)
        if i < 0:
            styles.addItem("eksen")
            i = styles.count() - 1
        styles.setItemData(i, path("style", "eksen.qss"))
        styles.setCurrentIndex(i)
    for name in ("themesLabel", "themesCombobox", "moreThemesLabel"):       # dark and light are chosen in our settings
        w = d.findChild(QtWidgets.QWidget, name)
        if w is not None:
            w.hide()


def _give_back(kept):
    for (g, n), v in kept.items():
        if params(g).GetString(n, "") != v:
            params(g).SetString(n, v)


def _look(*_):
    w = QtWidgets.QApplication.activeModalWidget()
    if w is not None and w.objectName() == NAME and not w.property("eksen"):
        try:
            dress(w)
        except Exception:
            complain("FreeCAD's settings window")


def show(text=""):
    """Opens FreeCAD's settings; with a text its own search looks for it."""
    def begin():
        _look()
        w = QtWidgets.QApplication.activeModalWidget()
        box = w.findChild(QtWidgets.QLineEdit, "searchBox") if w is not None and w.objectName() == NAME else None
        if box is not None and text:
            box.setFocus()
            box.setText(text)
    soon(begin)
    Gui.runCommand("Std_DlgPreferences")


def watch():
    """The window may also be opened from FreeCAD's menus or by its key."""
    QtGui.QGuiApplication.instance().focusWindowChanged.connect(guard(_look))
