"""The language of the system reaches every text; EKSEN_LANG=de (or another) takes the pictures in it."""
from kit import *


def job():
    from freecad.eksen import commands, core, flows, sample
    from freecad.eksen.shell import shell
    p = App.ParamGet("User parameter:BaseApp/Preferences/General")
    was = p.GetString("Language", "")
    try:
        for name, code in {"German": "de", "Portuguese": "pt-BR", "Chinese (Simplified)": "zh-CN", "Chinese (Traditional)": "en", "Turkish": "tr", "Klingon": "en"}.items():
            p.SetString("Language", name)
            check(f"{name} is read as {code}", core.language() == code, core.language())
    finally:
        p.SetString("Language", was) if was else p.RemString("Language")
    check("search without accents", core.fold("Équidistance Größe Işık łuk") .startswith("equidistance gro"), core.fold("Équidistance Größe Işık łuk"))
    for code in ("de", "fr", "es", "pt-BR", "it", "pl", "ru", "zh-CN", "ja"):
        f = core.path("data", "languages", code + ".json")
        check(f"{code} is there", os.path.exists(f))
    if os.environ.get("EKSEN_LANG"):
        check("the program speaks it", core.language() == os.environ["EKSEN_LANG"] and commands.BY_ID["y.extrude"].name != "Extrude", (core.language(), commands.BY_ID["y.extrude"].name))
    d, b, r = sample.build(finished=False, tr=core.tr); yield 500
    grab("model")
    for tab in ("sketch", "surface", "assembly", "drawing", "make", "print"):
        shell.ribbon.pick(tab); yield 700
        grab("tab-" + tab)
    shell.ribbon.pick("solid"); yield 700
    from freecad.eksen.camera import camera
    camera.home(0); yield 100
    Gui.Selection.addSelection(d.Name, r["e5"].Name)
    flows.run("y.extrude"); yield 900
    grab("card")
    shell.card.accept(); yield 500
    click(shell.header.settings); yield 900
    grab("settings")


test(job)
