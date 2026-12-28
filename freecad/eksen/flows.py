"""How a command starts. Missing things are asked for in the model instead of in message boxes: first the command, then the click."""
import time

import FreeCAD as App
import FreeCADGui as Gui
import Part
from PySide6 import QtCore, QtGui

from . import commands, flat, guest, jobs, objects, panels, preferences, printing, state, updates, viewport, welcome
from .camera import camera
from .core import guard, soon, tr
from .events import bus
from .theme import T
from .widgets import Menu, TipCard

V = App.Vector
# Commands that may run while a step or a sketch is open.
FREE = ("Std_View", "Std_Draw", "Std_Persp", "Std_Ortho", "Std_Save", "Std_Undo", "Std_Redo", "Std_Align", "Std_DlgP", "Std_DlgC", "Std_Select",
        "Std_Toggle", "Std_Copy", "Std_Paste", "Std_Refresh", "Std_DlgMacro", "Std_AddonMgr", "y.home", "y.views", "y.orbit", "y.pan", "y.projection", "y.origin", "y.sketches", "y.edit", "y.repeat", "y.section", "y.theme", "y.settings", "y.keys", "y.normal", "y.visible", "y.params", "y.classictree", "y.finish", "y.fullscreen")
IN_SKETCH = ("Sketcher_", "y.line", "Std_Delete", "Std_Cut", "Std_Measure")
DRAW = ("Sketcher_Create", "y.line")


def shell():
    from .shell import shell as s
    return s


def say(text, icon="bilgi", **k):
    shell().say(text, icon, **k)


def run(id, value=None):
    """Starts any command, ours or FreeCAD's."""
    c = commands.get(id)
    if c is None:
        say(tr("Bu komut bulunamadı."), "uyari")
        return
    TipCard.gone()
    shell().toast.hide()
    shell().planes.stop()
    if c.id in ("y.move", "y.turn") and isinstance(shell().card.panel, panels.Move):     # it is open already: arrows or rings
        shell().card.panel.switch(None if c.id == "y.move" else "turn")
        return
    if not c.id.startswith(FREE) and not settle(c):
        return
    shell().recent(c)
    shell().voice.expect()
    if value is not None:
        when_open(lambda p: p.link() and p.link().put(value))
    own = OWN.get(c.id)
    shell().card.host.note_command(c)
    if own is not None:
        own()
    elif c.id.startswith(DRAW) and not state.in_sketch():
        draw(c)
    else:
        native(c)


def native(c):
    if state.doc() is None and not c.native.startswith(("Std_New", "Std_Open", "Std_Dlg", "Std_Addon", "Std_Recent", "Std_Workbench", "Std_About", "Std_View", "Std_Toggle", "Std_User")):
        new_design()
    if c.native.startswith("PartDesign_") and c.native not in ("PartDesign_Body",):
        state.body(create=True)
        fix_selection(c)
    if not commands.wake(c.native):
        say(tr("Bu komut şu an yüklenemedi."), "uyari")
    elif ready(c.native):
        commands.run_native(c.native, c.index)
        if c.native in MODES and not state.Picked():
            soon(lambda: say_mode(c.native), 60)
    shell().hands.hint.again()


# What FreeCAD's own tools want selected. Without it they do nothing, or open a box. (what, how many, what to say)
PAIR = "Ctrl ile iki gövdeye tıkla, sonra yeniden bas."
NEEDS = {
    "PartDesign_Clone": ("body", 1, "Kopyalanacak gövdeye tıkla, sonra yeniden bas."), "Std_SetAppearance": ("body", 1, "Rengi değişecek gövdeye tıkla, sonra yeniden bas."),
    "Std_SetMaterial": ("body", 1, "Malzemesi seçilecek gövdeye tıkla, sonra yeniden bas."), "Part_CheckGeometry": ("body", 1, "Denetlenecek gövdeye tıkla, sonra yeniden bas."),
    "Part_Offset": ("body", 1, "Ofset verilecek gövdeye ya da yüzeye tıkla, sonra yeniden bas."), "Part_Thickness": ("body", 1, "İçi boşaltılacak gövdeye tıkla, sonra yeniden bas."),
    "Part_Cut": ("body", 2, PAIR), "Part_Fuse": ("body", 2, PAIR), "Part_Common": ("body", 2, PAIR), "Part_Section": ("body", 2, PAIR), "Part_SliceApart": ("body", 2, PAIR),
    "Part_MakeSolid": ("any", 1, "Kapalı bir yüzeye tıkla, sonra yeniden bas."), "Part_MakeFace": ("any", 1, "Kapalı bir eskize tıkla, sonra yeniden bas."),
    "Surface_ExtendFace": ("face", 1, "Uzatılacak yüze tıkla, sonra yeniden bas."), "Surface_BlendCurve": ("edge", 2, "Ctrl ile iki kenara tıkla, sonra yeniden bas."),
    "Part_RuledSurface": ("edge", 2, "Ctrl ile iki kenara tıkla, sonra yeniden bas."), "Surface_CurveOnMesh": ("any", 1, "Önce bir ağ (mesh) modeline tıkla, sonra yeniden bas."),
    "Assembly_ToggleGrounded": ("any", 1, "Yerinde kalacak parçaya tıkla, sonra yeniden bas."), "TechDraw_HoleShaftFit": ("any", 1, "Bir çap ölçüsüne tıkla, sonra yeniden bas."),
    "TechDraw_LeaderLine": ("any", 1, "Çizginin bağlanacağı görünüme tıkla, sonra yeniden bas."), "TechDraw_WeldSymbol": ("any", 1, "Bir kılavuz çizgisine tıkla, sonra yeniden bas."),
    "Assembly_CreateJointRigidGroup": ("any", 2, "Birlikte kalacak parçaları Ctrl ile seç, sonra yeniden bas."),
    "Assembly_CreateSimulation": ("", 0, "Hareket için montajda önce en az bir bağlantı kurulur."),
    "TechDraw_BrokenView": ("any", 1, "Kırılacak görünüme tıkla, sonra yeniden bas."),
}


# Switches of the sketch that FreeCAD shows only in the colour of its icons: (a tool, its icon while on, said when on, said when off)
MODES = {
    "Sketcher_ToggleConstruction": ("Sketcher_CreateLine", "Sketcher_CreateLine_Constr", "Bundan sonra yardımcı çizgi çizilir.", "Bundan sonra normal çizgi çizilir."),
    "Sketcher_ToggleDrivingConstraint": ("Sketcher_ConstrainDistanceX", "Constraint_HorizontalDistance_Driven", "Bundan sonra ölçüler yalnız gösterir, çizimi değiştirmez.",
                                         "Bundan sonra ölçüler çizimi belirler."),
}


def mode_on(native):
    tool, icon, _, _ = MODES[native]
    c, there = Gui.Command.get(tool), Gui.getIcon(icon)
    return bool(c and c.getAction() and there) and c.getAction()[0].icon().pixmap(24, 24).toImage() == there.pixmap(24, 24).toImage()


def show_modes():
    for n in MODES:
        shell().ribbon.hold(n, mode_on(n))


@guard
def say_mode(native):
    on = mode_on(native)
    shell().ribbon.hold(native, on)
    say(tr(MODES[native][2 if on else 3]), "ipucu")


def ready(native):
    """Can the tool start? The only body there is gets selected by itself; otherwise we say what to click."""
    kind, n, text = NEEDS.get(native, ("", 0, ""))
    if kind:
        p = state.Picked()
        if kind == "body":
            have = len({(state.body_of(o) or o).Name for o in p.objects + [o for o, _ in p.faces + p.edges]})
            if not have and n == 1 and len(every := jobs.solids()) == 1:
                select([(every[0], [])])
                have = 1
        else:
            have = len({"edge": p.edges, "face": p.faces, "any": p.items}[kind])
        if have < n:
            say(tr(text), "ipucu", ms=6000)
            return False
    if not Gui.Command.get(native).isActive():
        say(tr(text) if text else tr("Bu araç seçtiğin şeyle çalışmıyor.") if state.Picked() else tr("Bu araç için önce uygun bir şey seç."), "ipucu", ms=6000)
        return False
    return True


def settle(c):
    """Ends what is open: a step that works is kept, an unfinished one is given up, a sketch is closed."""
    card = shell().card
    if state.in_sketch():
        if c.id.startswith(IN_SKETCH):
            return True
        finish()
        return True
    if not c.id.startswith("Assembly_") and state.leave_assembly():
        return True
    d = card.dialog
    if d is None:
        return True
    good = d.obj is not None and d.obj.isValid() and (d.obj.Name not in card.host.known or not d.creating)
    (card.accept if good else card.reject)()
    if Gui.Control.activeDialog():
        card.reject()
    return not Gui.Control.activeDialog()


_waiting = []


def when_open(fn):
    """Runs fn(panel) as soon as the next task card with a panel is there."""
    _waiting[:] = [(fn, time.monotonic())]


_helper = [None]     # (document, its object, name of the undo step) that only exists for the step that is open


def card_closed():
    """A step was given up: what we had made only for it goes as well."""
    if _helper[0] is None or state.open_object() is not None:
        return
    d, name, step = _helper[0]
    _helper[0] = None
    try:
        o = d.getObject(name)
        if o is not None and not state.users(o) and d.UndoNames[:1] == [step]:
            d.undo()
    except ReferenceError:      # the document was closed
        pass


def card_opened(panel):
    if _waiting and panel is not None:
        fn, when = _waiting.pop()
        if time.monotonic() - when < 5:
            guard(fn)(panel)


# ---------------------------------------------------------------- designs
def new_design():
    Gui.runCommand("Std_New")
    camera.follow()
    camera.home(0)


# ---------------------------------------------------------------- sketches
def sketch():
    if state.doc() is None:
        new_design()
    p = state.Picked()
    faces, planes = p.flat_faces, [o for o in p.objects if state.is_a(o, "App::Plane", "PartDesign::Plane", "Part::DatumPlane")]
    if len(faces) == 1 and not planes:
        start_sketch(*faces[0])
    elif len(planes) == 1 and not faces:
        start_sketch(planes[0], "")
    elif state.view() is None:
        say(tr("Önce modelin olduğu sekmeye geç."), "uyari")
    else:
        shell().planes.start(start_sketch)


def start_sketch(o, sub, then=None):
    """A new sketch on this plane or face, open for drawing."""
    if sub and loose_solid(o):
        o = take_in(o).Tip
    own = state.body_of(o)
    if own is not None:
        state.activate(own)
    b = own or state.body(create=True)
    d = state.doc()
    if state.is_a(o, "App::Plane") and own is None and b is not None:   # the same plane of the body itself
        o = next((f for f in b.Origin.OriginFeatures if f.Role == getattr(o, "Role", "")), o)
    Gui.Selection.clearSelection()
    d.openTransaction(tr("Eskiz"))
    s = b.newObject("Sketcher::SketchObject", "Sketch")
    s.Label = objects.next_label(d, tr("Eskiz"))
    s.AttachmentSupport = (o, [sub])
    s.MapMode = "FlatFace"
    d.recompute()
    d.commitTransaction()
    if then:
        shell().then_in_sketch(then)
    edit(s)


def edit(o):
    """Opens a step or a sketch."""
    g = Gui.ActiveDocument
    if g is None:
        return
    if shell().card.dialog is not None and state.open_object() is not o:
        class _C:
            id = "y.edit"
        settle(_C)
    elif state.is_sketch(o) or state.body_of(o) is not None:        # an assembly is open without a card; what belongs to a part is not edited in it
        state.leave_assembly()
    shell().card.host.note_command(None)
    b = state.body_of(o)
    with shell().card.host.opening():
        if state.is_sketch(o) and b is not None:
            state.activate(b)
            g.setEdit(b, 0, o.Name + ".")
        elif o.ViewObject is not None and not o.ViewObject.doubleClicked():
            g.setEdit(o)


def tool_active():
    """Is a drawing tool waiting for clicks? FreeCAD then shows hints; otherwise there are none."""
    return bool(state.in_sketch() and shell().hint())


def finish():
    """Leaves the sketch and shows the model again."""
    g = Gui.ActiveDocument
    o = state.open_object()
    if g is None or o is None:
        return
    g.resetEdit()
    state.doc().recompute()
    if state.is_sketch(o):
        Gui.Selection.clearSelection()
        shell().sketch_left(o)


def draw(c):
    """A drawing tool outside a sketch: first the plane, then the tool."""
    if state.doc() is None:
        new_design()
    p = state.Picked()
    if len(p.sketches) == 1 and not p.faces:
        shell().then_in_sketch(c.id)
        edit(p.sketches[0])
        return
    faces = p.flat_faces
    go = lambda o, sub: start_sketch(o, sub, c.id)  # noqa: E731
    if len(faces) == 1:
        go(*faces[0])
    else:
        shell().planes.start(go, tr("{}: önce düzlemi seç, renkli bir düzleme ya da düz bir yüze tıkla").format(c.name))


# ---------------------------------------------------------------- from a sketch to a body
def has_solid_before(o):
    """Is there already material in the body that this step could join or cut?"""
    b = state.body_of(o)
    base = getattr(o, "BaseFeature", None)
    return b is not None and base is not None and not base.Shape.isNull() and bool(base.Shape.Solids)


def closed(s):
    """Has the sketch an area?"""
    shape = getattr(s, "InternalShape", None)
    return bool(shape is not None and not shape.isNull() and shape.Faces)


def profile(p, allow_face=True):
    """[(object, [subnames])] to work with: the selection, or the newest sketch that is still unused."""
    if p.regions:
        out = {}
        for o, n in p.regions:
            out.setdefault(o.Name, (o, []))[1].append(n)
        return list(out.values())
    if p.sketches:
        return [(s, []) for s in p.sketches]
    if allow_face and p.flat_faces:
        o = p.flat_faces[0][0]
        return [(o, [n for q, n in p.flat_faces if q is o])]
    s = state.free_sketch()
    return [(s, [])] if s is not None else []


def select(items):
    Gui.Selection.clearSelection()
    for o, subs in items:
        for n in subs or [""]:
            Gui.Selection.addSelection(o.Document.Name, o.Name, n)


def need_sketch(what):
    """Nothing to work with: explain and offer the way."""
    say(tr("{} için önce kapalı bir eskiz gerekir.").format(what), "ipucu", action=tr("Eskiz çiz"), run=lambda: run("y.sketch"), ms=7000)


def extrude(cut=False):
    if state.doc() is None:
        need_sketch(tr("Uzat"))
        return
    b = state.body()
    items = profile(state.Picked())
    if not items or b is None and not adopt(items[0][0]):
        need_sketch(tr("Uzat"))
        return
    b = state.body_of(items[0][0]) or state.body(create=True)
    state.activate(b)
    if cut and not solid(b):
        say(tr("Kesmek için önce bir gövde gerekir."), "uyari")
        return
    item = items[0]
    if len(item[1]) > 1 and not state.is_sketch(item[0]):
        item = (item[0], item[1][:1])
    if state.is_sketch(item[0]) and not item[1] and not one_area(item[0]):
        n = len(item[0].InternalShape.Faces) if closed(item[0]) else 0
        if n == 0:
            say(tr("“{}” kapalı bir alan içermiyor. Çizgilerin uçları birleşmeli.").format(item[0].Label), "uyari", action=tr("Eskizi aç"), run=lambda: edit(item[0]), ms=8000)
            return
        choose_first(item[0], lambda subs: extrude_item((item[0], subs), cut))
        return
    extrude_item(item, cut)


def extrude_item(item, cut):
    select([item])
    shell().card.host.note_command(commands.get("y.extrude"))
    commands.run_native("PartDesign_Pocket" if cut else "PartDesign_Pad")


def solid(b):
    s = getattr(b, "Shape", None)
    return s is not None and not s.isNull() and bool(s.Solids)


def loose_solid(o):
    """A solid without a history, from a STEP file for instance."""
    return hasattr(o, "Shape") and not state.is_body(o) and state.body_of(o) is None and not state.is_sketch(o) and not o.TypeId.startswith(("App::", "TechDraw::", "Assembly::", "Path::")) and solid(o)


def take_in(o):
    """An imported solid becomes the first step of a body, so that every tool works on it. Undone again if the tool is given up."""
    d, p = o.Document, state.Picked()
    keep = [(x, n) for x, n in p.edges + p.faces if x is o]
    name, look = o.Label, getattr(o.ViewObject, "ShapeAppearance", None)
    d.openTransaction(tr("Gövdeye çevir"))
    b = d.addObject("PartDesign::Body", "Body")
    home = o.getParentGeoFeatureGroup()
    if home is not None:
        home.addObject(b)
    o.Label = tr("{} (kaynak)").format(name)
    b.Label = name
    b.BaseFeature = o
    d.recompute()
    if look:
        b.ViewObject.ShapeAppearance = look[:1]
    o.Visibility = False
    d.commitTransaction()
    state.activate(b)
    if keep:
        select([(b.Tip, [n for _, n in keep])])
    _helper[0] = (d, b.Name, tr("Gövdeye çevir"))
    return b


def working_body():
    """The body a tool works on. An imported solid that is selected, or the only thing there, becomes one."""
    if state.doc() is None:
        return None
    p = state.Picked()
    o = next((x for x in p.objects + [x for x, _ in p.faces + p.edges] if loose_solid(x)), None)
    if o is None and not state.bodies():
        every = [x for x in state.doc().Objects if x.Visibility and loose_solid(x)]
        o = every[0] if len(every) == 1 else None
    return take_in(o) if o is not None else state.body()


def adopt(o):
    """A sketch outside every body moves into a new one."""
    if not state.is_sketch(o):
        return False
    b = state.body(create=True)
    b.addObject(o)
    return True


def one_area(s):
    """Is it clear what is meant by the whole sketch? Outlines with holes are; lines that cross or share a side make areas one has to choose from."""
    try:
        if s.Shape.isNull() or not s.Shape.Wires or any(not w.isClosed() for w in s.Shape.Wires):
            return False
        return len(s.InternalShape.Edges) <= len(s.Shape.Edges)
    except Exception:
        return False


# ---- regions
class _Regions(QtCore.QObject):
    """While it is active, clicks on areas of a sketch switch them on and off."""

    def __init__(self):
        super().__init__()
        self.sketch, self.on, self.change, self.busy = None, [], None, False
        bus.selection.connect(self._picked)

    def start(self, sketch, on, change, text):
        self.sketch, self.on, self.change = sketch, list(on), change
        sketch.Visibility = True
        shell().prompt.say(self, text, "fare")
        Gui.Selection.clearSelection()

    def stop(self):
        self.sketch, self.change = None, None
        shell().prompt.clear(self)

    @guard
    def _picked(self):
        if self.sketch is None or self.busy:
            return
        new = [n for o, n in state.Picked().regions if o is self.sketch]
        if not new:
            return
        for n in new:
            (self.on.remove if n in self.on else self.on.append)(n)
        self.busy = True
        Gui.Selection.clearSelection()
        self.busy = False
        self.change(list(self.on))


_regions = None


def regions():
    global _regions
    if _regions is None:
        _regions = _Regions()
    return _regions


def choose_first(s, go):
    """Before the step: wait for the click on an area."""
    def picked(subs):
        if subs:
            regions().stop()
            go(subs)
    regions().start(s, [], picked, tr("Uzatılacak bölgeye tıkla"))


def choose_regions(panel):
    """Inside the open step: click areas on and off."""
    o = panel.o
    s = o.Profile[0] if isinstance(o.Profile, tuple) else o.Profile
    if regions().sketch is not None:
        regions().stop()
        s.Visibility = False
        return
    if not state.is_sketch(s):
        say(tr("Bu adım bir yüzden yapıldı; bölge seçilemez."))
        return
    now = [x for x in (o.Profile[1] if isinstance(o.Profile, tuple) else []) if x]

    def change(subs):
        if not subs:
            return
        o.Profile = (s, subs)
        o.Document.recompute([o])
        panel.refresh()
        shell().card.judge()
    regions().start(s, now, change, tr("Bölgelere tıkla: seçilir ya da bırakılır"))


KEEP = ("Length", "Length2", "TaperAngle", "TaperAngle2", "SideType")


def switch_extrude(panel, to, length=None):
    """Join, cut or new body: the step is made again with the same measures."""
    regions().stop()
    panel.flush()
    o = panel.o
    item = (o.Profile[0], [x for x in o.Profile[1] if x]) if isinstance(o.Profile, tuple) else (o.Profile, [])
    keep = {k: getattr(o, k) for k in KEEP if hasattr(o, k)}
    keep = {k: float(v.Value) if hasattr(v, "Value") else v for k, v in keep.items()}
    if length is not None:
        keep["Length"] = length
    shell().card.reject()

    def restore(p):
        for name, prop in (("sidesMode", "SideType"),):
            w = p.d.find(name)
            options = p.o.getEnumerationsOfProperty(prop) if hasattr(p.o, prop) else []
            if w is not None and keep.get(prop) in options:
                w.setCurrentIndex(options.index(keep[prop]))
                w.activated.emit(w.currentIndex())
        for name, prop in (("lengthEdit", "Length"), ("lengthEdit2", "Length2"), ("taperEdit", "TaperAngle")):
            k = p.link(name)
            if k is not None and keep.get(prop):
                k.put(keep[prop])
    when_open(restore)
    if to == "new":
        extrude_new_body(item)
    else:
        extrude_item(item, to == "cut")


def turn_round(panel, length):
    """The first step of a body: below zero simply means the other direction."""
    n = panel.d.find("checkBoxReversed")
    if n is not None:
        n.click()
    panel.link().put(length)


def extrude_new_body(item):
    d = state.doc()
    d.openTransaction(tr("Uzat"))
    b = d.addObject("PartDesign::Body", "Body")
    b.Label = objects.next_label(d, tr("Gövde"))
    r = b.newObject("PartDesign::SubShapeBinder", "Binder")
    r.Label = objects.next_label(d, tr("Başvuru"))
    r.Support = [(item[0], tuple(item[1]) or ("",))]
    d.recompute()
    f = b.newObject("PartDesign::Pad", "Pad")
    f.Profile = r
    f.Length = 10
    r.Visibility = False
    d.recompute()
    state.activate(b)
    shell().card.host.note_command(commands.get("y.extrude"))
    shell().card.host.known.discard(f.Name)
    Gui.ActiveDocument.setEdit(f)


def revolve(cut=False):
    b = state.body() if state.doc() else None
    items = profile(state.Picked()) if state.doc() else []
    if not items or b is None and not adopt(items[0][0]):
        need_sketch(tr("Döndür"))
        return
    b = state.body_of(items[0][0]) or state.body()
    state.activate(b)
    if cut and not solid(b):
        say(tr("Kesmek için önce bir gövde gerekir."), "uyari")
        return
    select(items[:1])
    commands.run_native("PartDesign_Groove" if cut else "PartDesign_Revolution")


def switch_revolve(panel, to):
    o = panel.o
    item = (o.Profile[0], [x for x in o.Profile[1] if x]) if isinstance(o.Profile, tuple) else (o.Profile, [])
    axis, angle = o.ReferenceAxis, float(o.Angle)
    shell().card.reject()

    def restore(p):
        p.o.ReferenceAxis = axis
        if p.link():
            p.link().put(angle)
    when_open(restore)
    select([item])
    shell().card.host.note_command(commands.get("y.revolve"))
    commands.run_native("PartDesign_Groove" if to == "cut" else "PartDesign_Revolution")


def free_sketches(area=None):
    d = state.doc()
    out = [o for o in d.Objects if state.is_sketch(o) and o.GeometryCount and not state.users(o)] if d else []
    return out if area is None else [o for o in out if closed(o) == area]


def sweep(cut=False):
    """Two sketches: the one with an area is the section, the open one is the path."""
    if state.doc() is None:
        need_sketch(tr("Süpür"))
        return
    s = state.Picked().sketches
    if len(s) < 2:
        area, line = [x for x in s if closed(x)] or free_sketches(True), [x for x in s if not closed(x)] or free_sketches(False)
        s = area[-1:] + line[-1:]
    elif closed(s[1]) and not closed(s[0]):
        s = [s[1], s[0]]
    if not s or not closed(s[0]):
        need_sketch(tr("Süpür"))
        return
    state.activate(state.body_of(s[0]) or state.body(create=True))
    select([(x, []) for x in s[:2]])
    commands.run_native("PartDesign_SubtractivePipe" if cut else "PartDesign_AdditivePipe")


def loft(cut=False):
    if state.doc() is None:
        need_sketch(tr("Geçiş"))
        return
    s = [x for x in state.Picked().sketches if closed(x)]
    if len(s) < 2:
        s = free_sketches(True) or s
    if len(s) < 2:
        say(tr("Geçiş için farklı düzlemlerde en az iki kapalı eskiz gerekir."), "ipucu", action=tr("Eskiz çiz"), run=lambda: run("y.sketch"), ms=7000)
        return
    state.activate(state.body_of(s[0]) or state.body(create=True))
    select([(x, []) for x in s])
    commands.run_native("PartDesign_SubtractiveLoft" if cut else "PartDesign_AdditiveLoft")


def helix(cut=False):
    items = [x for x in profile(state.Picked(), allow_face=False)] if state.doc() else []
    if not items:
        need_sketch(tr("Sarmal"))
        return
    state.activate(state.body_of(items[0][0]) or state.body(create=True))
    select(items[:1])
    commands.run_native("PartDesign_SubtractiveHelix" if cut else "PartDesign_AdditiveHelix")


def round_or_point(s):
    """Has the sketch something a hole can sit on?"""
    return any(g.TypeId in ("Part::GeomCircle", "Part::GeomArcOfCircle", "Part::GeomPoint") for g in s.Geometry)


def hole():
    """On the circles and points of a sketch; or simply where one clicks on a face."""
    b = working_body()
    if b is None or not solid(b):
        say(tr("Delik açmak için önce bir gövde gerekir."), "uyari")
        return
    p = state.Picked()
    s = [x for x in p.sketches if round_or_point(x)] or ([] if p.flat_faces else [x for x in free_sketches() if round_or_point(x)][-1:])
    if s:
        hole_on(s[0])
    elif len(p.flat_faces) == 1:
        o, n = p.flat_faces[0]
        at = next((q for i in p.items if i.Object in (o, state.body_of(o)) for q in i.PickedPoints), None)
        hole_at(o, n, at)
    else:
        shell().faces.start(hole_at, tr("Deliğin yerine tıkla: düz bir yüzün üstünde"))


def hole_on(s):
    state.activate(state.body_of(s) or state.body())
    select([(s, [])])
    shell().card.host.note_command(commands.get("PartDesign_Hole"))
    commands.run_native("PartDesign_Hole")


def hole_at(o, sub, at):
    """A small sketch with one point where the user clicked, then the hole."""
    b, d, face = state.body_of(o), o.Document, o.getSubObject(sub)
    if b is None:       # a solid from a file
        if not loose_solid(o):
            say(tr("Delik açmak için önce bir gövde gerekir."), "uyari")
            return
        b = take_in(o)
        o = b.Tip
    state.activate(b)
    at = b.getGlobalPlacement().inverse().multVec(at) if at else face.CenterOfMass       # a click is told in the coordinates of the whole design
    d.openTransaction(tr("Delik"))
    s = b.newObject("Sketcher::SketchObject", "Sketch")
    s.Label = objects.next_label(d, tr("Delik yeri"))
    s.AttachmentSupport = (o, [sub])
    s.MapMode = "FlatFace"
    d.recompute()
    q = s.Placement.inverse().multVec(at)
    s.addGeometry(Part.Point(V(round(q.x, 1), round(q.y, 1), 0)))
    d.recompute()
    d.commitTransaction()
    hole_on(s)
    _helper[0] = (d, s.Name, tr("Delik"))

    def points(p):
        w = p.d.find("BaseProfileType")
        if w is not None and p.o.BaseProfileType != 1:
            w.setCurrentIndex(2)
            w.activated.emit(2)
    when_open(points)


# ---------------------------------------------------------------- the rest
def fix_selection(c):
    """FreeCAD's step commands accept only parts of one step of the active body; everything else would open a message box."""
    p = state.Picked()
    if not p:
        return
    n = c.native
    if n in ("PartDesign_Fillet", "PartDesign_Chamfer"):
        keep = [(o, x) for o, x in p.edges + p.faces if not state.is_sketch(o)]
    elif n in ("PartDesign_Thickness", "PartDesign_Draft"):
        keep = [(o, x) for o, x in p.faces if not state.is_sketch(o)]
    elif n in ("PartDesign_Mirrored", "PartDesign_LinearPattern", "PartDesign_PolarPattern", "PartDesign_CircularPattern", "PartDesign_PathPattern", "PartDesign_PointPattern", "PartDesign_MultiTransform"):
        steps = [o for o in p.objects if state.is_a(o, "PartDesign::FeatureAddSub")]
        for o, x in p.faces + p.edges:
            f = maker(o, x)
            if f is not None and f not in steps:
                steps.append(f)
        select([(o, []) for o in steps])
        return
    elif n == "PartDesign_Boolean":
        b = state.body()
        select([(o, []) for o in {x.Name: x for x in map(state.body_of, p.objects + [o for o, _ in p.faces + p.edges]) if x is not None and x is not b}.values()])
        return
    elif n in ("PartDesign_Plane", "PartDesign_Line", "PartDesign_Point", "PartDesign_CoordinateSystem", "PartDesign_SubShapeBinder", "PartDesign_Clone", "PartDesign_Defeaturing"):
        return
    else:
        Gui.Selection.clearSelection()
        return
    if keep:
        b = state.body_of(keep[0][0])
        if b is not None:
            state.activate(b)
            o = b.Tip
            select([(o, [x for q, x in keep if q is o])] if any(q is o for q, _ in keep) else [])
    else:
        Gui.Selection.clearSelection()


def maker(o, sub):
    """The step that made this face or edge."""
    try:
        h = o.Shape.getElementHistory(o.Shape.getElementMappedName(sub) if hasattr(o.Shape, "getElementMappedName") else sub)
        while h:
            h = h[0] if isinstance(h, list) else h
            f = next((x for x in o.Document.Objects if x.ID == abs(h[0])), None)
            if f is not None and state.is_a(f, "PartDesign::FeatureAddSub"):
                return f
            break
    except Exception:
        pass
    b = state.body_of(o)
    return o if state.is_a(o, "PartDesign::FeatureAddSub") else b.Tip if b is not None and state.is_a(b.Tip, "PartDesign::FeatureAddSub") else None


def last_step():
    """What a mirror or a pattern repeats when nothing is selected."""
    b = state.body()
    t = b.Tip if b is not None else None
    return t if state.is_a(t, "PartDesign::FeatureAddSub") else None


def repeat(native):
    def go():
        b = working_body()
        if b is None or not solid(b):
            say(tr("Çoğaltmak için önce bir gövde gerekir."), "uyari")
            return
        fix_selection(commands.get(native))
        if not Gui.Selection.getSelection():
            t = last_step()
            if t is not None:
                select([(t, [])])
        commands.run_native(native)
    return go


def undo():
    """FreeCAD's command remembers what an undo has brought back until the next redo. If that has been given up for good by then, the redo
    crashes (26.3): delete, undo twice, do something else, undo, redo. The undo of the document itself is the same work without that list."""
    card = shell().card
    if card.dialog is not None and not state.in_sketch():
        card.reject()       # a step that is open is given up. Undone under its panel, it would be gone while the panel goes on asking for it
        return
    d, g = state.doc(), Gui.ActiveDocument
    names = d.UndoNames if d is not None else []
    shared = names and any(o.UndoNames[:1] == names[:1] for o in App.listDocuments().values() if o is not d)
    if not names or shared or g is None or g.ActiveView is None:        # a step that spans several designs: only the command knows how
        native(commands.get("Std_Undo"))
        return
    d.undo()
    if names[1:2] == [tr("Delik")]:     # a hole and the point it sits on were made by one click
        d.undo()


def redo():
    d = state.doc()
    both = d is not None and d.RedoNames[:1] == [tr("Delik")]
    native(commands.get("Std_Redo"))
    if both and d.RedoNames:
        native(commands.get("Std_Redo"))


def rings():
    """FreeCAD starts this one with 37 copies, 25 mm apart; on a small part that takes seconds before anything is seen. Seven are enough to begin."""
    def few(o):
        if o.TypeId == "PartDesign::CircularPattern":
            o.NumberCircles, o.TangentialDistance = 2, 50
    bus.fresh.connect(few)
    try:
        repeat("PartDesign_CircularPattern")()
    finally:
        bus.fresh.disconnect(few)


def dress(native):
    def go():
        b = working_body()
        if b is None or not solid(b):
            say(tr("Bunun için önce bir gövde gerekir."), "uyari", action=tr("Eskiz çiz"), run=lambda: run("y.sketch"))
            return
        fix_selection(commands.get(native))
        commands.run_native(native)
    return go


def combine():
    p = state.Picked() if state.doc() else None
    for o in [x for x in p.objects + [x for x, _ in p.faces + p.edges] if loose_solid(x)] if p else []:
        if loose_solid(o):      # not the same one twice
            Gui.Selection.addSelection(take_in(o))
    every = state.bodies() if state.doc() else []
    if len(every) < 2:
        say(tr("Birleştirmek için en az iki gövde gerekir. “Uzat” kartında “Yeni gövde” ile ikinciyi yapabilirsin."), "uyari", ms=7000)
        return
    state.body()
    fix_selection(commands.get("PartDesign_Boolean"))
    commands.run_native("PartDesign_Boolean")


def move(how="move"):
    """`how`: the card begins with the arrows ("move") or with the rings ("turn")."""
    panels.Move.start = how
    p = state.Picked() if state.doc() is not None else None
    if p is None:
        return
    made = {f.Name: f for f in p.objects + [maker(o, x) for o, x in p.faces + p.edges] if f is not None}
    if how == "move" and len(made) == 1 and state.is_a(f := next(iter(made.values())), "PartDesign::Hole"):        # a hole goes over its face, not the part away under it
        edit(f)
        return
    o = next(iter(p.objects + [x for x, _ in p.faces + p.edges]), None)
    o = state.body_of(o) or o if o is not None else (state.bodies() or [None])[-1] if len(state.bodies()) == 1 else None
    if o is None:
        shell().faces.start(lambda: move(how), tr("Taşımak istediğin parçaya tıkla"), any_=True)
        return
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(o)
    commands.run_native("Std_TransformManip")


def visible():
    p = state.Picked()
    done = set()
    for o in p.objects + [x for x, _ in p.faces + p.edges + p.points]:
        o = (state.body_of(o) or o) if o not in p.objects and not state.is_sketch(o) else o
        if o.Name not in done:
            done.add(o.Name)
            o.Visibility = not o.Visibility
    if not done:
        say(tr("Önce gizlenecek ya da gösterilecek öğeyi seç."), "ipucu")


def line():
    if not state.in_sketch():
        draw(commands.get("y.line"))
    else:
        commands.run_native("Sketcher_CreatePolyline")
        shell().hands.hint.again()


def fit_selection():
    """Goes close to the chosen face or edge; FreeCAD's command shows the whole body again."""
    box = App.BoundBox()
    for s in Gui.Selection.getSelectionEx("", 0):
        for name in s.SubElementNames or ("",):
            shape = state.shape_of(s.Object, name)
            if hasattr(shape, "BoundBox") and shape.BoundBox.isValid():
                box.add(shape.BoundBox)
    if box.isValid():
        camera.fit(box, margin=2 if any(s.HasSubObjects for s in Gui.Selection.getSelectionEx()) else 1.18)


def popup(ids, checked=None):
    """A short list of commands where the pointer is."""
    m = Menu(shell().box)
    m.setAttribute(QtCore.Qt.WidgetAttribute.WA_DeleteOnClose)
    for i in ids:
        c = commands.get(i) if i != "-" else None
        if c is None:
            m.addSeparator()
        else:
            m.add(c.name, c.qicon(), lambda i=i: run(i), c.key)
    m.popup(QtGui.QCursor.pos())


def shapes():
    popup([f"PartDesign_CompPrimitiveAdditive:{i}" for i in range(8)])


def views():
    popup(["y.home", "Std_ViewFitAll", "-", *(f"Std_View{x}" for x in ("Front", "Rear", "Left", "Right", "Top", "Bottom")), "-", "Std_AlignToSelection"])


def projection():
    v = state.view()
    if v is not None:
        viewport.set_projection(v.getCameraType() == "Orthographic")


def open_chosen():
    """Opens the chosen step or sketch; what is open already is finished."""
    if state.in_sketch():
        return finish()
    card = shell().card
    if card.dialog is not None:
        return card.accept()
    p = state.Picked() if state.doc() is not None else None
    o = next(iter(p.objects + [maker(o, x) for o, x in p.faces + p.edges]), None) if p else None
    if o is None:
        say(tr("Önce açılacak adımı ya da eskizi seç."), "ipucu")
    else:
        edit(o.Tip if state.is_body(o) and o.Tip is not None else o)


def repeat_last():
    c = shell().last_command
    if c is not None:
        run(c.id)


def switch_theme():
    from .theme import choose
    choose("light" if T.dark else "dark")


def window(name):
    """Cards of our own that open at a click: settings, variables, section, keys, classic tree."""
    return lambda: shell().window(name)


OWN = {
    "y.sketch": sketch, "y.extrude": extrude, "y.cut": lambda: extrude(True), "y.revolve": revolve, "y.groove": lambda: revolve(True), "y.sweep": sweep,
    "y.sweepcut": lambda: sweep(True), "y.loft": loft, "y.loftcut": lambda: loft(True), "y.helix": helix, "y.helixcut": lambda: helix(True), "PartDesign_Hole": hole,
    "PartDesign_Fillet": dress("PartDesign_Fillet"), "PartDesign_Chamfer": dress("PartDesign_Chamfer"), "PartDesign_Thickness": dress("PartDesign_Thickness"),
    "PartDesign_Draft": dress("PartDesign_Draft"), "y.combine": combine, "y.move": move, "y.turn": lambda: move("turn"), "y.visible": visible, "y.line": line, "y.finish": finish,
    "y.views": views, "y.shapes": shapes, "y.projection": projection, "y.origin": lambda: viewport.toggle_origin(), "y.sketches": lambda: viewport.toggle_sketches(),
    "y.orbit": lambda: shell().nav.mode("orbit"), "y.pan": lambda: shell().nav.mode("pan"), "y.look": lambda: shell().nav.menu(), "y.grid": lambda: shell().nav.grid.click(), "y.edit": open_chosen, "y.repeat": repeat_last,
    "y.home": lambda: camera.home(), "Std_ViewFitAll": lambda: camera.fit(), "Std_ViewFitSelection": fit_selection, "y.theme": switch_theme, "Std_New": new_design,
    **{n: repeat(n) for n in ("PartDesign_Mirrored", "PartDesign_LinearPattern", "PartDesign_PolarPattern", "PartDesign_PathPattern", "PartDesign_PointPattern", "PartDesign_MultiTransform")}, "PartDesign_CircularPattern": rings, "Std_Undo": undo, "Std_Redo": redo,
    **{f"y.{n}": window(n) for n in ("settings", "params", "section", "keys", "classictree")},
    "Std_DlgPreferences": lambda: preferences.show(),
    "y.welcome": welcome.show, "y.update": updates.show, "y.normal": lambda: soon(guest.off), "y.fullscreen": lambda: shell().classic.large(),
    "y.bed": printing.bed_menu, "y.laydown": printing.lay_down, "y.seat": printing.seat, "y.printcheck": window("printcheck"), "y.slicer": printing.to_slicer,
    "y.stl": lambda: printing.save("stl"), "y.3mf": lambda: printing.save("3mf"), "y.facedxf": lambda: flat.save("dxf"), "y.facesvg": lambda: flat.save("svg"),
}
OWN |= jobs.table()
commands.set_hook(run)
