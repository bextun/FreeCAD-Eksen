<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen、FreeCAD向けのモダンなインターフェース：背面は通常のFreeCAD、前面はEksenで同じ工程を表示" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen：FreeCAD向けのモダンなインターフェース

**Windows、macOS、Linuxで使える、わかりやすくモダンなFreeCAD UI。名前付きのツール、タイムライン、リングメニュー、ライトとダークのテーマ。**

<a href="#インストール"><img src="../site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#インストール"><img src="../site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#インストール"><img src="../site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/ja/#support)

[**ウェブサイトとライブデモ**](https://bextun.github.io/FreeCAD-Eksen/) · [インストール](#インストール) · [変更点](#変更点) · [よくある質問](#よくある質問) · [支援](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;**日本語**

</div>

FreeCADではほとんど何でもできます。Eksenを使えば、必要なツールをすぐに見つけられます。これは [FreeCAD](https://www.freecad.org/) 26.3に新しいインターフェースを追加するアドオンです。エンジン、ファイル形式、すべてのコマンドはFreeCADのままで、ワンクリックで通常のFreeCADに戻れます。

## インストール

<table>
<tr><th width="50%" align="left">FreeCAD 26.3を使っています</th><th width="50%" align="left">FreeCADはまだありません</th></tr>
<tr><td valign="top">

**アドオンを入れる。** Windows、macOS、Linuxでの手順は同じです：

1. *編集、設定、Addon Manager*（macOS：*FreeCAD、設定*）：*Custom repositories*の下にある緑の **+** を押し、このアドレスを貼り付けてOKを2回押します。

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *ツール、Addon Manager*：**Eksen**を検索して開き、*Install*を押します。
3. Addon Managerを閉じて、*Restart Now*を選びます。

**通常のFreeCADに戻る：** 左上の≡をクリックし、*通常のFreeCADに戻る*を選びます。Eksenを削除するには、Addon Managerで*Uninstall*を選び、FreeCADを再起動します。自分の設定は元どおりになります。

</td><td valign="top">

**インストーラーを使う。** FreeCAD 26.3を公式ページからダウンロードし（約600 MB）、必要なものをすべて設定します。

**Windows** 10、11：[インストーラーをダウンロード](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe)して開き、Installを押します。まだ署名されていないため、Windowsに*More info*と*Run anyway*が先に表示される場合があります。

**macOS** 11以降、ターミナルで実行：

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64、ARM64、ターミナルで実行：

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

アカウントも管理者パスワードも不要です。削除するには、Windowsの*設定 > アプリ*を開くか、同じコマンドの末尾に `bash -s -- remove` を付けます。

</td></tr>
</table>

## 安心して使えること

<table>
<tr><td><b>FreeCADはそのままFreeCAD</b></td><td>下では公式のFreeCAD 26.3が変更なしで動作します。設計データは通常の <code>.FCStd</code> ファイルなので、通常のFreeCADでも開けます。</td></tr>
<tr><td><b>FreeCADに合わせて更新</b></td><td>Eksenは定期的に更新されます。新しいFreeCADがリリースされると、まず各システムでEksenとの動作をテストし、その後に更新が届きます。</td></tr>
<tr><td><b>設定はそのまま</b></td><td>アドオンの実行中はFreeCADの設定を退避し、終了時に元に戻します。インストーラーは専用フォルダーを使い、設定には一切触れません。</td></tr>
<tr><td><b>ダウンロードはすべて検証</b></td><td>インストーラーはFreeCADのリリースページから取得し、使う前にSHA-256の値と照合します。</td></tr>
<tr><td><b>公開前にテスト</b></td><td>Windows、macOS、Linuxで実際のプログラムを使った自動テストに合格した場合にのみ、バージョンを公開します。</td></tr>
<tr><td><b>あなたの情報は送信されません</b></td><td>アカウントも統計情報の収集もありません。1日に1回、EksenはGitHubに最新バージョンの番号を問い合わせます。この確認は無効にできます。</td></tr>
<tr><td><b>簡単にアンインストール</b></td><td>ワンクリックで通常のFreeCADが開き、Eksenは1回の操作で削除できます。設計データは保存した場所に残ります。</td></tr>
<tr><td><b>すべて読めます</b></td><td>ソースコード全体と、そのすべての変更をここで確認できます。</td></tr>
</table>

## 変更点

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="FreeCAD Eksenで押し出し：高さはモデルの横、タイムラインは下に表示" src="../site/img/extrude-dark-1600.webp"></picture>

- **ツール名が表示されるリボン。** 青は材料を追加、赤は除去、黄は形状を変更、緑は作成を補助します。
- **寸法は部品の横に表示。** 数値を入力するか、矢印をドラッグします。`2*12+3` のような計算式も使えます。
- **リングメニュー**には、選択内容に合った8つのツールがポインターの周りに表示されます。他のコマンドは横の一覧から選べます。
- **タイムライン。** 任意の工程に戻って、変更したり移動したりできます。
- **Sキーで検索。** `フィレット 3` と入力すると、選択したエッジに3 mmのフィレットを付けます。
- 長いパネルの代わりに**小さなカード**を表示。FreeCADの他の設定もワンクリックで開けます。
- **3Dプリント。** プリンターのベッド、薄肉やオーバーハングのチェック、OrcaSlicer、Bambu Studio、PrusaSlicer、Curaへの直接送信に対応。
- **すべてのワークベンチ。** BIM、FEM、Draftや自分でインストールしたアドオンが、すべてのツールとともに他のワークベンチと並ぶタブで開きます。
- ワンクリックの**図面**、アセンブリ、ツールパス、サーフェス。
- **ライトとダークのテーマ**、11言語に対応。

| スケッチ | 印刷前にチェック |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="FreeCAD Eksenでスケッチを作成" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="FreeCAD Eksenで3Dプリント用の部品をチェック" src="../site/img/print-dark-1000.webp"></picture> |

## 別のプログラムから移行する場合

初回起動時か、あとで設定から選べます。マウス、ホイール、ショートカットをまとめて **Fusion、SolidWorks、Inventor、Onshape、Blender、SketchUp、Tinkercad、Bambu Studio、PrusaSlicer** の操作に合わせられます。FreeCAD標準の操作も選べます。キーはどれでも変更できます。マウスも自分好みに設定できます。ジェスチャーを行い、必要ならサイドボタンやキーを押したままにして、その動作を選びます。

## よくある質問

**フォークですか？** いいえ。下では公式のFreeCAD 26.3が動作し、設計データは通常の `.FCStd` ファイルです。

**FreeCADに変更を加えますか？** Eksenを開いている間に変わるのは見た目だけです。設定への変更はFreeCADを閉じると元に戻ります。アドオンを削除した場合や、その間にFreeCADがクラッシュした場合も同じです。Windows、macOS、Linuxで設定項目ごとにテストしています。

**なぜAddon Managerの一覧にありませんか？** その一覧に載るのはFreeCAD本体のインターフェースをそのまま保つアドオンだけで、Eksen自体がインターフェースだからです。アドレスを使えば同じようにインストールできます。

**料金はかかりますか？** いいえ、仕事での利用も無料です。作成した設計はあなたのもので、販売することもできます。

**Fusion 360やSolidWorksの無料代替になりますか？** 自分のパソコンで部品、アセンブリ、図面、ツールパスを扱う用途なら代替になり得ます。サブスクリプションもクラウドもありません。他のプログラムの設計はSTEPファイルとして読み込めます。

**FreeCADの動作は遅くなりますか？** 起動が約0.25秒遅くなります。モデルの回転はこれまでと同じように滑らかです。Linuxパソコン1台で部品1つを使って測定しました。

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Eksenを支援

Eksen は無料で、これからも無料です。役に立ったら、コーヒー1杯分や少しの暗号資産で応援してもらえると、続ける励みになります。 これは贈り物です。支援しても機能は増えませんし、支援しなくても何も失いません。

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="コーヒーを1杯おごる" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ja/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>アドレスとQRコード</summary>

送金前にネットワークを確認してください。別のネットワーク経由で送った暗号資産は失われます。

| 通貨 | ネットワーク | アドレス | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/ja/#bch) |

</details>

<!-- /support -->

## 参加する

わかりにくい、表示が小さい、位置がおかしいところがあれば、[お知らせください](https://github.com/bextun/FreeCAD-Eksen/issues)。画像があると伝わりやすくなります。ソースからの起動方法とテストの実行方法は[CONTRIBUTING.md](../CONTRIBUTING.md)にあります。

質問や感想、作ったものの写真は[ディスカッション](https://github.com/bextun/FreeCAD-Eksen/discussions)にぜひ投稿してください。

## ライセンス

[Commons Clause](https://commonsclause.com/)付きのMITです。誰でも無料で利用、閲覧、変更、再配布できますが、Eksen自体は販売できません。[LICENSE](../LICENSE)と[NOTICE.md](../NOTICE.md)を参照してください。

FreeCAD Eksenは独立したプロジェクトです。FreeCADプロジェクトまたはFreeCAD Project Associationが制作、承認、支援しているものではありません。FreeCADはFreeCAD Project Associationの商標です。他の製品名は各所有者に帰属します。
