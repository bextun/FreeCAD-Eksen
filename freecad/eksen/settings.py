"""The settings: one large page, sorted by subject, with a search. Every choice works at once; there is nothing to confirm."""
import os

import FreeCAD as App
import FreeCADGui as Gui
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import QRectF, Qt, Signal

from . import commands, guest, hands, layouts, measures, state, theme
from .commands import trigger
from .core import Later, fold, guard, keys, paints, params, pref, set_pref, soon, tr, turkish
from .events import bus
from .pages import Bare, Group, Nav, Page, Programs, Purposes, Row, Scroll, link_button, printer_combo, stuff_combo
from .theme import T, elide
from .updates import PAGE
from .widgets import Button, Combo, Label, NumberField, Paragraph, Segment, TextField, draw_icon, draw_keycap, draw_text, keycap_width, rounded


# ---------------------------------------------------------------- small controls
def switch(group, name, default, run=None, reverse=False):
    """A switch for a setting of FreeCAD."""
    def put(on):
        params(group).SetBool(name, on != reverse)
        if run:
            run(on)
    return Bare(params(group).GetBool(name, default) != reverse, put, name=f"set{name}")


def own_switch(name, default, run=None):
    """A switch for one of our own settings."""
    def put(on):
        set_pref(name, on)
        if run:
            run(on)
    return Bare(pref(name, default), put, name=f"set{name}")


def combo(options, now, run, name=None):
    """options = [(value, text), …]"""
    c = Combo(name=name)
    c.addItems([t for _, t in options])
    values = [v for v, _ in options]
    c.setCurrentIndex(values.index(now) if now in values else -1)
    c.activated.connect(guard(lambda i: run(values[i])))
    return c


def nearest(value, values):
    return min(values, key=lambda v: abs(v - value))


# ---------------------------------------------------------------- the pages
def look():
    from . import viewport
    from .shell import shell
    s = Segment([("dark", tr("Koyu"), "ay"), ("light", tr("Açık"), "gunes"), ("system", tr("Sistem"), "ekran")], theme.choice(), name="setTheme")
    s.changed.connect(guard(theme.choose))
    bus.theme.connect(Later(lambda: s.set_value(theme.choice()), 0, s))
    lang = combo(languages(), params("General").GetString("Language", ""), choose_language, "setLanguage")
    view = params("View")
    flat = Segment([(False, tr("Paralel"), "paralelbak"), (True, tr("Perspektif"), "perspektif")], view.GetBool("Perspective", False), name="setProjection")

    def project(on):
        view.SetBool("Perspective", on)
        view.SetBool("Orthographic", not on)
        viewport.set_projection(on)
    flat.changed.connect(guard(project))
    smooth = combo([(0, tr("Kapalı")), (2, "2×"), (3, "4×"), (4, "8×")], view.GetInt("AntiAliasing", 0), lambda n: view.SetInt("AntiAliasing", n), "setSmooth")
    return [
        Group(tr("Renk ve dil"), [
            Row(tr("Tema"), s, tr("Sistem seçiliyken gündüz ve gece ayarını bilgisayarından alır."), "dark light koyu açık renk", 270),
            Row(tr("Dil"), lang, tr("Programı kapatıp açınca değişir."), "language türkçe english ingilizce", 210)]),
        Group(tr("Üst bar"), [
            Row(tr("İkonların altında adları göster"), own_switch("ToolNames", True, lambda _: shell.ribbon.names()), tr("Kapatınca üst bar incelir. Üzerine gelince adı yine görünür."), "ribbon toolbar labels names text isim")]),
        Group(tr("Model görünümü"), [
            Row(tr("Yer ızgarası"), own_switch("Grid", True, show_grid), tr("Modelin altında ölçüye göre sıklaşan çizgiler."), "grid"),
            Row(tr("Görünüm küpü"), own_switch("Cube", True, lambda _: show_cube()), tr("Sağ üstteki küp; yüzüne tıklayınca oradan bakar."), "cube navigation"),
            Row(tr("Modelin yanında ölçü kutusu"), own_switch("ValueBox", True), tr("Uzatırken ölçüyü modelin yanında yazarsın."), "value box"),
            Row(tr("Bakış"), flat, tr("Perspektifte uzaktaki kenarlar kısalır; paralelde ölçüler gerçek oranında durur."), "perspective orthographic", 230),
            Row(tr("Yumuşak bakış geçişleri"), own_switch("Smooth", True), "", "animation animasyon"),
            Row(tr("Kenar yumuşatma"), smooth, tr("Yeni açılan pencerelerde geçerli olur. Yavaş ekran kartında kapat."), "anti aliasing msaa", 110)]),
    ]


def mouse():
    programs = Programs()
    view = params("View")
    styles = {"CAD": "CAD", "Revit": "Revit", "SolidWorks": "SolidWorks", "Blender": "Blender", "Touchpad": tr("Dokunmatik yüzey"), "Gesture": tr("Parmak hareketleri"),
              "MayaGesture": "Maya", "OpenCascade": "OpenCascade", "OpenSCAD": "OpenSCAD", "TinkerCAD": "TinkerCAD", "Siemens NX": "Siemens NX", "SiemensNX": "Siemens NX", "Inventor": "Open Inventor"}
    own = combo([(k, styles.get(k, k)) for k in layouts.FREECAD], layouts.style(), lambda k: layouts.choose("freecad", k), "setFreecadMouse")
    fine = Row(tr("FreeCAD'in fare biçimi"), own, tr("FreeCAD'de hangisini kullanıyorsan onu seç."), "navigation style gesture touchpad", 210)
    left = Segment([("box", tr("Kutuyla seç"), None), ("orbit", tr("Döndür|bakış"), None), ("pan", tr("Kaydır"), None)], layouts.mouse()["L"], name="setLeft")
    left.changed.connect(guard(layouts.set_left))
    wheel = Segment([(True, tr("Yakınlaş"), None), (False, tr("Uzaklaş"), None)], view.GetBool("InvertZoom", True), name="setWheel")
    wheel.changed.connect(guard(lambda near: (view.SetBool("InvertZoom", near), programs.again())))
    around = combo([("pointer", tr("İmlecin altındaki nokta")), ("model", tr("Modelin ortası")), ("screen", tr("Ekranın ortası"))], pref("Pivot", "pointer"), lambda v: set_pref("Pivot", v), "setPivot")
    turn = Segment([("slow", tr("Yavaş"), None), ("even", tr("Orta"), None), ("fast", tr("Hızlı"), None)], pref("TurnSpeed", "even"), name="setTurnSpeed")
    turn.changed.connect(guard(lambda n: set_pref("TurnSpeed", n)))
    free = Segment([("level", tr("Dik kalsın"), None), ("free", tr("Serbest dönsün"), None)], "free" if layouts.free() else "level", name="setOrbit")
    free.changed.connect(guard(lambda way: set_pref("Orbit", way)))
    ring = combo([("hover", tr("Üstüne gelince açılsın")), ("always", tr("Hep açık dursun")), ("click", tr("Tıklayınca açılsın"))], pref("RingList", "hover"), lambda v: set_pref("RingList", v), "setRing")

    def again():
        fine.off = layouts.current().id != "freecad"
        fine.setVisible(not fine.off)
        left.set_value(layouts.mouse()["L"])
        wheel.set_value(view.GetBool("InvertZoom", True))
        own.setCurrentIndex(list(layouts.FREECAD).index(layouts.style()))
        free.set_value("free" if layouts.free() else "level")
    later = Later(again, 0, programs)
    bus.keys.connect(later)
    first = Free(tr("Hangi programa alışıksın?"), programs, tr("Fare, tekerlek ve kısayollar birlikte değişir. Seçince hemen geçerli olur."), "fusion solidworks blender onshape inventor mouse fare")
    again()
    return [
        first,
        Group(tr("Ayrıca"), [
            fine,
            Row(tr("Boşlukta sol tuşla sürükleyince"), left, tr("Tıklamak her zaman seçer."), "left drag select", 290),
            Row(tr("Tekerleği ileri çevirince"), wheel, "", "wheel zoom invert tekerlek yön", 200),
            Row(tr("İmlecin olduğu yere yakınlaş"), switch("View", "ZoomAtCursor", True), "", "zoom cursor"),
            Row(tr("Döndürme hızı"), turn, "", "orbit rotation speed sensitivity fast slow hassasiyet", 240),
            Row(tr("Döndürürken model"), free, tr("Dik kalınca altı hep altta durur, serbestken her yöne döner."), "orbit style turntable trackball free arcball ufuk", 270),
            Row(tr("Döndürme merkezi"), around, "", "pivot orbit center rotation", 210),
            Row(tr("Dokunmatik yüzeyde iki parmakla kaydır"), own_switch("TouchPad", True), tr("Sıkıştırınca yakınlaşır."), "touchpad trackpad"),
            Row(tr("Sağ tık menüsündeki liste"), ring, tr("Halkanın altındaki uzun liste ne zaman açılsın."), "right click ring marking menu", 210)]),
    ]


def shortcuts():
    return [Keys()]


def units():
    p = params("Units")
    now = App.Units.getSchema()
    names = [(n, tr(t)) for n, t in measures.COMMON]
    if now not in dict(names):
        names.append((now, App.Units.listSchemas(now) if isinstance(App.Units.listSchemas(now), str) else str(now)))
    say = Label("", "mu", 12)

    def show():
        say.setText(tr("Örnek: {}").format(f"{measures.length(25.4, int(p.GetInt('Decimals', 2)))}   ·   {measures.area(645.16)}"))

    def pick(n):
        measures.choose(n)
        digits.setCurrentIndex(p.GetInt("Decimals", 2) - 1)
        show()
        bus.recomputed.emit()
    unit = combo(names, now, pick, "setUnit")
    digits = combo([(n, str(n)) for n in range(1, 7)], p.GetInt("Decimals", 2), lambda n: (App.Units.setDecimals(n) if hasattr(App.Units, "setDecimals") else None, p.SetInt("Decimals", n), show()), "setDigits")
    comma = combo([(1, tr("Seçilen dildeki gibi")), (0, tr("Sistemdeki gibi")), (2, "1234.5")], params("General").GetInt("UseLocaleFormatting", 0), lambda n: params("General").SetInt("UseLocaleFormatting", n), "setComma")
    show()
    return [
        Group(tr("Ölçü"), [
            Row(tr("Birim"), unit, tr("Açık tasarımda ve yenilerinde geçerli olur. Kutulara her zaman başka birimle de yazabilirsin: 1 in, 2 cm gibi."), "unit mm inch metre inç", 210),
            Row(tr("Virgülden sonraki basamak"), digits, tr("Eskizdeki ve teknik resimdeki ölçüler için."), "decimals", 90),
            Row(tr("Sayıların yazımı"), comma, tr("Programı kapatıp açınca değişir."), "decimal point comma", 210)]),
        say,
        Group(tr("Eskizde"), [
            Row(tr("Ölçülerin yanında birim yazmasın"), switch("Mod/Sketcher", "HideUnits", False), "", "hide units"),
            Row(tr("Ölçü verince değerini hemen sor"), switch("Mod/Sketcher", "ShowDialogOnDistanceConstraint", True), "", "dimension dialog")]),
    ]


def files():
    from . import carry
    d = params("Document")
    every = combo([(0, tr("Kapalı"))] + [(n, tr("{} dakikada bir").format(n)) for n in (1, 2, 5, 10, 15, 30)],
                  nearest(d.GetInt("AutoSaveTimeout", 15), (1, 2, 5, 10, 15, 30)) if d.GetBool("AutoSaveEnabled", True) else 0,
                  lambda n: (d.SetBool("AutoSaveEnabled", n > 0), n and d.SetInt("AutoSaveTimeout", n)), "setAutosave")
    old = combo([(0, tr("Tutma"))] + [(n, str(n)) for n in (1, 3, 5, 10)], nearest(d.GetInt("CountBackupFiles", 1), (1, 3, 5, 10)) if d.GetBool("CreateBackupFiles", True) else 0,
                lambda n: (d.SetBool("CreateBackupFiles", n > 0), n and d.SetInt("CountBackupFiles", n)), "setBackups")
    undo = combo([(n, str(n)) for n in (20, 50, 100, 200)], nearest(d.GetInt("MaxUndoSize", 20), (20, 50, 100, 200)), lambda n: d.SetInt("MaxUndoSize", n), "setUndo")
    recent = combo([(n, str(n)) for n in (4, 8, 12, 20)], nearest(params("RecentFiles").GetInt("RecentFiles", 12), (4, 8, 12, 20)), lambda n: params("RecentFiles").SetInt("RecentFiles", n), "setRecent")

    pair = QtWidgets.QWidget()
    line = QtWidgets.QHBoxLayout(pair)
    line.setContentsMargins(0, 0, 0, 0)
    line.setSpacing(8)
    for t, icon, run, name in ((tr("Dışa aktar"), "disari", carry.send, "setSend"), (tr("İçe aktar"), "iceri", carry.fetch, "setFetch")):
        line.addWidget(Button(t, icon, "plain", 32, 15, radius=9, clicked=run, name=name), 1)

    def text(name):
        f = TextField(d.GetString(name, ""), name=f"set{name}")
        f.editingFinished.connect(guard(lambda: d.SetString(name, f.text().strip())))
        return f
    return [
        Group(tr("Güvende kalsın"), [
            Row(tr("Kurtarma kopyası"), every, tr("Program ya da elektrik giderse kaldığın yerden sürdürürsün."), "autosave recovery otomatik kayıt", 170),
            Row(tr("Eski sürümler"), old, tr("Her kayıtta bir önceki dosya .FCBak olarak yanında kalır."), "backup yedek", 110),
            Row(tr("Geri alınabilen adım"), undo, "", "undo", 110)]),
        Group(tr("Dosyanın içindeki bilgiler"), [
            Row(tr("Adın"), text("prefAuthor"), tr("Yeni tasarımların bilgilerine yazılır. Boş bırakabilirsin."), "author yazar", 230),
            Row(tr("Firma"), text("prefCompany"), "", "company şirket", 230),
            Row(tr("Listede duran son dosya sayısı"), recent, "", "recent files", 110)]),
        Group(tr("Ayarların"), [
            Row(tr("Bütün ayarların tek dosyada"), pair, tr("Başka bilgisayara taşı ya da birine ver. Adın, dosyaların ve klasörlerin içinde olmaz."), "export import backup share settings yedek", 250)]),
    ]


FINE = {"fast": (1.0, 35.0), "even": (.5, 28.5), "fine": (.05, 8.0)}


def set_fineness(which):
    """How round things that are round look: for new objects and for those that are open."""
    a, b = FINE[which]
    p = params("Mod/Part")
    p.SetFloat("MeshDeviation", a)
    p.SetFloat("MeshAngularDeflection", b)
    for name in App.listDocuments():
        for o in App.getDocument(name).Objects:
            v = o.ViewObject
            if v is not None and hasattr(v, "Deviation") and hasattr(v, "AngularDeflection"):
                v.Deviation, v.AngularDeflection = a, b


def modelling():
    now = params("Mod/Part").GetFloat("MeshDeviation", .5)
    fine = Segment([("fast", tr("Hızlı"), None), ("even", tr("Dengeli"), None), ("fine", tr("İnce"), None)], min(FINE, key=lambda k: abs(FINE[k][0] - now)), name="setFine")
    fine.changed.connect(guard(set_fineness))
    near = Segment([(5, tr("Kısa"), None), (7, tr("Orta"), None), (10, tr("Geniş"), None)], nearest(pref("Reach", 7), (5, 7, 10)), name="setReach")
    near.changed.connect(guard(lambda n: (set_pref("Reach", n), hands.reach())))
    return [
        Group(tr("Katı"), [
            Row(tr("Kenarı yakalama mesafesi"), near, tr("Geniş olunca kenara yaklaşman yeter, çok küçük yüzleri seçmek zorlaşır."), "pick radius selection edge snap", 240),
            Row(tr("Yuvarlak yüzeylerin inceliği"), fine, tr("Yalnızca ekrandaki görüntü; modelin kendisi hep tam yuvarlaktır."), "tessellation deviation mesh", 240),
            Row(tr("Modelin üstündeki oklar"), switch("Gui/Gizmos", "EnableGizmos", True), tr("Uzatırken ya da yuvarlarken ölçüyü okla çekersin."), "gizmo dragger arrow"),
            Row(tr("Değişen yeri saydam göster"), switch("Mod/PartDesign/Preview", "ShowTransparentPreview", True), "", "preview önizleme"),
            Row(tr("Aynı düzlemdeki yüzleri birleştir"), switch("Mod/PartDesign", "RefineModel", True), tr("İşlemden sonra gereksiz çizgi kalmaz."), "refine"),
            Row(tr("Ayrı duran parçalar tek gövdede olabilsin"), switch("Mod/PartDesign", "AllowCompoundDefault", True), "", "compound multiple solids")]),
        Group(tr("Eskiz"), [
            Row(tr("Çizim aracı açık kalsın"), switch("Mod/Sketcher", "ContinuousCreationMode", True), tr("Bir daire çizince sıradakini çizmeye devam edersin."), "continue mode"),
            Row(tr("Kısıt aracı açık kalsın"), switch("Mod/Sketcher", "ContinuousConstraintMode", True), "", "constraint"),
            Row(tr("Fazla kısıtı kendiliğinden sil"), switch("Mod/Sketcher", "AutoRemoveRedundants", False), "", "redundant"),
            Row(tr("İmlecin yanında koordinat"), switch("Mod/Sketcher", "ShowCursorCoords", True), "", "coordinates")]),
    ]


class Version(QtWidgets.QWidget):
    """This version, the next one, and the one button that leads there."""

    def __init__(self):
        super().__init__()
        from .updates import updates
        from .welcome import Mark
        self.updates = updates
        self.name, self.line = Label("", "tx", 17, 700), Label("", "mu", 12.5)
        self.button = Button("", None, "primary", 36, radius=10, weight=600, clicked=self._press, name="updateButton")
        text = QtWidgets.QVBoxLayout()
        text.setSpacing(2)
        text.addWidget(self.name)
        text.addWidget(self.line)
        head = QtWidgets.QHBoxLayout()
        head.setSpacing(16)
        head.addWidget(Mark(52))
        head.addLayout(text, 1)
        head.addWidget(self.button)
        self.title = Label("", "tx", 13, 600)
        self.notes = Paragraph("", 13)
        self.page = link_button(tr("GitHub'da oku"), lambda: QtGui.QDesktopServices.openUrl(QtCore.QUrl(PAGE)), "disari", "updatePage")
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(20, 18, 20, 16)
        box.setSpacing(8)
        box.addLayout(head)
        box.addSpacing(26)
        box.addWidget(self.title)
        box.addWidget(self.notes)
        box.addSpacing(4)
        box.addWidget(self.page, 0, Qt.AlignmentFlag.AlignLeft)
        updates.changed.connect(Later(self.tell, 0, self))
        self.tell()

    def tell(self):
        from .updates import freecad, notes, own
        u, version = self.updates, own()[0]
        new = u.state in ("new", "fetching", "ready") or u.state == "trouble" and u.found
        self.name.setText(f"FreeCAD Eksen {version}")
        self.line.setText({"": tr("FreeCAD {} ile çalışıyor.").format(freecad()), "asking": tr("GitHub'a soruluyor …"), "newest": tr("En yeni sürüm sende."), "trouble": u.trouble,
                           "new": (tr("{} çıktı. Eklenti yöneticisinden güncellersin.") if guest.here else tr("{} çıktı.")).format(u.found.get("version", "")), "fetching": tr("Hazırlanıyor … %{}. Bu sırada çalışmaya devam edebilirsin.").format(round(u.part * 100)),
                           "ready": tr("{} hazır. Açık tasarımların yeniden açılacak.").format(u.found.get("version", ""))}[u.state])
        self.button.setText({"": tr("Şimdi bak"), "newest": tr("Şimdi bak"), "asking": tr("Bakılıyor …"), "new": tr("Güncelle") if u.possible() else tr("Eklenti yöneticisini aç") if guest.here else tr("İndir"), "fetching": tr("Hazırlanıyor …"),
                             "ready": tr("Yeniden başlat"), "trouble": tr("Yeniden dene")}[u.state])
        self.button.setEnabled(u.state not in ("asking", "fetching"))
        self.button.updateGeometry()
        lines = (u.found.get("notes") or {}).get("tr" if turkish() else "en", []) if new else notes()
        self.title.setText(tr("{} ile gelenler").format(u.found["version"]) if new else tr("Bu sürümde"))
        self.title.setVisible(bool(lines))
        self.notes.setText("\n".join("•  " + str(x)[:300] for x in lines[:12]))
        self.notes.setVisible(bool(lines))
        self.update()

    def _press(self):
        u = self.updates
        if u.state == "ready":
            u.install()
        elif u.state == "new" and guest.here:
            close()
            soon(lambda: Gui.runCommand("Std_AddonMgr"))
        elif u.state == "new" and not u.possible():
            QtGui.QDesktopServices.openUrl(QtCore.QUrl(PAGE))
        elif u.state == "new" or u.state == "trouble" and u.found:
            u.fetch()
        else:
            u.ask()

    @paints
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        rounded(p, self.rect(), 12, T.soft("fld", .55), T.ln)
        if self.updates.state == "fetching":
            r = QRectF(20, 84, self.width() - 40, 4)
            rounded(p, r, 2, T.ln)
            rounded(p, QRectF(r.x(), r.y(), max(4.0, r.width() * self.updates.part), 4), 2, T.focus)


def renewal():
    from .updates import updates
    news = Row(tr("Yeni FreeCAD"), None, "", "freecad new version")

    def tell():
        news.help.setText((tr("FreeCAD {} çıktı. Eksen'in ona uyan sürümü çıkana kadar bu FreeCAD'de kalman iyi olur.") if guest.here else tr("FreeCAD {} çıktı. Eksen ile denenip hazır olunca buradan birlikte gelecek.")).format(updates.freecad))
        news.off = not updates.freecad
        news.setVisible(not news.off)
    news.help = Paragraph("", 12)
    news.layout().itemAt(0).layout().addWidget(news.help)
    updates.changed.connect(Later(tell, 0, news))
    tell()
    return [Free("", Version(), "", "version update release güncelleme yenilik"),
            Group("", [Row(tr("Yeni sürüm çıkınca haber ver"), own_switch("UpdateCheck", True), tr("Günde bir kez GitHub'a sorar. Senden ya da tasarımlarından hiçbir şey göndermez."), "update check privacy"), news])]


def more():
    from . import sheets, welcome

    def b(text, run, name=None):
        return link_button(text, lambda: (close(), soon(run)), name=name)

    def folder():
        QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(App.getUserAppDataDir()))
    return [
        Group(tr("FreeCAD"), [
            Row(tr("Normal FreeCAD"), b(tr("Dön"), guest.off, "setNormal"), tr("FreeCAD kendi görünümüyle açılır, kendi ayarlarıyla. Görünüm menüsünden Eksen'e dönersin."), "original classic switch back eski klasik"),
            Row(tr("FreeCAD'in bütün ayarları"), b(tr("Aç"), lambda: trigger("Std_DlgPreferences"), "setAll"), tr("Burada olmayan her şey orada durur."), "preferences tercihler"),
            Row(tr("Eklentiler"), b(tr("Aç"), lambda: Gui.runCommand("Std_AddonMgr"), "setAddons"), tr("Vida, sac metal ve daha yüzlercesi; çalışma alanı olarak sekmelere gelir."), "addon manager workbench"),
            Row(tr("Makrolar"), b(tr("Aç"), lambda: Gui.runCommand("Std_DlgMacroExecute"), "setMacros"), "", "macro python")]),
        Group(tr("Klasik pencereler"), [
            Row(tr(text), b(tr("Aç"), lambda n=name: sheets.dock(n, True))) for name, text, _ in sheets.DOCKS]),
        Group(tr("Eksen"), [
            Row(tr("Karşılama ekranı"), b(tr("Aç"), welcome.show, "setWelcome"), tr("Görünüm, alışkanlık ve amaç: üç kısa seçim."), "welcome first start"),
            Row(tr("Ayar klasörü"), b(tr("Göster"), folder, "setFolder"), App.getUserAppDataDir(), "profile folder"),
            Row(tr("Eksen'in ayarları"), b(tr("İlk hâline getir"), reset, "setReset"), tr("Tema, fare, kısayollar ve bu sayfadakiler. Tasarımlarına dokunmaz."), "reset sıfırla")]),
    ]


def work():
    from . import printing, purpose
    fields = []
    size = QtWidgets.QWidget()
    line = QtWidgets.QHBoxLayout(size)
    line.setContentsMargins(0, 0, 0, 0)
    line.setSpacing(6)
    for n, first in (("BedX", 220.0), ("BedY", 220.0), ("BedZ", 250.0)):
        f = NumberField("mm", pref(n, first), minimum=10, step=10, digits=0, name="set" + n)
        f.setFixedWidth(84)
        f.edited.connect(guard(lambda v, n=n: (set_pref(n, float(v)), printing.show_bed(True))))
        fields.append(f)
        line.addWidget(f)
    own = Row(tr("Tablanın ölçüsü"), size, tr("Genişlik, derinlik, yükseklik."), "build volume size")
    printer = printer_combo()

    def show(*_):
        own.off = pref("Bed", "") != printing.OWN
        own.setVisible(not own.off)
    printer.activated.connect(guard(show))
    show()
    found = printing.slicers()
    slicer = combo([("", tr("Birden çoksa sor"))] + [(n, n) for n in found], pref("Slicer", "") if pref("Slicer", "") in found else "", lambda n: set_pref("Slicer", n), "setSlicer")
    printers = Group(tr("3B baskı"), [
        Row(tr("Yazıcı"), printer, tr("Tablası yerde görünür; tasarım büyük gelirse kırmızı olur."), "printer bed bambu prusa creality ender", 230),
        own,
        Row(tr("Dilimleyici"), slicer, tr("Bu bilgisayarda bulunanlar.") if found else tr("Bu bilgisayarda dilimleyici bulamadım."), "slicer orca cura bambu prusa", 210)])

    def needed():
        printers.off = not purpose.prints() and not pref("BedOn", False)
        printers.look([])
    bus.purpose.connect(Later(needed, 0, printers))
    needed()
    return [
        Free(tr("Ne yapıyorsun?"), Purposes(), tr("İlgili sekmeler ve araçlar öne gelir; hiçbiri kaybolmaz."), "purpose 3d print metal lathe laser baskı torna freze lazer amaç"),
        printers,
        Group(tr("Ağırlık"), [
            Row(tr("Malzeme"), stuff_combo(), tr("Bir gövde seçince altta ağırlığı da yazar."), "weight material density kütle yoğunluk", 210)]),
    ]


PAGES = (("look", "Görünüm", "palet", look), ("purpose", "Ne için", "durbun", work), ("mouse", "Fare", "fare", mouse), ("keys", "Kısayollar", "klavye", shortcuts), ("units", "Ölçü ve birim", "birimler", units),
         ("model", "Modelleme", "kup", modelling), ("files", "Dosya", "kaydet", files), ("update", "Güncelleme", "yenile", renewal), ("more", "Gelişmiş", "ayar", more))


# ---------------------------------------------------------------- what the choices do
def show_grid(on):
    from .shell import shell
    b = shell.nav.grid
    if b.isChecked() != on:
        b.setChecked(on)
        shell.nav.toggle_grid()


def show_cube():
    from .shell import shell
    shell.cube.follow()
    shell.nav._show()


def languages():
    out = []
    for name, code in Gui.supportedLocales().items():
        own = name if name == "English" else QtCore.QLocale(code).nativeLanguageName()      # Qt says "American English"
        out.append((name, own[:1].upper() + own[1:] if own else name))
    first = [x for n in ("English", "Turkish") for x in out if x[0] == n]
    return [("", tr("Sistemin dili"))] + first + sorted((x for x in out if x not in first), key=lambda x: fold(x[1]))


def choose_language(name, quiet=False):
    from . import updates
    from .shell import shell
    params("General").SetString("Language", name)
    if not quiet:
        again = updates.starter()
        shell.say(tr("Dil, programı kapatıp açınca değişir."), "bilgi", action=tr("Yeniden başlat") if again else None, run=lambda: (close(), updates.restart()), ms=9000)


def reset():
    from .shell import shell
    from .presets import FIRST
    m = QtWidgets.QMessageBox(QtWidgets.QMessageBox.Icon.Question, tr("Ayarlar"), tr("Eksen'in ayarları ilk hâline dönsün mü?"), QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No, shell.mw)
    if m.exec() != QtWidgets.QMessageBox.StandardButton.Yes:
        return
    p = params()
    for kind, name, _ in p.GetContents() or ():
        if name not in ("Recent", "TreeFolds", "Dark", "Tried"):
            {"String": p.RemString, "Boolean": p.RemBool, "Integer": p.RemInt, "Float": p.RemFloat}.get(kind, lambda n: None)(name)
    layouts.reset_keys()
    layouts.forget()
    layouts.choose(FIRST["Mod/Eksen"]["Layout"])
    show_grid(True)
    show_cube()
    shell.say(tr("Ayarlar ilk hâline döndü."), "tamam")


# ---------------------------------------------------------------- a part that is not made of rows
class Free(QtWidgets.QWidget):
    """A heading, a sentence and something of its own below."""

    def __init__(self, title, inside, help="", words=""):
        super().__init__()
        self.words = fold(f"{title} {help} {words}")
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)
        if title:
            box.addWidget(Label(title, "tx", 15, 600))
        if help:
            box.addWidget(Paragraph(help, 12.5))
        if title or help:
            box.addSpacing(8)
        box.addWidget(inside)

    def look(self, words):
        on = not words or all(w in self.words for w in words)
        self.setVisible(on)
        return on


# ---------------------------------------------------------------- keys
class KeyRows(QtWidgets.QWidget):
    """All commands with their keys. A click on a line waits for the new key."""
    said = Signal(str)
    ROW, HEAD = 34, 40

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setObjectName("keyRows")
        self.words, self.over, self.wait = [], None, None
        self.lines = []
        bus.keys.connect(self.update)
        self.fill()

    def fill(self):
        """[(top, height, heading or command)]"""
        from .ribbon import TABS
        seen, blocks = set(), []

        def some(ids):
            out = []
            for i in ids:
                c = commands.get(i) if i != "-" else None
                if c is not None and i not in seen and (not self.words or all(w in fold(f"{c.name} {c.help} {c.key}") for w in self.words)):
                    seen.add(i)
                    out.append(c)
            return out
        blocks.append((tr("Dosya ve görünüm"), some([i for i in commands.BY_ID if i.startswith(("Std_", "y.")) and not any(i in f"{a} {b}".split() for t in TABS for _, a, b in t[3])])))
        for id in ("solid", "sketch", "surface", "assembly", "drawing", "make", "print"):
            t = next(t for t in TABS if t[0] == id)
            blocks.append((tr(t[1]), some([i for _, a, b in t[3] for i in f"{a} {b}".split()])))
        self.lines, y = [], 0
        for title, cs in blocks:
            if cs:
                self.lines.append((y, self.HEAD, title))
                y += self.HEAD
                for c in cs:
                    self.lines.append((y, self.ROW, c))
                    y += self.ROW
        self.setFixedHeight(max(y, 40))
        self.update()

    def look(self, words):
        self.words, self.wait = words, None
        self.fill()

    def _at(self, y):
        return next((c for t, h, c in self.lines if t <= y < t + h and not isinstance(c, str)), None)

    def where(self, id):
        t, h, _ = next(x for x in self.lines if not isinstance(x[2], str) and x[2].id == id)
        return QtCore.QPoint(120, t + h // 2)

    def mouseMoveEvent(self, e):
        c = self._at(e.position().y())
        if c is not self.over:
            self.over = c
            self.update()

    def leaveEvent(self, _):
        self.over = None
        self.update()

    def mousePressEvent(self, e):
        c = self._at(e.position().y())
        if c is None:
            return
        self.setFocus()
        if c.id in layouts.own_keys() and e.position().x() > self.width() - 34:
            layouts.set_key(c.id, None)
            self.wait = None
            self.said.emit(tr("“{}” yine ilk tuşunda.").format(c.name))
        else:
            self.wait = c.id
            self.said.emit(tr("“{}” için yeni tuşa bas. Esc vazgeçer, Sil tuşu boş bırakır.").format(c.name))
        self.update()

    def event(self, e):
        if e.type() == QtCore.QEvent.Type.ShortcutOverride and self.wait:
            e.accept()
            return True
        if e.type() == QtCore.QEvent.Type.KeyPress and self.wait:
            self._take(e)
            return True
        return super().event(e)

    def _take(self, e):
        id, k = self.wait, layouts.pressed(e)
        if not k:
            return
        c = commands.get(id)
        if k == "Esc":
            self.said.emit("")
        elif k in ("Del", "Backspace"):
            layouts.set_key(id, "")
            self.said.emit(tr("“{}” artık tuşsuz.").format(c.name))
        elif k in ("Enter", "Tab") and layouts.current().base not in ("solidworks", "blender") or k[:4] == "Num+" and layouts.current().base != "blender" or k.isdigit():
            self.said.emit(tr("Bu tuş ölçü yazmak için gerekli. Başka bir tuş dene."))
            return
        else:
            lost = [commands.get(x).name if commands.get(x) else tr("Ara") for x in layouts.clash(id, k)]
            layouts.set_key(id, k)
            self.said.emit(tr("“{}” artık {} ile başlar. “{}” tuşsuz kaldı.").format(c.name, keys(k), ", ".join(lost)) if lost else tr("“{}” artık {} ile başlar.").format(c.name, keys(k)))
        self.wait = None
        self.update()

    def focusOutEvent(self, e):
        self.wait = None
        self.update()
        super().focusOutEvent(e)

    @paints
    def paintEvent(self, e):
        p = QtGui.QPainter(self)
        own, top, bottom = layouts.own_keys(), e.rect().top(), e.rect().bottom()
        for y, h, c in self.lines:
            if y + h < top or y > bottom:
                continue
            if isinstance(c, str):
                draw_text(p, QRectF(2, y + 8, self.width(), h - 10), c, T.tx, 13, 600)
                continue
            r = QRectF(0, y, self.width() - 6, h - 2)
            waiting = c.id == self.wait
            if waiting or c is self.over:
                rounded(p, r, 8, T.sel if waiting else T.hov)
            if commands.icons.has(c.icon):
                draw_icon(p, c.icon, 10, y + 6, 20, self)
            draw_text(p, QRectF(40, y, self.width() - 230, h - 2), elide(c.name, self.width() - 230, 13, 500), T.tx, 13, 500)
            right = self.width() - 40
            if waiting:
                draw_text(p, QRectF(right - 180, y, 180, h - 2), tr("Tuşa bas …"), T.focus, 13, 600, Qt.AlignmentFlag.AlignRight)
            elif c.key:
                w = keycap_width(c.key)
                draw_keycap(p, right, y + h / 2 - 1, c.key)
                if c.id in own:
                    rounded(p, QRectF(right - w, y + h / 2 - 10, w, 18), 5, None, T.focus, 1.4)
            elif c is self.over:
                draw_text(p, QRectF(right - 160, y, 160, h - 2), tr("Tuş ver"), T.mu, 12.5, 400, Qt.AlignmentFlag.AlignRight)
            if c.id in own:
                draw_icon(p, "geriyukle", self.width() - 28, y + 9, 14, self, T.mu)


class Keys(QtWidgets.QWidget):
    """The page of the keys: a search, all commands, and what just happened."""

    def __init__(self):
        super().__init__()
        self.find = TextField(hint=tr("Komut ya da tuş ara"), icon="ara", name="keyFind")
        self.back = Button(tr("Hepsini ilk hâline getir"), None, "plain", 32, radius=9, clicked=self._reset, name="keyReset")
        self.note, self.rows = Label("", "tx", 12.5, 500), KeyRows()
        top = QtWidgets.QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(self.find, 1)
        top.addWidget(self.back)
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(8)
        self.which = Paragraph("", 12.5)
        for w in (self.which, ):
            box.addWidget(w)
        box.addLayout(top)
        box.addWidget(self.note)
        box.addWidget(self.rows)
        self.find.textChanged.connect(guard(lambda t: self.rows.look(fold(t).split())))
        self.note.hide()
        self.rows.said.connect(guard(self._note))
        bus.keys.connect(self._say)
        self._say()

    def _say(self):
        self.which.setText(tr("Şimdi {} tuşları geçerli. Bir komuta tıkla, sonra vermek istediğin tuşa bas.").format(tr(layouts.current().name)))
        self.back.setEnabled(bool(layouts.own_keys()))

    def _note(self, text):
        self.note.setText(text)
        self.note.setVisible(bool(text))

    def _reset(self):
        layouts.reset_keys()
        self._note(tr("Bütün tuşlar ilk hâline döndü."))

    def look(self, words):
        """In the search over all settings: the commands that fit."""
        for w in (self.which, self.find, self.back):
            w.setVisible(not words)
        self.rows.look(words)
        on = bool(self.rows.lines)
        self.setVisible(on)
        return on


# ---------------------------------------------------------------- the page itself
class Part(QtWidgets.QWidget):
    """One subject: its heading and its groups. Built when it is first needed."""

    def __init__(self, title, make):
        super().__init__()
        self.make, self.blocks = make, None
        self.box = QtWidgets.QVBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 14)
        self.box.setSpacing(20)
        self.box.addWidget(Label(title, "tx", 21, 700))

    def build(self):
        if self.blocks is None:
            self.blocks = self.make()
            for b in self.blocks:
                self.box.addWidget(b)

    def look(self, words):
        self.build()
        found = False
        for b in self.blocks:
            if hasattr(b, "look"):
                found = b.look(words) or found
            else:
                b.setVisible(not words)
        self.setVisible(found)
        return found


_open = []


def close():
    """Closes the page; tells whether it was open."""
    if _open:
        _open[0].shut()
        return True
    return False


class Settings(Page):
    def __init__(self, host):
        super().__init__(host, "eksenSettingsPage")
        self.find = TextField(hint=tr("Ayarlarda ara"), icon="ara", height=36, name="settingsFind")
        self.find.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.nav = Nav([(i, tr(t), icon) for i, t, icon, _ in PAGES])
        side = QtWidgets.QVBoxLayout()
        side.setContentsMargins(14, 10, 14, 8)
        side.setSpacing(12)
        side.addWidget(Label(tr("Ayarlar"), "tx", 17, 700))
        side.addWidget(self.find)
        side.addWidget(self.nav)
        side.addStretch(1)
        side.addWidget(link_button(tr("FreeCAD'in bütün ayarları"), self._native, "ayar", "settingsNative"))
        left = QtWidgets.QWidget()
        left.setLayout(side)
        left.setFixedWidth(238)
        self.parts = {i: Part(tr(t), make) for i, t, _, make in PAGES}
        inside = QtWidgets.QWidget()
        self.stack = QtWidgets.QVBoxLayout(inside)
        self.stack.setContentsMargins(26, 12, 20, 14)
        self.stack.setSpacing(6)
        for w in self.parts.values():
            w.hide()
            self.stack.addWidget(w)
        self.none = Button(tr("FreeCAD'in ayarlarında ara"), "ara", "plain", 34, 15, radius=9, clicked=self._native, name="settingsElsewhere")
        self.none.hide()
        self.stack.addWidget(self.none, 0, Qt.AlignmentFlag.AlignLeft)
        self.stack.addStretch(1)
        self.scroll = Scroll(inside, "settingsScroll")
        box = QtWidgets.QHBoxLayout(self.sheet)
        box.setContentsMargins(0, 6, 5, 6)
        box.setSpacing(0)
        box.addWidget(left)
        box.addWidget(_Edge())
        box.addWidget(self.scroll, 1)
        self.cross = Button(icon="carpi", height=30, icon_size=15, tip=tr("Kapat"), key="Esc", clicked=self.shut, name="settingsClose", parent=self.sheet)
        self.cross.adjustSize()     # no layout does it for us
        self.nav.picked.connect(guard(self.show_part))
        self.find.textChanged.connect(guard(self._look))
        self.words = []
        self.show_part("look")

    def place(self):
        super().place()
        self.cross.move(self.sheet.width() - 42, 12)
        self.cross.raise_()

    def open(self, part=None):
        _open[:] = [self]
        if part:
            self.show_part(part)
        super().open()

    def gone(self):
        _open.clear()
        f = self.focusWidget()      # what was typed last still counts
        if f is not None:
            f.clearFocus()

    def show_part(self, id):
        if self.find.text():
            self.find.clear()
        self.nav.select(id)
        for i, w in self.parts.items():
            if i == id:
                w.look([])
                w.show()
            else:
                w.hide()
        self.none.hide()
        self.scroll.verticalScrollBar().setValue(0)

    def _look(self, text):
        self.words = fold(text).split()
        if not self.words:
            return self.show_part(self.nav.now or "look")
        any_ = [w.look(self.words) for w in self.parts.values()]
        self.none.setText(tr("“{}”: FreeCAD'in ayarlarında ara").format(elide(text, 160)))
        self.none.show()
        self.scroll.verticalScrollBar().setValue(0)
        return any_

    def _native(self):
        from . import preferences
        text = self.find.text().strip()
        self.shut()
        soon(lambda: preferences.show(text))

    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Escape and self.find.text():
            self.find.clear()
        elif e.text().isprintable() and e.text() and not self.find.hasFocus() and e.key() != Qt.Key.Key_Space:       # just begin to type
            self.find.setFocus()
            self.find.setText(self.find.text() + e.text())
        else:
            super().keyPressEvent(e)


class _Edge(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedWidth(1)

    @paints
    def paintEvent(self, _):
        QtGui.QPainter(self).fillRect(self.rect(), T.ln)


__all__ = ["PAGES", "Settings", "close", "os", "state"]
