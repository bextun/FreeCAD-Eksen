"""Makes or repairs a profile for FreeCAD Eksen: its own folder with the add-on, the style files and good first settings.
Runs with plain Python, before FreeCAD:   python3 profile.py FOLDER [--light | --dark] [--link]
The settings of a normal FreeCAD are never touched. --link is for those who work on Eksen: it uses the add-on where it lies.
--known leaves out the welcome page: the tests need the window at once."""
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import presets  # noqa: E402

sys.path.pop(0)


def group(root, path):
    for name in path.split("/"):
        for g in root.findall("FCParamGroup"):
            if g.get("Name") == name:
                root = g
                break
        else:
            root = ET.SubElement(root, "FCParamGroup", Name=name)
    return root


def put(root, path, name, value, unsigned=False, only_new=False):
    g = group(root, path)
    old = [e for e in g if e.tag != "FCParamGroup" and e.get("Name") == name]
    if old and only_new:
        return
    for e in old:
        g.remove(e)
    if isinstance(value, bool):
        ET.SubElement(g, "FCBool", Name=name, Value="1" if value else "0")
    elif isinstance(value, int):
        ET.SubElement(g, "FCUInt" if unsigned else "FCInt", Name=name, Value=str(value))
    elif isinstance(value, float):
        ET.SubElement(g, "FCFloat", Name=name, Value=f"{value:.12f}")
    else:
        ET.SubElement(g, "FCText", Name=name).text = value


def link(target, place):
    if os.path.islink(place) and os.readlink(place) == target:
        return
    if os.path.islink(place):
        os.remove(place)
    elif os.path.exists(place):
        shutil.rmtree(place)
    os.makedirs(os.path.dirname(place), exist_ok=True)
    os.symlink(target, place)


def copy(source, place, folder):
    """The old copy stays until the new one is complete."""
    new, old = os.path.join(folder, "new.tmp"), os.path.join(folder, "old.tmp")
    for p in (new, old):
        shutil.rmtree(p, ignore_errors=True)
    shutil.copytree(source, new, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    os.makedirs(os.path.dirname(place), exist_ok=True)
    if os.path.islink(place):
        os.remove(place)
    elif os.path.exists(place):
        os.replace(place, old)
    os.replace(new, place)
    shutil.rmtree(old, ignore_errors=True)


def said(*command):
    try:
        return subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=4).stdout.decode(errors="replace")
    except (OSError, subprocess.SubprocessError):
        return ""


def desktop_is_dark():
    """What the rest of the desktop looks like; dark where it does not say."""
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
                return not winreg.QueryValueEx(k, "AppsUseLightTheme")[0]
        except OSError:
            return True
    if sys.platform == "darwin":
        return "Dark" in said("defaults", "read", "-g", "AppleInterfaceStyle")
    portal = said("dbus-send", "--session", "--print-reply=literal", "--reply-timeout=2000", "--dest=org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop",
                  "org.freedesktop.portal.Settings.Read", "string:org.freedesktop.appearance", "string:color-scheme").split()
    if portal and portal[-1] in ("1", "2"):
        return portal[-1] == "1"
    return "light" not in said("gsettings", "get", "org.gnome.desktop.interface", "color-scheme")


def native_icons(folder):
    """Our drawings under the names of FreeCAD's icons, so that its own menus and panels speak the same language."""
    with open(os.path.join(HERE, "data", "native.json"), encoding="utf-8") as f:
        names = json.load(f)
    with open(os.path.join(HERE, "data", "icons.json"), encoding="utf-8") as f:
        tools = json.load(f)["tools"]
    colors = presets.SEMANTIC[True] | {"n": ("#D3DAE4", "#9AA6B6", "#6C7889"), "ln": ("#8792A0",)}     # readable on dark and on white
    place = os.path.join(folder, "icons")
    os.makedirs(place, exist_ok=True)
    for native, ours in names.items():
        body = re.sub(r"\{([a-z]+)(\d?)\}", lambda m: colors[m[1]][int(m[2] or 0)], tools[ours])
        with open(os.path.join(place, native + ".svg"), "w", encoding="utf-8") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24">{body}</svg>')


def title_icons(folder):
    """The small signs in the title of a panel; FreeCAD's are black. One grey that can be seen on dark and on white."""
    place = os.path.join(folder, "Gui", "Stylesheets", "overlay", "icons")
    os.makedirs(place, exist_ok=True)
    for name, d in (("close", "M3 3l6 6M9 3l-6 6"), ("float", "M4.5 4.500V2.500h5v5h-2M2.500 4.500h5v5h-5z"), ("overlay", "M2 2.500h8v7H2zM7 2.500v7")):
        with open(os.path.join(place, name + ".svg"), "w", encoding="utf-8") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12">'
                    f'<path d="{d}" fill="none" stroke="#8A9299" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def make(folder, dark=None, linked=False, known=False):
    os.makedirs(folder, exist_ok=True)
    source, addon, images = os.path.dirname(os.path.dirname(HERE)), os.path.join(folder, "Mod", "Eksen"), os.path.join(folder, "Gui", "Stylesheets", "eksen")
    home = os.path.join(addon, "freecad", "eksen")
    if linked:
        link(source, addon)
        link(os.path.join(HERE, "style", "img"), images)
    else:
        copy(source, addon, folder)
        copy(os.path.join(HERE, "style", "img"), images, folder)
    native_icons(folder)
    title_icons(folder)
    file = os.path.join(folder, "user.cfg")
    doc = root = None
    if os.path.exists(file):
        try:
            doc = ET.parse(file).getroot()
            root = doc.find("FCParamGroup")
        except ET.ParseError:       # half written, for instance after a power cut: keep it aside and begin anew
            os.replace(file, file + ".broken")
    fresh = root is None
    if fresh:
        doc = ET.Element("FCParameters")
        root = ET.SubElement(doc, "FCParamGroup", Name="Root")
    P = "BaseApp/Preferences/"
    if not fresh:       # profiles from before the layouts: they worked like Fusion
        put(root, P + "Mod/Eksen", "Layout", "fusion", only_new=True)
    for g, values in presets.FIRST.items():
        for name, value in values.items():
            put(root, P + g, name, value, only_new=True)
    for g, values in presets.CLASSIC_OFF.items():
        for name, value in values.items():
            put(root, "BaseApp/" + g, name, value)
    if not fresh:
        dark = not any(e.get("Name") == "Dark" and e.get("Value") == "0" for e in group(root, P + "Mod/Eksen"))
    else:
        dark = desktop_is_dark() if dark is None else dark
        put(root, P + "Mod/Eksen", "Dark", dark)
        for g, colors in presets.view_colors(dark).items():
            for name, value in colors.items():
                put(root, P + g, name, presets.packed(value), unsigned=True)
        put(root, P + "MainWindow", "Theme", "Eksen Dark" if dark else "Eksen Light")
        put(root, P + "MainWindow", "ThemeStyleParametersFile", style(home, "dark.yaml" if dark else "light.yaml"))
    if known:
        put(root, P + "Mod/Eksen", "Welcomed", True)
    put(root, P + "MainWindow", "StyleSheet", style(home, "eksen.qss"))
    ET.indent(doc)
    ET.ElementTree(doc).write(file + ".new", encoding="UTF-8", xml_declaration=True)
    os.replace(file + ".new", file)
    place = os.path.join(folder, "Gui", "images")       # the picture that FreeCAD shows while it loads
    os.makedirs(place, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "brand", "splash_dark.png" if dark else "splash_light.png"), os.path.join(place, "splash_image.png"))
    build = os.path.join(source, "build")       # written by tools/pack.sh; a start script compares it with the stamp
    with open(os.path.join(folder, "eksen.stamp"), "w", newline="\n") as f:
        if os.path.exists(build):
            with open(build) as b:
                f.write(b.read())


def style(home, name):
    return os.path.join(home, "style", name).replace("\\", "/")


if __name__ == "__main__":
    make(os.path.abspath(sys.argv[1]), True if "--dark" in sys.argv else False if "--light" in sys.argv else None, "--link" in sys.argv, "--known" in sys.argv)
