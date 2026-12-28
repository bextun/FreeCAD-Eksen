"""Is there a newer FreeCAD? Then its number, files, sizes and sums are written into the installers and the texts that name them.   new_freecad.py [--check]
Prints the new number, or nothing. GitHub asks this once a day (.github/workflows/freecad.yml) and opens a pull request with the tests on every system."""
import glob
import hashlib
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LATEST = "https://api.github.com/repos/FreeCAD/FreeCAD/releases/latest"
FILES = {"linux-x86_64": r"-Linux-x86_64\.AppImage", "linux-aarch64": r"-Linux-aarch64\.AppImage", "windows-x86_64": r"-Windows-x86_64\.7z", "macos-arm64": r"-macOS\d*-arm64\.dmg",
         "macos-x86_64": r"-macOS\d*-x86_64\.dmg"}


def get(url):
    r = urllib.request.Request(url, headers={"User-Agent": "FreeCAD-Eksen"})
    if os.environ.get("GH_TOKEN") and url.startswith("https://api.github.com/"):
        r.add_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    return urllib.request.urlopen(r, timeout=60)


def total(asset):
    """The SHA-256 as GitHub tells it; where it does not, the file is fetched and reckoned."""
    if (asset.get("digest") or "").startswith("sha256:"):
        return asset["digest"][7:]
    h = hashlib.sha256()
    with get(asset["browser_download_url"]) as r:
        while part := r.read(1 << 20):
            h.update(part)
    return h.hexdigest()


def write(name, change):
    file = os.path.join(ROOT, name)
    with open(file, encoding="utf-8") as f:
        text = f.read()
    new = change(text)
    if new != text:
        with open(file, "w", encoding="utf-8") as f:
            f.write(new)


def main():
    with open(os.path.join(ROOT, "install", "freecad.json"), encoding="utf-8") as f:
        known = json.load(f)
    with get(os.environ.get("FREECAD_LATEST", LATEST)) as r:
        latest = json.load(r)
    number, old = latest["tag_name"].lstrip("v"), known["version"]
    order = lambda v: [int(x) for x in v.split(".")]        # noqa: E731
    if latest.get("prerelease") or not re.fullmatch(r"\d+(\.\d+)+", number) or order(number) <= order(old):
        return
    files = {}
    for system, pattern in FILES.items():
        found = [a for a in latest["assets"] if re.search(pattern + "$", a["name"])]
        if len(found) != 1:
            sys.exit(f"FreeCAD {number} has {len(found)} files for {system}: {[a['name'] for a in latest['assets']]}")
        files[system] = [found[0]["name"], "" if "--check" in sys.argv else total(found[0]), found[0]["size"]]
    print(number)
    if "--check" in sys.argv:
        return
    lines = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in files.items())
    write("install/freecad.json", lambda _: f'{{\n "version": "{number}",\n "page": "https://github.com/FreeCAD/FreeCAD/releases/download/{latest["tag_name"]}/",\n "files": {{\n{lines}\n }}\n}}\n')
    for script, system in (("linux", "linux"), ("mac", "macos")):
        def change(text, system=system):
            text = re.sub(r"^FREECAD=.*$", f"FREECAD={number}", text, count=1, flags=re.M)
            for k, (name, sum_, size) in files.items():
                if k.startswith(system):
                    for what, value in (("FILE", name), ("SUM", sum_), ("SIZE", size)):
                        text = re.sub(rf"^{what}_{k.split('-', 1)[1]}=.*$", f"{what}_{k.split('-', 1)[1]}={value}", text, flags=re.M)
            return text
        write(f"install/{script}.sh", change)
    # the texts that name the version
    names = ["NOTICE.md", *(os.path.relpath(f, ROOT) for p in ("README*.md", "docs/*.md", "site/*.html", "site/*.json", "site/*.py", "install/linux/*", "install/mac/*", "install/windows/*.[ch]*")
                            for f in glob.glob(os.path.join(ROOT, p)))]
    was = re.escape(old)
    for name in names:
        if os.path.isfile(os.path.join(ROOT, name)):
            write(name, lambda t: re.sub(rf"(FreeCAD |FreeCAD\u00a0|/tag/|FreeCAD-){was}(?!\.?\d)", lambda m: m[1] + number, t))


main()
