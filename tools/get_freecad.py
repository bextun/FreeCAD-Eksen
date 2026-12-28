"""Fetches the official FreeCAD for this computer, checks it and unpacks it.   get_freecad.py FOLDER   prints where it is.
The download itself is kept in FOLDER/download, so that a cache can hold it."""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(folder):
    with open(os.path.join(ROOT, "install", "freecad.json"), encoding="utf-8") as f:
        known = json.load(f)
    system = {"Linux": "linux", "Windows": "windows", "Darwin": "macos"}[platform.system()]
    machine = {"amd64": "x86_64"}.get(platform.machine().lower(), platform.machine().lower())
    name, want = known["files"][f"{system}-{machine}"]
    file = os.path.join(folder, "download", name)
    os.makedirs(os.path.dirname(file), exist_ok=True)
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
        subprocess.run([file, "--appimage-extract"], cwd=folder, stdout=subprocess.DEVNULL, check=True)
        return os.path.join(folder, "squashfs-root", "AppRun")
    if system == "windows":
        subprocess.run(["7z", "x", "-y", "-bd", f"-o{folder}\\unpacked", file], stdout=subprocess.DEVNULL, check=True)
        inside = os.path.join(folder, "unpacked")
        return inside if os.path.isdir(os.path.join(inside, "bin")) else os.path.join(inside, os.listdir(inside)[0])
    mount = os.path.join(folder, "mount")
    subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-mountpoint", mount, file], stdout=subprocess.DEVNULL, check=True)
    try:
        app = os.path.join(folder, "FreeCAD.app")
        subprocess.run(["cp", "-R", os.path.join(mount, "FreeCAD.app"), app], check=True)
    finally:
        subprocess.run(["hdiutil", "detach", mount], stdout=subprocess.DEVNULL)
    return app


if __name__ == "__main__":
    print(main(os.path.abspath(sys.argv[1])))
