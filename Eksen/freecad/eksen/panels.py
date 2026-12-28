"""Short panels for the frequent steps. Each control drives one of FreeCAD's own fields, so preview, limits and undo stay FreeCAD's."""
import operator

import FreeCAD as App
import FreeCADGui as Gui
import shiboken6
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QObject, SIGNAL, Signal

from . import measures, objects, state, variables
from .core import MANY, Later, complain, guard, params, soon, tr
from .events import bus
from .theme import T
from .widgets import Button, Chip, Combo, Label, NumberField, Paragraph, Segment, Switch, shown

LABEL = 108


def value_of(o, path):
    """The number behind a path of a formula, such as Radius or AttachmentOffset.Rotation.Roll."""
    place, _, angle = path.rpartition(".Rotation.")
    if place:
        return operator.attrgetter(place)(o).Rotation.toEuler()[("Yaw", "Pitch", "Roll").index(angle)]
    v = operator.attrgetter(path)(o)
    return float(getattr(v, "Value", v))


class Link(QObject):
    """Keeps our number fields and one of FreeCAD's the same. FreeCAD's arrow in the model changes them, too."""
    changed = Signal(float)

    def __init__(self, native, obj=None, prop=None, whole=False):
        super().__init__(native)
        self.native, self.obj, self.prop, self.whole, self.fields, self.quiet = native, obj, prop, whole, [], False
        QObject.connect(native, SIGNAL("valueChanged(int)" if whole else "valueChanged(double)"), self._from_native)

    def get(self):
        if self.whole:
            text = "".join(c for c in self.native.text() if c.isdigit())
            return float(text or 0)
        return float(self.native.property("rawValue") or 0)

    def expression(self):
        if self.obj is None or self.prop is None:
            return ""
        for path, text in self.obj.ExpressionEngine:
            if path.lstrip(".") == self.prop:
                return text
        return ""

    def add(self, field):
        self.fields.append(field)
        e = self.expression()
        field.set_value(self.get(), force=True)
        if e:
            field.show_formula(variables.pretty(e))
        field.edited.connect(guard(self.put))
        field.formula.connect(guard(self.formula))
        return field

    def _from_native(self, *_):
        if self.quiet:
            return
        v = self.get()
        for f in list(self.fields):
            try:
                f.set_value(v)
            except RuntimeError:
                self.fields.remove(f)
        self.changed.emit(v)

    def put(self, v):
        if not shiboken6.isValid(self.native):
            return
        if self.expression():
            self.obj.setExpression(self.prop, None)
        if self.whole:
            v = max(1, round(v))
            self.native.setProperty("value", int(v))
            if round(self.get()) != v:      # numbers without sign are stored shifted
                self.native.lineEdit().setText(str(int(v)))
                self.native.interpretText()
        else:
            self.native.setProperty("rawValue", float(v))
        for f in self.fields:
            if f is not self.sender():
                f.set_value(self.get())
        self.changed.emit(self.get())

    def begin(self):
        """A new step: 0.5 in rather than the 10 mm of FreeCAD, for those who work in inches."""
        if not self.whole and self.fields and self.fields[0].unit == "mm" and not self.expression():
            v = measures.rounded(self.get())
            if v != self.get():
                self.put(v)

    def formula(self, text):
        """Something that is not a number: maths with the names of variables."""
        if self.obj is None or self.prop is None or not shiboken6.isValid(self.native):
            return
        try:
            self.obj.setExpression(self.prop, variables.expand(text))
            self.obj.Document.recompute([self.obj])
        except Exception as e:
            for f in self.fields:
                f.bad = True
                f.update()
            from .shell import shell
            shell.say(tr("Bunu anlayamadım: {}").format(text), "uyari")
            return
        self.native.setProperty("rawValue", value_of(self.obj, self.prop))
        for f in self.fields:
            f.set_value(self.get(), force=not f.hasFocus())
            f.show_formula(variables.pretty(self.expression()))


PARTS = {"Face": "yüz", "Edge": "kenar", "Vertex": "köşe"}


def part(sub, many=False):
    """What kind of thing "Face8" is."""
    k = PARTS.get(sub.rpartition(".")[2].rstrip("0123456789"))
    return "" if k is None else tr(MANY[k] if many else k)


def readable(text):
    """FreeCAD's "Yuva:Face8" as "Yuva · yüz"."""
    name, _, sub = text.partition(":")
    return f"{name} · {part(sub)}" if part(sub) else text


class Panel(QtWidgets.QWidget):
    """Base: rows with a name on the left and a control on the right."""
    main, title, icon, footer, more = None, "", "", True, True
    prompt = ""         # what to click in the model while the chip is waiting

    def __init__(self, d, card):
        super().__init__()
        self.d, self.o, self.card, self.links, self.rows, self.chips = d, d.obj, card, {}, {}, []
        self.box = QtWidgets.QVBoxLayout(self)
        self.box.setContentsMargins(15, 4, 15, 6)
        self.box.setSpacing(11)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_NoSystemBackground)
        self.build()
        if d.creating:
            for k in self.links.values():
                k.begin()
        self.refresh()

    def build(self):
        pass

    def refresh(self):
        """Shows the rows that matter for the present choice."""

    def ready(self):
        """The card is on the screen."""

    def gone(self):
        from .shell import shell
        shell.prompt.clear(self)

    def missing(self):
        """What has to be done before OK can do anything; else FreeCAD asks in a window of its own."""
        return ""

    def accepted(self):
        """OK was pressed."""

    def ended(self, kept):
        """FreeCAD has closed its panel: with OK or with Cancel."""

    def trouble(self, status):
        return tr("Bu ölçüyle hesaplanamadı. Değeri küçültmeyi ya da seçimi değiştirmeyi dene.")

    def flush(self):
        for f in self.findChildren(NumberField):
            f.flush()

    def link(self, name=None):
        return self.links.get(name or self.main)

    # ---- rows
    def row(self, key, label, w):
        r = QtWidgets.QWidget()
        h = QtWidgets.QHBoxLayout(r)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        t = Label(label, "mu", 13)
        t.setFixedWidth(LABEL)
        h.addWidget(t)
        h.addWidget(w, 1)
        w.setAccessibleName(label)
        self.box.addWidget(r)
        self.rows[key] = r
        return w

    def wide(self, key, w, label=None):
        """A control over the whole width, perhaps with its name above."""
        r = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(r)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)
        if label:
            v.addWidget(Label(label, "mu", 13))
            w.setAccessibleName(label)
        v.addWidget(w)
        self.box.addWidget(r)
        self.rows[key] = r
        return w

    def show_rows(self, **on):
        moved = False
        for key, yes in on.items():
            r = self.rows.get(key)
            if r is not None and r.isHidden() == bool(yes):
                r.setVisible(bool(yes))
                moved = True
        if moved:
            self.card.fit()

    def number(self, name, label, prop=None, unit="mm", minimum=None, step=1.0, nth=0, key=None, whole=False, link=None):
        n = self.d.find(name, nth)
        if n is None:
            return None
        key = key or name
        k = self.links[key] = link or Link(n, self.o, prop, whole)
        f = NumberField("" if whole else unit, minimum=minimum, step=step, digits=0 if whole else 2, name=key)
        f.accepted.connect(self.card.accept)
        f.rejected.connect(self.card.reject)
        self.row(key, label, f)
        return k.add(f)

    def segment(self, name, options, label=None, nth=0, key=None):
        """options: [(text, icon)] in the order of FreeCAD's list."""
        n = self.d.find(name, nth)
        if n is None:
            return None
        s = Segment([(i, t, icon) for i, (t, icon) in enumerate(options)], n.currentIndex(), name=key or name)
        s.changed.connect(guard(lambda i: self._pick_index(n, i)))
        n.currentIndexChanged.connect(guard(lambda i: (s.set_value(i), self._later())))
        return self.wide(key or name, s, label)

    def choice(self, name, label, texts=None, nth=0, key=None):
        """A list of FreeCAD's; `texts` gives the entries other names."""
        n = self.d.find(name, nth)
        if n is None:
            return None
        c = Mirror(n, texts, name=key or name)
        c.changed.connect(self._later)
        return self.row(key or name, label, c)

    def switch(self, name, text, nth=0, key=None, reverse=False):
        n = self.d.find(name, nth)
        if n is None:
            return None
        s = Switch(text, n.isChecked() != reverse, name=key or name)
        s.toggled.connect(guard(lambda on: n.isChecked() != (on != reverse) and n.click()))
        n.toggled.connect(guard(lambda on: (s.setChecked(on != reverse), self._later())))
        self.box.addWidget(s)
        self.rows[key or name] = s
        return s

    def pick(self, button, items, label, one, many, empty, prompt, key="pick"):
        """What the step works on. `button` is FreeCAD's button that starts picking, `items` its list."""
        b, li = self.d.find(button), self.d.find(items)
        if b is None or li is None:
            return None
        c = Chip(name=key)
        self.row(key, label, c)

        def count(*_):
            if not shiboken6.isValid(li):
                return
            n = li.count()
            c.set_state(empty if n == 0 else tr(one) if n == 1 else f"{n} {tr(many)}", n == 0)
            self._say(prompt if c.isChecked() else "")
        for s in (li.model().rowsInserted, li.model().rowsRemoved, li.model().modelReset):
            s.connect(Later(count, 0, c))

        def native(on):
            c.setChecked(on)
            count()
        if b.isCheckable():
            c.setChecked(b.isChecked())
            b.toggled.connect(guard(native))
            c.clicked.connect(guard(lambda *_: b.isChecked() != c.isChecked() and b.click()))
        else:
            c.clicked.connect(guard(lambda *_: (b.click(), c.setChecked(False))))
        c.cleared.connect(guard(lambda: self.empty(li)))
        self.chips.append((c, b, li))
        count()
        return c

    def empty(self, li):
        """Takes everything out of FreeCAD's list, the way its own menu does it."""
        li.selectAll()
        for a in li.actions():
            if a.shortcut().toString() in ("Del", "Delete", "Backspace") or "emove" in a.text() or "aldır" in a.text() or a is li.actions()[0]:
                a.trigger()
                break

    def _say(self, text):
        from .shell import shell
        shell.prompt.say(self, text) if text else shell.prompt.clear(self)

    @staticmethod
    def _pick_index(n, i):
        if n.currentIndex() != i:
            n.setCurrentIndex(i)
            n.activated.emit(i)     # some panels listen only to the hand of the user

    def _later(self, *_):
        soon(self._again)

    def _again(self):
        if not self.d.there():      # closed in the meantime
            return
        try:
            self.refresh()
        except RuntimeError:
            pass


# Names of axes and planes in FreeCAD's lists, short enough for the card. They arrive translated, so the table is made with the same translations.
SHORT = {"Vertical sketch axis": "Eskizin dik ekseni", "Horizontal sketch axis": "Eskizin yatay ekseni", "Normal sketch axis": "Eskize dik", "Sketch normal": "Eskize dik", "Face normal": "Yüze dik",
         "Base X-axis": "X ekseni", "Base Y-axis": "Y ekseni", "Base Z-axis": "Z ekseni", "Base XY-plane": "Üst düzlem", "Base XZ-plane": "Ön düzlem", "Base YZ-plane": "Sağ düzlem",
         "Select reference…": "Modelden seç…", "Custom direction": "Özel yön", "No reference": "Seçilmedi"}
_short = {}


def short(text):
    if not _short:
        t = QtCore.QCoreApplication.translate
        for source, ours in SHORT.items():
            _short[source] = tr(ours)
            for where in ("Transformed", "Revolution", "Helix", "Extrude", "Mirrored"):
                _short[t(f"PartDesignGui::Task{where}Parameters", source)] = tr(ours)
            _short[t("QObject", source)] = tr(ours)
    return _short.get(text, text)


class Mirror(Combo):
    """One of FreeCAD's lists in our look."""
    changed = Signal()

    def __init__(self, native, texts=None, name=None):
        super().__init__(name=name)
        self.native, self.texts = native, texts
        self.read()
        native.currentIndexChanged.connect(guard(lambda *_: (self.read(), self.changed.emit())))
        self.activated.connect(guard(self._chosen))

    def read(self):
        self.blockSignals(True)
        self.clear()
        for i in range(self.native.count()):
            t = self.texts[i] if self.texts and i < len(self.texts) else short(self.native.itemText(i))
            self.addItem(t)
        self.setCurrentIndex(self.native.currentIndex())
        self.blockSignals(False)
        self.update()

    def showPopup(self):
        self.read()
        super().showPopup()

    def _chosen(self, i):
        if i != self.native.currentIndex():
            self.native.setCurrentIndex(i)
        self.native.activated.emit(i)
        self.changed.emit()


# ---------------------------------------------------------------- the steps
SIDES = (("Tek", "tek"), ("İki yön", "cift"), ("Simetrik", "simetrik"))


class Extrude(Panel):
    main = "lengthEdit"

    @property
    def cut(self):
        return self.o.TypeId == "PartDesign::Pocket"

    def build(self):
        self.title = tr("Uzat")
        from . import flows
        c = self.profile = Chip(name="profile")
        c.can_clear = False
        c.clicked.connect(guard(lambda *_: (c.setChecked(False), flows.choose_regions(self))))
        self.row("profile", tr("Eskiz"), c)
        self.sides = self.segment("sidesMode", [(tr(t), i) for t, i in SIDES])
        far = [tr("Mesafe"), tr("Sonuna kadar") if self.cut else tr("Son yüze kadar"), tr("İlk yüze kadar"), tr("Seçilen yüze kadar"), tr("Seçilen gövdeye kadar")]
        self.choice("changeMode", tr("Nereye kadar"), far)
        self.number("lengthEdit", tr("Mesafe"), "Length")
        self.face("buttonFace", "lineFaceName", "face")
        self.choice("changeMode2", tr("Öbür yön"), far)
        self.number("lengthEdit2", tr("Mesafe"), "Length2")
        self.face("buttonFace2", "lineFaceName2", "face2")
        self.number("taperEdit", tr("Eğim açısı"), "TaperAngle", "°")
        solid = flows.has_solid_before(self.o)
        if self.d.creating and solid:
            self.op = Segment([("add", tr("Birleştir"), None), ("cut", tr("Kes"), None), ("new", tr("Yeni gövde"), None)], "cut" if self.cut else "add", name="operation")
            self.op.changed.connect(lambda v: soon(lambda: flows.switch_extrude(self, v)))
            self.wide("operation", self.op, tr("Mevcut parçayla"))
        elif not self.d.creating:
            pass
        self.box.addSpacing(2)
        if self.links.get(self.main):
            self.links[self.main].fields[0].edited.connect(guard(self.negative))

    def negative(self, v):
        """A length below zero means the other way: from adding to cutting and back."""
        if v < 0:
            from . import flows
            soon(lambda: flows.switch_extrude(self, "add" if self.cut else "cut", abs(v)) if "operation" in self.rows else flows.turn_round(self, abs(v)))

    def face(self, button, line, key):
        b, t = self.d.find(button), self.d.find(line)
        if b is None or t is None:
            return
        c = Chip(name=key)
        c.can_clear = False

        def read(*_):
            c.setChecked(b.isChecked())
            c.set_state(t.text() or tr("Yüz seç"), not t.text())
            self._say(tr("Durulacak yüze tıkla") if b.isChecked() else "")
        t.textChanged.connect(guard(read))
        b.toggled.connect(guard(read))
        c.clicked.connect(guard(lambda *_: b.click()))
        self.row(key, tr("Yüz"), c)
        read()

    def refresh(self):
        s = self.d.find("sidesMode").currentIndex()
        m = self.d.find("changeMode").currentIndex()
        two = self.d.find("changeMode2")
        m2 = two.currentIndex() if two is not None else 0
        self.show_rows(lengthEdit=m == 0, face=m == 3, taperEdit=m == 0, changeMode2=s == 1, lengthEdit2=s == 1 and m2 == 0, face2=s == 1 and m2 == 3)
        p = self.o.Profile
        if p:
            subs = [x for x in p[1] if x] if isinstance(p, tuple) else []
            n = len(subs)
            if p[0].TypeId == "PartDesign::SubShapeBinder" and p[0].Support:    # a new body: name the sketch behind the binder
                p = p[0].Support[0]
                n = len([x for x in p[1] if x])
            self.profile.set_state(p[0].Label if not n or not state.is_sketch(p[0]) else tr("1 bölge seçili") if n == 1 else f"{n} {tr('bölge seçili')}")

    def trouble(self, status):
        s = status.lower()
        if "wire" in s or "face" in s or "closed" in s:
            return tr("Eskizde kapalı bir alan bulunamadı. Çizgilerin uçları birleşiyor mu, bak.")
        return tr("Bu ölçüyle uzatılamadı.")


class Revolve(Panel):
    main = "revolveAngle"

    def build(self):
        self.title = tr("Döndür")
        self.choice("axis", tr("Eksen"))
        self.segment("sidesMode", [(tr(t), i) for t, i in SIDES])
        far = [tr("Açı"), tr("Sonuna kadar"), tr("İlk yüze kadar"), tr("Seçilen yüze kadar")]
        self.choice("changeMode", tr("Nereye kadar"), far)
        self.number("revolveAngle", tr("Açı"), "Angle", "°", step=15)
        self.number("revolveAngle2", tr("Öbür açı"), "Angle2", "°", step=15)
        self.switch("checkBoxReversed", tr("Ters yöne"))
        from . import flows
        if self.d.creating and flows.has_solid_before(self.o):
            s = Segment([("add", tr("Birleştir"), None), ("cut", tr("Kes"), None)], "cut" if self.o.TypeId.endswith("Groove") else "add", name="operation")
            s.changed.connect(lambda v: soon(lambda: flows.switch_revolve(self, v)))
            self.wide("operation", s, tr("Mevcut parçayla"))

    def refresh(self):
        s, m = self.d.find("sidesMode").currentIndex(), self.d.find("changeMode").currentIndex()
        self.show_rows(revolveAngle=m == 0, revolveAngle2=s == 1)

    def trouble(self, status):
        return tr("Bu eksenle döndürülemedi. Eksen, eskizin içinden geçmemeli.")


class Dress(Panel):
    """Fillet, chamfer, shell, draft: pick, then a number."""
    kinds = ("1 kenar", "kenar|çok", "Kenar seç", "Yuvarlanacak kenarlara tıkla")
    word = "Kenarlar"

    def picker(self):
        return self.pick("buttonRefSel", "listWidgetReferences", tr(self.word), self.kinds[0], self.kinds[1], tr(self.kinds[2]), tr(self.kinds[3]))

    def ready(self):
        """Nothing is selected yet: wait for clicks at once."""
        for c, b, li in self.chips:
            if li.count() == 0 and b.isCheckable() and not b.isChecked() and b.isEnabled():
                b.click()

    def keep_picking(self, *_):
        """FreeCAD stops picking when the number changes; in Fusion one goes on clicking edges."""
        c, b, li = self.chips[0]
        if b.isEnabled() and not b.isChecked():
            b.click()


class Fillet(Dress):
    main, kinds = "filletRadius", ("1 kenar", "kenar|çok", "Kenar seç", "Yuvarlanacak kenarlara tıkla")

    def build(self):
        self.picker()
        self.number("filletRadius", tr("Yarıçap"), "Radius", minimum=0)
        self.switch("checkBoxUseAllEdges", tr("Bütün kenarlar"))

    def trouble(self, status):
        return tr("Bu yarıçap seçilen kenarlara sığmıyor. Küçült ya da bir kenarı çıkar.") if self.chips[0][2].count() else ""


class Chamfer(Dress):
    main, kinds = "chamferSize", ("1 kenar", "kenar|çok", "Kenar seç", "Pah kırılacak kenarlara tıkla")

    def build(self):
        self.picker()
        self.choice("chamferType", tr("Biçim"), [tr("Eşit"), tr("İki ölçü"), tr("Ölçü ve açı")])
        self.number("chamferSize", tr("Ölçü"), "Size", minimum=0)
        self.number("chamferSize2", tr("İkinci ölçü"), "Size2", minimum=0)
        self.number("chamferAngle", tr("Açı"), "Angle", "°", step=5)
        self.switch("flipDirection", tr("Yönü çevir"))
        self.switch("checkBoxUseAllEdges", tr("Bütün kenarlar"))

    def refresh(self):
        t = self.d.find("chamferType").currentIndex()
        self.show_rows(chamferSize2=t == 1, chamferAngle=t == 2, flipDirection=t > 0)

    trouble = Fillet.trouble


class Shell(Dress):
    main, word, kinds = "Value", "Açık yüzler", ("1 yüz", "yüz|çok", "Yüz seç", "Açık kalacak yüze tıkla")

    def build(self):
        self.picker()
        self.number("Value", tr("Duvar"), "Value", minimum=0)
        s = Segment([(True, tr("İçe doğru"), None), (False, tr("Dışa doğru"), None)], self.d.find("checkReverse").isChecked(), name="inside")
        n = self.d.find("checkReverse")
        s.changed.connect(guard(lambda v: n.isChecked() != v and n.click()))
        self.wide("inside", s)

    def trouble(self, status):
        return tr("Bu duvar kalınlığı parçaya sığmıyor. İncelt ya da başka yüz seç.") if self.chips[0][2].count() else ""


class Draft(Dress):
    main, word, kinds = "draftAngle", "Yüzler", ("1 yüz", "yüz|çok", "Yüz seç", "Eğilecek yüzlere tıkla")

    def build(self):
        self.picker()
        self.number("draftAngle", tr("Açı"), "Angle", "°")
        self.reference("buttonPlane", "linePlane", tr("Sabit düzlem"), tr("Eğimin başlayacağı düzleme tıkla"))
        self.reference("buttonLine", "lineLine", tr("Çekme yönü"), tr("Kalıbın açılacağı yöndeki kenara tıkla"))
        self.switch("checkReverse", tr("Ters yöne"))

    def reference(self, button, line, label, prompt):
        b, t = self.d.find(button), self.d.find(line)
        if b is None or t is None:
            return
        c = Chip(name=button)
        c.can_clear = False

        def read(*_):
            c.setChecked(b.isChecked())
            c.set_state(readable(t.text()) or tr("Kendiliğinden"), not t.text())
            self._say(prompt if b.isChecked() else "")
        t.textChanged.connect(guard(read))
        b.toggled.connect(guard(read))
        c.clicked.connect(guard(lambda *_: b.click()))
        self.row(button, label, c)
        read()


class Hole(Panel):
    main = "Diameter"

    def build(self):
        self._place()
        self.choice("ThreadType", tr("Vida ölçüsü"), [tr(t) for t in ("Yok, çapı ben yazarım", "Metrik (M)", "Metrik ince", "UTS kaba", "UTS ince", "UTS çok ince", "ANSI boru", "ISO/BSP boru", "BSW Whitworth", "BSF Whitworth", "ISO lastik supabı")])
        self.choice("ThreadSize", tr("Boy"))
        self.choice("HoleType", tr("Ne için"), [tr("Vida geçsin"), tr("Kılavuz çekilecek"), tr("Dişli olsun")])
        self.choice("ThreadFit", tr("Boşluk"), [tr("Normal"), tr("Dar"), tr("Geniş")])
        self.number("Diameter", tr("Çap"), "Diameter", minimum=0)
        self.choice("HoleCutType", tr("Başı"), self._heads())
        self.number("HoleCutDiameter", tr("Baş çapı"), "HoleCutDiameter", minimum=0)
        self.number("HoleCutDepth", tr("Baş derinliği"), "HoleCutDepth", minimum=0)
        self.number("HoleCutCountersinkAngle", tr("Havşa açısı"), "HoleCutCountersinkAngle", "°")
        self.choice("DepthType", tr("Nereye kadar"), [tr("Derinlik"), tr("Sonuna kadar")])
        self.number("Depth", tr("Derinlik"), "Depth", minimum=0)
        for n in ("ThreadType", "HoleCutType"):
            self.d.find(n).currentIndexChanged.connect(self._later)

    # ---- where it sits
    def _place(self):
        """How far it is from two edges, in the colours of the lines in the model. A hole on a sketch of one's own is moved there."""
        from .place import TONES
        from .shell import shell
        p = self.spot = shell.place
        self.where = []
        if not p.begin(self.o, self.d.find("DepthType")):
            s = self.o.Profile[0] if self.o.Profile else None
            if state.is_sketch(s):
                self.row("Place", tr("Yeri"), Button(tr("Eskizi aç"), "eskiz", "plain", 32, 16, radius=9, name="holeSketch", clicked=lambda: self._to_sketch(s)))
            return
        edges = p.edges is not None
        for i, text in enumerate((tr("Kenara uzaklık"), tr("Öteki kenara")) if edges else (tr("Ortadan yana"), tr("Ortadan yukarı"))):
            f = NumberField("mm", name=f"holePlace{i + 1}")
            f.accepted.connect(self.card.accept)
            f.rejected.connect(self.card.reject)
            f.edited.connect(guard(lambda v, i=i: p.set_distance(i, v)))
            self.row(f"Place{i + 1}", text, f)
            t = self.rows[f"Place{i + 1}"].findChild(Label)
            t.color = TONES[i]
            self.where.append(f)
        self.row("Center", "", Button(tr("Yüzün ortasına al"), "sigdir", "plain", 32, 15, radius=9, name="holeCenter", clicked=p.center))
        p.changed.connect(self._moved)
        self._moved()

    @guard
    def _moved(self):
        for f, v in zip(self.where, self.spot.distances()):
            f.set_value(v)

    def _to_sketch(self, s):
        from . import flows
        self.card.accept()
        soon(lambda: flows.edit(s), 80)

    def ready(self):
        if self.where:
            from .shell import shell
            shell.prompt.say(self, tr("Deliği sürükle ya da yeni yerine tıkla"), "tasi", key="")

    def flush(self):
        super().flush()
        if self.where:
            self.spot._compute()

    def gone(self):
        if self.where:
            self.spot.changed.disconnect(self._moved)
        self.spot.stop()
        super().gone()

    def anchor(self):
        """Where the value box stands: at the mouth of the first hole; the hole itself may go far through the part."""
        sketch = next((x for x in (self.o.Profile[0] if self.o.Profile else None,) if state.is_sketch(x)), None)
        for i, g in enumerate(sketch.Geometry if sketch is not None else ()):
            if not sketch.getConstruction(i) and (hasattr(g, "Center") or g.TypeId == "Part::GeomPoint"):
                return sketch.getGlobalPlacement().multVec(g.Center if hasattr(g, "Center") else App.Vector(g.X, g.Y, 0))
        return None

    def _heads(self):
        names = {"None": tr("Düz"), "Counterbore": tr("Silindir başlı"), "Countersink": tr("Havşa başlı"), "Counterdrill": tr("Kademeli")}
        n = self.d.find("HoleCutType")
        every = [str(x) for x in self.o.getEnumerationsOfProperty("HoleCutType")]
        return [names.get(every[i], n.itemText(i)) if i < len(every) else n.itemText(i) for i in range(n.count())]

    def refresh(self):
        shown_ = lambda n: (lambda w: w is not None and w.isEnabled() and not w.isHidden())(self.d.find(n))  # noqa: E731
        t, cut = self.d.find("ThreadType").currentIndex(), self.d.find("HoleCutType").currentIndex()
        c = self.findChild(Mirror, "HoleCutType")
        if c is not None:
            c.texts = self._heads()
            c.read()
        self.show_rows(ThreadSize=t > 0, HoleType=t > 0, ThreadFit=t > 0 and self.d.find("HoleType").currentIndex() == 0, Diameter=t == 0,
                       HoleCutDiameter=cut > 0 and shown_("HoleCutDiameter"), HoleCutDepth=cut > 0 and shown_("HoleCutDepth"), HoleCutCountersinkAngle=cut > 0 and shown_("HoleCutCountersinkAngle"),
                       Depth=self.d.find("DepthType").currentIndex() == 0)

    def trouble(self, status):
        return tr("Delik açılamadı. Eskizde daire ya da nokta var mı, parçanın üstüne geliyor mu, bak.")


class Pattern(Panel):
    """Mirror and patterns: which steps, along what, how many."""

    def features(self):
        b, li = self.d.find("buttonAddFeature"), self.d.find("listWidgetFeatures")
        c = Chip(name="features")
        whole = self.d.find("radioTransformBody")

        def count(*_):
            if not shiboken6.isValid(li):
                return
            n = li.count()
            c.set_state(tr("Bütün gövde") if whole is not None and whole.isChecked() else li.item(0).text() if n == 1 else f"{n} {tr('adım')}" if n else tr("Adım seç"), n == 0 and not (whole and whole.isChecked()))
        for s in (li.model().rowsInserted, li.model().rowsRemoved, li.model().modelReset):
            s.connect(Later(count, 0, c))
        if whole is not None:
            whole.toggled.connect(guard(count))

        def click(*_):
            if whole is not None and whole.isChecked():
                self.d.find("radioTransformToolShapes").click()
            b.click()
            c.setChecked(b.isChecked())
            self._say(tr("Çoğaltılacak adıma tıkla: ağaçta, yapım sırasında ya da modelde") if b.isChecked() else "")
        c.clicked.connect(guard(click))
        b.toggled.connect(guard(lambda on: (c.setChecked(on), self._say(""))[0] if not on else c.setChecked(True)))
        c.cleared.connect(guard(lambda: whole.click() if whole is not None else None))
        self.row("features", tr("Ne"), c)
        count()

    def ready(self):
        o = self.o.ViewObject
        if hasattr(o, "PreviewColor"):
            from .theme import SEMANTIC
            o.PreviewColor = QtGui.QColor(SEMANTIC[T.dark]["add"][1]).getRgbF()

    def trouble(self, status):
        return tr("Çoğaltılan parçalar gövdeye değmiyor ya da hesaplanamadı. Aralığı ya da yönü değiştir.")


class Mirror_(Pattern):
    def build(self):
        self.features()
        self.choice("comboPlane", tr("Ayna düzlemi"))


class Linear(Pattern):
    main = "spinExtent"

    def build(self):
        self.features()
        self.choice("comboDirection", tr("Yön"), nth=0, key="dir")
        self.segment("comboMode", [(tr("Toplam boy"), None), (tr("Aralık"), None)], nth=0, key="mode")
        self.number("spinExtent", tr("Boy"), "Length", nth=0)
        self.number("spinSpacing", tr("Aralık"), "Offset", nth=0)
        self.number("spinOccurrences", tr("Adet"), "Occurrences", nth=0, whole=True, minimum=1)
        self.flip(0)
        self.switch("enableCheckbox", tr("İkinci yön"), nth=1, key="two")
        self.choice("comboDirection", tr("Yön"), nth=1, key="dir2")
        self.number("spinExtent", tr("Boy"), "Length2", nth=1, key="length2")
        self.number("spinOccurrences", tr("Adet"), "Occurrences2", nth=1, key="count2", whole=True, minimum=1)

    def flip(self, nth):
        n = self.d.find("PushButtonReverse", nth)
        if n is not None and n.isCheckable():
            self.switch("PushButtonReverse", tr("Ters yöne"), nth=nth, key=f"flip{nth}")

    def refresh(self):
        m, two = self.d.find("comboMode").currentIndex(), self.d.find("enableCheckbox", 1)
        on = two is not None and two.isChecked()
        self.show_rows(spinExtent=m == 0, spinSpacing=m == 1, dir2=on, length2=on, count2=on)


class Polar(Linear):
    def build(self):
        self.features()
        self.choice("comboDirection", tr("Eksen"), nth=0, key="dir")
        self.segment("comboMode", [(tr("Toplam açı"), None), (tr("Aralık"), None)], nth=0, key="mode")
        self.number("spinExtent", tr("Açı"), "Angle", "°", step=15)
        self.number("spinSpacing", tr("Aralık"), "Offset", "°", step=15)
        self.number("spinOccurrences", tr("Adet"), "Occurrences", whole=True, minimum=1)
        self.flip(0)


class Combine(Panel):
    def build(self):
        self.segment("comboType", [(tr("Topla"), "topla"), (tr("Çıkar"), "cikar"), (tr("Ortak"), "kesisim")])
        self.pick("buttonBodyAdd", "listWidgetBodies", tr("Araç gövde"), "1 gövde", "gövde", tr("Gövde seç"), tr("Birleştirilecek gövdeye tıkla"))

    def ready(self):
        Dress.ready(self)

    def trouble(self, status):
        return tr("Bu gövdeler birleştirilemedi. Birbirine değiyorlar mı, bak.")


class Loft(Panel):
    def build(self):
        self.pick("buttonRefAdd", "listWidgetReferences", tr("Öbür eskizler"), "1 eskiz", "eskiz", tr("Eskiz seç"), tr("Geçişin gideceği eskizlere sırayla tıkla"))
        self.switch("checkBoxRuled", tr("Düz yüzeylerle"))
        self.switch("checkBoxClosed", tr("Başa dönsün"))

    ready = Combine.ready

    def trouble(self, status):
        return tr("Geçiş kurulamadı. Eskizler birbirine paralel ve sıralı mı, bak.") if self.chips[0][2].count() else ""


class Sweep(Panel):
    def build(self):
        self.choice("comboBoxTransition", tr("Köşeler"), [tr("Olduğu gibi"), tr("Keskin"), tr("Yuvarlak")], nth=0)
        b, t = self.d.find("buttonSpineBase"), self.d.find("spineBaseEdit")
        c = Chip(name="path")
        c.can_clear = False

        def read(*_):
            c.setChecked(b.isChecked())
            c.set_state(t.text() or tr("Yol seç"), not t.text())
            self._say(tr("Yolu gösteren eskize tıkla") if b.isChecked() else "")
        t.textChanged.connect(guard(read))
        b.toggled.connect(guard(read))
        c.clicked.connect(guard(lambda *_: b.click()))
        self.row("path", tr("Yol"), c)
        self.b, self.t = b, t
        read()

    def ready(self):
        if not self.t.text() and not self.b.isChecked():
            self.b.click()

    def trouble(self, status):
        return tr("Bu yol boyunca süpürülemedi. Yol, kesitin düzleminden başlamalı; keskin dönüşler sorun çıkarabilir.") if self.t.text() else ""


class Helix(Panel):
    main = "pitch"

    def build(self):
        self.choice("axis", tr("Eksen"))
        self.choice("inputMode", tr("Ölçüler"), [tr("Adım ve boy"), tr("Adım ve tur"), tr("Boy ve tur"), tr("Boy, tur, büyüme")])
        self.number("pitch", tr("Adım"), "Pitch", minimum=0)
        self.number("height", tr("Boy"), "Height", minimum=0)
        self.number("turns", tr("Tur"), "Turns", "", minimum=0)
        self.number("coneAngle", tr("Koni açısı"), "Angle", "°")
        self.number("growth", tr("Büyüme"), "Growth")
        self.switch("checkBoxLeftHanded", tr("Sola saran"))
        self.switch("checkBoxReversed", tr("Ters yöne"))

    def refresh(self):
        m = self.d.find("inputMode").currentIndex()
        self.show_rows(pitch=m in (0, 1), height=m in (0, 2, 3), turns=m in (1, 2, 3), growth=m == 3, coneAngle=m < 3)

    def trouble(self, status):
        return tr("Sarmal kurulamadı: kesit kendine değiyor olabilir. Adımı büyüt.")


class Primitive(Panel):
    FIELDS = {
        "Box": (("boxLength", "Boy", "Length"), ("boxWidth", "En", "Width"), ("boxHeight", "Yükseklik", "Height")),
        "Cylinder": (("cylinderRadius", "Yarıçap", "Radius"), ("cylinderHeight", "Yükseklik", "Height"), ("cylinderAngle", "Açı", "Angle")),
        "Sphere": (("sphereRadius", "Yarıçap", "Radius"),),
        "Cone": (("coneRadius1", "Alt yarıçap", "Radius1"), ("coneRadius2", "Üst yarıçap", "Radius2"), ("coneHeight", "Yükseklik", "Height")),
        "Ellipsoid": (("ellipsoidRadius1", "Z yarıçapı", "Radius1"), ("ellipsoidRadius2", "X yarıçapı", "Radius2"), ("ellipsoidRadius3", "Y yarıçapı", "Radius3")),
        "Torus": (("torusRadius1", "Halka yarıçapı", "Radius1"), ("torusRadius2", "Kalınlık yarıçapı", "Radius2")),
        "Prism": (("prismPolygon", "Kenar sayısı", "Polygon"), ("prismCircumradius", "Yarıçap", "Circumradius"), ("prismHeight", "Yükseklik", "Height")),
    }

    def build(self):
        kind = self.o.TypeId.split("::")[1].removeprefix("Additive").removeprefix("Subtractive")
        for name, label, prop in self.FIELDS.get(kind, ()):
            self.number(name, tr(label), prop, "°" if prop == "Angle" else "mm", minimum=0, whole=prop == "Polygon")
        self.main = self.FIELDS[kind][0][0] if kind != "Prism" else "prismCircumradius"


class Plane(Panel):
    """An empty surface to draw on. FreeCAD sees from what is clicked how it should lie, but it goes on waiting and takes every further
    click as a change of mind. So here one says first what one wants, and it stops when it has that."""
    main = "attachmentOffsetZ"
    WAYS = ((1, "Bir yüzden", "Düzlemin başlayacağı yüze tıkla. Kenara tıklarsan ona dik durur."),
            (2, "Ortadan", "Karşılıklı iki yüze tıkla, düzlem tam ortasına gelir"),
            (3, "3 köşeden", "Üç köşeye tıkla, düzlem üçünden de geçer"))

    def build(self):
        self.title = tr("Düzlem")
        self.box.addWidget(Paragraph(tr("Boş bir çizim yüzeyi: parçada düz yüz olmayan bir yere eskiz çizmek için."), 13, "mu"))
        self.lines = [(self.d.find(f"buttonRef{i}"), self.d.find(f"lineRef{i}")) for i in (1, 2, 3, 4)]
        self.waiting = False
        s = self.way = Segment([(n, tr(t), None) for n, t, _ in self.WAYS], {"MidPlane": 2, "ThreePointsPlane": 3}.get(self.o.MapMode, 1), name="planeWay")
        s.changed.connect(guard(lambda _: self.start()))
        self.wide("planeWay", s)
        c = self.chip = Chip(name="planeFrom")
        c.can_clear = False
        c.clicked.connect(guard(lambda *_: self.start()))
        self.row("planeFrom", tr("Nereden"), c)
        self.look = Later(self._look, 0, self)
        for b, _ in self.lines:
            b.toggled.connect(self.look)
        bus.selection.connect(self.look)        # FreeCAD changes its lines without a signal
        bus.recomputed.connect(self.look)
        self.number("attachmentOffsetZ", tr("Uzaklık"), "AttachmentOffset.Base.z")
        self.number("attachmentOffsetRoll", tr("Öne eğim"), "AttachmentOffset.Rotation.Roll", "°", step=15)
        self.number("attachmentOffsetPitch", tr("Yana eğim"), "AttachmentOffset.Rotation.Pitch", "°", step=15)

    def ready(self):
        if not self.refs():     # FreeCAD waits for the first click already
            self.waiting = True
        elif self.d.creating and self.odd():
            self.again()
        self._look()

    def missing(self):
        return tr("Önce düzlemin nereden başlayacağını seç.") if self.d.creating and (self.waiting or self.odd()) else ""

    def refs(self):
        return [(o, n) for o, subs in self.o.AttachmentSupport for n in subs or ("",)]

    def odd(self):
        """FreeCAD made something of it, but nobody would want that plane: a round face gives one through its centre of mass."""
        want = {2: ("MidPlane",), 3: ("ThreePointsPlane",)}.get(self.way.value())
        return self.o.MapMode not in want if want else self.o.MapMode in ("Deactivated", "InertialCS")

    def again(self):
        from .shell import shell
        shell.say(tr({1: "Bu yüz düz değil. Düz bir yüze ya da bir kenara tıkla.", 2: "Ortası bulunamadı. İki düz yüze tıkla.",
                      3: "Bu üç noktadan düzlem geçmiyor. Aynı çizgide olmayan üç köşeye tıkla."}[self.way.value()]), "uyari")
        self.start()

    def start(self):
        """Forgets what was clicked and waits for new clicks."""
        for b, _ in self.lines:
            if b.isChecked():
                b.click()
        for i in reversed(range(len(self.refs()))):
            self.lines[i][1].textEdited.emit("")        # as if one had emptied the line by hand
        self.d.find("listOfModes").setCurrentRow(0)     # no way of lying: FreeCAD looks for the best one again
        self.waiting = True
        self.lines[0][0].click()
        self._look()

    def _look(self):
        if not shiboken6.isValid(self.lines[0][0]):
            return
        need, refs = self.way.value(), self.refs()
        if self.waiting and len(refs) >= need:
            self.waiting = False
            for b, _ in self.lines:
                if b.isChecked():
                    b.click()
            if self.odd():
                self.again()
                return
        if self.waiting and refs:       # the next click is the next of them, and FreeCAD should look anew for the best way
            self.d.find("listOfModes").setCurrentRow(0)
            if not self.lines[len(refs)][0].isChecked():
                self.lines[len(refs)][0].click()
        if not refs:
            text = tr("Köşe seç") if need == 3 else tr("Yüz seç")
        elif len(refs) < need:
            text = f"{len(refs)} / {need}"
        elif len(refs) == 1:
            text = " · ".join(filter(None, (objects.label(refs[0][0]), part(refs[0][1]))))
        else:
            kinds = {part(n, many=True) for _, n in refs}
            text = f"{len(refs)} {kinds.pop() if len(kinds) == 1 else tr('seçim')}"
        self.chip.setChecked(self.waiting)
        self.chip.set_state(text, not refs)
        self._say(tr(self.WAYS[need - 1][2]) if self.waiting else "")

    def anchor(self):
        """Where the value box stands: the plane itself has no end."""
        return self.o.Placement.Base

    def accepted(self):
        from . import flows
        if self.d.creating and not Gui.Control.activeDialog():
            flows.select([(self.o, [])])
            flows.say(tr("Düzlem hazır. Şimdi üstüne çizebilirsin."), "ipucu", action=tr("Eskiz çiz"), run=lambda: flows.run("y.sketch"), ms=7000)

    def trouble(self, status):
        return tr("Bu seçimle düzlem kurulamadı. Başka bir yüz seç.") if self.refs() else ""


class Sketch(Panel):
    """What matters while drawing. FreeCAD's long lists are behind "Diğer seçenekler"."""

    def build(self):
        self.title = tr("Eskiz")
        self.state = Paragraph("", 13, "tx")
        self.box.addWidget(self.state)
        self.rows["state"] = self.state
        g = Switch(tr("Izgarayı göster"), self.o.ViewObject.ShowGrid, name="sketchGrid")
        g.toggled.connect(guard(lambda on: setattr(self.o.ViewObject, "ShowGrid", on)))
        snap = params("Mod/Sketcher/Snap")
        s = Switch(tr("Izgaraya yapış"), snap.GetBool("SnapToGrid", False), name="sketchSnap")
        s.toggled.connect(guard(lambda on: snap.SetBool("SnapToGrid", on)))
        look = Button(tr("Düzleme dik bak"), "on", "ghost", 30, 16, name="sketchLook", clicked=lambda: Gui.runCommand("Sketcher_ViewSketch"))
        for w in (g, s, look):
            self.box.addWidget(w)
        self.watch = Later(self.read, 120, self)
        bus.recomputed.connect(self.watch)
        bus.selection.connect(self.watch)
        for w in self.d.root.findChildren(QtWidgets.QAbstractItemView):    # FreeCAD's lists change with every line drawn
            w.model().rowsInserted.connect(self.watch)
            w.model().rowsRemoved.connect(self.watch)
        self.read()

    def read(self):
        o = self.o
        n = o.GeometryCount
        bad = len(getattr(o, "ConflictingConstraints", ())) + len(getattr(o, "RedundantConstraints", ()))
        if not n:
            text, tone = tr("Boş eskiz. Bir çizim aracı seçip düzleme tıkla."), "mu"
        elif bad:
            text, tone = tr("Birbirini tutmayan ölçü ya da kısıt var. Son ekleneni sil."), "bad"
        elif o.FullyConstrained:
            text, tone = tr("Tam belirli: hiçbir çizgi kendiliğinden kaymaz."), "good"
        else:
            text, tone = tr("Mavi çizgiler hâlâ serbest: sürükleyebilir ya da ölçü (D) verebilirsin."), "mu"
        if text != self.state.text():
            self.state.setText(text)
            self.state.color = tone
            self.state.tone()
            self.card.fit()

    def trouble(self, status):
        return ""


class Turned(Link):
    """An angle of the card below: how far the part is turned around one axis since the card was opened. FreeCAD's own number says how its handle is
    turned, and the handle is straight again after every pull."""

    def __init__(self, native, move, nth):
        self.move, self.nth = move, nth
        super().__init__(native)

    def get(self):
        return self.move.angles()[self.nth]

    def put(self, v):
        self.move.turn(self.nth, v)
        self._from_native()


class Move(Panel):
    """A part on its way: the arrows and rings in the model, or the numbers here."""
    icon, more, start = "tasi", True, "move"
    mover = None

    def build(self):
        self.title = tr("Taşı")
        self.mode, Move.start = Move.start, "move"
        self.modes = self.wide("Mode", Segment([("move", tr("Taşı"), "tasi"), ("turn", tr("Döndür|parça"), "cevir")], self.mode, name="moveMode"))
        self.modes.changed.connect(guard(self.switch))
        doc = self.o.Document
        self.before = len(doc.UndoNames) - bool(doc.HasPendingTransaction)
        self.begun, self.stood, self.axes, self.told = self.o.Placement, self.o.Placement.Rotation, App.Rotation(), [0.0] * 3
        n = self.d.find("positionModeComboBox")
        if n.count() > 1:
            n.setCurrentIndex(1)        # X, Y, Z of the design, not U, V, W of the part
            n = self.d.find("alignRotationCheckBox")
            if n is not None and not n.isChecked():
                n.click()       # and the arrows point the same way
        for axis in "xyz":
            self.number(f"{axis}PositionSpinBox", axis.upper())
        for i, axis in enumerate("xyz"):
            n = f"{axis}RotationSpinBox"
            self.number(n, axis.upper(), unit="°", step=5.0, link=Turned(self.d.find(n), self, i))
        for key, r in self.rows.items():        # in the colours of the arrows and rings
            if key != "Mode":
                name = r.findChild(Label)
                name.color, name.weight = f"a{key[0]}", 700
        self.wide("Reset", Button(tr("Hepsini sıfırla"), "geriyukle", "plain", 32, 15, radius=9, name="moveReset", clicked=self._back))
        self.watch = QtCore.QTimer(self)        # FreeCAD does not tell while an arrow is pulled
        self.watch.setInterval(60)
        self.watch.timeout.connect(guard(self._read))
        self.watch.start()

    def refresh(self):
        self.show_rows(**{f"{a}{k}SpinBox": (k == "Position") == (self.mode == "move") for a in "xyz" for k in ("Position", "Rotation")})

    def switch(self, mode=None):
        """Arrows and lengths, or rings and angles. Without a mode: the other one."""
        self.mode = mode or ("turn" if self.mode == "move" else "move")
        self.modes.set_value(self.mode)
        self.refresh()
        if self.mover is not None:
            self.mover.show(self.mode)
        self._hint()

    def _hint(self):
        from .shell import shell
        turn = self.mode == "turn"
        shell.prompt.say(self, tr("Halkayı çek, parça o eksende döner.") if turn else tr("Oku çek, parça o yöne gider. Kareyi çek, iki yöne birden gider."), "cevir" if turn else "tasi", key="")

    def _read(self):
        for k in self.links.values():
            if shiboken6.isValid(k.native):
                k._from_native()

    def _back(self):
        """As it was when the card opened."""
        self.o.Placement, self.told = self.begun, [0.0] * 3
        self.align()
        for k in self.links.values():
            for f in k.fields:
                f.set_value(k.get(), force=True)

    def _now(self):
        """How the part is turned at the moment. While a ring is pulled FreeCAD has that only in the picture."""
        return self.mover.turn.multiply(self.stood) if self.mover is not None and self.mover.there else self.o.Placement.Rotation

    def angles(self):
        """Around X, Y and Z of the design, one after the other, since the card opened. The same place can be reached by several angles: those that
        are nearest to the last ones count, so that nothing jumps at 90 or 180 degrees."""
        r = self.axes.inverted().multiply(self._now()).multiply(self.begun.Rotation.inverted()).multiply(self.axes)
        if not r.isSame(App.Rotation(*self.told[::-1]), 1e-6):
            z, y, x = r.getYawPitchRoll()
            near = [[a + 360 * round((t - a) / 360) for a, t in zip(way, self.told)] for way in ((x, y, z), (x + 180, 180 - y, z + 180))]
            best = min(near, key=lambda way: sum(abs(a - t) for a, t in zip(way, self.told)))
            self.told = [0.0 if abs(a) < 1e-4 else a for a in best]
        return list(self.told)

    def turn(self, nth, v):
        a, p = self.angles(), self.o.Placement
        a[nth] = v
        self.told = a
        r = self.axes.multiply(App.Rotation(*a[::-1])).multiply(self.axes.inverted()).multiply(self.begun.Rotation)
        at = self.mover.where if self.mover is not None and self.mover.there else p.Base
        self.o.Placement = App.Placement(at + r.multiply(p.Rotation.inverted()).multVec(p.Base - at), r)
        self.align()

    def align(self):
        """FreeCAD's handle stands straight again, at the place where the part is now. It only does that when one clicks here."""
        n = self.d.find("alignRotationCheckBox")
        if n is None or self.mover is None or not self.mover.there:
            return
        self.settle.stop()
        for _ in range(2):
            n.click()
        self.settle.stop()
        self._other()

    def ended(self, kept):
        """The first arrow that is pulled after the start of the program makes FreeCAD finish a step of its own (TaskTransform::dragStartCallback).
        Cancel would leave what was done until then, and OK two steps to undo. Here it is always one step or none."""
        doc, o = self.o.Document, self.o
        names = doc.UndoNames[:max(0, len(doc.UndoNames) - self.before)]
        if len(names) <= (1 if kept else 0) or set(names) != {"Transform"} or doc.HasPendingTransaction:
            return
        end = o.Placement
        for _ in names:
            doc.undo()
        doc.openTransaction("Transform")
        o.Placement = end
        doc.commitTransaction() if kept else doc.abortTransaction()     # either way there is nothing left to redo
        doc.recompute()

    def ready(self):
        from .mover import Mover
        from .shell import shell
        Gui.Selection.clearSelection()      # in the colour of a selection nobody sees the part itself
        v = state.view()
        if v is not None:
            self.mover = shell.hands.mover = Mover(v, self, shell.stage)
            self.mover.show(self.mode)
            self.axes = self.mover.rest
            self.settle = Later(self._other, 0, self)       # another point or other axes chosen among FreeCAD's options
            for n, signal in (("positionModeComboBox", "currentIndexChanged"), ("placementComboBox", "currentIndexChanged"), ("alignRotationCheckBox", "clicked")):
                n = self.d.find(n)
                if n is not None:
                    getattr(n, signal).connect(self.settle)
        self._hint()

    def _other(self):
        if self.mover is not None and self.mover.there:
            self.stood = self.o.Placement.Rotation
            self.mover.settle()

    def gone(self):
        from .shell import shell
        if self.mover is not None:
            shell.hands.mover = None
            self.mover.close()
            self.mover = None
        super().gone()

    def trouble(self, status):
        return ""


PANELS = {"Sketcher::SketchObject": Sketch, "PartDesign::Plane": Plane, "PartDesign::Pad": Extrude, "PartDesign::Pocket": Extrude, "PartDesign::Revolution": Revolve, "PartDesign::Groove": Revolve, "PartDesign::Fillet": Fillet,
          "PartDesign::Chamfer": Chamfer, "PartDesign::Thickness": Shell, "PartDesign::Draft": Draft, "PartDesign::Hole": Hole, "PartDesign::Mirrored": Mirror_,
          "PartDesign::LinearPattern": Linear, "PartDesign::PolarPattern": Polar, "PartDesign::Boolean": Combine, "PartDesign::AdditiveLoft": Loft,
          "PartDesign::SubtractiveLoft": Loft, "PartDesign::AdditivePipe": Sweep, "PartDesign::SubtractivePipe": Sweep, "PartDesign::AdditiveHelix": Helix,
          "PartDesign::SubtractiveHelix": Helix}


def make(d, card):
    """The panel for this dialog, or None: then FreeCAD's own is shown."""
    if d.obj is None:
        return None
    t = d.obj.TypeId
    c = PANELS.get(t) if d.find("xPositionSpinBox") is None else Move
    if c is None and t.startswith(("PartDesign::Additive", "PartDesign::Subtractive")) and t.split("tive")[-1] in Primitive.FIELDS:
        c = Primitive
    if c is None:
        return None
    try:
        p = c(d, card)
    except Exception:
        complain(f"panel {t}")
        return None
    return p if p.rows else None
