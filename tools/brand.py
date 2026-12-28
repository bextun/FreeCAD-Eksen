"""Makes every picture of the logo: icons for the three systems, the start picture and the picture that links show.
Needs Google Chrome or Chromium, and ImageMagick for the .ico.   brand.py"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import logo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAND, FONTS = os.path.join(ROOT, "Eksen", "freecad", "eksen", "brand"), os.path.join(ROOT, "Eksen", "freecad", "eksen", "fonts")
CHROME = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "chrome"))))
FACES = "".join(f"@font-face{{font-family:Inter;font-weight:{w};src:url(file://{FONTS}/Inter-{n}.ttf)}}" for n, w in (("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)))


def shot(html, out, width, height, scale=1):
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "page.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write(f"<!DOCTYPE html><meta charset=utf-8><style>{FACES}*{{margin:0;box-sizing:border-box}}html,body{{width:{width}px;height:{height}px;overflow:hidden;background:transparent;"
                    f"font-family:Inter}}svg{{display:block}}.a{{position:absolute}}</style>{html}")
        for i in range(4):      # now and then Chrome hangs while it ends
            try:
                subprocess.run([CHROME, "--headless=new", "--no-first-run", "--hide-scrollbars", "--allow-file-access-from-files", "--default-background-color=00000000", f"--user-data-dir={d}/chrome{i}",
                                f"--force-device-scale-factor={scale}", f"--window-size={width},{height}", f"--screenshot={out}", "file://" + page],
                               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=12)
                return
            except subprocess.TimeoutExpired:
                pass
        sys.exit(f"Chrome does not draw {out}")


def grid(color):
    """The floor grid of the program, seen from the same side as the part."""
    return (f'<svg class=a width=100% height=100%><defs><pattern id=p width=69.282 height=40 patternUnits=userSpaceOnUse><path d="M0 0L69.282 40M69.282 0L0 40" stroke="{color}" fill=none /></pattern></defs>'
            '<rect width=100% height=100% fill="url(#p)"/></svg>')


def splash(dark, cube=True):
    ink, soft, back, line = ("#F2F4F5", "#A6AEB4", "radial-gradient(120% 140% at 72% 40%,#24292E,#0E1012 70%)", "#ffffff0a") if dark else (
        "#14171A", "#5B6369", "radial-gradient(120% 140% at 72% 40%,#FFFFFF,#ECECE7 80%)", "#0000000b")
    return (f'<div class=a style="inset:0;background:{back}">{grid(line)}'
            + (f'<div class=a style="left:400px;top:86px;width:172px">{logo.mark() if dark else logo.mark_light()}</div>' if cube else "") +
            f'<div class=a style="left:50px;top:116px;color:{soft};font-size:22px;font-weight:500;letter-spacing:-.01em">FreeCAD</div>'
            f'<div class=a style="left:47px;top:138px;color:{ink};font-size:76px;line-height:1.05;font-weight:700;letter-spacing:-.045em">Eksen</div></div>')


def icns(pngs, out):
    """Apple's icon file: PNGs, each with a four letter name for its size."""
    kinds = {16: ("icp4",), 32: ("icp5", "ic11"), 64: ("icp6", "ic12"), 128: ("ic07",), 256: ("ic08", "ic13"), 512: ("ic09", "ic14"), 1024: ("ic10",)}
    body = b""
    for size, names in kinds.items():
        with open(pngs[size], "rb") as f:
            data = f.read()
        for n in names:
            body += n.encode() + struct.pack(">I", len(data) + 8) + data
    with open(out, "wb") as f:
        f.write(b"icns" + struct.pack(">I", len(body) + 8) + body)


def main():
    write = lambda name, text: open(os.path.join(BRAND, name), "w", encoding="utf-8").write(text)
    write("eksen.svg", logo.icon())
    write("mark.svg", logo.mark())
    write("mark-light.svg", logo.mark_light())
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(6) as run:
        big = {n: f"{d}/{n}.png" for n in (16, 24, 32, 48, 64, 128, 256, 512, 1024)}
        # Apple's icons keep a margin around the plate; Windows and Linux fill the square
        apple = {n: f"{d}/a{n}.png" for n in (16, 32, 64, 128, 256, 512, 1024)}
        jobs = [run.submit(shot, logo.icon().replace("<svg ", f'<svg width={n} height={n} ', 1), out, n, n) for n, out in big.items()]
        jobs += [run.submit(shot, f'<div style="padding:{n * .086:.3f}px">' + logo.icon().replace("<svg ", '<svg width=100% height=100% ', 1) + "</div>", out, n, n) for n, out in apple.items()]
        jobs += [run.submit(shot, splash(dark), os.path.join(BRAND, f"splash_{'dark' if dark else 'light'}.png"), 640, 360) for dark in (True, False)]
        # the window of the Windows setup: the cube apart, because it fills up while the setup works
        jobs += [run.submit(shot, splash(True, False), os.path.join(ROOT, "install", "windows", "setup.png"), 640, 400, 2),
                 run.submit(shot, f'<div style="width:172px">{logo.mark()}</div>', os.path.join(ROOT, "install", "windows", "cube.png"), 172, 190, 2)]
        for j in jobs:
            j.result()
        icns(apple, os.path.join(BRAND, "eksen.icns"))
        subprocess.run(["magick", *(big[n] for n in (16, 24, 32, 48, 64, 128, 256)), os.path.join(BRAND, "eksen.ico")], check=True)
        shutil.copyfile(big[256], os.path.join(BRAND, "eksen.png"))


if __name__ == "__main__":
    main()
