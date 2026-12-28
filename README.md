<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="site/img/social-light.png"><img alt="FreeCAD Eksen, a modern interface for FreeCAD: plain FreeCAD behind, the same step with Eksen in front" src="site/img/social.png" width="900"></picture>

# FreeCAD Eksen: a modern interface for FreeCAD

**A clear, modern UI for FreeCAD on Windows, macOS and Linux. Tools with names, a timeline, a ring menu, dark and light.**

[**Website and live demo**](https://bextun.github.io/FreeCAD-Eksen/) · [Install](#install) · [Features](#what-changes) · [Questions](#questions)

**English** · [Türkçe](docs/README.tr.md) · [Deutsch](docs/README.de.md) · [Français](docs/README.fr.md) · [Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [Italiano](docs/README.it.md) · [Polski](docs/README.pl.md) · [Русский](docs/README.ru.md) · [简体中文](docs/README.zh-CN.md) · [日本語](docs/README.ja.md)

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

**What does it send?** Once a day it asks GitHub for the number of the newest version. You can switch that off. Nothing else leaves the computer.

**And when a new FreeCAD comes out?** Eksen is tested with one version of FreeCAD at a time. When the next one is ready for Eksen, the update brings both.

## Taking part

Something is unclear, too small or in the wrong place? [Tell us](https://github.com/bextun/FreeCAD-Eksen/issues), a picture helps. How to run it from the source and how the tests work is in [CONTRIBUTING.md](CONTRIBUTING.md).

Questions, opinions and pictures of what you made are welcome in the [discussions](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licence

MIT with the [Commons Clause](https://commonsclause.com/): free for everyone to use, read, change and pass on, but Eksen itself may not be sold. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

FreeCAD Eksen is an independent project. It is not made, endorsed or supported by the FreeCAD project or the FreeCAD Project Association. FreeCAD is a trademark of the FreeCAD Project Association. Other product names belong to their owners.
