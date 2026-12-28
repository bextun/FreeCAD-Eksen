"""The picture that links and the README show, 1280 x 640: plain FreeCAD and the same step in Eksen.   social.py PICTURES (a folder of tools/pictures.sh)"""
import os
import sys

import brand
import logo


def main():
    pics = os.path.abspath(sys.argv[1])
    out = os.path.join(brand.ROOT, "site", "img")
    for dark in (True, False):
        look = "dark" if dark else "light"
        back, ink, soft = ("radial-gradient(900px 620px at 72% 45%,#262D33,#0E1012 80%)", "#F2F4F5", "#A6AEB4") if dark else ("radial-gradient(900px 620px at 72% 45%,#FFFFFF,#E9E9E5 85%)", "#17191A", "#5E6466")
        window = "position:absolute;border-radius:12px;box-shadow:0 0 0 1px #0004,0 30px 70px #0007;overflow:hidden"
        html = (f'<div class=a style="inset:0;background:{back}">{brand.grid("#ffffff0d" if dark else "#0000000c")}'
                f'<div style="{window};left:96px;top:236px;width:640px;height:355px"><img src="file://{pics}/before-{look}/before.png" style="width:640px"></div>'
                f'<div style="{window};left:420px;top:148px;width:820px;height:455px"><img src="file://{pics}/{look}/extrude.png" style="width:820px"></div>'
                f'<div class=a style="left:60px;top:44px;width:62px">{logo.mark() if dark else logo.mark_light()}</div>'
                f'<div class=a style="left:142px;top:36px;font-size:50px;font-weight:700;letter-spacing:-.04em;color:{ink};white-space:nowrap">FreeCAD Eksen</div>'
                f'<div class=a style="left:144px;top:97px;font-size:23px;font-weight:500;letter-spacing:-.01em;color:{soft};white-space:nowrap">A modern interface for FreeCAD. Windows, macOS, Linux.</div></div>')
        brand.shot(html, os.path.join(out, "social.png" if dark else "social-light.png"), 1280, 640)


main()
