"""The sample part of the program (Eksen/freecad/eksen/sample.py), also for a FreeCAD without Eksen: the pictures of before and after need it."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("eksen_sample", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Eksen", "freecad", "eksen", "sample.py"))
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
build = _module.build
