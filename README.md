<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="site/img/social-light.png"><img alt="FreeCAD Eksen, a modern interface for FreeCAD: plain FreeCAD behind, the same step with Eksen in front" src="site/img/social.png" width="900"></picture>

# FreeCAD Eksen: a modern interface for FreeCAD

**A clear, modern UI for FreeCAD on Windows, macOS and Linux. Tools with names, a timeline, a ring menu, dark and light.**

<a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="site/img/support/get-windows.svg" alt="Windows" height="46"></a>
<a href="#install"><img src="site/img/support/get-macos.svg" alt="macOS" height="46"></a>
<a href="#install"><img src="site/img/support/get-linux.svg" alt="Linux" height="46"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

[**Website and live demo**](https://bextun.github.io/FreeCAD-Eksen/) · [Install](#install) · [Features](#what-changes) · [Questions](#questions) · [Support](#support)

<img src="docs/flags/en.svg" alt="" width="20">&nbsp;**English** &nbsp; <img src="docs/flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](docs/README.tr.md) &nbsp; <img src="docs/flags/de.svg" alt="" width="20">&nbsp;[Deutsch](docs/README.de.md) &nbsp; <img src="docs/flags/fr.svg" alt="" width="20">&nbsp;[Français](docs/README.fr.md) &nbsp; <img src="docs/flags/es.svg" alt="" width="20">&nbsp;[Español](docs/README.es.md) &nbsp; <img src="docs/flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](docs/README.pt-BR.md)<br>
<img src="docs/flags/it.svg" alt="" width="20">&nbsp;[Italiano](docs/README.it.md) &nbsp; <img src="docs/flags/pl.svg" alt="" width="20">&nbsp;[Polski](docs/README.pl.md) &nbsp; <img src="docs/flags/ru.svg" alt="" width="20">&nbsp;[Русский](docs/README.ru.md) &nbsp; <img src="docs/flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](docs/README.zh-CN.md) &nbsp; <img src="docs/flags/ja.svg" alt="" width="20">&nbsp;[日本語](docs/README.ja.md)

</div>

FreeCAD can do almost anything. Eksen makes it easy to find. It is an add-on that puts a new interface in front of [FreeCAD](https://www.freecad.org/) 26.3: the engine, the file format and every command stay FreeCAD's own, and your normal FreeCAD is left alone.

## Install

The installer fetches FreeCAD 26.3 from its own page (about 600 MB) and sets everything up beside the FreeCAD you may already have.

| System | How |
| --- | --- |
| **Windows** 10, 11 | [Download the setup](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), open it, press Install. It is not signed yet, so Windows may ask first: *More info*, *Run anyway*. |
| **macOS** 11 or newer | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

No account, no administrator password. To take it out again: *Settings, Apps* on Windows, or the same line with `bash -s -- remove` at the end.

## What you can count on

<table>
<tr><td><b>FreeCAD stays FreeCAD</b></td><td>The official version 26.3 runs underneath, unchanged. Your designs are ordinary <code>.FCStd</code> files that open in plain FreeCAD as well.</td></tr>
<tr><td><b>Your own FreeCAD is left alone</b></td><td>Eksen has a folder and settings of its own.</td></tr>
<tr><td><b>Every download is checked</b></td><td>FreeCAD comes from its own release page. The installer compares it with its SHA-256 sum before it uses it.</td></tr>
<tr><td><b>Tested before it goes out</b></td><td>A version is only published after tests have worked with the real program on Windows, macOS and Linux.</td></tr>
<tr><td><b>Nothing about you is sent</b></td><td>No account, no statistics. Once a day it asks GitHub for the number of the newest version; you can switch that off.</td></tr>
<tr><td><b>Easy to leave</b></td><td>It is removed in one step, and your designs stay where you saved them.</td></tr>
<tr><td><b>Everything can be read</b></td><td>The whole source code is here, and so is every change to it.</td></tr>
</table>

## What changes

<picture><source media="(prefers-color-scheme: light)" srcset="site/img/extrude-light-1600.webp"><img alt="Extruding in FreeCAD Eksen: the height stands beside the model, the timeline below" src="site/img/extrude-dark-1600.webp"></picture>

- **A ribbon whose tools have names.** Blue adds material, red takes it away, yellow changes its shape, green helps you build.
- **The number sits at the part.** Type it or pull the arrow. Sums like `2*12+3` work.
- **A ring menu** around the pointer with the eight tools that fit what you picked. All other commands are in the list beside it.
- **A timeline.** Go back to any step, change it, move it.
- **Search with S.** Type `fil 3` and the chosen edge is round by 3 mm.
- **Small cards** instead of long panels. FreeCAD's further options are one click away.
- **3D printing.** Your printer's plate, a check for thin walls and overhangs, and straight into OrcaSlicer, Bambu Studio, PrusaSlicer or Cura.
- **Drawings** in one click, assemblies, toolpaths, surfaces: the workbenches are all there.
- **Dark and light**, and 11 languages.

| Sketch | Ask before you print |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="site/img/sketch-light-1000.webp"><img alt="Sketching in FreeCAD Eksen" src="site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="site/img/print-light-1000.webp"><img alt="Checking a part for 3D printing in FreeCAD Eksen" src="site/img/print-dark-1000.webp"></picture> |

## Coming from another program

Choose it at the first start or later in the settings. Mouse, wheel and shortcuts follow together: **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio and PrusaSlicer**, or FreeCAD's own. Every key can be changed. So can every button of the mouse, in any of these programs or in a setup of your own: press it, side buttons included, say whether it is a click, a drag or the wheel, and choose what it does.

## Questions

**Is it a fork?** No. The official FreeCAD 26.3 runs underneath, and your designs are ordinary `.FCStd` files.

**Does it cost anything?** No, also not at work. What you design is yours, also to sell.

**Is it a free alternative to Fusion 360 or SolidWorks?** For parts, assemblies, drawings and toolpaths on your own computer it can be. There is no subscription and no cloud; designs from other programs come in as STEP files.

**Does it make FreeCAD slower?** It starts about a tenth of a second later. Turning a model is as smooth as before. Measured with one part on one Linux computer.

**And when a new FreeCAD comes out?** Eksen is tested with one version of FreeCAD at a time. When the next one is ready for Eksen, the update brings both.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Support Eksen

Eksen is free and stays free. If it helps you, a coffee or a little crypto helps me to keep going. It is a gift: nothing is unlocked by it, and nothing is missing without it.

<a href="https://buymeacoffee.com/bextun"><img src="site/img/support/coffee.svg" alt="Buy me a coffee" height="52"></a>

<a href="https://bextun.github.io/FreeCAD-Eksen/#btc"><img src="site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#eth"><img src="site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#sol"><img src="site/img/support/button-sol.svg" alt="Solana (SOL)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#trx"><img src="site/img/support/button-trx.svg" alt="TRON (TRX)" height="40"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/#ton"><img src="site/img/support/button-ton.svg" alt="TON" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#ltc"><img src="site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#doge"><img src="site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#bch"><img src="site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="40"></a>

<details><summary><b>Addresses and QR codes</b></summary>

Check the network before you send. Coins sent over another network are lost.

<table>
<tr><td align="center"><img src="site/img/support/coin-btc.svg" alt="" width="32"></td><td><b>Bitcoin (BTC)</b><br>Network: Bitcoin

```
bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj
```

</td><td><img src="site/img/support/qr-btc.svg" alt="QR code of the address" width="120"></td></tr>
<tr><td align="center"><img src="site/img/support/coin-eth.svg" alt="" width="32"></td><td><b>Ethereum (ETH, BNB)</b><br>Network: Ethereum · BNB Smart Chain · EVM

```
0xf72959aFF3a745D304a7F899A9792dc97226832D
```

</td><td><img src="site/img/support/qr-eth.svg" alt="QR code of the address" width="120"></td></tr>
<tr><td align="center"><img src="site/img/support/coin-sol.svg" alt="" width="32"></td><td><b>Solana (SOL)</b><br>Network: Solana

```
4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4
```

</td><td><img src="site/img/support/qr-sol.svg" alt="QR code of the address" width="120"></td></tr>
<tr><td align="center"><img src="site/img/support/coin-trx.svg" alt="" width="32"></td><td><b>TRON (TRX)</b><br>Network: TRON

```
TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw
```

</td><td><img src="site/img/support/qr-trx.svg" alt="QR code of the address" width="120"></td></tr>
<tr><td align="center"><img src="site/img/support/coin-ton.svg" alt="" width="32"></td><td><b>TON</b><br>Network: TON

```
UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF
```

</td><td><img src="site/img/support/qr-ton.svg" alt="QR code of the address" width="120"></td></tr>
<tr><td align="center"><img src="site/img/support/coin-ltc.svg" alt="" width="32"></td><td><b>Litecoin (LTC)</b><br>Network: Litecoin

```
ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d
```

</td><td><img src="site/img/support/qr-ltc.svg" alt="QR code of the address" width="120"></td></tr>
<tr><td align="center"><img src="site/img/support/coin-doge.svg" alt="" width="32"></td><td><b>Dogecoin (DOGE)</b><br>Network: Dogecoin

```
DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi
```

</td><td><img src="site/img/support/qr-doge.svg" alt="QR code of the address" width="120"></td></tr>
<tr><td align="center"><img src="site/img/support/coin-bch.svg" alt="" width="32"></td><td><b>Bitcoin Cash (BCH)</b><br>Network: Bitcoin Cash

```
bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x
```

</td><td><img src="site/img/support/qr-bch.svg" alt="QR code of the address" width="120"></td></tr>
</table>
</details>

<!-- /support -->

## Taking part

Something is unclear, too small or in the wrong place? [Tell us](https://github.com/bextun/FreeCAD-Eksen/issues), a picture helps. How to run it from the source and how the tests work is in [CONTRIBUTING.md](CONTRIBUTING.md).

Questions, opinions and pictures of what you made are welcome in the [discussions](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licence

MIT with the [Commons Clause](https://commonsclause.com/): free for everyone to use, read, change and pass on, but Eksen itself may not be sold. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

FreeCAD Eksen is an independent project. It is not made, endorsed or supported by the FreeCAD project or the FreeCAD Project Association. FreeCAD is a trademark of the FreeCAD Project Association. Other product names belong to their owners.
