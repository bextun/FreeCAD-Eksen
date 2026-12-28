"""FreeCAD runs this file while it starts."""
import FreeCAD as App

try:
    from .shell import begin
    begin()
except Exception:
    import traceback
    App.Console.PrintError("FreeCAD Eksen could not start:\n" + traceback.format_exc() + "\n")
