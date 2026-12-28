"""What someone makes with the program. It puts the tabs and tools for that work first and sets what weights are reckoned with. Nothing is taken away."""
from collections import namedtuple

from .core import pref, set_pref
from .events import bus

Purpose = namedtuple("Purpose", "id name text icon tabs lead stuff")
# tabs: their order; lead: {(tab, group): tools that move to the front}; stuff: the material that weights are told for
PURPOSES = {p.id: p for p in (
    Purpose("all", "Her şey", "Biraz ondan, biraz bundan.", "parca", "sketch solid surface assembly drawing make print", {}, ""),
    Purpose("print", "3B baskı", "Tabla, destek denetimi, tek tıkla dilimleyici.", "dilimleyici", "sketch solid print assembly surface drawing make", {}, "PLA"),
    Purpose("machine", "Makine ve ürün", "Çok parçalı işler, montaj, teknik resim.", "montaj", "sketch solid assembly drawing surface make print", {}, "Çelik"),
    Purpose("metal", "Torna ve freze", "Döndürme önde, takım yolu yanında.", "mil", "sketch solid make drawing assembly surface print",
            {("solid", "Oluştur"): "y.sketch y.revolve y.extrude PartDesign_Hole y.groove", ("solid", "Değiştir"): "PartDesign_Chamfer PartDesign_Fillet"}, "Çelik"),
    Purpose("flat", "Lazer ve sac", "Bir yüzü DXF ya da SVG olarak al.", "lazer", "sketch solid make drawing assembly surface print", {("make", "Lazer"): "first"}, "Çelik"),
)}
# grams in a cubic centimetre
STUFF = (("Çelik", 7.85), ("Paslanmaz çelik", 7.9), ("Alüminyum", 2.7), ("Pirinç", 8.5), ("Bakır", 8.96), ("Titanyum", 4.5), ("Döküm demir", 7.2), ("PLA", 1.24), ("PETG", 1.27),
         ("ABS", 1.04), ("ASA", 1.07), ("TPU", 1.21), ("PA (naylon)", 1.14), ("POM", 1.41), ("Pleksi", 1.19), ("Polikarbonat", 1.2), ("Reçine", 1.15), ("MDF", .75), ("Kontrplak", .6))


def current():
    return PURPOSES.get(pref("Purpose", "all"), PURPOSES["all"])


def prints():
    """Does this work have to do with a 3D printer?"""
    return current().id in ("print", "all")


def choose(id):
    was = current()
    set_pref("Purpose", id)
    if not prints() and pref("BedOn", False):       # nobody turns steel on the plate of a printer; it comes back with the printing
        set_pref("BedOn", False)
        set_pref("BedBack", True)
    elif prints() and pref("BedBack", False):
        set_pref("BedOn", True)
        set_pref("BedBack", False)
    if pref("Stuff", "") == was.stuff:       # a material someone chose for themselves stays
        set_pref("Stuff", current().stuff)
    bus.purpose.emit()


def order(tabs):
    """The tabs of the ribbon in the order of the work."""
    want = current().tabs.split()
    return sorted(tabs, key=lambda t: want.index(t[0]) if t[0] in want else len(want))


def groups(tab, all_):
    """The groups of a tab, with the tools of this work at the front."""
    lead, out = current().lead, []
    for title, seen, more in all_:
        first = lead.get((tab, title))
        if first == "first":
            out.insert(0, (title, seen, more))
            continue
        if first:
            wanted, have = first.split(), seen.split()
            front = [i for i in wanted if i in have or i in more.split()]
            rest = [i for i in have if i not in front]
            keep = max(len(have), len(front))
            seen = " ".join((front + rest)[:keep])
            more = " ".join((front + rest)[keep:] + [i for i in more.split() if i not in front])
        out.append((title, seen, more))
    return out


def weight(volume):
    """"1,12 kg" for so many mm³ of the chosen material; nothing when none is chosen."""
    from . import measures
    dense = dict(STUFF).get(pref("Stuff", ""))
    if dense is None:
        return ""
    g = volume / 1000 * dense
    if measures.now() in (measures.IN, measures.FT):
        lb = g / 453.592
        return f"{measures.number(lb, 2)} lb" if lb >= 1 else f"{measures.number(lb * 16, 2)} oz"
    return f"{measures.number(g / 1000, 2)} kg" if g >= 1000 else f"{measures.number(g, 1 if g < 100 else 0)} g"
