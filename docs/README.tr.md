<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, FreeCAD için modern bir arayüz: arkada yalın FreeCAD, önde Eksen ile aynı adım" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: FreeCAD için modern bir arayüz

**Windows, macOS ve Linux için açık ve modern FreeCAD arayüzü. Adı olan araçlar, zaman çizelgesi, halka menü, açık ve koyu tema.**

[**Web sitesi ve canlı demo**](https://bextun.github.io/FreeCAD-Eksen/) · [Kurulum](#kurulum) · [Neler değişiyor](#neler-değişiyor) · [Sorular](#sorular)

[English](../README.md) · **Türkçe** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

</div>

FreeCAD ile neredeyse her şeyi yapabilirsin. Eksen, aradığın araçları bulmanı kolaylaştırır. [FreeCAD](https://www.freecad.org/) 26.3'ün önüne yeni bir arayüz ekleyen bir eklentidir: motor, dosya biçimi ve bütün komutlar FreeCAD'e aittir; kullandığın FreeCAD kurulumu olduğu gibi kalır.

## Kurulum

Kurucu, FreeCAD 26.3'ü kendi sayfasından indirir (yaklaşık 600 MB) ve varsa FreeCAD kurulumunun yanına her şeyi hazırlar.

| Sistem | Nasıl |
| --- | --- |
| **Windows** 10, 11 | [Kurulum dosyasını indir](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), aç ve Kur'a bas. Henüz imzalı olmadığı için Windows önce *Ek bilgi* ve *Yine de çalıştır* seçeneklerini gösterebilir. |
| **macOS** 11 veya üstü | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

Hesap gerekmez, yönetici parolası gerekmez. Kaldırmak için Windows'ta *Ayarlar, Uygulamalar* bölümünü aç ya da aynı satırın sonunu `bash -s -- remove` yap.

## Neler değişiyor

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="FreeCAD Eksen'de Uzat aracı: yükseklik modelin yanında, zaman çizelgesi altta" src="../site/img/extrude-dark-1600.webp"></picture>

- **Araç adları olan bir şerit.** Mavi malzeme ekler, kırmızı çıkarır, sarı biçimini değiştirir, yeşil yapı kurmana yardım eder.
- **Ölçü parçanın yanında durur.** Sayıyı yaz ya da oku çek. `2*12+3` gibi işlemler de olur.
- **Halka menü**, imlecin çevresinde seçtiğin öğeye uygun sekiz araç gösterir. Diğer komutlar yanındaki listede durur.
- **Zaman çizelgesi.** İstediğin adıma dön, değiştir ya da yerini değiştir.
- **S ile ara.** `yuv 3` yazınca seçtiğin kenar, 3 mm'lik Yuvarla aracıyla yuvarlanır.
- Uzun paneller yerine **küçük kartlar**. FreeCAD'in diğer seçenekleri bir tık uzakta.
- **3B baskı.** Yazıcının tablası, ince duvar ve çıkıntı denetimi; ardından doğrudan OrcaSlicer, Bambu Studio, PrusaSlicer veya Cura.
- Tek tıkla **teknik resimler**, montajlar, takım yolları ve yüzeyler: bütün çalışma tezgâhları hazır.
- **Açık ve koyu tema**, 11 dil.

| Eskiz | Baskıdan önce denetle |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="FreeCAD Eksen'de eskiz çizimi" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="FreeCAD Eksen'de parçayı 3B baskıya uygunluk açısından denetleme" src="../site/img/print-dark-1000.webp"></picture> |

## Başka bir programdan geçiyorsan

İlk açılışta ya da daha sonra ayarlardan seç. Fare, tekerlek ve kısayollar birlikte şu programlara göre ayarlanır: **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio ve PrusaSlicer** ya da FreeCAD'in kendi düzeni. Her tuşu değiştirebilirsin. Farenin her tuşunu da değiştirebilirsin, ister bu programlardan birinde ister kendi düzeninde: tuşa bas (yan tuşlar da olur), tıklama mı, sürükleme mi, tekerlek mi olduğunu söyle, sonra ne yapacağını seç.

## Sorular

**FreeCAD'in bir çatallaması mı?** Hayır. Altta resmî FreeCAD 26.3 çalışır ve tasarımların sıradan `.FCStd` dosyalarıdır.

**Ücretli mi?** Hayır, işte kullanmak da ücretsiz. Tasarladıkların sana ait; satabilirsin de.

**Fusion 360 veya SolidWorks'e ücretsiz bir alternatif mi?** Kendi bilgisayarında parça, montaj, teknik resim ve takım yolları için olabilir. Abonelik yok, bulut yok; başka programlardan gelen tasarımlar STEP dosyası olarak açılır.

**FreeCAD'i yavaşlatır mı?** Yaklaşık saniyenin onda biri kadar geç açılır. Modeli döndürmek eskisi kadar akıcıdır. Ölçüm, tek bir Linux bilgisayarda tek bir parçayla yapıldı.

**Ne gönderiyor?** Günde bir kez GitHub'a en yeni sürümün numarasını sorar. Bunu kapatabilirsin. Bilgisayarından başka hiçbir şey çıkmaz.

**Yeni bir FreeCAD sürümü çıkınca ne olur?** Eksen aynı anda yalnızca bir FreeCAD sürümüyle sınanır. Sonraki sürüm Eksen'e hazır olduğunda güncelleme ikisini birlikte getirir.

## Katkıda bulunma

Bir şey anlaşılmıyor, çok küçük ya da yanlış yerde mi? [Bize bildir](https://github.com/bextun/FreeCAD-Eksen/issues); bir ekran görüntüsü yardımcı olur. Kaynak koddan nasıl çalıştırılacağı ve testlerin nasıl işlediği [CONTRIBUTING.md](../CONTRIBUTING.md) dosyasında.

Sorularını, düşüncelerini ve yaptıklarının resimlerini [tartışmalar](https://github.com/bextun/FreeCAD-Eksen/discussions) bölümüne bekliyoruz.

## Lisans

[Commons Clause](https://commonsclause.com/) içeren MIT: herkes kullanabilir, okuyabilir, değiştirebilir ve paylaşabilir; Eksen'in kendisi satılamaz. [LICENSE](../LICENSE) ve [NOTICE.md](../NOTICE.md) dosyalarına bak.

FreeCAD Eksen bağımsız bir projedir. FreeCAD projesi veya FreeCAD Project Association tarafından yapılmamış, onaylanmamış ya da desteklenmemiştir. FreeCAD, FreeCAD Project Association'ın ticari markasıdır. Diğer ürün adları sahiplerine aittir.
