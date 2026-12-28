<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen，FreeCAD 的现代界面：后方是原版 FreeCAD，前方是 Eksen 中的同一步骤" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen：FreeCAD 现代界面

**适用于 Windows、macOS 和 Linux 的清晰、现代 FreeCAD 界面。工具带名称、时间轴、环形菜单，以及深色和浅色主题。**

<a href="#安装"><img src="../site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#安装"><img src="../site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#安装"><img src="../site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#support)

[**网站和在线演示**](https://bextun.github.io/FreeCAD-Eksen/) · [安装](#安装) · [有哪些变化](#有哪些变化) · [常见问题](#常见问题) · [支持](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;**简体中文** &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD 几乎什么都能做。Eksen 让你更容易找到需要的工具。它是一个插件，为 [FreeCAD](https://www.freecad.org/) 26.3 添加一套新界面：底层引擎、文件格式和所有命令仍属于 FreeCAD，一键即可切回普通 FreeCAD。

## 安装

<table>
<tr><th width="50%" align="left">我已安装 FreeCAD 26.3</th><th width="50%" align="left">我还没有 FreeCAD</th></tr>
<tr><td valign="top">

**安装插件。** Windows、macOS 和 Linux 上都是这三步：

1. *编辑、偏好设置、插件管理器*（macOS：*FreeCAD、偏好设置*）：点击 *自定义仓库* 下方的绿色 **+**，粘贴此地址，然后点击两次“确定”。

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *工具、插件管理器*：搜索 **Eksen**，打开后点击*安装*。
3. 关闭插件管理器，然后选择*立即重启*。

**返回普通 FreeCAD：** 点击左上角的 ≡，选择*返回普通 FreeCAD*。要移除 Eksen，请在插件管理器中选择*卸载*，然后重新启动 FreeCAD。你的个人设置会恢复原样。

</td><td valign="top">

**使用安装程序。** 它会从 FreeCAD 自己的页面下载 FreeCAD 26.3（约 600 MB），并完成所有配置。

**Windows** 10、11：[下载安装程序](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe)，打开后点击“安装”。程序尚未签名，Windows 可能会先显示*更多信息*和*仍要运行*。

**macOS** 11 或更新版本，在终端中运行：

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64 和 ARM64，在终端中运行：

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

不需要账号或管理员密码。要卸载时，在 Windows 中打开*设置 > 应用*，或者在同一行命令末尾加上 `bash -s -- remove`。

</td></tr>
</table>

## 让你放心的保障

<table>
<tr><td><b>FreeCAD 仍是 FreeCAD</b></td><td>底层运行的是未作修改的官方 FreeCAD 26.3。你的设计是普通的 <code>.FCStd</code> 文件，在原版 FreeCAD 中也能打开。</td></tr>
<tr><td><b>与 FreeCAD 同步更新</b></td><td>Eksen 会定期更新。FreeCAD 发布新版本后，会先在每个系统上与 Eksen 一起测试，然后推出更新。</td></tr>
<tr><td><b>你的设置仍由你掌控</b></td><td>插件运行时会暂存你的 FreeCAD 设置，并在关闭时恢复。安装程序使用自己的文件夹，绝不会动这些设置。</td></tr>
<tr><td><b>每次下载都会经过验证</b></td><td>安装程序从 FreeCAD 自己的发布页面获取 FreeCAD，并在使用前将其与 SHA-256 校验和进行比对。</td></tr>
<tr><td><b>发布前经过测试</b></td><td>只有在 Windows、macOS 和 Linux 上使用实际程序通过自动测试后，才会发布新版本。</td></tr>
<tr><td><b>不会发送你的任何信息</b></td><td>无需账号，也不收集统计数据。Eksen 每天向 GitHub 查询一次最新版本号；你可以关闭这项检查。</td></tr>
<tr><td><b>容易卸载</b></td><td>一键即可打开普通 FreeCAD，也能一步卸载 Eksen。你的设计仍保存在原处。</td></tr>
<tr><td><b>所有内容都可查阅</b></td><td>完整源代码和所有更改记录都在这里。</td></tr>
</table>

## 有哪些变化

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="在 FreeCAD Eksen 中拉伸：高度显示在模型旁边，时间轴位于下方" src="../site/img/extrude-dark-1600.webp"></picture>

- **工具栏上的工具都有名称。** 蓝色添加材料，红色移除材料，黄色改变形状，绿色帮助你构建。
- **尺寸显示在零件旁边。** 输入数值或拖动箭头，也支持 `2*12+3` 这样的算式。
- **环形菜单**围绕指针显示八个适合当前选择的工具。其他命令在旁边的列表中。
- **时间轴。** 返回任意步骤进行修改或移动。
- **按 S 搜索。** 输入 `圆角 3`，即可为选中的边添加半径 3 mm 的圆角。
- 用**小卡片**代替长面板。FreeCAD 的其他选项一点就能打开。
- **3D 打印。** 显示打印机底板，检查薄壁和悬垂，并可直接在 OrcaSlicer、Bambu Studio、PrusaSlicer 或 Cura 中打开。
- **每个工作台。** BIM、FEM、Draft 和你自己安装的插件都会在旁边的标签页中打开，并显示全部工具。
- 一键打开**工程图**，还有装配、刀具路径和曲面。
- **深色和浅色主题**，支持 11 种语言。

| 草图 | 打印前检查 |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="在 FreeCAD Eksen 中绘制草图" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="在 FreeCAD Eksen 中检查零件是否适合 3D 打印" src="../site/img/print-dark-1000.webp"></picture> |

## 从其他程序切换过来

首次启动时或之后在设置中选择。鼠标、滚轮和快捷键会一起适配 **Fusion、SolidWorks、Inventor、Onshape、Blender、SketchUp、Tinkercad、Bambu Studio 和 PrusaSlicer** 的操作方式，也可以使用 FreeCAD 自己的方式。每个按键都可以更改。你还可以按自己的习惯设置鼠标：做出一个手势，也可以按住侧键或键盘按键，然后选择这个手势的功能。

## 常见问题

**这是一个分支版本吗？** 不是。底层运行的是官方 FreeCAD 26.3，你的设计仍是普通的 `.FCStd` 文件。

**它会改动我的 FreeCAD 吗？** Eksen 打开时只会改变界面外观。关闭 FreeCAD 后，对设置所做的修改会恢复原样；即使插件已被删除，或 FreeCAD 中途崩溃，也会恢复。测试会在 Windows、macOS 和 Linux 上逐项检查。

**为什么它不在插件管理器列表里？** 该列表只收录不改变 FreeCAD 自带界面的插件，而 Eksen 本身就是一套界面。使用它的地址安装，效果完全一样。

**需要付费吗？** 不需要，工作中使用也免费。设计归你所有，也可以拿去出售。

**它能替代 Fusion 360 或 SolidWorks 吗？** 如果你要在自己的电脑上设计零件、装配、工程图和刀具路径，它可以胜任。没有订阅，也不依赖云服务；其他程序的设计可以作为 STEP 文件导入。

**它会让 FreeCAD 变慢吗？** 启动大约多花四分之一秒。旋转模型仍和以前一样流畅。测试使用一台 Linux 电脑上的一个零件。

<!-- support: made by tools/support.py -->
<a id="support"></a>

## 支持 Eksen

Eksen 免费，而且会一直免费。如果它对你有帮助，买杯咖啡或捐一点加密货币就能支持我继续做下去。 这是一份心意：不会因此解锁任何功能，不支持也不会少任何东西。

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="请我喝杯咖啡" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/zh-CN/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>地址和二维码</summary>

发送前请确认网络。通过其他网络发送的加密货币将会丢失。

| 币种 | 网络 | 地址 | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/zh-CN/#bch) |

</details>

<!-- /support -->

## 参与

哪里看不懂、太小或位置不合适？[告诉我们](https://github.com/bextun/FreeCAD-Eksen/issues)，附张截图会更容易说明。[CONTRIBUTING.md](../CONTRIBUTING.md) 介绍如何从源代码运行程序以及测试如何进行。

欢迎在[讨论](https://github.com/bextun/FreeCAD-Eksen/discussions)中提出问题、分享看法和展示你的作品照片。

## 许可

MIT 加 [Commons Clause](https://commonsclause.com/)：任何人都可以免费使用、阅读、修改和分享，但不能出售 Eksen 本身。参见 [LICENSE](../LICENSE) 和 [NOTICE.md](../NOTICE.md)。

FreeCAD Eksen 是独立项目。它并非由 FreeCAD 项目或 FreeCAD Project Association 制作、认可或支持。FreeCAD 是 FreeCAD Project Association 的商标。其他产品名称归其所有者所有。
