"""Makes our drawing sheets (A4 and A3, landscape) with a plain title block, Turkish and English:  python3 tools/sheets.py"""
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Eksen", "freecad", "eksen", "data", "sheets")
FONT = "osifont"


ENGLISH = {"Parça": "Part", "Çizen": "Drawn by", "Onay": "Approved", "Ölçek": "Scale", "Malzeme": "Material", "Çizim no": "Drawing no.", "Tarih": "Date", "Sayfa": "Sheet",
           "Ölçüler mm": "Dimensions in mm", "Ad": "Name"}


def sheet(lang, name, w, h):
    t = {k: k if lang == "tr" else v for k, v in ENGLISH.items()}
    e = []
    line = lambda x0, y0, x1, y1, s=.25: e.append(f'<path d="M{x0} {y0}L{x1} {y1}" stroke="#000" stroke-width="{s}" fill="none"/>')
    text = lambda x, y, t, size=2.4, anchor="start": e.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" fill="#000">{t}</text>')

    def field(x, y, id, value, size=3.4, fill="", anchor="start"):
        fill = f' freecad:autofill="{fill}"' if fill else ""
        e.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" fill="#000" freecad:editable="{id}"{fill}><tspan>{value}</tspan></text>')
    x0, y0, x1, y1 = 20, 10, w - 10, h - 10     # wider on the left, for the folder
    e.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="#000" stroke-width=".7"/>')
    for x, y, a, b in (((x0 + x1) / 2, y0, 0, -5), ((x0 + x1) / 2, y1, 0, 5), (x0, (y0 + y1) / 2, -5, 0), (x1, (y0 + y1) / 2, 5, 0)):    # centre marks
        line(x, y, x + a, y + b, .5)
    bx, by, bw, bh = x1 - 150, y1 - 30, 150, 30
    e.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="none" stroke="#000" stroke-width=".7"/>')
    line(bx, by + 16, bx + bw, by + 16)
    line(bx + 80, by, bx + 80, by + 16)
    line(bx + 80, by + 8, bx + 128, by + 8)
    line(bx + 128, by, bx + 128, by + 16)
    for x in (30, 66, 100, 128):
        line(bx + x, by + 16, bx + x, by + bh)
    text(bx + 2, by + 3.8, t["Parça"])
    field(bx + 2, by + 11.4, "title", t["Ad"], 6, "title")
    text(bx + 82, by + 5.2, t["Çizen"])
    field(bx + 95, by + 5.4, "creator", "-", 3.2, "author")
    text(bx + 82, by + 13.2, t["Onay"])
    field(bx + 95, by + 13.4, "approval_person", "-", 3.2)
    for x, label, id, value, fill in ((0, "Ölçek", "scale", "1 : 1", "scale"), (30, "Malzeme", "part_material", "-", ""), (66, "Çizim no", "drawing_number", "-", ""),
                                     (100, "Tarih", "date_of_issue", "-", "date"), (128, "Sayfa", "sheet_number", "1 / 1", "sheet")):
        text(bx + x + 2, by + 19.8, t[label])
        field(bx + x + 2, by + 26, id, value, 3.4, fill)
    cx, cy = bx + 139, by + 8       # first angle: the side seen from the left stands on the right
    e.append(f'<path d="M{cx - 8} {cy - 1.7}L{cx - 1.6} {cy - 3.2}V{cy + 3.2}L{cx - 8} {cy + 1.7}Z" fill="none" stroke="#000" stroke-width=".35"/>')
    e.append(f'<circle cx="{cx + 4.6}" cy="{cy}" r="3.2" fill="none" stroke="#000" stroke-width=".35"/><circle cx="{cx + 4.6}" cy="{cy}" r="1.7" fill="none" stroke="#000" stroke-width=".35"/>')
    text(x1 - 1, y1 + 4.6, name, 2.6, "end")
    text(x0, y1 + 4.6, t["Ölçüler mm"], 2.2)
    os.makedirs(os.path.join(OUT, lang), exist_ok=True)
    with open(os.path.join(OUT, lang, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" xmlns:freecad="https://www.freecad.org/wiki/index.php?title=Svg_Namespace" '
                f'width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n' + "\n".join(e) + "\n</svg>\n")


for lang in ("tr", "en"):
    sheet(lang, "A4", 297, 210)
    sheet(lang, "A3", 420, 297)
