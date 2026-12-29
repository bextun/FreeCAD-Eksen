"""Eksen as an add-on in somebody's own FreeCAD: it has to work there, and to leave every setting as it was.
    guest.py FREECAD OUTPUT [--jobs N] [case …]
FREECAD is named as for run.py. Every case has a home folder of its own; what happens inside FreeCAD is in guest_steps.py.
The case "manager" runs only when it is named: it takes the add-on from GitHub, from the branch in EKSEN_BRANCH (dev)."""
import argparse
import base64
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tests"), os.path.join(ROOT, "freecad", "eksen")]
from run import programs        # noqa: E402
import profile as settings      # noqa: E402 (ours, not Python's)

LINUX = sys.platform.startswith("linux")
PARTS = ("freecad", "package.xml", "LICENSE", "NOTICE.md")
OURS = "BaseApp/Preferences/Mod/Eksen"
# Somebody who has made FreeCAD their own. {group: {name: value}}
PERSON = {
    "Preferences/General": {"Language": "Turkish", "AutoloadModule": "PartWorkbench"},
    "Preferences/View": {"NavigationStyle": "Gui::BlenderNavigationStyle", "OrbitStyle": 1, "InvertZoom": False, "ZoomAtCursor": False, "ShowNaviCube": True, "AxisLetterColor": 0x11223344},
    "Preferences/Mod/Start": {"ShowOnStartup": False},
    "Preferences/Mod/Sketcher": {"ShowGrid": False},
    "Preferences/Shortcut": {"Std_New": "Ctrl+Alt+N"},
    "MainWindow/Toolbars": {"Macro": False, "Clipboard": False},
}


def close(name, a, b, far=16):
    """Sizes of panels that differ by a few pixels at most. (MainWindowState holds the smallest size of every panel, too.)"""
    if name == "MainWindowState":
        a, b = base64.b64decode(a), base64.b64decode(b)
        other = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]

        def number(x, i):
            return int.from_bytes(x[max(i, 0):i + 2], "big")
        return len(a) == len(b) and len(other) <= 16 and all(min(abs(number(a, j) - number(b, j)) for j in (i, i - 1)) <= far for i in other)
    if not name.startswith(("ColumnSize", "Width", "Height", "Geometry")):
        return False
    a, b = str(a).split(), str(b).split()       # Geometry: four numbers
    return len(a) == len(b) and all(abs(int(x) - int(y)) <= far for x, y in zip(a, b))


def flat(file):
    """{(group, name, kind): value} of a settings file, without what is Eksen's own."""
    out = {}

    def walk(e, path):
        for x in e:
            name = x.get("Name")
            if x.tag == "FCParamGroup":
                walk(x, f"{path}/{name}" if path else name)
            else:
                out[path, name, x.tag] = x.get("Value") if x.tag != "FCText" else x.text or ""
    walk(ET.parse(file).getroot().find("FCParamGroup"), "")
    return {k: v for k, v in out.items() if k[0] != OURS and not k[0].startswith(OURS + "/") and k[1] != "WindowStateRestored"}      # FreeCAD turns this one over at every start


def inside(a, b):
    """MainWindowState is Qt's own record of the window: which numbers in it differ, and after which name."""
    try:
        a, b = base64.b64decode(a), base64.b64decode(b)
    except (TypeError, ValueError):
        return "not there"
    names = [(m.end(), m[0].decode("utf-16-be")) for m in re.finditer(rb"(?:\x00[ -~]){4,}", a)]
    other = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
    return f"{len(a)} and {len(b)} bytes; " + ", ".join(f"{next((n for p, n in reversed(names) if p <= i), 'the window')} +{i}: {a[i]} -> {b[i]}" for i in other[:12])


def unlike(a, b):
    """What is not the same in two settings files."""
    return [f"{'/'.join(k[:2])}: " + (inside(a.get(k), b.get(k)) if k[1] == "MainWindowState" else f"{a.get(k, 'nothing')!r:.70} -> {b.get(k, 'nothing')!r:.70}")
            for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]


class Trouble(Exception):
    pass


class Case:
    """One person with their FreeCAD."""

    def __init__(self, name, freecad, out):
        self.name, self.freecad, self.folder = name, freecad, os.path.join(out, name)
        self.home, self.addon = os.path.join(self.folder, "home"), os.path.join(self.folder, "home", "Mod", "FreeCAD-Eksen")
        self.cfg, self.lines, self.n, self.starter = os.path.join(self.home, "user.cfg"), [], 0, ""
        shutil.rmtree(self.folder, ignore_errors=True)
        probe = os.path.join(self.home, "Mod", "AProbe")
        os.makedirs(probe)
        for d in ("cfg", "data"):
            os.makedirs(os.path.join(self.home, d))
        with open(os.path.join(probe, "InitGui.py"), "w", encoding="utf-8") as f:     # runs our steps at every start, also at one that Eksen makes itself
            f.write("import os\nif os.environ.get('EKSEN_STEPS'):\n    b = os.path.join(os.environ['EKSEN_PATHS'].split(os.pathsep)[0], 'boot.py')\n    exec(compile(open(b, encoding='utf-8').read(), b, 'exec'))\n")

    def say(self, ok, what, *more):
        self.lines.append(("ok    " if ok else "FAIL  ") + what)
        if not ok:
            self.lines += ["      " + str(m)[:1500] for m in more]

    def person(self, more=None):
        """Their settings, as FreeCAD itself writes them."""
        doc = ET.Element("FCParameters")
        root = ET.SubElement(doc, "FCParamGroup", Name="Root")
        for table in (PERSON, more or {}):
            for group, values in table.items():
                for name, value in values.items():
                    settings.put(root, "BaseApp/" + group, name, value, unsigned=name.endswith("Color"))
        ET.ElementTree(doc).write(self.cfg, encoding="UTF-8", xml_declaration=True)
        self.start("plain")
        self.start("plain")
        self.before = flat(self.cfg)

    def install(self, change=None):
        for p in PARTS:
            a, b = os.path.join(ROOT, p), os.path.join(self.addon, p)
            if os.path.isdir(a):
                shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__"))
            elif os.path.exists(a):
                shutil.copy(a, b)
        for file, old, new in change or ():
            f = os.path.join(self.addon, "freecad", "eksen", file)
            with open(f, encoding="utf-8") as x:
                text = x.read()
            if old not in text:
                raise Trouble(f"{file} has no {old!r}")
            with open(f, "w", encoding="utf-8") as x:
                x.write(text.replace(old, new))

    def program(self):
        """The program that our installer makes: a profile of its own, and a script that starts it."""
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "freecad", "eksen", "profile.py"), self.home, "--dark"], check=True, stdout=subprocess.DEVNULL)
        doc = ET.parse(self.cfg)
        ET.SubElement(doc.find("./FCParamGroup/*[@Name='BaseApp']/*[@Name='Preferences']/*[@Name='General']"), "FCText", Name="Language").text = "Turkish"
        doc.write(self.cfg, encoding="UTF-8", xml_declaration=True)
        self.starter = os.path.join(self.folder, "start.sh")

    def start(self, steps, code=0, seconds=60):
        """Starts FreeCAD; `steps` are the functions of guest_steps.py for this start and for those that follow from it."""
        self.n += 1
        folder = os.path.join(self.folder, f"{self.n}-{steps.replace(' ', '-')}")
        os.makedirs(folder)
        env = {**os.environ, "OUTDIR": folder, "STARTED": repr(time.time()), "FREECAD_USER_HOME": self.home, "XDG_CONFIG_HOME": os.path.join(self.home, "cfg"), "XDG_DATA_HOME": os.path.join(self.home, "data"),
               "EKSEN_STEPS": steps, "EKSEN_SCRIPT": os.path.join(ROOT, "tests", "guest_steps.py"), "EKSEN_PATHS": os.pathsep.join(os.path.join(ROOT, p) for p in ("tools", "tests")), "PYTHONDONTWRITEBYTECODE": "1"}
        if LINUX:
            env["QT_STYLE_OVERRIDE"] = "windows"        # a desktop with a style of its own, as Windows and KDE have; without one this is Fusion, like Eksen
        for k in ("LD_LIBRARY_PATH", "EKSEN_START"):
            env.pop(k, None)
        run = self.freecad
        if self.starter:
            env["EKSEN_START"] = self.starter
            with open(self.starter, "w", encoding="utf-8") as f:      # as the start script of the installer: all that it needs is in it
                f.write("#!/bin/sh\n" + "".join(f"export {k}={shlex.quote(env[k])}\n" for k in ("OUTDIR", "STARTED", "FREECAD_USER_HOME", "EKSEN_STEPS", "EKSEN_SCRIPT", "EKSEN_PATHS", "EKSEN_START"))
                        + f"{shlex.quote(sys.executable)} -I {shlex.quote(os.path.join(ROOT, 'freecad', 'eksen', 'profile.py'))} {shlex.quote(self.home)}\nexec {shlex.join(self.freecad)}\n")
            os.chmod(self.starter, 0o755)
            run = [self.starter]
        with open(os.path.join(folder, "out.txt"), "w", encoding="utf-8") as f:
            try:
                got = subprocess.run(run, env=env, stdout=f, stderr=f, stdin=subprocess.DEVNULL, timeout=seconds).returncode
            except subprocess.TimeoutExpired:
                got = "no answer"
        log, end = "", time.time() + 40
        while time.time() < end:        # a start that Eksen made itself is not our child: its last line tells that it is over
            try:
                with open(os.path.join(folder, "log.txt"), encoding="utf-8", errors="replace") as f:
                    log = f.read()
            except OSError:
                pass
            if log.count("\nCLOSED") + log.count("\nERROR") >= len(steps.split()) or got == "no answer" or code:
                break
            time.sleep(.2)
        if not code and "\nCLOSED" in log:      # FreeCAD writes its settings a moment after that line
            def written():
                return os.stat(self.cfg).st_mtime_ns if os.path.exists(self.cfg) else 0
            said, end = os.stat(os.path.join(folder, "log.txt")).st_mtime_ns, time.time() + 10
            while written() < said and time.time() < end:
                time.sleep(.1)
            time.sleep(.3)
        with open(os.path.join(folder, "out.txt"), encoding="utf-8", errors="replace") as f:
            tail = f.read()[-1200:]
        self.lines += [x for x in log.splitlines() if x.startswith(("ok", "FAIL", "      ", "ERROR", "TIME"))]
        self.say(got == code and "\nERROR" not in log and log.count("\nCLOSED") == (len(steps.split()) if not code else 0), f"start {self.n} ({steps}) ends as it should", f"exit {got}", log[-1500:], tail)
        if "\nERROR" in log or got == "no answer":
            raise Trouble(f"{steps}: no use going on")

    def same(self, what, but=(), measured=False):
        """What Eksen leaves behind has to be the same to the last entry.
        measured: since then the normal FreeCAD has run, and it measures its panels anew. They may be some pixels off: on macOS now and then by themselves,
        on every system when Eksen's look was still in the settings while the window was made."""
        now = flat(self.cfg)
        if measured:
            self.lines += [f"NOTE {what}, some pixels off: {x}" for x in unlike(self.before, now)]
            now = {k: self.before[k] if k in self.before and close(k[1], self.before[k], v) else v for k, v in now.items()}
        d = [x for x in unlike(self.before, now) if not x.startswith(but)] if but else unlike(self.before, now)
        self.say(not d, f"{what}: every setting is as it was ({len(now)})", *d[:40])


# ---------------------------------------------------------------- the cases
def back(c):
    """Working with it, closing it, working again, taking the add-on away."""
    c.person()
    c.install()
    c.start("work")
    c.same("closed")
    c.start("again")
    c.same("closed a second time")
    shutil.rmtree(c.addon)
    c.start("plain")
    c.same("add-on taken away", measured=True)


def fresh(c):
    """FreeCAD and Eksen are both new here."""
    c.start("plain")
    c.before = flat(c.cfg)
    os.remove(c.cfg)
    c.install()
    c.start("first")
    left = [f"{'/'.join(k[:2])}: {v}" for k, v in flat(c.cfg).items() if c.before.get(k) != v]
    c.say(not left, "nothing in the file that FreeCAD would not write itself", *left)
    shutil.rmtree(c.addon)
    c.start("plain")
    c.same("add-on taken away", measured=True)      # two new windows: nothing was there to give back


def killed(c):
    """The computer loses its power while Eksen is open, just after FreeCAD wrote its settings."""
    c.person()
    c.install()
    c.start("dies", code=9)
    c.say(bool(unlike(c.before, flat(c.cfg))), "what FreeCAD wrote is not theirs (otherwise this case shows nothing)")
    c.start("look")
    c.same("closed after that")


def fell(c):
    """FreeCAD falls over while Eksen starts. The next time it is the normal one, and it says why."""
    c.person()
    c.install()
    c.start("falls", code=9)
    c.say(os.path.exists(os.path.join(c.home, "temp", "eksen-start.lock")), "that leaves a trace")
    c.start("after")
    c.same("closed after that", measured=True)
    c.start("stays")
    c.same("closed again", measured=True)


def gone(c):
    """The folder of the add-on is deleted while Eksen runs: this is how FreeCAD removes one."""
    c.person()
    c.install()
    c.start("deletes")
    c.same("closed")
    c.start("plain")
    c.same("the next day", measured=True)


def aside(c):
    """The Addon Manager puts our folder aside to fetch it anew, and that breaks off: without a network, or because the person uninstalls it just then."""
    c.person()
    c.install()
    mod = os.path.dirname(c.addon)
    c.start("breaks")
    c.say(sorted(os.listdir(mod)) == ["AProbe", "FreeCAD-Eksen"], "no network: the folder has its name back", os.listdir(mod))
    c.start("halfway")
    c.say(os.listdir(mod) == ["AProbe"], "uninstalled: nothing of it stays", os.listdir(mod))
    c.same("uninstalled")
    c.start("plain")
    c.same("the next day", measured=True)


def slow(c):
    """The same with a slow network. The Addon Manager stops git after ten seconds, and half a folder stands where ours was."""
    def back(what):
        c.say(sorted(os.listdir(mod)) == ["AProbe", "FreeCAD-Eksen"] and os.path.exists(os.path.join(c.addon, "package.xml")), what, os.listdir(mod))
    c.person()
    c.install()
    mod = os.path.dirname(c.addon)
    c.start("stopped")
    back("the whole folder has its name back")
    os.rename(c.addon, c.addon + ".backup1735430400.25")
    os.makedirs(os.path.join(c.addon, ".git"))
    c.start("stuck")
    back("the same one start later")
    c.start("refused")
    c.say(os.listdir(mod) == ["AProbe"], "uninstalled, though the Addon Manager could not: nothing of it stays", os.listdir(mod))
    c.same("uninstalled", ("BaseApp/Preferences/Workbenches/",))        # the Addon Manager writes there itself


def switch(c):
    """To the normal FreeCAD and back, with a design open. FreeCAD remembers its panels with a design otherwise than without: so they had one before, too."""
    c.person()
    c.start("makes")
    c.start("opens")
    c.start("opens")
    c.before = flat(c.cfg)
    c.install()
    c.start("off normal on")
    c.same("there and back", measured=True)
    c.before = flat(c.cfg)
    c.start("look")
    c.same("the next day")


def broken(c):
    """Eksen has a fault and cannot start: then there is the normal FreeCAD."""
    c.person()
    c.install([("ribbon.py", "class Ribbon(QtWidgets.QWidget):", "raise RuntimeError('a fault')\n\n\nclass Ribbon(QtWidgets.QWidget):")])
    c.start("helpless")
    c.same("closed", measured=True)
    c.start("helpless")
    c.same("closed again", measured=True)
    shutil.rmtree(c.addon)
    c.start("plain")
    c.same("add-on taken away", measured=True)


def newer(c):
    """A FreeCAD that Eksen was not tried with: it asks. Then the add-on is taken away and put there again: it asks once more."""
    c.person()
    c.install([("guest.py", "_version() > TESTED", "_version() > (0, 0)")])
    c.start("after")
    c.say(not os.path.exists(os.path.join(c.home, "temp", "eksen-start.lock")), "no trace of a start that broke off")
    c.same("no was said", measured=True)
    c.start("stays")
    c.same("the next day", measured=True)
    shutil.rmtree(c.addon)
    c.install([("guest.py", "_version() > TESTED", "_version() > (0, 0)")])
    c.start("yes first")
    c.same("yes was said", measured=True)
    c.before = flat(c.cfg)
    c.start("look")
    c.same("no question the next day")


def program(c):
    """The program of our installer: there, too, one can change to the normal FreeCAD and back."""
    c.program()
    c.start("first")
    c.start("saves")
    c.start("look")
    c.before = flat(c.cfg)
    c.start("off normal on")
    c.same("there and back")
    c.start("off normal on")
    c.same("there and back again")


def manager(c):
    """As the README tells it: the address, Install, Restart Now. Later Uninstall, from inside Eksen."""
    own = "BaseApp/Preferences/Addons/", "BaseApp/Preferences/Workbenches/"       # what the Addon Manager writes itself
    c.person({"Preferences/General": {"Language": "English"}})
    c.start("gets first", seconds=100)
    c.before = flat(c.cfg + ".before-eksen")        # OK in FreeCAD's Preferences has written down every setting of every page, before Eksen was there
    c.same("closed", own)
    c.start("look")
    c.same("closed again", own)
    c.start("takes", seconds=100)
    c.start("plain")
    left = [d for d in os.listdir(os.path.dirname(c.addon)) if "Eksen" in d]
    c.say(not left, "the folder is gone, and no other name of it is there", left)
    c.same("add-on taken away", own)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("freecad")
    p.add_argument("out")
    p.add_argument("names", nargs="*")
    p.add_argument("--jobs", type=int, default=1)
    a = p.parse_args()
    freecad, _ = programs(os.path.abspath(a.freecad))
    cases = {f.__name__: f for f in (back, switch, fell, newer, killed, gone, aside, slow, fresh, broken, *((program,) if LINUX else ()))}
    every = list(cases)
    cases["manager"] = manager

    def one(name):
        c, t = Case(name, freecad, os.path.abspath(a.out)), time.time()
        try:
            cases[name](c)
        except Trouble as e:
            c.say(False, str(e))
        good = not any(x.startswith(("FAIL", "ERROR")) for x in c.lines)
        n = sum(x.startswith("ok") for x in c.lines)
        with open(os.path.join(c.folder, "result.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(c.lines) + "\n")
        times = "  ".join(x for x in c.lines if x.startswith("TIME")) + "".join("\n    " + x for x in c.lines if x.startswith("NOTE"))
        return good, "\n".join([f"{'PASSED' if good else 'FAILED'}  {name}  ({n} checks, {time.time() - t:.0f} s)  {times}"] + ([] if good else ["    " + x for x in c.lines if not x.startswith(("ok", "TIME", "NOTE"))]))
    ok = True
    with ThreadPoolExecutor(a.jobs) as pool:
        for good, text in pool.map(one, a.names or every):
            print(text, flush=True)
            ok = ok and good
    sys.exit(not ok)


if __name__ == "__main__":
    main()
