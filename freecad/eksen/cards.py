"""The task card: whatever FreeCAD opens in its task panel appears here, beside the model.
Frequent steps get a short panel of ours (panels.py) that drives FreeCAD's fields; everything else shows FreeCAD's own panel in the same card."""
import gc
import time
from contextlib import contextmanager
from functools import partial

import FreeCADGui as Gui
import shiboken6
from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import QEvent, QObject, QRect, Qt, SIGNAL, Signal

from . import objects, state, words
from .core import Later, complain, guard, paints, params, pref, set_pref, soon, tr
from .events import bus
from .theme import T
from .widgets import Button, Card, Label, Paragraph, draw_icon

TOP, WIDTH, SIDE = 112, 292, 16
Box = QtWidgets.QDialogButtonBox


class Dialog:
    """The dialog that is open in FreeCAD's task panel.

    Ask only for fields known by name, never for all of them. In FreeCAD's panels written in Python the parts without a name have no
    Python side of their own; asking for them makes one, which outlives the panel. When Qt later puts a new field in the same place
    in memory, Python takes it for the old one: the next panel fails to open, or FreeCAD crashes (tests/test_often.py)."""

    def __init__(self, page, box, obj, command, creating):
        self.page, self.box, self._obj, self.command, self.creating = page, box, obj, command, creating
        self.root = page.findChild(QtWidgets.QScrollArea).widget()

    @property
    def obj(self):
        """What it is about; None if that is gone, for instance after an undo."""
        try:
            return self._obj if self._obj is not None and self._obj.Name else None
        except ReferenceError:
            return None

    def find(self, name, nth=0):
        """One of FreeCAD's fields by its name."""
        found = self.root.findChildren(QtWidgets.QWidget, name)
        return found[nth] if len(found) > nth else None

    def groups(self):
        return [w for w in self.root.children() if isinstance(w, QtWidgets.QWidget) and w.inherits("QSint::ActionGroup")]

    def there(self):
        """False when FreeCAD has just closed it and we have not looked yet."""
        return shiboken6.isValid(self.box) and shiboken6.isValid(self.root)

    def button(self, accept):
        """OK (or its like) or Cancel (or Close)."""
        roles = (Box.ButtonRole.AcceptRole, Box.ButtonRole.YesRole) if accept else (Box.ButtonRole.RejectRole, Box.ButtonRole.NoRole)
        for b in self.box.buttons():
            if self.box.buttonRole(b) in roles:
                return b
        return None

    def placed(self):
        """Is this one of FreeCAD's panels for planes, axes, points and coordinate systems?"""
        return self.find("listOfModes") is not None

    def others(self):
        a, r = self.button(True), self.button(False)
        return [b for b in self.box.buttons() if b is not a and b is not r and b.text() and self.box.buttonRole(b) != Box.ButtonRole.HelpRole]


def sweep():
    """Lets go of the Python sides of parts that are gone. As long as somebody holds on to one, it stands in Python's book; when Qt puts a new part
    in the same place in memory, Python would hand out the dead one for it. The book has 1000 to 2000 entries: about 1 ms."""
    for x in shiboken6.getAllValidWrappers():       # they are not all valid
        if not shiboken6.isValid(x):
            shiboken6.invalidate(x)


def tidy():
    """FreeCAD's Python panels are rings of objects that only Python's collector takes apart. Until it comes by, their dead parts can be handed
    out for new ones, also by FreeCAD's own code. So it comes at once. What has long been there is left out, which makes it a matter of 1 to 2 ms."""
    t = time.perf_counter()
    gc.collect()
    if time.perf_counter() - t > .012:
        gc.freeze()


class Host(QObject):
    """Notices when a dialog comes or goes."""
    opened, closed = Signal(object), Signal()

    def __init__(self):
        super().__init__()
        params("General").SetBool("ShowTaskWatcher", False)     # the lists of commands that FreeCAD shows while nothing is open
        self.dock, self.view = None, None
        self.current, self.key, self.last, self.known = None, None, (None, 0.0), set()
        self.parts = {}         # of the dialog that is open, by their place in memory
        self.busy = False       # FreeCAD is in the middle of opening something
        self.check = Later(self._check, 0, self)

    def attach(self, mw):
        """FreeCAD makes its task panel after us; as soon as it is there we take it over."""
        dock = mw.findChild(QtWidgets.QDockWidget, "Tasks") if self.dock is None else None
        if dock is None or dock.widget() is None:
            return
        self.dock, self.view = dock, dock.widget()
        QObject.connect(self.view, SIGNAL("taskUpdate()"), self.check)
        self.view.currentChanged.connect(self.check)
        bus.document.connect(self.check)
        bus.editing.connect(self.check)
        self.check()

    def note_command(self, command):
        """The command that is starting now: a dialog that opens next belongs to it."""
        sweep()
        d = state.doc()
        self.last, self.known = (command, time.monotonic()), {o.Name for o in d.Objects} if d else set()

    @contextmanager
    def opening(self):
        """While a sketch opens, FreeCAD turns the camera, and events go on meanwhile; what is open it says only at the end. We look then."""
        self.busy = True
        try:
            yield
        finally:
            self.busy = False
            self.check()

    @guard
    def _gone(self, part):
        """Qt says so while it takes the part apart. For Python it is still alive then, and would be given out for a new one in the same place
        until somebody sweeps; FreeCAD may open the next panel before that."""
        w = self.parts.pop(part, None)
        if w is not None:
            shiboken6.invalidate(w)
        QtCore.QCoreApplication.postEvent(self, QEvent(QEvent.Type.User), Qt.EventPriority.HighEventPriority.value)     # its neighbours go next
        if part == self.key:
            self.key = None
            self.check()

    @guard
    def customEvent(self, e):
        """All of the panel is gone, and nothing else has had its turn yet."""
        sweep()

    @staticmethod
    def _buttons(page):
        """OK and Cancel of the whole dialog. They stand beside the scrolled part; boxes inside it belong to something smaller,
        such as the entry of a point in the panel for drilling."""
        area = page.findChild(QtWidgets.QScrollArea)
        return next((b for b in page.findChildren(Box) if area is None or not area.isAncestorOf(b)), None)

    def _check(self):
        if self.view is None or self.busy:
            return
        sweep()
        page, box = self.view.currentWidget(), None
        if page is not None and Gui.ActiveDocument is not None and Gui.Control.activeDialog():
            box = self._buttons(page)
        key = shiboken6.getCppPointer(box)[0] if box is not None else None
        before, obj = self.current, state.open_object()
        same = key is not None and key == self.key
        if same and (before is None or before.obj is not None or obj is None):
            return
        if before is not None:
            self.current = None
            self.closed.emit()
            tidy()
        self.key = key
        if box is None:
            return
        if same:        # opened by FreeCAD itself, which tells only now what it is about
            command, fresh = before.command, before.command is not None
        else:
            command, when = self.last
            fresh = time.monotonic() - when < 8
        self.last = (None, 0.0)
        self.current = Dialog(page, box, obj, command if fresh else None, fresh and obj is not None and obj.Name not in self.known)
        for w in (box, box.parentWidget(), *self.current.groups()):
            part = shiboken6.getCppPointer(w)[0]
            if part not in self.parts:
                self.parts[part] = w
                QObject.connect(w, SIGNAL("destroyed()"), partial(self._gone, part))
        self.opened.emit(self.current)


class Native(QtWidgets.QWidget):
    """The place inside the card where FreeCAD's own panel sits."""

    def __init__(self):
        super().__init__()
        self.box = QtWidgets.QVBoxLayout(self)
        self.box.setContentsMargins(9, 0, 5, 0)
        self.bare = QtWidgets.QWidget()      # instead of its title bar

    def take(self, dock):
        if dock.parentWidget() is not self:
            dock.setParent(self)
            dock.setTitleBarWidget(self.bare)
            dock.setProperty("eksenKeep", True)
            self.box.addWidget(dock)
        dock.show()


class TaskCard(Card):
    def __init__(self, stage):
        super().__init__(stage, 12, movable=True)
        self.setObjectName("eksenTask")
        self.host = Host()
        self.dialog, self.panel, self.icon, self.folded = None, None, "parca", not pref("CardOpen", True)
        self.title, self.sub = Label("", "tx", 15, 600), Label("", "mu", 13)
        self.close_ = Button(icon="carpi", height=28, icon_size=14, tip=tr("Vazgeç"), key="Esc", clicked=self.reject, name="cardClose")
        head = QtWidgets.QHBoxLayout()
        head.setContentsMargins(46, 0, 8, 0)
        head.setSpacing(7)
        head.addWidget(self.title)
        head.addWidget(self.sub, 1)
        head.addWidget(self.close_)
        self.body = QtWidgets.QScrollArea()
        self.body.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.body.setWidgetResizable(True)
        self.body.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.body.setStyleSheet("QScrollArea{background:transparent;border:0}")
        self.body.viewport().setAutoFillBackground(False)
        self.more = _More(tr("Diğer seçenekler"), clicked=self.toggle_more)
        self.native = Native()
        self.note = Paragraph("", 12, "bad")
        self.note.setContentsMargins(15, 0, 15, 4)
        self.foot = QtWidgets.QWidget()
        row = self.row = QtWidgets.QHBoxLayout(self.foot)
        row.setContentsMargins(15, 6, 15, 15)
        row.setSpacing(8)
        self.no = Button(tr("Vazgeç"), None, "plain", 34, radius=9, clicked=self.reject, name="cardCancel")
        self.ok = Button(tr("Tamam"), None, "primary", 34, radius=9, weight=600, clicked=self.accept, name="cardOk")
        for b, s in ((self.no, 10), (self.ok, 14)):
            b.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
            row.addWidget(b, s)
        self.extra = []
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 10, 0, 0)
        box.setSpacing(0)
        box.addLayout(head)
        box.addSpacing(8)
        for w in (self.body, self.more, self.native, self.note, self.foot):
            box.addWidget(w)
        self.open_more = False
        self.fit = Later(self._fit, 0, self)
        self.host.opened.connect(guard(self._opened))
        self.host.closed.connect(guard(self._closed))
        self._judge = Later(self.judge, 30, self)
        bus.recomputed.connect(self._judge)
        bus.theme.connect(self._theme)

    def attach(self, mw):
        """Takes FreeCAD's task panel into the card; again if something has put it back into the window or hidden it."""
        self.host.attach(mw)
        dock = self.host.dock
        if dock is not None and (dock.parentWidget() is not self.native or dock.isHidden()):
            self.native.take(dock)

    # ---- coming and going
    def _opened(self, d):
        from . import panels
        self.dialog, self.moved = d, False
        self.note.hide()
        words.put(d)
        if (blue := d.find("noBaseGeometry")) is not None:      # FreeCAD writes it in pure blue, which nobody can read on black
            blue.setStyleSheet("")
        try:
            self.panel = panels.make(d, self)
        except Exception:
            complain("panel")
            self.panel = None
        c, o = d.command, d.obj
        whole = state.is_a(o, "Assembly::AssemblyObject")       # there the command says more than the object
        self.icon = self.panel.icon if self.panel is not None and self.panel.icon else objects.icon(o) if o is not None and not (whole and c is not None) else c.icon if c is not None else "ayar"
        self.title.setText(self.panel.title if self.panel and self.panel.title else o is not None and objects.kind(o) or (c.name if c is not None else o.Label if o is not None else self._native_title(d)))
        self.sub.setText("" if o is None or d.creating or objects.label(o) == self.title.text() else objects.label(o))
        self.open_more = False
        if self.panel is not None:
            self.body.setWidget(self.panel)
            self.panel.show()
        groups = d.groups()
        if groups:
            self._hide_header(groups[0])
        d.box.parentWidget().hide()
        self._footer(d)
        d.root.installEventFilter(self)
        self.show_native(self.panel is None)
        self.more.setVisible(self.panel is not None and self.panel.more)
        self._fit()
        self.setVisible(not (self.folded and self.panel is not None and self.panel.main))
        self.lift()
        bus.task.emit()
        if self.panel is not None:
            self.panel.ready()
        self.judge()

    def _closed(self):
        self._let_keys_go()
        self.dialog = None
        p, self.panel = self.panel, None
        if p is not None:
            p.gone()
            self.body.takeWidget()
            p.deleteLater()
        self.hide()
        bus.task.emit()

    @staticmethod
    def _native_title(d):
        direct = Qt.FindChildOption.FindDirectChildrenOnly
        for g in d.groups():
            for f in g.findChildren(QtWidgets.QFrame, options=direct):
                for b in f.findChildren(QtWidgets.QAbstractButton, options=direct):
                    if b.property("class") == "header" and b.text():
                        return b.text()
        return tr("İşlem")

    @staticmethod
    def _hide_header(group):
        """The card has a title already."""
        for f in group.findChildren(QtWidgets.QFrame, options=Qt.FindChildOption.FindDirectChildrenOnly):
            if f.property("class") == "header":
                f.hide()

    def _footer(self, d):
        for b in self.extra:
            self.row.removeWidget(b)
            b.deleteLater()
        self.extra = []
        a, r = d.button(True), d.button(False)
        for n in d.others():
            b = Button(n.text().replace("&", ""), None, "ghost", 34, radius=9, clicked=n.click)
            self.row.insertWidget(0, b)
            self.extra.append(b)
        shown = self.panel is None or self.panel.footer
        sketch = d.obj is not None and state.is_sketch(d.obj)
        self.ok.setText(tr("Eskizi bitir") if sketch else tr("Tamam"))
        self.ok.setVisible(a is not None or sketch)
        self.no.setVisible(r is not None and not sketch)
        self.no.setText(tr("Vazgeç") if a is not None else tr("Kapat"))
        self.close_.set_tip(self.no.text(), "", "Esc")
        self.close_.setVisible(shown and (r is not None or a is not None))
        self.foot.setVisible(shown and (a is not None or r is not None or bool(self.extra)))

    # ---- buttons
    def accept(self):
        d = self.dialog
        if d is None or not d.there():
            return
        if state.is_sketch(d.obj):
            from . import flows
            flows.finish()
            return
        if d.button(True) is None and state.leave_assembly():       # its own card has only "Close"
            return
        if self.panel is not None:
            self.panel.flush()
            if text := self.panel.missing():
                from .shell import shell
                shell.say(text, "uyari")
                return
        b = d.button(True) or d.button(False)
        if b is not None and b.isEnabled():
            p, w = self.panel, self._let_keys_go()
            b.click()
            if p is not None:
                if not Gui.Control.activeDialog():
                    p.ended(True)
                soon(p.accepted)

            def after():
                if w is not None and self.dialog is d and d.there() and shiboken6.isValid(w) and w.isVisible():     # FreeCAD did not take it: go on typing
                    w.setFocus()
                self.judge()
            QtCore.QTimer.singleShot(60, guard(after))

    def _let_keys_go(self):
        from .shell import shell
        return shell.hands.keyboard(self, shell.value)

    def reject(self):
        d = self.dialog
        if d is None or not d.there():
            return
        if state.is_sketch(d.obj):      # a sketch has nothing to give up; its lines are there already
            self.accept()
            return
        if d.button(True) is None and state.leave_assembly():       # its own card has only "Close"
            return
        self._let_keys_go()
        if d.placed():
            self._give_up(d)
            return
        b, p = d.button(False) or d.button(True), self.panel
        if b is not None and b.isEnabled():
            b.click()
            if p is not None:
                p.ended(False)

    @staticmethod
    def _give_up(d):
        """What Cancel does in the panels for planes, axes and points, in an order that is safe.
        FreeCAD 26.3 crashes in its own Cancel there when the last thing done before was an undo (TaskView::reject uses a dialog that is gone)."""
        doc = d.obj.Document if d.obj is not None else state.doc()
        doc.abortTransaction()      # first: leaving the edit mode would commit it
        Gui.getDocument(doc.Name).resetEdit()
        if Gui.Control.activeDialog():
            Gui.Control.closeDialog()
        doc.recompute()

    def toggle_more(self):
        self.open_more = not self.open_more
        self.show_native(self.open_more)
        self._fit()

    def show_native(self, on):
        """Either our short panel or all of FreeCAD's fields, never both at once."""
        self.native.setVisible(on)
        self.body.setVisible(self.panel is not None and not on)
        self.more.set_open(on)

    def toggle_card(self):
        """The button with the dots in the value box: with or without this card."""
        self.folded = not self.folded
        set_pref("CardOpen", not self.folded)
        self.setVisible(not self.folded and self.dialog is not None)
        if self.isVisible():
            self._fit()
            self.lift()

    def judge(self):
        """Says in the card when the step cannot be made like this."""
        d = self.dialog
        text = ""
        if d is not None and d.obj is not None:
            try:
                if not state.is_sketch(d.obj) and "Invalid" in d.obj.State:
                    text = self.panel.trouble(d.obj.getStatusString()) if self.panel is not None else d.obj.getStatusString()
            except (ReferenceError, RuntimeError):
                text = ""
        if text != self.note.text() or self.note.isHidden() == bool(text):
            self.note.setText(text)
            self.note.setVisible(bool(text))
            self._fit()

    # ---- size and place
    def eventFilter(self, w, e):
        if e.type() == QEvent.Type.LayoutRequest and self.dialog is not None and not self.native.isHidden():
            self.fit()
        return False

    def _fit(self):
        d = self.dialog
        if d is None or not shiboken6.isValid(d.root) or not shiboken6.isValid(d.box):      # it is just being taken away
            return
        stage = self.parentWidget().rect()
        native = not self.native.isHidden()
        width = WIDTH
        if native:
            width = max(WIDTH, min(470, d.root.minimumSizeHint().width() + 34))
        top = self.y() if self.moved else TOP
        room = stage.height() - top - 14 - 46
        room -= 34 if not self.more.isHidden() else 0
        room -= self.foot.sizeHint().height() if not self.foot.isHidden() else 0
        if not self.note.isHidden():
            self.note.setFixedHeight(self.note.heightForWidth(width))
            room -= self.note.height()
        own = 0
        if self.panel is not None and not self.body.isHidden():
            self.panel.setFixedWidth(width)
            self.panel.layout().activate()
            own = self.panel.sizeHint().height()
        need = 0
        if native:
            d.root.layout().activate()
            need = d.root.sizeHint().height() + sum(w.sizeHint().height() for w in self._contextual()) + 8
        own, need = min(own, max(80, room)), min(need, max(80, room))
        self.body.setFixedHeight(own)
        self.native.setFixedHeight(need)
        self.layout().activate()
        self.resize(width, self.layout().sizeHint().height())
        if native:      # some panels are wider than they say, above all beside a scroll bar
            page = d.page.findChild(QtWidgets.QScrollArea)
            page.widget().layout().activate()
            more = page.widget().minimumSizeHint().width() - page.viewport().width()
            if 0 < more < 200:
                self.resize(width + more, self.height())
        self.place()

    def _contextual(self):
        page = self.dialog.page
        if state.is_a(self.dialog.obj, "Assembly::AssemblyObject"):     # FreeCAD's messages of the solver: only when something is wrong
            for w in page.children():
                if isinstance(w, QtWidgets.QWidget) and not isinstance(w, QtWidgets.QScrollArea) and w is not self.dialog.box.parentWidget():
                    text = " ".join(x.text() for x in w.findChildren(QtWidgets.QLabel))
                    if text:
                        w.setVisible(any(k in text for k in ("#conflicting", "#redundant", "#malformed")))
        return [w for w in page.children() if isinstance(w, QtWidgets.QWidget) and not w.isHidden() and not isinstance(w, QtWidgets.QScrollArea) and w is not self.dialog.box.parentWidget()]

    def place(self):
        r = self.parentWidget().rect()
        if self.moved:
            self.move(max(6, min(self.x(), r.width() - self.width() - 6)), max(6, min(self.y(), r.height() - self.height() - 6)))
        else:
            self.move(r.width() - self.width() - SIDE, max(6, min(TOP, r.height() - self.height() - 14)))

    def zone(self):
        """The room the card takes, for things that want to stay clear of it."""
        return self.geometry() if self.isVisible() else QRect()

    def _theme(self):
        self.note.tone()
        for part in self.findChildren(QtWidgets.QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly):
            for w in [part] + part.findChildren(QtWidgets.QWidget) if part is not self.native else ():
                if hasattr(w, "tone"):
                    w.tone()
                w.update()
        self.update()

    @paints
    def paintEvent(self, e):
        super().paintEvent(e)
        from PySide6 import QtGui
        p = QtGui.QPainter(self)
        draw_icon(p, self.icon, 15, 12, 24, self, T.tx)


class _More(Button):
    """"Diğer seçenekler": opens FreeCAD's own panel below ours."""

    def __init__(self, text, clicked):
        super().__init__(text, "sag", "ghost", 30, 13, clicked=clicked, weight=400, name="cardMore")
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)

    def set_open(self, on):
        self.set_icon("sol" if on else "sag")
        self.setText(tr("Kısa görünüm") if on else tr("Diğer seçenekler"))

    @paints
    def paintEvent(self, _):
        from PySide6 import QtGui

        from .widgets import draw_text
        p = QtGui.QPainter(self)
        ink = T.tx if self.underMouse() else T.mu
        draw_icon(p, self.icon_name, 15, 8, 13, self, ink)
        draw_text(p, self.rect().adjusted(34, 0, 0, 0), self.text(), ink, 13)
