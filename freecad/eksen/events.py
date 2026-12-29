"""One place that listens to FreeCAD and tells our parts what changed, at most once per turn of the event loop."""
import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore
from PySide6.QtCore import Signal

from .core import Later, guard

STRUCTURE = {"Group", "Tip", "BaseFeature", "Profile", "Originals", "AttachmentSupport", "Sections", "Spine"}
FACE = {"Label", "Visibility", "Suppressed", "Label2"}


class _Refresh(QtCore.QObject):
    """Whenever FreeCAD refreshes its buttons it asks the view in front for its camera. The view of a design that is closing at that very moment has
    none any more: FreeCAD throws an error, and on macOS the whole program goes down with it. Such a round is left out; the next one comes at once."""

    def eventFilter(self, _, e):
        if e.type() != QtCore.QEvent.Type.Timer:
            return False
        try:
            v = Gui.getMainWindow().getActiveWindow()
            return v is not None and hasattr(v, "getCameraNode") and v.getCameraNode() is None
        except Exception:
            return False


class Bus(QtCore.QObject):
    structure = Signal()        # objects of the active document came, went or changed places
    gone = Signal(object)       # this object is about to be deleted, at once; None: a whole document
    fresh = Signal(object)       # an object was just made; FreeCAD has not computed it yet
    faces = Signal(set)         # names whose label or visibility changed
    recomputed = Signal()       # the model was computed anew
    selection = Signal()
    editing = Signal(object)    # the view provider that is open for editing, or None
    document = Signal()         # another document is active, or none
    title = Signal()            # name, path or "modified" of a document changed
    view = Signal()             # another window (3D view, drawing, table) is active
    resized = Signal()          # the 3D view has another size
    workbench = Signal(str)
    task = Signal()             # a task panel opened or closed
    theme = Signal()
    keys = Signal()             # other mouse and keys were chosen
    purpose = Signal()          # another kind of work was chosen

    def __init__(self):
        super().__init__()
        self._names = set()
        self._structure = Later(self.structure.emit, 15, self)
        self._faces = Later(self._send_faces, 15, self)
        self._recomputed = Later(self.recomputed.emit, 15, self)
        self._selection = Later(self.selection.emit, 0, self)
        self._document = Later(self.document.emit, 0, self)
        self._title = Later(self.title.emit, 30, self)
        self.open = None    # view provider in edit
        self._app = self._gui = self._sel = None

    def _send_faces(self):
        names, self._names = self._names, set()
        self.faces.emit(names)

    def listen(self):
        self._app, self._gui, self._sel = _AppSide(self), _GuiSide(self), _Selection(self)
        App.addDocumentObserver(self._app)
        Gui.addDocumentObserver(self._gui)
        Gui.Selection.addObserver(self._sel)
        timer = Gui.getMainWindow().findChild(QtCore.QTimer, "activityTimer")
        if timer is not None:
            self._refresh = _Refresh(self)
            timer.installEventFilter(self._refresh)

    def deaf(self):
        for stop, who in ((App.removeDocumentObserver, self._app), (Gui.removeDocumentObserver, self._gui), (Gui.Selection.removeObserver, self._sel)):
            if who is not None:
                guard(stop)(who)
        self._app = self._gui = self._sel = None


bus = Bus()


def _active(doc):
    a = App.ActiveDocument
    return a is not None and doc is not None and a.Name == doc.Name


class _AppSide:
    def __init__(self, b):
        self.b = b

    @guard
    def slotCreatedObject(self, o):
        self.b.fresh.emit(o)
        self.b._structure()

    @guard
    def slotDeletedObject(self, o):
        if o.TypeId == "Assembly::AssemblyObject" and self.b.open is not None and self.b.open == o.ViewObject:      # for instance undone while it is open; FreeCAD's own side hears of it after us
            from .state import leave_assembly
            leave_assembly()
        self.b.gone.emit(o)
        self.b._structure()

    def slotChangedObject(self, o, prop):
        if prop in FACE:
            self.b._names.add(o.Name)
            self.b._faces()
            if prop == "Label":
                self.b._title()
        elif prop in STRUCTURE:
            self.b._structure()

    def slotRecomputedDocument(self, d):
        self.b._recomputed()

    def slotCreatedDocument(self, d):
        self.b._document()
        self.b._title()

    @guard
    def slotDeletedDocument(self, d):
        self.b.gone.emit(None)
        self.b._structure()
        self.b._document()
        self.b._title()

    def slotActivateDocument(self, d):
        self.b._document()

    def slotRelabelDocument(self, d):
        self.b._title()

    def slotFinishSaveDocument(self, d, name):
        self.b._title()

    def slotUndoDocument(self, d):
        self.b._structure()
        self.b._recomputed()

    slotRedoDocument = slotUndoDocument

    def slotCommitTransaction(self, d):
        self.b._title()


class _GuiSide:
    def __init__(self, b):
        self.b = b

    @guard
    def slotInEdit(self, vp):
        self.b.open = vp
        self.b.editing.emit(vp)

    @guard
    def slotResetEdit(self, vp):
        self.b.open = None
        self.b.editing.emit(None)


class _Selection:
    def __init__(self, b):
        self.b = b

    def addSelection(self, *a):
        self.b._selection()

    def removeSelection(self, *a):
        self.b._selection()

    def setSelection(self, *a):
        self.b._selection()

    def clearSelection(self, *a):
        self.b._selection()
