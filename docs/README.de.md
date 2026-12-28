<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, eine moderne Benutzeroberfläche für FreeCAD: hinten das unveränderte FreeCAD, vorn derselbe Schritt mit Eksen" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: eine moderne Benutzeroberfläche für FreeCAD

**Eine klare, moderne UI für FreeCAD unter Windows, macOS und Linux. Werkzeuge mit Namen, eine Zeitleiste, ein Ringmenü sowie dunkles und helles Design.**

[**Website und Live-Demo**](https://bextun.github.io/FreeCAD-Eksen/) · [Installation](#installation) · [Was ändert sich?](#was-ändert-sich) · [Fragen](#fragen)

[English](../README.md) · [Türkçe](README.tr.md) · **Deutsch** · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

</div>

FreeCAD kann fast alles. Eksen macht die passenden Werkzeuge leicht auffindbar. Das Add-on legt eine neue Oberfläche vor [FreeCAD](https://www.freecad.org/) 26.3: Die Rechenengine, das Dateiformat und alle Befehle bleiben die von FreeCAD, und deine vorhandene FreeCAD-Installation bleibt unberührt.

## Installation

Das Installationsprogramm lädt FreeCAD 26.3 von der eigenen FreeCAD-Seite herunter (etwa 600 MB) und richtet alles neben einer eventuell schon vorhandenen FreeCAD-Installation ein.

| System | Vorgehen |
| --- | --- |
| **Windows** 10, 11 | [Installationsprogramm herunterladen](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), öffnen und auf *Installieren* klicken. Da es noch nicht signiert ist, zeigt Windows möglicherweise zuerst *Weitere Informationen* und *Trotzdem ausführen* an. |
| **macOS** 11 oder neuer | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

Kein Konto, kein Administratorkennwort. Zum Entfernen öffnest du unter Windows *Einstellungen, Apps* oder hängst an dieselbe Befehlszeile `bash -s -- remove` an.

## Was ändert sich?

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Extrudieren in FreeCAD Eksen: die Höhe steht neben dem Modell, die Zeitleiste darunter" src="../site/img/extrude-dark-1600.webp"></picture>

- **Ein Menüband mit benannten Werkzeugen.** Blau fügt Material hinzu, Rot trägt es ab, Gelb ändert die Form und Grün hilft beim Aufbau.
- **Das Maß steht direkt am Bauteil.** Tippe es ein oder ziehe den Pfeil. Auch Ausdrücke wie `2*12+3` funktionieren.
- **Ein Ringmenü** um den Zeiger mit den acht Werkzeugen, die zur Auswahl passen. Alle anderen Befehle stehen in der Liste daneben.
- **Eine Zeitleiste.** Gehe zu einem beliebigen Schritt zurück, ändere oder verschiebe ihn.
- **Suche mit S.** Gib `ver 3` ein und die gewählte Kante erhält eine Verrundung mit 3 mm.
- **Kleine Karten** statt langer Bedienfelder. Weitere FreeCAD-Optionen sind nur einen Klick entfernt.
- **3D-Druck.** Druckbett, Prüfung auf dünne Wände und Überhänge und direkter Start in OrcaSlicer, Bambu Studio, PrusaSlicer oder Cura.
- **Technische Zeichnungen** mit einem Klick, Baugruppen, Werkzeugwege und Flächen: alle Arbeitsbereiche sind vorhanden.
- **Dunkles und helles Design** sowie 11 Sprachen.

| Skizze | Vor dem Drucken prüfen |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Skizzieren in FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Bauteil in FreeCAD Eksen für den 3D-Druck prüfen" src="../site/img/print-dark-1000.webp"></picture> |

## Wechsel von einem anderen Programm

Wähle das Programm beim ersten Start oder später in den Einstellungen aus. Maus, Rad und Tastenkürzel passen sich gemeinsam an: **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio und PrusaSlicer** oder FreeCADs eigene Bedienung. Jede Taste lässt sich ändern. Auch die Maus lässt sich individuell einrichten: Führe eine Geste aus, bei Bedarf mit gedrückter Seitentaste oder Taste, und wähle, was sie bewirken soll.

## Fragen

**Ist es ein Fork?** Nein. Darunter läuft das offizielle FreeCAD 26.3, und deine Entwürfe sind ganz normale `.FCStd`-Dateien.

**Kostet es etwas?** Nein, auch nicht für die Arbeit. Deine Entwürfe gehören dir, du kannst sie also auch verkaufen.

**Ist es eine kostenlose Alternative zu Fusion 360 oder SolidWorks?** Für Bauteile, Baugruppen, technische Zeichnungen und Werkzeugwege auf deinem eigenen Rechner kann es das sein. Es gibt weder ein Abo noch eine Cloud; Entwürfe aus anderen Programmen lassen sich als STEP-Dateien öffnen.

**Macht es FreeCAD langsamer?** Es startet etwa eine Zehntelsekunde später. Ein Modell lässt sich genauso flüssig drehen wie zuvor. Gemessen wurde das mit einem Bauteil auf einem Linux-Rechner.

**Welche Daten sendet es?** Einmal täglich fragt es bei GitHub nach der Nummer der neuesten Version. Du kannst das abschalten. Sonst verlässt nichts den Rechner.

**Was passiert, wenn eine neue FreeCAD-Version erscheint?** Eksen wird jeweils mit einer FreeCAD-Version getestet. Sobald die nächste Version mit Eksen bereit ist, bringt das Update beide mit.

## Mitmachen

Ist etwas unklar, zu klein oder an der falschen Stelle? [Melde es uns](https://github.com/bextun/FreeCAD-Eksen/issues); ein Bild hilft. Wie du es aus dem Quellcode startest und wie die Tests laufen, steht in [CONTRIBUTING.md](../CONTRIBUTING.md).

Fragen, Meinungen und Bilder deiner Arbeit sind in den [Diskussionen](https://github.com/bextun/FreeCAD-Eksen/discussions) willkommen.

## Lizenz

MIT mit der [Commons Clause](https://commonsclause.com/): Alle dürfen Eksen kostenlos nutzen, lesen, ändern und weitergeben, aber Eksen selbst darf nicht verkauft werden. Siehe [LICENSE](../LICENSE) und [NOTICE.md](../NOTICE.md).

FreeCAD Eksen ist ein unabhängiges Projekt. Es wird weder vom FreeCAD-Projekt noch von der FreeCAD Project Association entwickelt, empfohlen oder unterstützt. FreeCAD ist eine Marke der FreeCAD Project Association. Andere Produktnamen gehören ihren jeweiligen Inhabern.
