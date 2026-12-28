"""An installed FreeCAD Eksen, started like a person starts it (tests/installed.py). Any language, its own settings folder."""
from kit import *


def job():
    from freecad.eksen.shell import shell
    import sample_part
    main, home = Gui.getMainWindow(), os.path.realpath(os.environ["EKSEN_HOME"])
    check("our name in the title", "FreeCAD Eksen" in main.windowTitle(), main.windowTitle())
    check("our icon", not main.windowIcon().isNull())
    check("the interface is there", shell.ready and shell.header.isVisible() and shell.ribbon.isVisible() and shell.start.isVisible())
    check("its own settings", os.path.realpath(App.getUserAppDataDir()).startswith(home), App.getUserAppDataDir())
    grab("start")
    sample_part.build(); yield 1200
    check("a design can be shown", shell.hands.gl is not None and shell.hands.gl.isVisible() and not shell.start.isVisible())
    grab("design")


test(job, 1500)
