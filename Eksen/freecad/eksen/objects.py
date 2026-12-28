"""How FreeCAD's objects look and read in our tree and time line."""
import re

from . import measures
from .core import several, tr

ICONS = {
    "Sketcher::SketchObject": "eskiz", "PartDesign::Body": "govde", "PartDesign::FeatureBase": "govde", "PartDesign::Pad": "uzat", "PartDesign::Pocket": "kes",
    "PartDesign::Revolution": "dondur", "PartDesign::Groove": "kanal", "PartDesign::Hole": "delik", "PartDesign::Fillet": "yuvarla",
    "PartDesign::Chamfer": "pah", "PartDesign::Draft": "egim", "PartDesign::Thickness": "kabuk", "PartDesign::Mirrored": "ayna",
    "PartDesign::LinearPattern": "dizi", "PartDesign::PolarPattern": "dairesel", "PartDesign::MultiTransform": "coklu", "PartDesign::Boolean": "birlestir",
    "PartDesign::AdditiveLoft": "gecis", "PartDesign::SubtractiveLoft": "kes_gecis", "PartDesign::AdditivePipe": "supur", "PartDesign::SubtractivePipe": "kes_supur",
    "PartDesign::AdditiveHelix": "sarmal", "PartDesign::SubtractiveHelix": "kes_sarmal", "PartDesign::Plane": "duzlem", "PartDesign::Line": "eksen",
    "PartDesign::Point": "nokta_ref", "PartDesign::CoordinateSystem": "koordinat", "Part::LocalCoordinateSystem": "koordinat", "App::LocalCoordinateSystem": "koordinat",
    "Part::DatumPlane": "duzlem", "Part::DatumLine": "eksen", "Part::DatumPoint": "nokta_ref", "PartDesign::ShapeBinder": "bag", "PartDesign::SubShapeBinder": "bag",
    "App::Plane": "duzlem", "App::Line": "eksen", "App::Point": "nokta_ref", "App::VarSet": "degisken", "Spreadsheet::Sheet": "tablo", "App::Part": "parca",
    "App::DocumentObjectGroup": "grup", "Assembly::AssemblyObject": "montaj", "Assembly::JointGroup": "mafsal", "App::Link": "bagli_kopya", "TechDraw::DrawPage": "cizim",
    "Part::Box": "govde", "Part::Cylinder": "silindir", "Part::Sphere": "kure", "Part::Cone": "koni", "Part::Torus": "halka", "Part::Fuse": "birlestir", "Part::MultiFuse": "birlestir",
    "Part::Cut": "cikar", "Part::Common": "kesisim", "Part::MultiCommon": "kesisim", "Part::Extrusion": "uzat", "Part::Revolution": "dondur", "Part::Fillet": "yuvarla",
    "Part::Chamfer": "pah", "Part::Mirroring": "ayna", "Part::Loft": "y_gecis", "Part::Sweep": "y_supur", "Part::Thickness": "y_kalin", "Part::Offset": "y_ofset",
    "Part::Face": "y_yuz", "Part::RuledSurface": "y_dogrusal", "Surface::Filling": "y_doldur", "Surface::GeomFillSurface": "y_sinir", "Surface::Extend": "y_genislet",
}
PRIMITIVES = {"Box": "govde", "Cylinder": "silindir", "Sphere": "kure", "Cone": "koni", "Ellipsoid": "elipsoid", "Torus": "halka", "Prism": "prizma", "Wedge": "kama"}
KIND = {
    "PartDesign::Pad": "Uzat", "PartDesign::Pocket": "Kes", "PartDesign::Revolution": "Döndür", "PartDesign::Groove": "Döndürerek kes", "PartDesign::Hole": "Delik",
    "PartDesign::Fillet": "Yuvarla", "PartDesign::Chamfer": "Pah", "PartDesign::Draft": "Eğim", "PartDesign::Thickness": "Kabuk", "PartDesign::Mirrored": "Ayna",
    "PartDesign::LinearPattern": "Dizi", "PartDesign::PolarPattern": "Dairesel dizi", "PartDesign::MultiTransform": "Birleşik dizi", "PartDesign::Boolean": "Birleştir",
    "PartDesign::AdditiveLoft": "Geçiş", "PartDesign::SubtractiveLoft": "Geçişle kes", "PartDesign::AdditivePipe": "Süpür", "PartDesign::SubtractivePipe": "Süpürerek kes",
    "PartDesign::AdditiveHelix": "Sarmal", "PartDesign::SubtractiveHelix": "Sarmal kes", "Sketcher::SketchObject": "Eskiz", "PartDesign::Plane": "Düzlem", "PartDesign::Line": "Eksen",
    "PartDesign::Point": "Nokta", "PartDesign::CoordinateSystem": "Koordinat takımı", "PartDesign::SubShapeBinder": "Başvuru", "PartDesign::ShapeBinder": "Başvuru",
    "PartDesign::Body": "Gövde", "PartDesign::FeatureBase": "İçe alınan katı", "App::VarSet": "Değişkenler", "Spreadsheet::Sheet": "Tablo",
}
# the measure that says most about a step
MAIN = {"PartDesign::Pad": "Length", "PartDesign::Pocket": "Length", "PartDesign::Fillet": "Radius", "PartDesign::Chamfer": "Size", "PartDesign::Thickness": "Value",
        "PartDesign::Draft": "Angle", "PartDesign::Revolution": "Angle", "PartDesign::Groove": "Angle", "PartDesign::Hole": "Diameter", "PartDesign::LinearPattern": "Occurrences",
        "PartDesign::PolarPattern": "Occurrences"}
HELPERS = {"PartDesign::Plane", "PartDesign::Line", "PartDesign::Point", "PartDesign::CoordinateSystem", "PartDesign::ShapeBinder", "PartDesign::SubShapeBinder",
           "Part::DatumPlane", "Part::DatumLine", "Part::DatumPoint", "Part::LocalCoordinateSystem"}


SOLIDS = {"Box": "Kutu", "Cylinder": "Silindir", "Sphere": "Küre", "Cone": "Koni", "Ellipsoid": "Elipsoid", "Torus": "Halka", "Prism": "Prizma", "Wedge": "Kama"}


def icon(o):
    t = o.TypeId.removesuffix("Python")
    i = ICONS.get(t)
    if i is None:
        for start in ("PartDesign::Additive", "PartDesign::Subtractive"):
            if t.startswith(start):
                return PRIMITIVES.get(t[len(start):], "govde")
        i = ("sabitle" if hasattr(o, "ObjectToGround") else "cizim" if t.startswith("TechDraw") else "uretim" if t.startswith("Path") else "mafsal" if hasattr(o, "JointType") else "yuzey" if t.startswith("Surface")
             else "parca")
    return i


def kind(o):
    t = o.TypeId.removesuffix("Python")
    if t in KIND:
        return tr(KIND[t])
    for start in ("PartDesign::Additive", "PartDesign::Subtractive"):
        if t.startswith(start) and t[len(start):] in SOLIDS:
            return tr(SOLIDS[t[len(start):]])
    return ""


# what FreeCAD calls the parts of its machining jobs and drawings, unless the user gave them a name
GIVEN = {"Job": "İş", "Operations": "İşlemler", "Model": "Model", "Stock": "Ham parça", "SetupSheet": "Hazır değerler", "Tools": "Takımlar", "Joints": "Bağlantılar", "Template": "Antet"}


# names that FreeCAD gives to new objects where they differ from their type
NAMED = {"Plane": "DatumPlane", "Line": "DatumLine", "Point": "DatumPoint", "CoordinateSystem": "Local_CS", "SubShapeBinder": "Binder", "FeatureBase": "BaseFeature", "SketchObject": "Sketch",
         "Sheet": "Spreadsheet"}


def label(o):
    """The name to show: the user's own, else a readable one for what FreeCAD calls "DatumPlane"."""
    if o.Label != o.Name:
        return o.Label
    if o.Label in GIVEN:
        return tr(GIVEN[o.Label])
    if o.TypeId.startswith("Path::"):       # a machining step reads like its button
        from . import commands
        m = re.fullmatch(r"(.+?)(\d*)", o.Name)
        c = commands.get("CAM_" + m[1])
        if c is not None:
            return f"{c.name} {int(m[2]) + 1}" if m[2] else c.name
    tail, m = o.TypeId.removesuffix("Python").partition("::")[2], re.fullmatch(r"(.+?)(\d{3,})?", o.Name)
    if m[1] in (tail, NAMED.get(tail), tail.removeprefix("Additive").removeprefix("Subtractive")) and (k := kind(o)):
        return f"{k} {int(m[2]) + 1}" if m[2] else k        # and so does a step of a part: "Fillet001" is "Yuvarla 2"
    return o.Label


def summary(o):
    """Name and main measure of a step: ("Taban", "Uzat · 12 mm")."""
    text, prop = kind(o) or tr("İşlem"), MAIN.get(o.TypeId)
    if prop and hasattr(o, prop):
        v = getattr(o, prop)
        if prop == "Occurrences":
            text += f" · {v} {tr('adet')}"
        elif prop == "Length" and getattr(o, "Type", "Length") not in ("Length", "TwoLengths"):
            text += f" · {tr('sonuna kadar')}"
        else:
            n = float(getattr(v, "Value", v))
            text += f" · {'ø' if prop == 'Diameter' else ''}{f'{measures.number(n)}°' if prop == 'Angle' else measures.length(n)}"
    if o.TypeId == "Sketcher::SketchObject":
        text += f" · {several(o.GeometryCount, 'çizgi')}"
    return label(o), text


def next_label(d, word):
    """"Eskiz 1", "Eskiz 2", …: the first number that is free."""
    used, n = {o.Label for o in d.Objects}, 1
    while f"{word} {n}" in used:
        n += 1
    return f"{word} {n}"


def broken(o):
    from . import state
    return ("Invalid" in o.State or not o.isValid()) and o is not state.open_object()       # the card of an open step says itself what is missing


def off(o):
    return bool(getattr(o, "Suppressed", False))
