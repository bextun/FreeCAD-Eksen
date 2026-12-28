"""New versions: what GitHub's answer leads to, fetching and checking, what the installer says on the way, and the page that shows all of it."""
import hashlib
import io
import json
import shutil
import tarfile
import time

from kit import *

SCRIPT = """#!/bin/bash
[ "$1" = prepare ] || exit 0
[ -z "${PYTHONHOME:-}" ] || { echo "not clean" >&2; exit 1; }
D=$(dirname "$0"); printf '%0500d' 0 > "$D/big"; echo "@fetch 1000 $D/big"; sleep .6; echo "@unpack"; sleep .3
WORDS
"""


def job():
    from freecad.eksen import core, settings, updates
    from freecad.eksen.shell import shell
    u, B = shell.updates, updates.WINDOWS
    check("newer or not", updates.newer("0.10.0", "0.9.9") and updates.newer("1.0", "0.9.9") and not updates.newer("0.1", "0.1.0") and not updates.newer("0.1.0", "0.1.0"))
    check("the news of this version", len(updates.notes()) > 2, updates.notes())
    check("running from its source nothing is offered", not updates.own()[1] and not u.possible())
    updates.own = lambda: ("0.1.0", "abc")
    os.environ["EKSEN_START"] = __file__ if "__file__" in globals() else os.environ["EKSEN_SCRIPT"]
    folder = C + "/release"
    shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder)
    updates.SOURCE = QtCore.QUrl.fromLocalFile(folder).toString()
    updates.FREECAD = "https://127.0.0.1:9/nothing"

    def release(version, words="exit 0", harm=False):
        f = f"{folder}/{updates.FILE}"
        if B:
            open(f, "wb").write(b"MZ" + bytes(200000))
        else:
            with tarfile.open(f, "w:gz") as t:
                for n in ("linux.sh", "mac.sh"):
                    b = SCRIPT.replace("WORDS", words).encode()
                    i = tarfile.TarInfo(n); i.size = len(b); i.mode = 0o755
                    t.addfile(i, io.BytesIO(b))
        data = open(f, "rb").read()
        json.dump({"version": version, "freecad": "26.3", "date": "2027-01-01", "notes": {"en": ["One thing", "Another"], "tr": ["Bir şey", "Bir başkası"]},
                   "files": {updates.FILE: [hashlib.sha256(data + (b"x" if harm else b"")).hexdigest(), len(data)]}}, open(folder + "/latest.json", "w"))

    def until(*states, ms=8000):
        t = time.time()
        while u.state not in states and (time.time() - t) * 1000 < ms:
            yield 30

    page = settings.Settings(shell.box); page.open("update"); yield 150
    card = page.findChild(settings.Version)
    button = card.button
    grab("sayfa")
    check("it says what runs", "0.1.0" in card.name.text() and updates.freecad() in card.line.text(), card.name.text(), card.line.text())
    click(button); yield from until("trouble")
    check("nothing published yet", u.state == "trouble" and not u.found and card.line.text() == core.tr("Henüz yayımlanmış bir sürüm yok."), u.state, u.trouble)
    open(folder + "/latest.json", "w").write("<html>"); click(button); yield 60; yield from until("trouble")
    check("nonsense is not believed", u.trouble == core.tr("GitHub'dan beklenmedik bir yanıt geldi."), u.trouble)
    release("0.1.0"); click(button); yield 60; yield from until("newest")
    check("this is the newest", u.state == "newest" and not shell.header.news.isVisible())
    release("0.2.0", harm=True); click(button); yield 60; yield from until("new")
    check("a new one is told", u.state == "new" and "0.2.0" in card.line.text() and shell.header.news.isVisible(), u.state, card.line.text())
    check("with its news", card.notes.text().count("•") == 2, card.notes.text())
    grab("yeni")
    if not B:
        click(button); yield 40; yield from until("trouble")
        check("a damaged file is thrown away", u.state == "trouble" and u.trouble == core.tr("İnen dosya bozuk. Yeniden dener misin?"), u.state, u.trouble)
        release("0.2.0", words="echo 'no room' >&2; exit 1"); u.state = ""; u.ask(); yield 40; yield from until("new")
        click(button); yield 40; yield from until("trouble")
        check("the installer's own words are shown", u.trouble == "no room", u.trouble)
    release("0.2.0"); u.state = ""; u.ask(); yield 40; yield from until("new")
    seen = []
    u.changed.connect(lambda: seen.append(round(u.part, 2)))
    click(button); yield 60
    if not B:
        while u.state == "fetching" and u.part < .5:
            yield 30
        grab("hazirlik")
    yield from until("ready", "trouble")
    check("fetched, checked and made ready", u.state == "ready", u.state, u.trouble)
    check("the bar only goes on", seen == sorted(seen) and seen[-1] == 1.0 and (B or .55 < max(x for x in seen if x < .7) < .65), seen)
    yield 100
    check("a message offers the change", shell.toast.isVisible() and shell.toast.action.isVisible())
    grab("hazir")
    ran = []
    was, updates.restart = updates.restart, lambda installer=None: ran.append(installer) or True
    click(button); yield 40
    updates.restart = was
    check("the button starts it", len(ran) == 1 and os.path.exists(ran[0]), ran, sorted(os.listdir(os.path.join(C, "home", "update"))), [os.listdir(x) for x in map(os.path.dirname, ran) if os.path.isdir(x)])
    settings.close(); yield 60

    # ---- the next start
    def next_start(text, last):
        os.makedirs(updates.place(), exist_ok=True)
        if text:
            open(updates.place("result.txt"), "w", encoding="utf-8").write(text)
        core.set_pref("LastVersion", last)
        u.state, u.found = "", {}
        shell.toast.hide()
        core.set_pref("UpdateFound", ""); core.set_pref("UpdateAsked", int(time.time() / 60))
        u.begin()
    next_start("Done.\nexit 0\n", "0.0.9"); yield 60
    check("a new version says so", shell.toast.isVisible() and "0.1.0" in shell.toast.label.text() and not os.path.exists(updates.place()), shell.toast.label.text())
    next_start("5 GB boş yer gerekli\nexit 1\n", "0.1.0"); yield 60
    check("a failure too", shell.toast.isVisible() and shell.toast.label.text() == core.tr("Güncelleme olmadı, önceki sürümle devam ediyorsun."), shell.toast.label.text())
    click(shell.toast.action); yield 100
    check("with the reason", u.trouble == "5 GB boş yer gerekli" and settings._open)
    settings.close()
    next_start("", "0.1.0"); yield 60
    check("else nothing is said", not shell.toast.isVisible())
    next_start("", ""); yield 60
    check("nor the first time", not shell.toast.isVisible())

    # ---- once a day, and only for those who want it
    asked = []
    u.ask = lambda quiet=False: asked.append(quiet)
    u.daily(); check("asked today already", not asked)
    core.set_pref("UpdateAsked", int(time.time() / 60) - 1500); u.daily(); check("a day later quietly", asked == [True])
    core.set_pref("UpdateCheck", False); u.daily(); check("not for those who said no", asked == [True])
    core.set_pref("UpdateCheck", True)
    core.set_pref("UpdateFound", json.dumps({"version": "0.3.0", "notes": {}, "files": {}})); core.set_pref("UpdateAsked", int(time.time() / 60)); u.state = ""; u.daily()
    check("what was found yesterday is still known", u.state == "new" and u.found["version"] == "0.3.0")
    del u.ask
    # ---- a new FreeCAD
    u.after["freecad"] = "26.3"; check("the same FreeCAD is no news", not u.freecad)
    u.after["freecad"] = "27.1"; u.changed.emit()
    page = settings.Settings(shell.box); page.open("update"); yield 150
    check("a newer one is told", u.freecad == "27.1" and any("27.1" in p.text() and p.isVisible() for p in page.findChildren(QtWidgets.QLabel)))
    grab("freecad")
    settings.close()


test(job)
