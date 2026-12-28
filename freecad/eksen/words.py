"""Turkish for FreeCAD's own panels.

FreeCAD's language files leave about two thousand texts in English. Ours (translations/Eksen_tr.qm, made by tools/language.py)
fills them in the way any add-on may. A handful are written into FreeCAD's code and reach no language file: labels are
replaced on the finished panel; lists are only drawn in Turkish and keep their words, because FreeCAD reads some of them back."""
import json

import FreeCADGui as Gui
from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import QEvent

from .core import guard, path, turkish
from .events import bus


class Words(QtCore.QTranslator):
    """The file that is asked first is the one installed last, and every workbench brings its own when it is loaded;
    so ours goes back on top then, once for each."""

    def __init__(self, mw):
        super().__init__(mw)
        self.seen = set()
        if turkish():
            with open(path("translations", "Eksen_tr.qm"), "rb") as f:      # not by its name: Windows would keep the file, see theme.py
                self.data = f.read()
            if self.load(self.data):
                self.top("")
                bus.workbench.connect(guard(self.top))

    def top(self, workbench):
        if workbench not in self.seen:
            self.seen.add(workbench)
            QtCore.QCoreApplication.removeTranslator(self)
            QtCore.QCoreApplication.installTranslator(self)


_raw = None


def raw():
    """{name of a field: {FreeCAD's word: ours}}"""
    global _raw
    if _raw is None:
        _raw = {}
        if turkish():
            with open(path("translations", "raw_tr.json"), encoding="utf-8") as f:
                _raw = json.load(f)
    return _raw


class _Entries(QtWidgets.QStyledItemDelegate):
    def __init__(self, words):
        super().__init__(Gui.getMainWindow())
        self.words = words

    def displayText(self, value, locale):
        return self.words.get(value) or super().displayText(value, locale)


class _Closed(QtCore.QObject):
    """Draws closed lists with the Turkish of their entry. One for all of them, and it stays: with one per list, which went away together
    with FreeCAD's panel, FreeCAD crashed now and then."""

    def eventFilter(self, box, e):
        if e.type() != QEvent.Type.Paint or (t := raw().get(box.objectName(), {}).get(box.currentText())) is None:
            return False
        o = QtWidgets.QStyleOptionComboBox()
        o.initFrom(box)
        o.editable, o.frame, o.currentText = False, box.hasFrame(), t
        o.currentIcon, o.iconSize = box.itemIcon(box.currentIndex()), box.iconSize()
        o.subControls = QtWidgets.QStyle.SubControl.SC_All
        p = QtWidgets.QStylePainter(box)
        try:
            p.drawComplexControl(QtWidgets.QStyle.ComplexControl.CC_ComboBox, o)
            p.drawControl(QtWidgets.QStyle.ControlElement.CE_ComboBoxLabel, o)
        finally:
            p.end()
        return True


_closed, _entries = None, {}


@guard
def put(dialog):
    """Turkish for the few words that FreeCAD's code writes into its fields itself. The fields are asked for by name, see cards.Dialog."""
    global _closed
    if _closed is None:
        _closed = _Closed(Gui.getMainWindow())
    for name, words in raw().items():
        w = dialog.find(name)
        if isinstance(w, QtWidgets.QAbstractButton):
            if (t := words.get(w.text())) is not None:
                w.setText(t)
        elif isinstance(w, QtWidgets.QComboBox) and not w.isEditable():
            if name not in _entries:
                _entries[name] = _Entries(words)
            w.setItemDelegate(_entries[name])
            w.installEventFilter(_closed)
            w.update()
