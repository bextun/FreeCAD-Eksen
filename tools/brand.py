"""Makes every picture of the logo: icons for the three systems, the start picture and the picture that links show.
Needs Google Chrome or Chromium, and ImageMagick for the .ico.   brand.py"""
import json
import math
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


AXES = (30, "#35C9A3"), (150, "#FF6F61"), (270, "#4C97FF")      # the way each axis goes on the picture


def axes(x, y, begin="40%", full="62%"):
    """The three axes of the logo run on over the floor, with the ticks of a ruler."""
    way = lambda a: (math.cos(math.radians(a)), -math.sin(math.radians(a)))
    out = ""
    for a, c in AXES:
        (u, v), (p, q) = way(a), way(a + 90)
        line = f'<path d="M{x} {y}L{x + u * 620:.1f} {y + v * 620:.1f}" stroke="{c}" '
        out += f'<g stroke-linecap=round>{line}stroke-width=9 opacity=.16 />{line}stroke-width=2 /></g>'
        out += "".join(f'<path d="M{x + u * t - 4 * p:.1f} {y + v * t - 4 * q:.1f}L{x + u * t + 4 * p:.1f} {y + v * t + 4 * q:.1f}" stroke="{c}" stroke-width=1.4 opacity=.7 />' for t in range(140, 620, 20))
    return f'<svg class=a width=100% height=100% style="-webkit-mask:linear-gradient(90deg,transparent {begin},#000 {full})">{out}</svg>'


def splash(dark, whole=True):
    """The start picture: the cube of the logo, and its axes going on over the floor. The logo of FreeCAD below is the original from its logo kit
    (https://fpa.freecad.org/handbook/process/logo.html): a credit, unchanged, on a quiet ground, with free space around it and no words of ours beside it.
    FreeCAD itself writes its version on the picture: near black, 11 points, from 241 on the line at 68. On the light picture it ends the line of "FreeCAD";
    on the dark one nobody can read it, so the number stands below."""
    ink, soft = ("#F2F4F5", "#B9C0C5") if dark else ("#14171A", "#4B5358")
    x, y, k = (470, 190, 5.4) if whole else (486, 184.6, 0)
    back = f"radial-gradient(420px 340px at {x}px {y - 20}px," + ("#26323f,#0E1012 78%)" if dark else "#FFFFFF,#E6E8E7 88%)")
    up = 0 if whole else 62
    floor = f'<div class=a style="inset:0;-webkit-mask:linear-gradient(90deg,transparent 22%,#000 60%)">{grid("#ffffff14" if dark else "#0000000f")}</div>{axes(x, y)}'
    text = (f'<div class=a style="left:42px;top:{44 + up}px;color:{soft};font-size:28px;line-height:1.1;font-weight:500;letter-spacing:-.03em">FreeCAD</div>'
            f'<div class=a style="left:39px;top:{71 + up}px;color:{ink};font-size:76px;line-height:1.05;font-weight:700;letter-spacing:-.05em">Eksen</div>')
    if not whole:       # below are a button and a line of text: the floor ends before them
        return f'<div class=a style="inset:0;background:{back}"><div class=a style="inset:0;-webkit-mask:linear-gradient(#000 280px,transparent 318px)">{floor}</div>{text}</div>'
    with open(os.path.join(ROOT, "install", "freecad.json"), encoding="utf-8") as f:
        version = json.load(f)["version"]
    if dark:
        text += f'<div class=a style="left:43px;top:160px;color:{soft};font-size:13px;line-height:1.5;font-weight:500">{version}</div>'
    credit = os.path.join(BRAND, "freecad", f"FreeCAD-wordmark{'-light' if dark else ''}.svg")
    mx, my = logo.MID
    return (f'<div class=a style="inset:0;background:{back}">{floor}<svg class=a width=640 height=360><ellipse cx={x} cy={y + 128} rx=128 ry=34 fill="#000" opacity="{.5 if dark else .16}" style="filter:blur(16px)"/>'
            f'<g transform="translate({x - mx * k} {y - my * k}) scale({k})">{logo.cube(3.4)}</g></svg>{text}<img class=a style="left:42px;top:288px;height:36px" src="file://{credit}"></div>')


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
                 run.submit(shot, f'<div style="width:172px">{logo.mark(3.4)}</div>', os.path.join(ROOT, "install", "windows", "cube.png"), 172, 194, 2)]
        for j in jobs:
            j.result()
        icns(apple, os.path.join(BRAND, "eksen.icns"))
        subprocess.run(["magick", *(big[n] for n in (16, 24, 32, 48, 64, 128, 256)), os.path.join(BRAND, "eksen.ico")], check=True)
        shutil.copyfile(big[256], os.path.join(BRAND, "eksen.png"))


if __name__ == "__main__":
    main()
