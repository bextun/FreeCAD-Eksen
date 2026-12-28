"""Our small windows: settings, variables, section, keys; and the menu behind the three lines."""
import FreeCAD as App
import FreeCADGui as Gui
from pivy import coin
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt

from . import commands, state, variables
from .commands import trigger
from .core import Later, guard, paints, params, pref, set_pref, soon, tr
from .events import bus
from .theme import T
from .widgets import (Button, Card, Combo, Label, Line, Menu, NumberField, Paragraph, Segment, Switch, TextField, draw_icon, draw_keycap,
                      draw_text, dress_menu, keycap_width, read_number)

V = App.Vector


class Sheet(Card):
    """A card with a title and a cross. One of each kind; the second call closes it again."""
    title, icon, width_ = "", "ayar", 380

    def __init__(self, stage):
        super().__init__(stage, 14, movable=True)
        self.setObjectName("eksen" + type(self).__name__)
        head = QtWidgets.QHBoxLayout()
        head.setContentsMargins(46, 0, 8, 0)
        head.addWidget(Label(tr(self.title), "tx", 15, 600), 1)
        head.addWidget(Button(icon="carpi", height=28, icon_size=14, tip=tr("Kapat"), key="Esc", clicked=self.shut, name="sheetClose"))
        self.inner = QtWidgets.QVBoxLayout()
        self.inner.setContentsMargins(16, 4, 16, 16)
        self.inner.setSpacing(10)
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 10, 0, 0)
        box.setSpacing(8)
        box.addLayout(head)
        box.addLayout(self.inner)
        self.fit = Later(self._fit, 0, self)
        bus.theme.connect(self._theme)
        self.build()

    def build(self):
        pass

    def row(self, label, w, wide=170):
        h = QtWidgets.QHBoxLayout()
        h.addWidget(Label(label, "mu", 13), 1)
        w.setFixedWidth(wide)
        w.setAccessibleName(label)
        h.addWidget(w)
        self.inner.addLayout(h)
        return w

    def head(self, text):
        self.inner.addSpacing(2)
        self.inner.addWidget(Label(text, "tx", 12, 600))

    def toggle(self):
        self.shut() if self.isVisible() else self.open()

    def open(self):
        self.moved = False
        self.refresh()
        self._fit()
        self.show()
        self.lift()

    def shut(self):
        self.hide()
        self.gone()

    def refresh(self):
        pass

    def gone(self):
        pass

    def _fit(self):
        self.layout().activate()
        w = self.width_
        self.resize(w, min(self.layout().totalHeightForWidth(w) if self.layout().hasHeightForWidth() else self.layout().sizeHint().height(), self.parentWidget().height() - 24))
        self.place()

    def place(self):
        r = self.parentWidget().rect()
        if self.moved:
            self.move(max(6, min(self.x(), r.width() - self.width() - 6)), max(6, min(self.y(), r.height() - self.height() - 6)))
        else:
            self.move(*self.spot(r))

    def spot(self, r):
        return r.width() - self.width() - 16, 12

    def _theme(self):
        for w in self.findChildren(QtWidgets.QWidget):
            if hasattr(w, "tone"):
                w.tone()
            w.update()
        self.update()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape:
            self.shut()
        else:
            super().keyPressEvent(e)

    @paints
    def paintEvent(self, e):
        super().paintEvent(e)
        draw_icon(QtGui.QPainter(self), self.icon, 16, 13, 22, self, T.tx)


# ---------------------------------------------------------------- settings
MICE = (("Fusion gibi", "Gui::RevitNavigationStyle", "Orta tuş kaydırır, Shift ile döndürür."), ("SolidWorks gibi", "Gui::SolidWorksNavigationStyle", "Orta tuş döndürür, Ctrl ile kaydırır."),
        ("Blender gibi", "Gui::BlenderNavigationStyle", "Orta tuş döndürür, Shift ile kaydırır."), ("FreeCAD (CAD)", "Gui::CADNavigationStyle", "Orta tuş kaydırır; orta ve sol tuş birlikte döndürür."),
        ("Dokunmatik yüzey", "Gui::TouchpadNavigationStyle", "Shift ile kaydırır, Alt ile döndürür."))


class Settings(Sheet):
    title, icon, width_ = "Ayarlar", "ayar", 400

    def build(self):
        self.head(tr("Görünüm"))
        self.dark = self.row(tr("Tema"), Segment([(True, tr("Koyu"), "ay"), (False, tr("Açık"), "gunes")], T.dark, name="setTheme"), 200)
        self.dark.changed.connect(guard(lambda v: v != T.dark and trigger("y.theme")))
        g = self.grid = Switch(tr("Yer ızgarası"), pref("Grid", True), name="setGrid")
        g.toggled.connect(guard(self._grid))
        b = Switch(tr("Modelin yanında ölçü kutusu"), pref("ValueBox", True), name="setBox")
        b.toggled.connect(guard(lambda on: set_pref("ValueBox", on)))
        for w in (g, b):
            self.inner.addWidget(w)
        self.inner.addWidget(Line())
        self.head(tr("Fare ve dokunmatik yüzey"))
        view = params("View")
        now = view.GetString("NavigationStyle", MICE[0][1])
        known = {self._class(n) for n in Gui.ActiveDocument.ActiveView.listNavigationTypes()} if state.view() is not None else None
        self.mice = [m for m in MICE if known is None or m[1] in known or m is MICE[0]]
        c = self.mouse = self.row(tr("Fare düzeni"), Combo(name="setMouse"), 200)
        c.addItems([tr(m[0]) for m in self.mice])
        c.setCurrentIndex(next((i for i, m in enumerate(self.mice) if m[1] == now), -1))
        self.about = Paragraph("", 12, "mu")
        self.inner.addWidget(self.about)
        c.activated.connect(guard(self._mouse))
        self._say()
        z = Switch(tr("Tekerlek yönünü çevir"), not view.GetBool("InvertZoom", True), name="setZoom")
        z.toggled.connect(guard(lambda on: view.SetBool("InvertZoom", not on)))
        t = Switch(tr("İki parmakla kaydır, sıkıştırarak yakınlaş"), pref("TouchPad", True), name="setPad")
        t.toggled.connect(guard(lambda on: set_pref("TouchPad", on)))
        for w in (z, t):
            self.inner.addWidget(w)
        ways = (("hover", tr("Üstüne gelince açılsın")), ("always", tr("Hep açık dursun")), ("click", tr("Tıklayınca açılsın")))
        q = self.ring_list = self.row(tr("Sağ tık menüsü"), Combo(name="setRing"), 200)
        q.addItems([w[1] for w in ways])
        q.setCurrentIndex([w[0] for w in ways].index(pref("RingList", "hover")))
        q.activated.connect(guard(lambda i: set_pref("RingList", ways[i][0])))
        self.inner.addWidget(Line())
        row = QtWidgets.QHBoxLayout()
        row.addWidget(Button(tr("Kısayollar"), "klavye", "plain", 34, 16, radius=9, clicked=lambda: (self.shut(), trigger("y.keys")), name="setKeys"))
        row.addWidget(Button(tr("FreeCAD'in bütün ayarları"), "ayar", "plain", 34, 16, radius=9, clicked=lambda: (self.shut(), soon(lambda: trigger("Std_DlgPreferences"))), name="setAll"), 1)
        self.inner.addLayout(row)

    @staticmethod
    def _class(name):
        return name if name.startswith("Gui::") else f"Gui::{name}"

    def _say(self):
        i = self.mouse.currentIndex()
        self.about.setText(tr(self.mice[i][2]) if i >= 0 else "")

    def _mouse(self, i):
        params("View").SetString("NavigationStyle", self.mice[i][1])
        self._say()

    def _grid(self, on):
        nav = self.parentWidget().findChild(QtWidgets.QWidget, "navGrid")
        if nav is not None and nav.isChecked() != on:
            nav.click()

    def refresh(self):
        self.dark.set_value(T.dark)
        self.grid.setChecked(pref("Grid", True))

    def _theme(self):
        super()._theme()
        self.dark.set_value(T.dark)


# ---------------------------------------------------------------- variables
KINDS = (("mm", "App::PropertyLength"), ("°", "App::PropertyAngle"), ("sayı", "App::PropertyFloat"))


class Variables(Sheet):
    title, icon, width_ = "Değişkenler", "degisken", 400

    def build(self):
        self.inner.addWidget(Paragraph(tr("Ölçülere ad ver, sonra herhangi bir kutuya adını yaz: genişlik / 2 gibi. Burada değiştirince bütün parça uyar."), 12))
        self.list = QtWidgets.QVBoxLayout()
        self.list.setSpacing(6)
        self.inner.addLayout(self.list)
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(6)
        self.name, self.value = TextField(hint=tr("Ad"), name="varName"), TextField(hint=tr("Değer"), name="varValue")
        self.kind = Combo(name="varKind")
        self.kind.addItems([tr(k[0]) for k in KINDS])
        self.kind.setFixedWidth(74)
        self.value.setFixedWidth(92)
        add = Button(icon="arti", kind="primary", height=32, icon_size=16, radius=9, tip=tr("Ekle"), key="Enter", clicked=self.add, name="varAdd")
        for w in (self.name, self.value, self.kind, add):
            row.addWidget(w)
        self.inner.addLayout(row)
        self.name.returnPressed.connect(self.value.setFocus)
        self.value.returnPressed.connect(guard(self.add))
        self.lines = []
        again = Later(self._again, 40, self)
        bus.structure.connect(again)
        bus.document.connect(again)

    def spot(self, r):
        return 12, 12

    def _again(self):
        if self.isVisible():
            self.refresh()
            self._fit()

    def open(self):
        if state.doc() is None:
            trigger("Std_New")
        super().open()
        self.name.setFocus()

    def refresh(self):
        for w in self.lines:
            self.list.removeWidget(w)
            w.hide()
            w.deleteLater()
        self.lines = []
        for name, (s, prop) in variables.names().items():
            v = getattr(s, prop)
            kind = {"App::PropertyLength": "mm", "App::PropertyDistance": "mm", "App::PropertyAngle": "°"}.get(s.getTypeIdOfProperty(prop), "")
            if not isinstance(getattr(v, "Value", v), (int, float)) or isinstance(v, bool):
                continue
            w = QtWidgets.QWidget()
            h = QtWidgets.QHBoxLayout(w)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(6)
            h.addWidget(Label(name, "tx", 13, 500), 1)
            f = NumberField(kind, float(getattr(v, "Value", v)), digits=3, name=f"var_{name}")
            f.setFixedWidth(150)
            for path, text in s.ExpressionEngine:
                if path.lstrip(".") == prop:
                    f.show_formula(variables.pretty(text))
            f.edited.connect(guard(lambda x, s=s, prop=prop: self._set(s, prop, x)))
            f.formula.connect(guard(lambda t, s=s, prop=prop, f=f: self._formula(s, prop, t, f)))
            f.rejected.connect(self.shut)
            h.addWidget(f)
            h.addWidget(Button(icon="cop", height=30, icon_size=15, tip=tr("Sil"), clicked=lambda s=s, prop=prop: self._remove(s, prop)))
            self.list.addWidget(w)
            w.show()
            self.lines.append(w)

    @staticmethod
    def _set(s, prop, x):
        d = s.Document
        d.openTransaction(tr("Değişken"))
        s.setExpression(prop, None)
        setattr(s, prop, x)
        d.recompute()
        d.commitTransaction()

    @staticmethod
    def _formula(s, prop, text, f):
        try:
            s.setExpression(prop, variables.expand(text))
            s.Document.recompute()
            f.show_formula(text)
        except Exception:
            f.bad = True
            f.update()

    def add(self):
        name, text = self.name.text().strip().replace(" ", "_"), self.value.text().strip()
        d = state.doc()
        from .shell import shell
        if not name.isidentifier() or name in variables.UNITS:
            shell.say(tr("Ad harfle başlamalı; boşluk, işaret ve birim adı olmaz."), "uyari")
            self.name.setFocus()
            return
        if name in variables.names(d):
            shell.say(tr("“{}” zaten var.").format(name), "uyari")
            return
        unit, kind = KINDS[self.kind.currentIndex()]
        number = read_number(text or "0", unit if unit != "sayı" else "")
        d.openTransaction(tr("Değişken"))
        s = (variables.sets(d) or [None])[0]
        if s is None:
            s = d.addObject("App::VarSet", "VarSet")
            s.Label = tr("Değişkenler")
        s.addProperty(kind, name, tr("Değişkenler"))
        if number is not None:
            setattr(s, name, number)
        else:
            try:
                s.setExpression(name, variables.expand(text))
            except Exception:
                shell.say(tr("Bunu anlayamadım: {}").format(text), "uyari")
        d.recompute()
        d.commitTransaction()
        self.name.clear()
        self.value.clear()
        self.refresh()
        self.fit()
        self.name.setFocus()

    def _remove(self, s, prop):
        users = [o.Label for o in s.InList for _, t in o.ExpressionEngine if f"{s.Name}.{prop}" in t]
        from .shell import shell
        if users:
            shell.say(tr("“{}” kullanılıyor: {}. Önce orada değiştir.").format(prop, ", ".join(users[:3])), "uyari", ms=6000)
            return
        s.Document.openTransaction(tr("Değişkeni sil"))
        s.removeProperty(prop)
        s.Document.commitTransaction()
        soon(self._again)


# ---------------------------------------------------------------- section
class Section(Sheet):
    title, icon, width_ = "Kesit", "kesit", 292
    NORMAL = {"x": V(1, 0, 0), "y": V(0, 1, 0), "z": V(0, 0, 1)}

    def build(self):
        self.axis = Segment([("x", tr("Yandan"), None), ("y", tr("Önden"), None), ("z", tr("Üstten"), None)], "y", name="cutAxis")
        self.inner.addWidget(self.axis)
        self.slide = QtWidgets.QSlider(Qt.Orientation.Horizontal)
        self.slide.setRange(0, 1000)
        self.slide.setAccessibleName(tr("Kesitin yeri"))
        self.inner.addWidget(self.slide)
        self.at = self.row(tr("Yer"), NumberField("mm", name="cutAt"), 148)
        self.turn = Switch(tr("Öbür yarıyı göster"), False, name="cutFlip")
        self.inner.addWidget(self.turn)
        self.inner.addWidget(Button(tr("Kesiti kaldır"), None, "plain", 34, radius=9, clicked=self.shut, name="cutOff"))
        self.plane, self.view, self.low, self.high = None, None, 0.0, 1.0
        self.axis.changed.connect(guard(lambda _: self._range(True)))
        self.slide.valueChanged.connect(guard(lambda n: self._move(self.low + (self.high - self.low) * n / 1000, True)))
        self.at.edited.connect(guard(lambda x: self._move(x)))
        self.at.rejected.connect(self.shut)
        self.turn.toggled.connect(guard(lambda _: self._move(self.at.value())))
        bus.document.connect(self._other)

    def _other(self):
        if self.isVisible() and state.view() is not self.view:
            self.shut()

    def spot(self, r):
        return 12, 12

    def open(self):
        self.view = state.view()
        if self.view is None:
            return
        p = state.Picked()
        if self.view.hasClippingPlane():
            self.view.toggleClippingPlane(0)
        self.view.toggleClippingPlane(1, False, True, App.Placement())
        a = coin.SoSearchAction()
        a.setType(coin.SoClipPlane.getClassTypeId())
        a.setInterest(coin.SoSearchAction.LAST)
        a.apply(self.view.getSceneGraph())
        self.plane = a.getPath().getTail() if a.getPath() is not None else None
        super().open()
        self._range(True)
        if len(p.flat_faces) == 1:
            n = state.shape_of(*p.flat_faces[0]).normalAt(0, 0)
            axis = max(self.NORMAL, key=lambda k: abs(n.dot(self.NORMAL[k])))
            self.axis.set_value(axis)
            self._range(False)
            self._move(state.shape_of(*p.flat_faces[0]).CenterOfMass.dot(self.NORMAL[axis]))

    def _range(self, middle):
        from .camera import camera
        b = camera.bounds(self.view)
        n = self.axis.value()
        self.low, self.high = (getattr(b, n.upper() + "Min"), getattr(b, n.upper() + "Max")) if b is not None else (-50.0, 50.0)
        if middle:
            self._move((self.low + self.high) / 2)

    def _move(self, x, from_slide=False):
        if self.plane is None:
            return
        n = self.NORMAL[self.axis.value()] * (1 if self.axis.value() == "y" else -1) * (-1 if self.turn.isChecked() else 1)
        c = self.NORMAL[self.axis.value()] * x
        self.plane.getField("plane").setValue(coin.SbPlane(coin.SbVec3f(n.x, n.y, n.z), n.dot(c)))
        if not from_slide:
            self.slide.blockSignals(True)
            self.slide.setValue(round((x - self.low) / max(self.high - self.low, 1e-6) * 1000))
            self.slide.blockSignals(False)
        self.at.set_value(x)

    def gone(self):
        v, self.plane = self.view, None
        try:
            if v is not None and v.hasClippingPlane():
                v.toggleClippingPlane(0)
        except (RuntimeError, ReferenceError):
            pass
        self.view = None


# ---------------------------------------------------------------- keys
class _KeyList(QtWidgets.QWidget):
    ROW = 27

    def __init__(self, groups):
        super().__init__()
        self.groups = groups
        rows = [sum(len(items) + 1.4 for _, items in col) for col in groups]
        self.setFixedHeight(round(max(rows) * self.ROW))

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        w = self.width() / len(self.groups)
        for i, col in enumerate(self.groups):
            y = 0
            for title, items in col:
                draw_text(p, QRectF(i * w, y, w - 20, self.ROW), title, T.tx, 12, 600)
                y += self.ROW
                for key, text in items:
                    draw_keycap(p, i * w + max(34, keycap_width(key)), y + self.ROW / 2, key)
                    draw_text(p, QRectF(i * w + max(34, keycap_width(key)) + 10, y, w - 60, self.ROW), text, T.mu, 13)
                    y += self.ROW
                y += self.ROW * .4


class Keys(Sheet):
    title, icon, width_ = "Kısayollar", "klavye", 760

    def build(self):
        def some(ids):
            return [(c.key, c.name) for c in map(commands.get, ids) if c is not None and c.key]
        solid = some(("y.sketch", "y.extrude", "PartDesign_Hole", "PartDesign_Fillet", "PartDesign_Chamfer", "y.move", "Std_Measure", "Std_SetAppearance", "y.visible"))
        draw = some(("y.line", "Sketcher_CreateRectangle", "Sketcher_CreateCircle", "Sketcher_Create3PointArc", "Sketcher_Dimension", "Sketcher_Trimming", "Sketcher_Offset", "Sketcher_Translate", "Sketcher_Projection", "Sketcher_ToggleConstruction"))
        view = some(("Std_ViewFitAll", "Std_ViewFront", "Std_ViewTop", "Std_ViewRight"))
        file = some(("Std_New", "Std_Open", "Std_Save", "Std_Undo", "Std_Redo", "Std_Delete"))
        mouse = [(tr("Sağ tuş"), tr("Halka menü")), (tr("Orta tuş"), tr("Kaydır")), ("Shift + orta", tr("Döndür")), (tr("Tekerlek"), tr("Yakınlaş"))]
        self.inner.addWidget(_KeyList([[(tr("Katı"), [("S", tr("Ara ve başlat"))] + solid), ], [(tr("Eskiz içinde"), draw)], [(tr("Görünüm"), view), (tr("Dosya"), file)], [(tr("Fare"), mouse), (tr("İşlem açıkken"), [("Enter", tr("Tamam")), ("Esc", tr("Vazgeç"))])]]))

    def spot(self, r):
        return (r.width() - self.width()) // 2, max(12, (r.height() - self.height()) // 2)


SHEETS = {"settings": Settings, "params": Variables, "section": Section, "keys": Keys}


# ---------------------------------------------------------------- the menu behind the three lines
def recent_files():
    p = App.ParamGet("User parameter:BaseApp/Preferences/RecentFiles")
    out = []
    for i in range(p.GetInt("RecentFiles", 8)):
        f = p.GetString(f"MRU{i}", "")
        if f and not f.lower().endswith((".py", ".fcmacro")) and QtCore.QFileInfo.exists(f):
            out.append(f)
    return out


def open_file(file):
    from .core import complain
    known = set(App.listDocuments())
    try:
        Gui.loadFile(file) if hasattr(Gui, "loadFile") else App.openDocument(file)
        d = App.ActiveDocument
        if d is not None and d.Name not in known and not d.FileName:    # an imported file gives its name to the design
            d.Label = QtCore.QFileInfo(file).completeBaseName()
            from .camera import camera
            soon(lambda: camera.home(0), 50)
    except Exception:
        complain("opening a file")
        from .shell import shell
        shell.say(tr("Bu dosya açılamadı."), "uyari")


DOCKS = (("Model", "Klasik ağaç ve özellikler", "satirlar"), ("Report view", "Rapor", "belge"), ("Python console", "Python konsolu", "klavye"), ("Selection view", "Seçim listesi", "cerceve"))


def dock(name, on=None):
    """One of FreeCAD's own windows, loose above ours."""
    mw = Gui.getMainWindow()
    d = mw.findChild(QtWidgets.QDockWidget, name)
    if d is None:
        return
    on = not d.isVisible() if on is None else on
    d.setProperty("eksenKeep", on)
    if on:
        d.setFloating(True)
        d.resize(max(d.width(), 360), max(d.height(), 520))
    d.setVisible(on)


def main_menu(button):
    m = Menu(button.window())
    m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    has = state.doc() is not None

    def add(*ids):
        for i in ids:
            c = commands.get(i) if i != "-" else None
            if c is None:
                m.addSeparator()
            else:
                m.add(c.name, c.icon, lambda i=i: trigger(i), c.key, enabled=has or i in ("Std_New", "Std_Open", "y.settings", "y.keys"))
    add("Std_New", "Std_Open")
    files = recent_files()
    if files:
        r = Menu(m, tr("Son dosyalar"))
        for f in files[:10]:
            r.add(QtCore.QFileInfo(f).completeBaseName(), "parca", lambda f=f: soon(lambda: open_file(f)))
        r.menuAction().setIcon(commands.icons.icon("saat", T.mu, (18,)))
        m.addMenu(r)
    add("Std_Save", "Std_SaveAs", "-", "Std_Import", "Std_Export", "Std_Print", "-", "y.settings", "y.keys", "-")
    w = Menu(m, tr("Klasik pencereler"))
    for name, text, icon in DOCKS:
        d = Gui.getMainWindow().findChild(QtWidgets.QDockWidget, name)
        if d is not None:
            w.add(tr(text), icon, lambda n=name: dock(n), checked=d.isVisible())
    w.menuAction().setIcon(commands.icons.icon("panel", T.mu, (18,)))
    m.addMenu(w)
    f = Menu(m, tr("FreeCAD menüleri"))
    for a in Gui.getMainWindow().menuBar().actions():
        if a.menu() is not None and a.isVisible() and a.text():
            dress_menu(a.menu())
            f.addAction(a)
    f.menuAction().setIcon(commands.icons.icon("menu", T.mu, (18,)))
    m.addMenu(f)
    m.addSeparator()
    m.add(tr("Çık"), "kapat", lambda: soon(Gui.getMainWindow().close), "Ctrl+Q")
    m.open_under(button)
