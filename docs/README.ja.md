<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen、FreeCAD向けのモダンなインターフェース：背面は通常のFreeCAD、前面はEksenで同じ工程を表示" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen：FreeCAD向けのモダンなインターフェース

**Windows、macOS、Linuxで使える、わかりやすくモダンなFreeCAD UI。名前付きのツール、タイムライン、リングメニュー、ライトとダークのテーマ。**

[**ウェブサイトとライブデモ**](https://bextun.github.io/FreeCAD-Eksen/) · [インストール](#インストール) · [変更点](#変更点) · [よくある質問](#よくある質問)

[English](../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · **日本語**

</div>

FreeCADではほとんど何でもできます。Eksenを使えば、必要なツールをすぐに見つけられます。これは [FreeCAD](https://www.freecad.org/) 26.3に新しいインターフェースを追加するアドオンです。エンジン、ファイル形式、すべてのコマンドはFreeCADのままで、通常のFreeCAD環境にも影響しません。

## インストール

インストーラーはFreeCAD 26.3を公式ページからダウンロードし（約600 MB）、すでにFreeCADがある場合はその隣に環境を設定します。

| システム | 手順 |
| --- | --- |
| **Windows** 10、11 | [インストーラーをダウンロード](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe)して開き、「インストール」を押します。まだ署名されていないため、Windowsに*詳細情報*と*実行*が表示される場合があります。 |
| **macOS** 11以降 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64、ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

アカウントも管理者パスワードも不要です。削除するには、Windowsの*設定 > アプリ*を開くか、同じコマンドの末尾に `bash -s -- remove` を付けます。

## 変更点

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="FreeCAD Eksenで押し出し：高さはモデルの横、タイムラインは下に表示" src="../site/img/extrude-dark-1600.webp"></picture>

- **ツール名が表示されるリボン。** 青は材料を追加、赤は除去、黄は形状を変更、緑は作成を補助します。
- **寸法は部品の横に表示。** 数値を入力するか、矢印をドラッグします。`2*12+3` のような計算式も使えます。
- **リングメニュー**には、選択内容に合った8つのツールがポインターの周りに表示されます。他のコマンドは横の一覧から選べます。
- **タイムライン。** 任意の工程に戻って、変更したり移動したりできます。
- **Sキーで検索。** `フィレット 3` と入力すると、選択したエッジに3 mmのフィレットを付けます。
- 長いパネルの代わりに**小さなカード**を表示。FreeCADの他の設定もワンクリックで開けます。
- **3Dプリント。** プリンターのベッド、薄肉やオーバーハングのチェック、OrcaSlicer、Bambu Studio、PrusaSlicer、Curaへの直接送信に対応。
- ワンクリックの**図面**、アセンブリ、ツールパス、サーフェスなど、すべてのワークベンチを利用できます。
- **ライトとダークのテーマ**、11言語に対応。

| スケッチ | 印刷前にチェック |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="FreeCAD Eksenでスケッチを作成" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="FreeCAD Eksenで3Dプリント用の部品をチェック" src="../site/img/print-dark-1000.webp"></picture> |

## 別のプログラムから移行する場合

初回起動時か、あとで設定から選べます。マウス、ホイール、ショートカットをまとめて **Fusion、SolidWorks、Inventor、Onshape、Blender、SketchUp、Tinkercad、Bambu Studio、PrusaSlicer** の操作に合わせられます。FreeCAD標準の操作も選べます。キーはどれでも変更できます。マウスも自分好みに設定できます。ジェスチャーを行い、必要ならサイドボタンやキーを押したままにして、その動作を選びます。

## よくある質問

**フォークですか？** いいえ。下では公式のFreeCAD 26.3が動作し、設計データは通常の `.FCStd` ファイルです。

**料金はかかりますか？** いいえ、仕事での利用も無料です。作成した設計はあなたのもので、販売することもできます。

**Fusion 360やSolidWorksの無料代替になりますか？** 自分のパソコンで部品、アセンブリ、図面、ツールパスを扱う用途なら代替になり得ます。サブスクリプションもクラウドもありません。他のプログラムの設計はSTEPファイルとして読み込めます。

**FreeCADの動作は遅くなりますか？** 起動が約0.1秒遅くなります。モデルの回転はこれまでと同じように滑らかです。Linuxパソコン1台で部品1つを使って測定しました。

**何を送信しますか？** 1日に1回、GitHubに最新バージョンの番号を問い合わせます。この確認は無効にできます。それ以外の情報はパソコンから送信されません。

**FreeCADの新しいバージョンが出たらどうなりますか？** Eksenは一度に1つのFreeCADバージョンでテストしています。次のバージョンがEksenに対応した時点で、更新に両方が含まれます。

## 参加する

わかりにくい、表示が小さい、位置がおかしいところがあれば、[お知らせください](https://github.com/bextun/FreeCAD-Eksen/issues)。画像があると伝わりやすくなります。ソースからの起動方法とテストの実行方法は[CONTRIBUTING.md](../CONTRIBUTING.md)にあります。

質問や感想、作ったものの写真は[ディスカッション](https://github.com/bextun/FreeCAD-Eksen/discussions)にぜひ投稿してください。

## ライセンス

[Commons Clause](https://commonsclause.com/)付きのMITです。誰でも無料で利用、閲覧、変更、再配布できますが、Eksen自体は販売できません。[LICENSE](../LICENSE)と[NOTICE.md](../NOTICE.md)を参照してください。

FreeCAD Eksenは独立したプロジェクトです。FreeCADプロジェクトまたはFreeCAD Project Associationが制作、承認、支援しているものではありません。FreeCADはFreeCAD Project Associationの商標です。他の製品名は各所有者に帰属します。
