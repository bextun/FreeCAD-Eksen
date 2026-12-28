"""The original logo of FreeCAD, as thanks and as a way to its page. It belongs to the FreeCAD project and comes from its logo kit:
never altered, at least 32 points high, with free space around it and none of our words beside it
(https://fpa.freecad.org/handbook/process/logo.html)."""
from PySide6 import QtCore, QtGui, QtSvg, QtWidgets
from PySide6.QtCore import QRectF, Qt

from .core import paints, path, tr
from .events import bus
from .theme import T

HIGH = 32
WIDE = HIGH * 1800 // 480


class Credit(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(WIDE, HIGH)
        self.setObjectName("eksenCredit")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tr("freecad.org sayfasını aç"))
        self.drawing = {d: QtSvg.QSvgRenderer(path("brand", "freecad", f), self) for d, f in ((True, "FreeCAD-wordmark-light.svg"), (False, "FreeCAD-wordmark.svg"))}
        bus.theme.connect(self.update)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton and self.rect().contains(e.position().toPoint()):
            QtGui.QDesktopServices.openUrl(QtCore.QUrl("https://www.freecad.org"))

    @paints
    def paintEvent(self, _):
        self.drawing[T.dark].render(QtGui.QPainter(self), QRectF(self.rect()))
