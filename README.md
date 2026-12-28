<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="site/img/social-light.png"><img alt="FreeCAD Eksen, a modern interface for FreeCAD: plain FreeCAD behind, the same step with Eksen in front" src="site/img/social.png" width="900"></picture>

# FreeCAD Eksen: a modern interface for FreeCAD

**A clear, modern UI for FreeCAD on Windows, macOS and Linux. Tools with names, a timeline, a ring menu, dark and light.**

<a href="#install"><img src="site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#install"><img src="site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#install"><img src="site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/#support)

[**Website and live demo**](https://bextun.github.io/FreeCAD-Eksen/) · [Install](#install) · [Features](#what-changes) · [Questions](#questions) · [Support](#support)

<img src="docs/flags/en.svg" alt="" width="20">&nbsp;**English** &nbsp; <img src="docs/flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](docs/README.tr.md) &nbsp; <img src="docs/flags/de.svg" alt="" width="20">&nbsp;[Deutsch](docs/README.de.md) &nbsp; <img src="docs/flags/fr.svg" alt="" width="20">&nbsp;[Français](docs/README.fr.md) &nbsp; <img src="docs/flags/es.svg" alt="" width="20">&nbsp;[Español](docs/README.es.md) &nbsp; <img src="docs/flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](docs/README.pt-BR.md)<br>
<img src="docs/flags/it.svg" alt="" width="20">&nbsp;[Italiano](docs/README.it.md) &nbsp; <img src="docs/flags/pl.svg" alt="" width="20">&nbsp;[Polski](docs/README.pl.md) &nbsp; <img src="docs/flags/ru.svg" alt="" width="20">&nbsp;[Русский](docs/README.ru.md) &nbsp; <img src="docs/flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](docs/README.zh-CN.md) &nbsp; <img src="docs/flags/ja.svg" alt="" width="20">&nbsp;[日本語](docs/README.ja.md)

</div>

FreeCAD can do almost anything. Eksen makes it easy to find. It is an add-on that puts a new interface in front of [FreeCAD](https://www.freecad.org/) 26.3: the engine, the file format and every command stay FreeCAD's own, and one click brings the normal FreeCAD back.

## Install

<table>
<tr><th width="50%" align="left">I have FreeCAD 26.3</th><th width="50%" align="left">I have no FreeCAD yet</th></tr>
<tr><td valign="top">

**Take the add-on.** The same three steps on Windows, macOS and Linux:

1. *Edit, Preferences, Addon Manager* (macOS: *FreeCAD, Preferences*): press the green **+** under *Custom repositories*, paste this address and press OK twice.

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *Tools, Addon Manager*: search for **Eksen**, open it and press *Install*.
3. Close the Addon Manager and choose *Restart Now*.

**Back to the normal FreeCAD:** ≡ at the top left, *Back to the normal FreeCAD*. To take Eksen out, choose *Uninstall* in the Addon Manager and start FreeCAD again. Your own settings are then as they were before.

</td><td valign="top">

**Take the installer.** It fetches FreeCAD 26.3 from its own page (about 600 MB) and sets everything up.

**Windows** 10, 11: [download the setup](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), open it, press Install. It is not signed yet, so Windows may ask first: *More info*, *Run anyway*.

**macOS** 11 or newer, in the terminal:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64 and ARM64, in the terminal:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

No account, no administrator password. To take it out again: *Settings, Apps* on Windows, or the same line with `bash -s -- remove` at the end.

</td></tr>
</table>

## What you can count on

<table>
<tr><td><b>FreeCAD stays FreeCAD</b></td><td>The official version 26.3 runs underneath, unchanged. Your designs are ordinary <code>.FCStd</code> files that open in plain FreeCAD as well.</td></tr>
<tr><td><b>It keeps up with FreeCAD</b></td><td>Eksen is updated regularly. When a new FreeCAD comes out, it is first tested with Eksen on every system; then the update follows.</td></tr>
<tr><td><b>Your settings stay yours</b></td><td>The add-on puts your FreeCAD settings aside while it runs and puts them back when you close it. The installer makes a folder of its own and never touches them.</td></tr>
<tr><td><b>Every download is checked</b></td><td>The installer takes FreeCAD from its own release page and compares it with its SHA-256 sum before it uses it.</td></tr>
<tr><td><b>Tested before it goes out</b></td><td>A version is only published after tests have worked with the real program on Windows, macOS and Linux.</td></tr>
<tr><td><b>Nothing about you is sent</b></td><td>No account, no statistics. Once a day it asks GitHub for the number of the newest version; you can switch that off.</td></tr>
<tr><td><b>Easy to leave</b></td><td>One click opens the normal FreeCAD, and Eksen is removed in one step. Your designs stay where you saved them.</td></tr>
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
- **Every workbench.** BIM, FEM, Draft and the add-ons you installed yourself open in a tab next to the others, with all their tools.
- **Drawings** in one click, assemblies, toolpaths, surfaces.
- **Dark and light**, and 11 languages.

| Sketch | Ask before you print |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="site/img/sketch-light-1000.webp"><img alt="Sketching in FreeCAD Eksen" src="site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="site/img/print-light-1000.webp"><img alt="Checking a part for 3D printing in FreeCAD Eksen" src="site/img/print-dark-1000.webp"></picture> |

## Coming from another program

Choose it at the first start or later in the settings. Mouse, wheel and shortcuts follow together: **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio and PrusaSlicer**, or FreeCAD's own. Every key can be changed. So can every button of the mouse, in any of these programs or in a setup of your own: press it, side buttons included, say whether it is a click, a drag or the wheel, and choose what it does.

## Questions

**Is it a fork?** No. The official FreeCAD 26.3 runs underneath, and your designs are ordinary `.FCStd` files.

**Does it change my FreeCAD?** Only how it looks while Eksen is open. What it changes in your settings is put back when FreeCAD closes, also when the add-on is deleted or FreeCAD crashed in between. The tests check that entry by entry on Windows, macOS and Linux.

**Why is it not in the list of the Addon Manager?** That list takes only add-ons that leave FreeCAD's own interface as it is, and Eksen is an interface. With its address it installs just the same.

**Does it cost anything?** No, also not at work. What you design is yours, also to sell.

**Is it a free alternative to Fusion 360 or SolidWorks?** For parts, assemblies, drawings and toolpaths on your own computer it can be. There is no subscription and no cloud; designs from other programs come in as STEP files.

**Does it make FreeCAD slower?** It starts about a quarter of a second later. Turning a model is as smooth as before. Measured with one part on one Linux computer.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Support Eksen

Eksen is free and stays free. If it helps you, a coffee or a little crypto helps me to keep going. It is a gift: nothing is unlocked by it, and nothing is missing without it.

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="site/img/support/coffee.svg" alt="Buy me a coffee" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/#btc"><img src="site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#eth"><img src="site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#sol"><img src="site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#trx"><img src="site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/#ton"><img src="site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#ltc"><img src="site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#doge"><img src="site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/#bch"><img src="site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>Addresses and QR codes</summary>

Check the network before you send. Coins sent over another network are lost.

| Coin | Network | Address | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/#bch) |

</details>

<!-- /support -->

## Taking part

Something is unclear, too small or in the wrong place? [Tell us](https://github.com/bextun/FreeCAD-Eksen/issues), a picture helps. How to run it from the source and how the tests work is in [CONTRIBUTING.md](CONTRIBUTING.md).

Questions, opinions and pictures of what you made are welcome in the [discussions](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licence

MIT with the [Commons Clause](https://commonsclause.com/): free for everyone to use, read, change and pass on, but Eksen itself may not be sold. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

FreeCAD Eksen is an independent project. It is not made, endorsed or supported by the FreeCAD project or the FreeCAD Project Association. FreeCAD is a trademark of the FreeCAD Project Association. Other product names belong to their owners.
