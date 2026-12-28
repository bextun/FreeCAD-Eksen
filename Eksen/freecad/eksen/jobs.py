"""Assembly, drawing and machining: FreeCAD's commands, plus whatever they silently need (an open assembly, a sheet, a job)."""
import os
import re

import FreeCAD as App
import FreeCADGui as Gui
import Part

from . import commands, objects, state
from .camera import camera
from .core import guard, params, path, soon, tr, turkish
from .events import bus

V = App.Vector


def shell():
    from .shell import shell as s
    return s


def flows():
    from . import flows as f
    return f


def say(*a, **k):
    shell().say(*a, **k)


def start(native):
    c = commands.get(native)
    shell().card.host.note_command(c)
    if not commands.wake(c.native) or flows().ready(c.native):
        commands.run_native(c.native, c.index)
        if native in AFTER:
            say(tr(AFTER[native]), "ipucu", ms=5000)


AFTER = {"Assembly_SolveAssembly": "Parçalar bağlantılara göre yerine oturtuldu.", "TechDraw_Balloon": "Balonu koymak istediğin yere tıkla."}


# ---------------------------------------------------------------- assembly
def assembly():
    """The assembly that is open; if there is none, it is opened or made."""
    if state.doc() is None:
        flows().new_design()
    every = [o for o in state.doc().Objects if state.is_a(o, "Assembly::AssemblyObject")]
    if state.open_object() in every:
        return state.open_object()
    if every:
        every[0].ViewObject.doubleClicked()
        return every[0]
    known = {o.Name for o in state.doc().Objects}
    commands.run_native("Assembly_CreateAssembly")
    a = next((o for o in state.doc().Objects if o.Name not in known and state.is_a(o, "Assembly::AssemblyObject")), None)
    if a is not None:
        a.Label = objects.next_label(state.doc(), tr("Montaj"))
    return a


def new_assembly():
    if any(state.is_a(o, "Assembly::AssemblyObject") for o in state.doc().Objects) if state.doc() else False:
        start("Assembly_CreateAssembly")
    elif assembly() is not None:
        say(tr("Montaj hazır. Şimdi parçaları getir."), "tamam", action=tr("Parça ekle"), run=lambda: flows().run("Assembly_Insert"), ms=7000)


_inserting = [None]     # (assembly, names of the parts it had) while parts are being added


def parts_of(a):
    return [o for o in a.Group if state.is_a(o, "App::Link", "Assembly::AssemblyLink")]


def insert():
    a = assembly()
    if a is not None:
        _inserting[0] = (a, {o.Name for o in parts_of(a)})
        start("Assembly_Insert")


@guard
def beside():
    """FreeCAD puts every new part on the origin, inside the one before; we put it next to the others."""
    if _inserting[0] is None:
        return
    a, known = _inserting[0]
    try:
        if shell().card.dialog is None or state.doc() is not a.Document:
            _inserting[0] = None
            return
        new = [o for o in parts_of(a) if o.Name not in known]
        for o in new:
            old = [x.Shape.BoundBox for x in parts_of(a) if x.Name in known and x.Shape.BoundBox.isValid()]
            known.add(o.Name)
            again = re.fullmatch(r"(.*\D)\d{3}", o.Label)        # "Ayak001" is the second "Ayak"
            if again and any(x.Label == again[1] for x in parts_of(a)):
                n = 2
                while any(x.Label == f"{again[1]} {n}" for x in a.Document.Objects):
                    n += 1
                o.Label = f"{again[1]} {n}"
            box = o.Shape.BoundBox
            if box.isValid() and any(box.intersect(x) for x in old):
                gap = max(box.XLength, 1) * .15
                o.Placement.Base = o.Placement.Base + V(max(x.XMax for x in old) + gap - box.XMin, 0, 0)
        if new:
            camera.fit()
    except ReferenceError:      # the document was closed
        _inserting[0] = None


bus.structure.connect(beside)


def in_assembly(native, parts=0):
    def go():
        a = assembly()
        if a is None:
            return
        n = sum(1 for o in a.Group if not o.TypeId.startswith(("Assembly::JointGroup", "App::Origin", "Assembly::")) or o.TypeId == "Assembly::AssemblyLink")
        if n < parts:
            say(tr("Bağlamak için montajda en az iki parça gerekir.") if parts > 1 else tr("Montajda henüz parça yok."), "ipucu",
                action=tr("Parça ekle"), run=lambda: flows().run("Assembly_Insert"), ms=7000)
            return
        start(native)
    return go


# ---------------------------------------------------------------- drawing
STEPS = (100, 50, 20, 10, 5, 2, 1, .5, .2, .1, .05, .02, .01, .005, .002, .001)


def pages():
    return [o for o in state.doc().Objects if state.is_a(o, "TechDraw::DrawPage")] if state.doc() else []


def open_page():
    """The sheet in front, or None."""
    w = shell().mdi.currentSubWindow()
    if w is None or w.widget() is None or "MDIViewPage" not in w.widget().metaObject().className():
        return None
    v = Gui.ActiveDocument.ActiveView if Gui.ActiveDocument else None
    return v.getPage() if hasattr(v, "getPage") else None


def page(show=True):
    """A sheet to work on: the one in front, the newest one, or a new one."""
    p = open_page()
    if not show:
        p = p or (pages() or [None])[-1] or new_page(False)
        for w in shell().mdi.subWindowList():       # FreeCAD misplaces a group of views that is made while its sheet is open
            if w.widget() is not None and "MDIViewPage" in w.widget().metaObject().className() and w.widget().windowTitle().startswith(p.Label):
                w.close()
        return p
    if p is not None:
        return p
    every = pages()
    if every:
        every[-1].ViewObject.show()
        every[-1].ViewObject.doubleClicked()
        return every[-1]
    return new_page()


def number_pages():
    every = pages()
    for i, p in enumerate(every):
        texts = dict(p.Template.EditableTexts) if p.Template is not None else {}
        if re.fullmatch(r"\d+ / \d+", texts.get("sheet_number", "")):      # not when the user wrote something of their own
            texts["sheet_number"] = f"{i + 1} / {len(every)}"
            p.Template.EditableTexts = texts


def new_page(show=True):
    d = state.doc()
    d.openTransaction(tr("Yeni sayfa"))
    p = d.addObject("TechDraw::DrawPage", "Page")
    p.Label = objects.next_label(d, tr("Sayfa"))
    t = d.addObject("TechDraw::DrawSVGTemplate", "Template")
    t.Label = tr("Antet")
    file = params("Mod/TechDraw/Files").GetString("TemplateFile", "")
    if not os.path.isfile(file):
        file = path("data", "sheets", "tr" if turkish() else "en", "A4.svg")
    t.Template = file
    p.Template = t
    d.recompute()
    number_pages()
    d.commitTransaction()
    if show:
        p.ViewObject.doubleClicked()
    return p


@guard
def fit_page(sub):
    """A sheet that is opened for the first time fills the window."""
    w = sub.widget() if sub is not None else None
    if w is not None and "MDIViewPage" in w.metaObject().className() and not w.property("eksenFitted"):
        w.setProperty("eksenFitted", True)
        soon(fit_front, 60)


@guard
def fit_front():
    v = Gui.ActiveDocument.ActiveView if Gui.ActiveDocument else None
    if hasattr(v, "getPage"):
        v.fitAll()


def shown_solids():
    """What a view shows: the selected or else all visible parts."""
    p = state.Picked()
    out = []
    for o in p.objects + [x for x, _ in p.faces + p.edges]:
        o = state.body_of(o) or o
        if o not in out and hasattr(o, "Shape") and not o.Shape.isNull() and not o.TypeId.startswith("TechDraw::"):
            out.append(o)
    return out or solids()


def solids():
    """Every part that is in sight; an assembly counts as one."""
    f, d = flows(), state.doc()
    whole = [o for o in d.Objects if state.is_a(o, "Assembly::AssemblyObject") and not Part.getShape(o).isNull()]      # an empty one is nothing to draw
    return whole or [o for o in d.Objects if o.Visibility and (state.is_body(o) and o not in state.tools(d) and f.solid(o) or f.loose_solid(o))]


def nothing_to_draw():
    say(tr("Sayfaya koyacak bir parça yok. Önce bir gövde yap ya da göster."), "ipucu", ms=6000)


def three_views():
    """Front, top and side view, aligned, with the largest usual scale that fits the sheet, and a small picture in space."""
    if state.doc() is None or not (solids := shown_solids()):
        nothing_to_draw()
        return
    p = page(show=False)
    d = p.Document
    box = App.BoundBox()
    for o in solids:
        box.add(Part.getShape(o).BoundBox)      # an assembly has no shape of its own
    w, dep, h = box.XLength, box.YLength, box.ZLength
    pw, ph = float(p.PageWidth), float(p.PageHeight)
    left, right, low, high, gap = 24, 14, 46, 14, 16      # millimetres on paper; the title block sits below
    room_w, room_h = pw - left - right - gap, ph - low - high - gap
    want = min(room_w / max(w + dep, 1e-6), room_h / max(h + dep, 1e-6)) * .92
    scale = next((s for s in STEPS if s <= want), STEPS[-1])
    d.openTransaction(tr("Üç görünüş"))
    g = d.addObject("TechDraw::DrawProjGroup", "ProjGroup")
    g.Label = objects.next_label(d, tr("Görünüşler"))
    p.addView(g)
    g.Source = solids
    g.ScaleType, g.Scale = "Custom", scale
    g.ProjectionType = "First angle"
    g.addProjection("Front")
    g.Anchor.Direction, g.Anchor.RotationVector = V(0, -1, 0), V(1, 0, 0)
    if hasattr(g.Anchor, "XDirection"):
        g.Anchor.XDirection = V(1, 0, 0)
    g.Anchor.recompute()
    g.AutoDistribute = True
    g.spacingX = g.spacingY = gap
    names = {"Front": tr("Ön"), "Top": tr("Üst"), "Left": tr("Sol"), "FrontTopRight": tr("Uzaydan")}
    for n in ("Left", "Top"):
        g.addProjection(n)
    g.X = left + room_w / 2 + gap / 2 - (dep * scale + gap) / 2
    g.Y = low + room_h / 2 + gap / 2 + (dep * scale + gap) / 2
    d.recompute()
    for v in g.Views:
        v.Label = names.get(v.Type, v.Label)
    iso = d.addObject("TechDraw::DrawViewPart", "View")
    iso.Label = names["FrontTopRight"]
    p.addView(iso)
    iso.Source = solids
    iso.Direction, iso.XDirection = V(1, -1, 1).normalize(), V(1, 1, 0).normalize()
    small = next((s for s in STEPS if s <= min(dep * scale / max(box.DiagonalLength, 1e-6) * 1.5, scale)), scale)
    iso.ScaleType, iso.Scale = "Custom", small
    iso.X = float(g.X) + (w + dep) * scale / 2 + gap
    iso.Y = float(g.Y) - (h + dep) * scale / 2 - gap
    text = f"{shown(scale)}:1" if scale >= 1 else f"1:{shown(1 / scale)}"
    p.Scale = scale     # for whatever is put on this sheet later
    texts = dict(p.Template.EditableTexts)
    if "scale" in texts:
        texts["scale"] = text.replace(":", " : ")
        p.Template.EditableTexts = texts
    d.recompute()
    d.commitTransaction()
    Gui.Selection.clearSelection()
    p.ViewObject.doubleClicked()
    say(tr("Görünüşler hazır, ölçek {}. Ölçü için bir çizgiye tıkla, D'ye bas.").format(text), "tamam", ms=7000)


def shown(x):
    from .widgets import shown as s
    return s(x)


def one_view(native):
    def go():
        if state.doc() is None or not (solids := shown_solids()):
            nothing_to_draw()
            return
        page()
        Gui.Selection.clearSelection()
        for o in solids:
            Gui.Selection.addSelection(o)
        start(native)
    return go


def on_page(native, view=False):
    """Tools that write on a sheet; most of them want a view to work with."""
    def go():
        every = pages()
        if not every:
            say(tr("Önce bir çizim sayfası gerekir."), "ipucu", action=tr("Üç görünüş yap"), run=lambda: flows().run("TechDraw_ProjectionGroup"), ms=7000)
            return
        p = page()
        views = [o for o in p.Views if state.is_a(o, "TechDraw::DrawViewPart", "TechDraw::DrawProjGroup")]
        if view and not views:
            say(tr("Sayfada henüz görünüm yok."), "ipucu", action=tr("Üç görünüş yap"), run=lambda: flows().run("TechDraw_ProjectionGroup"), ms=7000)
            return
        start(native)
    return go


# (command, what to click first)
DIMENSIONS = {"TechDraw_LengthDimension": "Ölçülecek kenara tıkla, sonra yeniden bas.", "TechDraw_DiameterDimension": "Bir daireye tıkla, sonra yeniden bas.",
              "TechDraw_RadiusDimension": "Bir yaya tıkla, sonra yeniden bas.", "TechDraw_AngleDimension": "Ctrl ile iki çizgi seç, sonra yeniden bas.",
              "TechDraw_CenterLineGroup": "Bir yüze ya da iki çizgiye tıkla, sonra yeniden bas.", "TechDraw_Hatch": "Doldurulacak yüze tıkla, sonra yeniden bas.",
              "TechDraw_ExtensionCircleCenterLines": "Bir ya da birkaç daireye tıkla, sonra yeniden bas.", "TechDraw_SectionView": "Kesilecek görünümü seç, sonra yeniden bas.",
              "TechDraw_DetailView": "Büyütülecek görünümü seç, sonra yeniden bas.", "TechDraw_Balloon": "Numara verilecek görünümü seç, sonra yeniden bas."}


def needs_pick(native):
    """FreeCAD opens an error window when nothing fitting is selected; we say what to click."""
    ready = on_page(native, view=True)

    def go():
        if pages() and open_page() is not None:
            p = state.doc()
            views = [v for o in open_page().Views for v in ([o] if state.is_a(o, "TechDraw::DrawViewPart") else getattr(o, "Views", []))]
            if native in ("TechDraw_SectionView", "TechDraw_DetailView", "TechDraw_Balloon") and len(views) == 1 and not Gui.Selection.getSelection(p.Name):
                Gui.Selection.addSelection(views[0])
            if views and not any(s.Object.TypeId.startswith("TechDraw::") for s in Gui.Selection.getSelectionEx(p.Name)):
                say(tr(DIMENSIONS[native]), "ipucu", ms=6000)
                return
        ready()
    return go


# ---------------------------------------------------------------- machining
def job():
    return next((o for o in state.doc().Objects if hasattr(o, "SetupSheet") and hasattr(o, "Operations")), None) if state.doc() else None


def new_job():
    if state.doc() is None or not (solids := shown_solids()):
        say(tr("İşlenecek bir parça yok. Önce bir gövde yap ya da göster."), "ipucu", ms=6000)
        return
    Gui.Selection.clearSelection()
    for o in solids:
        Gui.Selection.addSelection(o)
    start("CAM_Job")


def with_job(native):
    def go():
        if job() is None:
            say(tr("Önce bir iş kurulur: parça, ham malzeme ve takım."), "ipucu", action=tr("Yeni iş"), run=lambda: flows().run("CAM_Job"), ms=7000)
            return
        start(native)
    return go


def table():
    """{command: what we do for it}"""
    joints = [c.id for c in commands.BY_ID.values() if c.id.startswith("Assembly_CreateJoint")]
    cam = [c.id for c in commands.BY_ID.values() if c.id.startswith("CAM_") and c.id not in ("CAM_Job", "CAM_ToolBitDock")]
    return {
        "Assembly_CreateAssembly": new_assembly, "Assembly_Insert": insert, "Assembly_InsertNewPart": in_assembly("Assembly_InsertNewPart"),
        **{j: in_assembly(j, 2) for j in joints}, **{n: in_assembly(n, 1) for n in ("Assembly_ToggleGrounded", "Assembly_SolveAssembly", "Assembly_CreateView", "Assembly_CreateSimulation",
                                                                                 "Assembly_CreateBom", "Assembly_CreateSnapshot")},
        "TechDraw_PageDefault": lambda: new_page() if state.doc() else flows().need_sketch(tr("Çizim sayfası")), "TechDraw_ProjectionGroup": three_views, "TechDraw_View": one_view("TechDraw_View"),
        **{n: needs_pick(n) for n in DIMENSIONS}, "TechDraw_Dimension": on_page("TechDraw_Dimension", True), "TechDraw_BrokenView": on_page("TechDraw_BrokenView", True),
        **{n: on_page(n) for n in ("TechDraw_Annotation", "TechDraw_LeaderLine", "TechDraw_WeldSymbol", "TechDraw_SurfaceFinishSymbols", "TechDraw_HoleShaftFit", "TechDraw_ExportPagePDF",
                                   "TechDraw_ExportPageDXF", "TechDraw_ExportPageSVG", "TechDraw_PrintAll", "TechDraw_ActiveView")},
        "CAM_Job": new_job, **{n: with_job(n) for n in cam},
    }
