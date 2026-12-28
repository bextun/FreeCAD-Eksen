"""All settings in one file: what goes in, what stays out, and that they work at once when they come back."""
import json

from kit import *


def job():
    from freecad.eksen import carry, commands, core, layouts, purpose, settings, theme
    from freecad.eksen.shell import shell
    from freecad.eksen.theme import T as colors
    import sample_part
    sample_part.build(); yield 300
    P = core.params
    file = C + "/a.json"

    # ---- someone has set everything their own way
    dark = colors.dark
    layouts.choose("solidworks"); layouts.change("L", "orbit"); layouts.change("[Space]+X1", "pan"); layouts.change("X2!", "Std_Undo"); layouts.set_key("y.extrude", "J")
    theme.choose("light" if dark else "dark"); purpose.choose("print")
    core.set_pref("ToolNames", False); shell.ribbon.names()
    settings.show_grid(False)
    P("Units").SetInt("UserSchema", 3); App.Units.setSchema(3)
    P("Mod/Part").SetFloat("MeshDeviation", .05)
    P("Document").SetString("prefAuthor", "Ayşe Yılmaz")
    P("Document").SetString("prefSomewhere", "/srv/ayse/gizli")
    core.set_pref("ExportFolder", "/srv/ayse/parts")
    core.set_pref("Recent", "abc")
    yield 200
    mouse, height = layouts.mouse(), shell.ribbon.height()
    carry.write(file)
    with open(file, encoding="utf-8") as f:
        text = f.read()
    data = json.loads(text)
    check("nothing of the person is in it", not any(w in text for w in ("Ayşe", "ayse", "abc", "ExportFolder", os.path.expanduser("~"))))
    check("the settings are", data["settings"]["Mod/Eksen"]["Layout"] == ["String", "solidworks"] and "X2!" in data["settings"]["Mod/Eksen/Mice"]["solidworks"][1] and data["settings"]["Mod/Eksen/Keys"]["y.extrude"] == ["String", "J"] and "Units" in data["settings"], list(data["settings"]))

    # ---- another computer: everything as it came
    def fresh():
        layouts.reset_keys(); layouts.forget(); layouts.choose("fusion"); theme.choose("dark" if dark else "light"); purpose.choose("all")
        core.set_pref("ToolNames", True); shell.ribbon.names(); settings.show_grid(True)
        P("Units").SetInt("UserSchema", 0); App.Units.setSchema(0)
        P("Mod/Part").RemFloat("MeshDeviation")
        P("Document").SetString("prefAuthor", "Can")
    fresh(); yield 250
    page = settings.Settings(shell.box); page.open("files"); yield 250
    grab("page")
    check("both buttons are there", all(shell.mw.findChild(QtWidgets.QWidget, n).isVisible() for n in ("setSend", "setFetch")))
    carry.take(file); yield 500
    check("theme", colors.dark != dark)
    check("mouse and keys", layouts.current().id == "solidworks" and layouts.mouse() == mouse and commands.get("y.extrude").key == "J", layouts.mouse(), mouse)
    check("purpose, bar and grid", purpose.current().id == "print" and shell.ribbon.height() == height and not shell.nav.grid.isChecked())
    check("units and FreeCAD's settings", App.Units.getSchema() == 3 and abs(P("Mod/Part").GetFloat("MeshDeviation") - .05) < 1e-9)
    check("the name stays that of the person here", P("Document").GetString("prefAuthor") == "Can")
    check("the page shows what counts now", bool(settings._open) and settings._open[0] is not page and settings._open[0].isVisible())
    toast = shell.toast
    p = toast.action.mapTo(shell.mw, toast.action.rect().center())
    check("a notice with a way back, and nothing lies on it", toast.isVisible() and shell.mw.childAt(p) is toast.action, shell.mw.childAt(p))
    grab("taken")
    settings.close(); yield 150
    check("it stays when the page closes", toast.isVisible() and toast.parentWidget() is shell.stage)
    click(toast.action); yield 500
    check("one click brings the old ones back", colors.dark == dark and layouts.current().id == "fusion" and commands.get("y.extrude").key == "E" and purpose.current().id == "all" and shell.nav.grid.isChecked()
          and App.Units.getSchema() == 0 and shell.ribbon.height() > height)
    check("what was not set before is not set again", "MeshDeviation" not in P("Mod/Part").GetFloats())
    settings.close(); yield 100

    # ---- the mouse of FreeCAD
    layouts.choose("freecad", "Touchpad"); carry.write(file); layouts.choose("fusion"); yield 60
    carry.put(carry.read(file)); yield 150
    check("FreeCAD's own mouse as well", layouts.current().id == "freecad" and layouts.style() == "Touchpad", layouts.current().id, layouts.style())
    layouts.choose("fusion")

    # ---- files that are none
    with open(C + "/b.json", "w", encoding="utf-8") as f:
        f.write('{"a": 1}')
    with open(C + "/c.json", "wb") as f:
        f.write(bytes(range(256)))
    check("other files are refused", carry.read(C + "/b.json") is None and carry.read(C + "/c.json") is None and carry.read(C + "/none.json") is None)
    evil = {carry.MARK: 1, "settings": {
        "General": {"AutoloadModule": ["String", "X"], "Language": ["String", "German"]}, "Macro": {"MacroPath": ["String", "/tmp"]}, "Mod/Eksen/../Macro": {"a": ["Int", 1]},
        "Mod/CAM": {"ToolPath": ["String", "x"], "Good": ["Bool", True], "Place": ["String", "C:\\x"], "Url": ["String", "https://a.b"]},
        "View": {"AntiAliasing": ["Int", 2 ** 40], "Gradient": ["Int", True], "MarkerSize": ["Int", 9]}, "Mod/Eksen": {"Slicer": ["String", "x"], "OwnMouse": ["String", "[1"], "Layout": ["String", "own"]}}}
    with open(file, "w", encoding="utf-8") as f:
        json.dump(evil, f)
    got = carry.read(file)
    check("only settings come in, no places and no programs", got == {"General": {"Language": ["String", "German"]}, "Mod/CAM": {"Good": ["Bool", True]}, "View": {"MarkerSize": ["Int", 9]},
                                                                    "Mod/Eksen": {"OwnMouse": ["String", "[1"], "Layout": ["String", "own"]}}, got)
    before = carry.collect()
    del got["General"]
    carry.put(got); yield 150
    check("a broken mouse in it does no harm", layouts.current().id == "own" and layouts.mouse()["M"] and shell.stage.isVisible())
    carry.put(before, instead_of=got); yield 150
    check("back again", layouts.current().id == "fusion")


test(job)
