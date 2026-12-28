<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, nowoczesny interfejs do FreeCAD: z tyłu zwykły FreeCAD, z przodu ten sam etap z Eksen" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: nowoczesny interfejs do FreeCAD

**Czytelny, nowoczesny interfejs FreeCAD dla Windows, macOS i Linux. Nazwane narzędzia, oś czasu, menu kołowe, jasny i ciemny motyw.**

<a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="46"></a>
<a href="#instalacja"><img src="../site/img/support/get-macos.svg" alt="macOS" height="46"></a>
<a href="#instalacja"><img src="../site/img/support/get-linux.svg" alt="Linux" height="46"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

[**Strona i demo na żywo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalacja](#instalacja) · [Co się zmienia?](#co-się-zmienia) · [Pytania](#pytania) · [Wsparcie](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;**Polski** &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD pozwala zrobić prawie wszystko. Eksen ułatwia znalezienie potrzebnych narzędzi. To dodatek, który nakłada nowy interfejs na [FreeCAD](https://www.freecad.org/) 26.3: silnik, format pliku i wszystkie polecenia nadal należą do FreeCAD, a twoja zwykła instalacja pozostaje bez zmian.

## Instalacja

Instalator pobiera FreeCAD 26.3 z jego strony (około 600 MB) i konfiguruje wszystko obok FreeCAD, który możesz już mieć.

| System | Jak |
| --- | --- |
| **Windows** 10, 11 | [Pobierz instalator](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), otwórz go i kliknij *Zainstaluj*. Program nie ma jeszcze podpisu, więc Windows może najpierw wyświetlić *Więcej informacji* i *Uruchom mimo to*. |
| **macOS** 11 lub nowszy | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

Bez konta i hasła administratora. Aby usunąć program, otwórz w Windows *Ustawienia, Aplikacje* albo dopisz `bash -s -- remove` na końcu tej samej komendy.

## Na czym możesz polegać

<table>
<tr><td><b>FreeCAD pozostaje FreeCAD-em</b></td><td>Pod spodem działa niezmieniony oficjalny FreeCAD 26.3. Twoje projekty są zwykłymi plikami <code>.FCStd</code>, które otwierają się także w zwykłym FreeCAD.</td></tr>
<tr><td><b>Twoja instalacja FreeCAD pozostaje bez zmian</b></td><td>Eksen ma własny folder i własne ustawienia.</td></tr>
<tr><td><b>Każde pobranie jest sprawdzane</b></td><td>FreeCAD pochodzi z oficjalnej strony wydań FreeCAD. Instalator przed użyciem porównuje plik z sumą kontrolną SHA-256.</td></tr>
<tr><td><b>Testowane przed publikacją</b></td><td>Wersja jest publikowana dopiero po pomyślnym przejściu testów automatycznych na prawdziwym programie w systemach Windows, macOS i Linux.</td></tr>
<tr><td><b>Żadne dane o tobie nie są wysyłane</b></td><td>Bez konta i statystyk. Raz dziennie Eksen pyta GitHub o numer najnowszej wersji; możesz wyłączyć to sprawdzanie.</td></tr>
<tr><td><b>Łatwe odinstalowanie</b></td><td>Program można usunąć jednym krokiem, a twoje projekty zostają tam, gdzie je zapisano.</td></tr>
<tr><td><b>Wszystko można przeczytać</b></td><td>Tutaj znajdziesz cały kod źródłowy i każdą jego zmianę.</td></tr>
</table>

## Co się zmienia?

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Narzędzie Wyciągnij w FreeCAD Eksen: wysokość obok modelu, oś czasu poniżej" src="../site/img/extrude-dark-1600.webp"></picture>

- **Wstążka z nazwanymi narzędziami.** Niebieski dodaje materiał, czerwony go usuwa, żółty zmienia kształt, a zielony pomaga budować.
- **Wymiar jest przy części.** Wpisz go albo przeciągnij strzałkę. Działają też działania takie jak `2*12+3`.
- **Menu kołowe** wokół wskaźnika pokazuje osiem narzędzi pasujących do wyboru. Pozostałe polecenia są na liście obok.
- **Oś czasu.** Wróć do dowolnego kroku, zmień go lub przesuń.
- **Szukaj klawiszem S.** Wpisz `zao 3`, aby narzędziem Zaokrąglenie zaokrąglić wybraną krawędź o 3 mm.
- **Małe karty** zamiast długich paneli. Pozostałe opcje FreeCAD są na jedno kliknięcie.
- **Druk 3D.** Stół drukarki, kontrola cienkich ścianek i nawisów oraz bezpośrednie otwarcie w OrcaSlicer, Bambu Studio, PrusaSlicer lub Cura.
- **Rysunki techniczne** jednym kliknięciem, złożenia, ścieżki narzędzia i powierzchnie: wszystkie środowiska pracy są dostępne.
- **Jasny i ciemny motyw** oraz 11 języków.

| Szkic | Sprawdź przed drukiem |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Tworzenie szkicu w FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Kontrola części do druku 3D w FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Jeśli przechodzisz z innego programu

Wybierz go przy pierwszym uruchomieniu albo później w ustawieniach. Mysz, kółko i skróty klawiszowe dopasują się razem do **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio i PrusaSlicer** albo do obsługi FreeCAD. Każdy klawisz możesz zmienić. Możesz też skonfigurować mysz po swojemu: wykonaj gest, opcjonalnie przytrzymując boczny przycisk lub klawisz, i wybierz, co ma robić.

## Pytania

**Czy to fork?** Nie. Pod spodem działa oficjalny FreeCAD 26.3, a projekty są zwykłymi plikami `.FCStd`.

**Czy to coś kosztuje?** Nie, także w pracy. Projekty należą do ciebie i możesz je sprzedawać.

**Czy to darmowa alternatywa dla Fusion 360 lub SolidWorks?** Do pracy nad częściami, złożeniami, rysunkami i ścieżkami narzędzia na własnym komputerze może wystarczyć. Nie ma abonamentu ani chmury; projekty z innych programów otworzysz jako pliki STEP.

**Czy FreeCAD działa wolniej?** Uruchamia się około jednej dziesiątej sekundy później. Obracanie modelu jest tak płynne jak wcześniej. Pomiar wykonano na jednym komputerze z Linuxem i jednym modelem.

**A co z nową wersją FreeCAD?** Eksen jest testowany z jedną wersją FreeCAD naraz. Gdy kolejna będzie gotowa do pracy z Eksen, aktualizacja przyniesie obie.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Wesprzyj Eksen

Eksen jest darmowy i taki pozostanie. Jeśli Ci pomaga, kawa albo odrobina kryptowalut pomoże mi działać dalej. To prezent: niczego nie odblokowuje, a bez niego niczego Ci nie brakuje.

<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Postaw mi kawę" height="52"></a>

<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="40"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="40"></a>

<details><summary><b>Adresy i kody QR</b></summary>

Przed wysłaniem sprawdź sieć. Kryptowaluty wysłane przez inną sieć przepadną.

<table>
<tr><td align="center"><img src="../site/img/support/coin-btc.svg" alt="" width="32"></td><td><b>Bitcoin (BTC)</b><br>Sieć: Bitcoin

```
bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj
```

</td><td><img src="../site/img/support/qr-btc.svg" alt="Kod QR adresu" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-eth.svg" alt="" width="32"></td><td><b>Ethereum (ETH, BNB)</b><br>Sieć: Ethereum · BNB Smart Chain · EVM

```
0xf72959aFF3a745D304a7F899A9792dc97226832D
```

</td><td><img src="../site/img/support/qr-eth.svg" alt="Kod QR adresu" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-sol.svg" alt="" width="32"></td><td><b>Solana (SOL)</b><br>Sieć: Solana

```
4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4
```

</td><td><img src="../site/img/support/qr-sol.svg" alt="Kod QR adresu" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-trx.svg" alt="" width="32"></td><td><b>TRON (TRX)</b><br>Sieć: TRON

```
TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw
```

</td><td><img src="../site/img/support/qr-trx.svg" alt="Kod QR adresu" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ton.svg" alt="" width="32"></td><td><b>TON</b><br>Sieć: TON

```
UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF
```

</td><td><img src="../site/img/support/qr-ton.svg" alt="Kod QR adresu" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ltc.svg" alt="" width="32"></td><td><b>Litecoin (LTC)</b><br>Sieć: Litecoin

```
ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d
```

</td><td><img src="../site/img/support/qr-ltc.svg" alt="Kod QR adresu" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-doge.svg" alt="" width="32"></td><td><b>Dogecoin (DOGE)</b><br>Sieć: Dogecoin

```
DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi
```

</td><td><img src="../site/img/support/qr-doge.svg" alt="Kod QR adresu" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-bch.svg" alt="" width="32"></td><td><b>Bitcoin Cash (BCH)</b><br>Sieć: Bitcoin Cash

```
bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x
```

</td><td><img src="../site/img/support/qr-bch.svg" alt="Kod QR adresu" width="120"></td></tr>
</table>
</details>

<!-- /support -->

## Udział w projekcie

Coś jest niejasne, za małe albo w złym miejscu? [Daj nam znać](https://github.com/bextun/FreeCAD-Eksen/issues); przyda się zrzut ekranu. Jak uruchomić program z kodu źródłowego i jak działają testy, opisano w [CONTRIBUTING.md](../CONTRIBUTING.md).

Pytania, opinie i zdjęcia Twoich projektów są mile widziane w [dyskusjach](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licencja

MIT z [Commons Clause](https://commonsclause.com/): każdy może bezpłatnie używać, czytać, zmieniać i przekazywać program dalej, ale samego Eksen nie wolno sprzedawać. Zobacz [LICENSE](../LICENSE) i [NOTICE.md](../NOTICE.md).

FreeCAD Eksen to niezależny projekt. Nie został stworzony, zatwierdzony ani wsparty przez projekt FreeCAD ani FreeCAD Project Association. FreeCAD jest znakiem towarowym FreeCAD Project Association. Pozostałe nazwy produktów należą do ich właścicieli.
