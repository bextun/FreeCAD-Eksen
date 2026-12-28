"""Fetches the official FreeCAD for this computer and checks it.   get_freecad.py FOLDER   prints the file."""
import hashlib
import json
import os
import platform
import shutil
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(folder):
    with open(os.path.join(ROOT, "install", "freecad.json"), encoding="utf-8") as f:
        known = json.load(f)
    system = {"Linux": "linux", "Windows": "windows", "Darwin": "macos"}[platform.system()]
    machine = {"amd64": "x86_64"}.get(platform.machine().lower(), platform.machine().lower())
    name, want, _ = known["files"][f"{system}-{machine}"]
    file = os.path.join(folder, name)
    os.makedirs(folder, exist_ok=True)
    if not os.path.exists(file):
        with urllib.request.urlopen(known["page"] + name) as r, open(file + ".part", "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
        os.replace(file + ".part", file)
    with open(file, "rb") as f:
        have = hashlib.file_digest(f, "sha256").hexdigest()
    if have != want:
        os.remove(file)
        sys.exit(f"{name} is damaged: {have}")
    if system == "linux":
        os.chmod(file, 0o755)
    return file


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    print(main(os.path.abspath(sys.argv[1])))
