<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, FreeCAD için modern bir arayüz: arkada yalın FreeCAD, önde Eksen ile aynı adım" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: FreeCAD için modern bir arayüz

**Windows, macOS ve Linux için açık ve modern FreeCAD arayüzü. Adı olan araçlar, zaman çizelgesi, halka menü, açık ve koyu tema.**

<a href="#kurulum"><img src="../site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#kurulum"><img src="../site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#kurulum"><img src="../site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/tr/#support)

[**Web sitesi ve canlı demo**](https://bextun.github.io/FreeCAD-Eksen/) · [Kurulum](#kurulum) · [Neler değişiyor](#neler-değişiyor) · [Sorular](#sorular) · [Destek ol](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;**Türkçe** &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD ile neredeyse her şeyi yapabilirsin. Eksen, aradığın araçları bulmanı kolaylaştırır. [FreeCAD](https://www.freecad.org/) 26.3'ün önüne yeni bir arayüz ekleyen bir eklentidir: motor, dosya biçimi ve bütün komutlar FreeCAD'e aittir; tek tıkla normal FreeCAD'e dönersin.

## Kurulum

<table>
<tr><th width="50%" align="left">FreeCAD 26.3 var</th><th width="50%" align="left">Henüz FreeCAD yok</th></tr>
<tr><td valign="top">

**Eklentiyi kur.** Windows, macOS ve Linux'ta aynı üç adım:

1. *Düzenle, Tercihler, Addon Manager* (macOS: *FreeCAD, Tercihler*): *Custom repositories* altındaki yeşil **+** düğmesine bas, bu adresi yapıştır ve iki kez Tamam de.

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *Araçlar, Addon Manager*: **Eksen**'i ara, aç ve *Install* düğmesine bas.
3. Addon Manager'ı kapat ve *Restart Now*'ı seç.

**Normal FreeCAD'e dön:** sol üstteki ≡ simgesine tıkla ve *Normal FreeCAD'e dön* komutunu seç. Eksen'i kaldırmak için Addon Manager'da *Uninstall*'ı seçip FreeCAD'i yeniden başlat. Kendi ayarların önceki haline döner.

</td><td valign="top">

**Kurucuyu kullan.** FreeCAD 26.3'ü kendi sayfasından indirir (yaklaşık 600 MB) ve gereken her şeyi kurar.

**Windows** 10, 11: [kurucuyu indir](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), aç ve Install'a bas. Henüz imzalı olmadığı için Windows önce *More info* ve *Run anyway* seçeneklerini gösterebilir.

**macOS** 11 veya üstü, terminalde:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64 ve ARM64, terminalde:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

Hesap gerekmez, yönetici parolası gerekmez. Kaldırmak için Windows'ta *Ayarlar, Uygulamalar* bölümünü aç ya da aynı satırın sonunu `bash -s -- remove` yap.

</td></tr>
</table>

## Neye güvenebilirsin

<table>
<tr><td><b>FreeCAD, FreeCAD olarak kalır</b></td><td>Altta resmî 26.3 sürümü değiştirilmeden çalışır. Tasarımların sıradan <code>.FCStd</code> dosyalarıdır; Eksen olmadan, düz FreeCAD'de de açılır.</td></tr>
<tr><td><b>FreeCAD'i takip eder</b></td><td>Eksen düzenli olarak güncellenir. Yeni bir FreeCAD çıkınca önce Eksen'le birlikte her sistemde sınanır; ardından güncelleme gelir.</td></tr>
<tr><td><b>Ayarların sana ait kalır</b></td><td>Eklenti çalışırken FreeCAD ayarlarını bir kenara alır ve kapatınca geri koyar. Kurucunun kendi klasörü vardır ve ayarlara hiç dokunmaz.</td></tr>
<tr><td><b>Her indirme denetlenir</b></td><td>Kurucu, FreeCAD'i kendi sürüm sayfasından alır ve kullanmadan önce dosyayı SHA-256 toplamıyla karşılaştırır.</td></tr>
<tr><td><b>Denenmeden yayımlanmaz</b></td><td>Bir sürüm ancak testler gerçek programı Windows, macOS ve Linux'ta kullandıktan sonra yayımlanır.</td></tr>
<tr><td><b>Seninle ilgili hiçbir şey gönderilmez</b></td><td>Hesap yok, istatistik yok. Günde bir kez GitHub'a en yeni sürümün numarasını sorar; bunu kapatabilirsin.</td></tr>
<tr><td><b>Vazgeçmek kolay</b></td><td>Tek tıkla normal FreeCAD açılır, Eksen ise tek adımda kaldırılır. Tasarımların kaydettiğin yerde kalır.</td></tr>
<tr><td><b>Her şey okunabilir</b></td><td>Kaynak kodun tamamı ve yapılan her değişiklik burada.</td></tr>
</table>

## Neler değişiyor

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="FreeCAD Eksen'de Uzat aracı: yükseklik modelin yanında, zaman çizelgesi altta" src="../site/img/extrude-dark-1600.webp"></picture>

- **Araç adları olan bir şerit.** Mavi malzeme ekler, kırmızı çıkarır, sarı biçimini değiştirir, yeşil yapı kurmana yardım eder.
- **Ölçü parçanın yanında durur.** Sayıyı yaz ya da oku çek. `2*12+3` gibi işlemler de olur.
- **Halka menü**, imlecin çevresinde seçtiğin öğeye uygun sekiz araç gösterir. Diğer komutlar yanındaki listede durur.
- **Zaman çizelgesi.** İstediğin adıma dön, değiştir ya da yerini değiştir.
- **S ile ara.** `yuv 3` yazınca seçtiğin kenar, 3 mm'lik Yuvarla aracıyla yuvarlanır.
- Uzun paneller yerine **küçük kartlar**. FreeCAD'in diğer seçenekleri bir tık uzakta.
- **3B baskı.** Yazıcının tablası, ince duvar ve çıkıntı denetimi; ardından doğrudan OrcaSlicer, Bambu Studio, PrusaSlicer veya Cura.
- **Her çalışma tezgâhı.** BIM, FEM, Draft ve kendi yüklediğin eklentiler tüm araçlarıyla diğerlerinin yanındaki bir sekmede açılır.
- Tek tıkla **teknik resimler**, montajlar, takım yolları ve yüzeyler.
- **Açık ve koyu tema**, 11 dil.

| Eskiz | Baskıdan önce denetle |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="FreeCAD Eksen'de eskiz çizimi" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="FreeCAD Eksen'de parçayı 3B baskıya uygunluk açısından denetleme" src="../site/img/print-dark-1000.webp"></picture> |

## Başka bir programdan geçiyorsan

İlk açılışta ya da daha sonra ayarlardan seç. Fare, tekerlek ve kısayollar birlikte şu programlara göre ayarlanır: **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio ve PrusaSlicer** ya da FreeCAD'in kendi düzeni. Her tuşu değiştirebilirsin. Farenin her tuşunu da değiştirebilirsin, ister bu programlardan birinde ister kendi düzeninde: tuşa bas (yan tuşlar da olur), tıklama mı, sürükleme mi, tekerlek mi olduğunu söyle, sonra ne yapacağını seç.

## Sorular

**FreeCAD'in bir çatallaması mı?** Hayır. Altta resmî FreeCAD 26.3 çalışır ve tasarımların sıradan `.FCStd` dosyalarıdır.

**FreeCAD'imi değiştirir mi?** Eksen açıkken yalnızca görünümünü değiştirir. Ayarlarda yaptığı değişiklikler FreeCAD kapanınca geri alınır; eklenti silinmiş olsa ya da FreeCAD bu sırada çökmüş olsa da. Testler Windows, macOS ve Linux'ta ayarları tek tek kontrol eder.

**Addon Manager listesinde neden yok?** Bu liste yalnızca FreeCAD'in kendi arayüzünü olduğu gibi bırakan eklentileri kabul eder; Eksen'in kendisi bir arayüzdür. Adresini kullanarak aynı şekilde kurabilirsin.

**Ücretli mi?** Hayır, işte kullanmak da ücretsiz. Tasarladıkların sana ait; satabilirsin de.

**Fusion 360 veya SolidWorks'e ücretsiz bir alternatif mi?** Kendi bilgisayarında parça, montaj, teknik resim ve takım yolları için olabilir. Abonelik yok, bulut yok; başka programlardan gelen tasarımlar STEP dosyası olarak açılır.

**FreeCAD'i yavaşlatır mı?** Yaklaşık çeyrek saniye daha geç açılır. Modeli döndürmek eskisi kadar akıcıdır. Ölçüm, tek bir Linux bilgisayarda tek bir parçayla yapıldı.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Eksen'e destek ol

Eksen ücretsiz ve öyle kalacak. İşine yarıyorsa, bir kahve ya da biraz kripto devam etmeme yardımcı olur. Bu bir hediyedir: karşılığında hiçbir özellik açılmaz, göndermeyen de hiçbir şeyden eksik kalmaz.

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Bana bir kahve ısmarla" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/tr/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>Adresler ve QR kodları</summary>

Göndermeden önce ağı kontrol et. Başka bir ağdan gönderilen para kaybolur.

| Para birimi | Ağ | Adres | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/tr/#bch) |

</details>

<!-- /support -->

## Katkıda bulunma

Bir şey anlaşılmıyor, çok küçük ya da yanlış yerde mi? [Bize bildir](https://github.com/bextun/FreeCAD-Eksen/issues); bir ekran görüntüsü yardımcı olur. Kaynak koddan nasıl çalıştırılacağı ve testlerin nasıl işlediği [CONTRIBUTING.md](../CONTRIBUTING.md) dosyasında.

Sorularını, düşüncelerini ve yaptıklarının resimlerini [tartışmalar](https://github.com/bextun/FreeCAD-Eksen/discussions) bölümüne bekliyoruz.

## Lisans

[Commons Clause](https://commonsclause.com/) içeren MIT: herkes kullanabilir, okuyabilir, değiştirebilir ve paylaşabilir; Eksen'in kendisi satılamaz. [LICENSE](../LICENSE) ve [NOTICE.md](../NOTICE.md) dosyalarına bak.

FreeCAD Eksen bağımsız bir projedir. FreeCAD projesi veya FreeCAD Project Association tarafından yapılmamış, onaylanmamış ya da desteklenmemiştir. FreeCAD, FreeCAD Project Association'ın ticari markasıdır. Diğer ürün adları sahiplerine aittir.
