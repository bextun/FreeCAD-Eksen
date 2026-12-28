"""FreeCAD runs this file while it starts."""
import FreeCAD as App

NEEDS = (26, 3)     # the same as in package.xml


def _begin():
    if tuple(int(x) for x in App.Version()[:2]) < NEEDS:
        App.Console.PrintWarning("FreeCAD Eksen needs FreeCAD %d.%d or newer.\n" % NEEDS)
        return
    from . import guest
    try:
        if guest.enter():
            from .shell import begin
            begin()
    except Exception:
        guest.give_up()
        raise


try:
    _begin()
except Exception:
    import traceback
    App.Console.PrintError("FreeCAD Eksen could not start:\n" + traceback.format_exc() + "\n")
