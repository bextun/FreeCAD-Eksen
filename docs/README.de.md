<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, eine moderne Benutzeroberfläche für FreeCAD: hinten das unveränderte FreeCAD, vorn derselbe Schritt mit Eksen" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: eine moderne Benutzeroberfläche für FreeCAD

**Eine klare, moderne UI für FreeCAD unter Windows, macOS und Linux. Werkzeuge mit Namen, eine Zeitleiste, ein Ringmenü sowie dunkles und helles Design.**

<a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="46"></a>
<a href="#installation"><img src="../site/img/support/get-macos.svg" alt="macOS" height="46"></a>
<a href="#installation"><img src="../site/img/support/get-linux.svg" alt="Linux" height="46"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

[**Website und Live-Demo**](https://bextun.github.io/FreeCAD-Eksen/) · [Installation](#installation) · [Was ändert sich?](#was-ändert-sich) · [Fragen](#fragen) · [Unterstützen](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;**Deutsch** &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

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

## Worauf du dich verlassen kannst

<table>
<tr><td><b>FreeCAD bleibt FreeCAD</b></td><td>Darunter läuft unverändert die offizielle FreeCAD-Version 26.3. Deine Entwürfe sind gewöhnliche <code>.FCStd</code>-Dateien und lassen sich auch im normalen FreeCAD öffnen.</td></tr>
<tr><td><b>Deine vorhandene FreeCAD-Installation bleibt unberührt</b></td><td>Eksen hat einen eigenen Ordner und eigene Einstellungen.</td></tr>
<tr><td><b>Jeder Download wird geprüft</b></td><td>FreeCAD wird von der offiziellen FreeCAD-Versionsseite geladen. Das Installationsprogramm vergleicht den Download vor der Verwendung mit seiner SHA-256-Prüfsumme.</td></tr>
<tr><td><b>Vor der Veröffentlichung getestet</b></td><td>Eine Version wird erst veröffentlicht, wenn automatische Tests mit dem echten Programm unter Windows, macOS und Linux erfolgreich waren.</td></tr>
<tr><td><b>Es werden keine Daten über dich gesendet</b></td><td>Kein Konto, keine Statistiken. Einmal täglich fragt Eksen bei GitHub die Nummer der neuesten Version ab; du kannst diese Prüfung ausschalten.</td></tr>
<tr><td><b>Leicht zu entfernen</b></td><td>Eksen lässt sich in einem Schritt entfernen, und deine Entwürfe bleiben dort, wo du sie gespeichert hast.</td></tr>
<tr><td><b>Alles ist einsehbar</b></td><td>Der gesamte Quellcode ist hier, ebenso jede Änderung daran.</td></tr>
</table>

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

**Was passiert, wenn eine neue FreeCAD-Version erscheint?** Eksen wird jeweils mit einer FreeCAD-Version getestet. Sobald die nächste Version mit Eksen bereit ist, bringt das Update beide mit.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Eksen unterstützen

Eksen ist kostenlos und bleibt kostenlos. Wenn es dir hilft, hilft mir ein Kaffee oder ein bisschen Kryptowährung, weiterzumachen. Es ist ein Geschenk: Dafür wird nichts freigeschaltet, und ohne es fehlt dir nichts.

<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Spendier mir einen Kaffee" height="52"></a>

<a href="https://bextun.github.io/FreeCAD-Eksen/de/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/de/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/de/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/de/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="40"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/de/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/de/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/de/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/de/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="40"></a>

<details><summary><b>Adressen und QR-Codes</b></summary>

Prüfe vor dem Senden das Netzwerk. Kryptowährungen, die über ein anderes Netzwerk gesendet werden, sind verloren.

<table>
<tr><td align="center"><img src="../site/img/support/coin-btc.svg" alt="" width="32"></td><td><b>Bitcoin (BTC)</b><br>Netzwerk: Bitcoin

```
bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj
```

</td><td><img src="../site/img/support/qr-btc.svg" alt="QR-Code der Adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-eth.svg" alt="" width="32"></td><td><b>Ethereum (ETH, BNB)</b><br>Netzwerk: Ethereum · BNB Smart Chain · EVM

```
0xf72959aFF3a745D304a7F899A9792dc97226832D
```

</td><td><img src="../site/img/support/qr-eth.svg" alt="QR-Code der Adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-sol.svg" alt="" width="32"></td><td><b>Solana (SOL)</b><br>Netzwerk: Solana

```
4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4
```

</td><td><img src="../site/img/support/qr-sol.svg" alt="QR-Code der Adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-trx.svg" alt="" width="32"></td><td><b>TRON (TRX)</b><br>Netzwerk: TRON

```
TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw
```

</td><td><img src="../site/img/support/qr-trx.svg" alt="QR-Code der Adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ton.svg" alt="" width="32"></td><td><b>TON</b><br>Netzwerk: TON

```
UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF
```

</td><td><img src="../site/img/support/qr-ton.svg" alt="QR-Code der Adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ltc.svg" alt="" width="32"></td><td><b>Litecoin (LTC)</b><br>Netzwerk: Litecoin

```
ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d
```

</td><td><img src="../site/img/support/qr-ltc.svg" alt="QR-Code der Adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-doge.svg" alt="" width="32"></td><td><b>Dogecoin (DOGE)</b><br>Netzwerk: Dogecoin

```
DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi
```

</td><td><img src="../site/img/support/qr-doge.svg" alt="QR-Code der Adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-bch.svg" alt="" width="32"></td><td><b>Bitcoin Cash (BCH)</b><br>Netzwerk: Bitcoin Cash

```
bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x
```

</td><td><img src="../site/img/support/qr-bch.svg" alt="QR-Code der Adresse" width="120"></td></tr>
</table>
</details>

<!-- /support -->

## Mitmachen

Ist etwas unklar, zu klein oder an der falschen Stelle? [Melde es uns](https://github.com/bextun/FreeCAD-Eksen/issues); ein Bild hilft. Wie du es aus dem Quellcode startest und wie die Tests laufen, steht in [CONTRIBUTING.md](../CONTRIBUTING.md).

Fragen, Meinungen und Bilder deiner Arbeit sind in den [Diskussionen](https://github.com/bextun/FreeCAD-Eksen/discussions) willkommen.

## Lizenz

MIT mit der [Commons Clause](https://commonsclause.com/): Alle dürfen Eksen kostenlos nutzen, lesen, ändern und weitergeben, aber Eksen selbst darf nicht verkauft werden. Siehe [LICENSE](../LICENSE) und [NOTICE.md](../NOTICE.md).

FreeCAD Eksen ist ein unabhängiges Projekt. Es wird weder vom FreeCAD-Projekt noch von der FreeCAD Project Association entwickelt, empfohlen oder unterstützt. FreeCAD ist eine Marke der FreeCAD Project Association. Andere Produktnamen gehören ihren jeweiligen Inhabern.
