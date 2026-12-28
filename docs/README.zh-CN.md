<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen，FreeCAD 的现代界面：后方是原版 FreeCAD，前方是 Eksen 中的同一步骤" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen：FreeCAD 现代界面

**适用于 Windows、macOS 和 Linux 的清晰、现代 FreeCAD 界面。工具带名称、时间轴、环形菜单，以及深色和浅色主题。**

[**网站和在线演示**](https://bextun.github.io/FreeCAD-Eksen/) · [安装](#安装) · [有哪些变化](#有哪些变化) · [常见问题](#常见问题)

[English](../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · **简体中文** · [日本語](README.ja.md)

</div>

FreeCAD 几乎什么都能做。Eksen 让你更容易找到需要的工具。它是一个加载项，为 [FreeCAD](https://www.freecad.org/) 26.3 添加一套新界面：底层引擎、文件格式和所有命令仍属于 FreeCAD，你原来的 FreeCAD 安装也不会受影响。

## 安装

安装程序会从 FreeCAD 自己的页面下载 FreeCAD 26.3（约 600 MB），并在你现有的 FreeCAD 旁边完成配置。

| 系统 | 安装方法 |
| --- | --- |
| **Windows** 10、11 | [下载安装程序](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe)，打开后点击 “安装”。安装程序尚未签名，Windows 可能会先显示*更多信息*和*仍要运行*。 |
| **macOS** 11 或更新版本 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64、ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

不需要账号或管理员密码。要卸载时，在 Windows 中打开*设置 > 应用*，或者在同一行命令末尾加上 `bash -s -- remove`。

## 有哪些变化

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="在 FreeCAD Eksen 中拉伸：高度显示在模型旁边，时间轴位于下方" src="../site/img/extrude-dark-1600.webp"></picture>

- **工具栏上的工具都有名称。** 蓝色添加材料，红色移除材料，黄色改变形状，绿色帮助你构建。
- **尺寸显示在零件旁边。** 输入数值或拖动箭头，也支持 `2*12+3` 这样的算式。
- **环形菜单**围绕指针显示八个适合当前选择的工具。其他命令在旁边的列表中。
- **时间轴。** 返回任意步骤进行修改或移动。
- **按 S 搜索。** 输入 `圆角 3`，即可为选中的边添加半径 3 mm 的圆角。
- 用**小卡片**代替长面板。FreeCAD 的其他选项一点就能打开。
- **3D 打印。** 显示打印机底板，检查薄壁和悬垂，并可直接在 OrcaSlicer、Bambu Studio、PrusaSlicer 或 Cura 中打开。
- 一键使用**工程图**，还有装配、刀具路径和曲面：所有工作台都在。
- **深色和浅色主题**，支持 11 种语言。

| 草图 | 打印前检查 |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="在 FreeCAD Eksen 中绘制草图" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="在 FreeCAD Eksen 中检查零件是否适合 3D 打印" src="../site/img/print-dark-1000.webp"></picture> |

## 从其他程序切换过来

首次启动时或之后在设置中选择。鼠标、滚轮和快捷键会一起适配 **Fusion、SolidWorks、Inventor、Onshape、Blender、SketchUp、Tinkercad、Bambu Studio 和 PrusaSlicer** 的操作方式，也可以使用 FreeCAD 自己的方式。每个按键都可以更改。你还可以按自己的习惯设置鼠标：做出一个手势，也可以按住侧键或键盘按键，然后选择这个手势的功能。

## 常见问题

**这是一个分支版本吗？** 不是。底层运行的是官方 FreeCAD 26.3，你的设计仍是普通的 `.FCStd` 文件。

**需要付费吗？** 不需要，工作中使用也免费。设计归你所有，也可以拿去出售。

**它能替代 Fusion 360 或 SolidWorks 吗？** 如果你要在自己的电脑上设计零件、装配、工程图和刀具路径，它可以胜任。没有订阅，也不依赖云服务；其他程序的设计可以作为 STEP 文件导入。

**它会让 FreeCAD 变慢吗？** 启动大约多花十分之一秒。旋转模型仍和以前一样流畅。测试使用一台 Linux 电脑上的一个零件。

**它会发送什么数据？** Eksen 每天向 GitHub 查询一次最新版本号。你可以关闭这项检查。没有其他数据离开电脑。

**FreeCAD 发布新版本时怎么办？** Eksen 每次只针对一个 FreeCAD 版本进行测试。下一个版本适配好后，更新程序会同时带上两者。

## 参与

哪里看不懂、太小或位置不合适？[告诉我们](https://github.com/bextun/FreeCAD-Eksen/issues)，附张截图会更容易说明。[CONTRIBUTING.md](../CONTRIBUTING.md) 介绍如何从源代码运行程序以及测试如何进行。

欢迎在[讨论](https://github.com/bextun/FreeCAD-Eksen/discussions)中提出问题、分享看法和展示你的作品照片。

## 许可

MIT 加 [Commons Clause](https://commonsclause.com/)：任何人都可以免费使用、阅读、修改和分享，但不能出售 Eksen 本身。参见 [LICENSE](../LICENSE) 和 [NOTICE.md](../NOTICE.md)。

FreeCAD Eksen 是独立项目。它并非由 FreeCAD 项目或 FreeCAD Project Association 制作、认可或支持。FreeCAD 是 FreeCAD Project Association 的商标。其他产品名称归其所有者所有。
