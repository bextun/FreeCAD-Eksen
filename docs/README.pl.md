<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, nowoczesny interfejs do FreeCAD: z tyłu zwykły FreeCAD, z przodu ten sam etap z Eksen" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: nowoczesny interfejs do FreeCAD

**Czytelny, nowoczesny interfejs FreeCAD dla Windows, macOS i Linux. Nazwane narzędzia, oś czasu, menu kołowe, jasny i ciemny motyw.**

<a href="#instalacja"><img src="../site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#instalacja"><img src="../site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#instalacja"><img src="../site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/pl/#support)

[**Strona i demo na żywo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalacja](#instalacja) · [Co się zmienia?](#co-się-zmienia) · [Pytania](#pytania) · [Wsparcie](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;**Polski** &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD pozwala zrobić prawie wszystko. Eksen ułatwia znalezienie potrzebnych narzędzi. To dodatek, który nakłada nowy interfejs na [FreeCAD](https://www.freecad.org/) 26.3: silnik, format pliku i wszystkie polecenia nadal należą do FreeCAD, a jednym kliknięciem wracasz do zwykłego FreeCAD.

## Instalacja

<table>
<tr><th width="50%" align="left">Mam FreeCAD 26.3</th><th width="50%" align="left">Nie mam jeszcze FreeCAD</th></tr>
<tr><td valign="top">

**Zainstaluj dodatek.** Te same trzy kroki w Windows, macOS i Linuxie:

1. *Edycja, Preferencje, Menedżer dodatków* (macOS: *FreeCAD, Preferencje*): kliknij zielony **+** pod *Repozytoria użytkownika*, wklej ten adres i kliknij OK dwa razy.

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *Przybory, Menedżer dodatków*: wyszukaj **Eksen**, otwórz go i kliknij *Zainstaluj*.
3. Zamknij Menedżer dodatków i wybierz *Uruchom ponownie teraz*.

**Wróć do zwykłego FreeCAD:** kliknij ≡ w lewym górnym rogu i wybierz *Wróć do zwykłego FreeCAD*. Aby usunąć Eksen, wybierz *Odinstaluj* w Menedżerze dodatków i ponownie uruchom FreeCAD. Twoje własne ustawienia wrócą do poprzedniego stanu.

</td><td valign="top">

**Użyj instalatora.** Pobiera FreeCAD 26.3 z jego strony (około 600 MB) i wszystko konfiguruje.

**Windows** 10, 11: [pobierz instalator](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), otwórz go i kliknij Zainstaluj. Nie jest jeszcze podpisany, więc Windows może najpierw wyświetlić *Więcej informacji* i *Uruchom mimo to*.

**macOS** 11 lub nowszy, w terminalu:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64 i ARM64, w terminalu:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

Bez konta i hasła administratora. Aby usunąć program, otwórz w Windows *Ustawienia, Aplikacje* albo dopisz `bash -s -- remove` na końcu tej samej komendy.

</td></tr>
</table>

## Na czym możesz polegać

<table>
<tr><td><b>FreeCAD pozostaje FreeCAD-em</b></td><td>Pod spodem działa niezmieniony oficjalny FreeCAD 26.3. Twoje projekty są zwykłymi plikami <code>.FCStd</code>, które otwierają się także w zwykłym FreeCAD.</td></tr>
<tr><td><b>Nadąża za FreeCAD</b></td><td>Eksen jest regularnie aktualizowany. Gdy pojawia się nowa wersja FreeCAD, najpierw jest testowana z Eksenem w każdym systemie; potem pojawia się aktualizacja.</td></tr>
<tr><td><b>Twoje ustawienia pozostają twoje</b></td><td>Dodatek odkłada ustawienia FreeCAD na czas działania i przywraca je po zamknięciu. Instalator ma własny folder i w ogóle ich nie dotyka.</td></tr>
<tr><td><b>Każde pobranie jest sprawdzane</b></td><td>Instalator pobiera FreeCAD z jego własnej strony wydań i przed użyciem porównuje go z sumą SHA-256.</td></tr>
<tr><td><b>Testowane przed publikacją</b></td><td>Wersja jest publikowana dopiero po pomyślnym przejściu testów automatycznych na prawdziwym programie w systemach Windows, macOS i Linux.</td></tr>
<tr><td><b>Żadne dane o tobie nie są wysyłane</b></td><td>Bez konta i statystyk. Raz dziennie Eksen pyta GitHub o numer najnowszej wersji; możesz wyłączyć to sprawdzanie.</td></tr>
<tr><td><b>Łatwe odinstalowanie</b></td><td>Jedno kliknięcie otwiera zwykły FreeCAD, a Eksen można usunąć w jednym kroku. Projekty zostają tam, gdzie je zapisano.</td></tr>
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
- **Każde środowisko pracy.** BIM, FEM, Draft i samodzielnie zainstalowane dodatki otwierają się na karcie obok pozostałych, ze wszystkimi swoimi narzędziami.
- **Rysunki** jednym kliknięciem, złożenia, ścieżki narzędzia i powierzchnie.
- **Jasny i ciemny motyw** oraz 11 języków.

| Szkic | Sprawdź przed drukiem |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Tworzenie szkicu w FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Kontrola części do druku 3D w FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Jeśli przechodzisz z innego programu

Wybierz go przy pierwszym uruchomieniu albo później w ustawieniach. Mysz, kółko i skróty klawiszowe dopasują się razem do **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio i PrusaSlicer** albo do obsługi FreeCAD. Każdy klawisz możesz zmienić. Możesz też skonfigurować mysz po swojemu: wykonaj gest, opcjonalnie przytrzymując boczny przycisk lub klawisz, i wybierz, co ma robić.

## Pytania

**Czy to fork?** Nie. Pod spodem działa oficjalny FreeCAD 26.3, a projekty są zwykłymi plikami `.FCStd`.

**Czy zmienia mój FreeCAD?** Tylko jego wygląd, gdy Eksen jest otwarty. Zmiany w ustawieniach są cofane po zamknięciu FreeCAD, również wtedy, gdy dodatek usunięto albo FreeCAD w międzyczasie uległ awarii. Testy sprawdzają ustawienia po kolei w Windows, macOS i Linuxie.

**Dlaczego nie ma go na liście Menedżera dodatków?** Na tej liście są tylko dodatki, które pozostawiają interfejs FreeCAD bez zmian, a Eksen sam jest interfejsem. Zainstalujesz go tak samo, używając jego adresu.

**Czy to coś kosztuje?** Nie, także w pracy. Projekty należą do ciebie i możesz je sprzedawać.

**Czy to darmowa alternatywa dla Fusion 360 lub SolidWorks?** Do pracy nad częściami, złożeniami, rysunkami i ścieżkami narzędzia na własnym komputerze może wystarczyć. Nie ma abonamentu ani chmury; projekty z innych programów otworzysz jako pliki STEP.

**Czy FreeCAD działa wolniej?** Uruchamia się około ćwierć sekundy później. Obracanie modelu jest tak płynne jak wcześniej. Pomiar wykonano na jednym komputerze z Linuxem i jednym modelem.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Wesprzyj Eksen

Eksen jest darmowy i taki pozostanie. Jeśli Ci pomaga, kawa albo odrobina kryptowalut pomoże mi działać dalej. To prezent: niczego nie odblokowuje, a bez niego niczego Ci nie brakuje.

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Postaw mi kawę" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pl/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>Adresy i kody QR</summary>

Przed wysłaniem sprawdź sieć. Kryptowaluty wysłane przez inną sieć przepadną.

| Moneta | Sieć | Adres | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/pl/#bch) |

</details>

<!-- /support -->

## Udział w projekcie

Coś jest niejasne, za małe albo w złym miejscu? [Daj nam znać](https://github.com/bextun/FreeCAD-Eksen/issues); przyda się zrzut ekranu. Jak uruchomić program z kodu źródłowego i jak działają testy, opisano w [CONTRIBUTING.md](../CONTRIBUTING.md).

Pytania, opinie i zdjęcia Twoich projektów są mile widziane w [dyskusjach](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licencja

MIT z [Commons Clause](https://commonsclause.com/): każdy może bezpłatnie używać, czytać, zmieniać i przekazywać program dalej, ale samego Eksen nie wolno sprzedawać. Zobacz [LICENSE](../LICENSE) i [NOTICE.md](../NOTICE.md).

FreeCAD Eksen to niezależny projekt. Nie został stworzony, zatwierdzony ani wsparty przez projekt FreeCAD ani FreeCAD Project Association. FreeCAD jest znakiem towarowym FreeCAD Project Association. Pozostałe nazwy produktów należą do ich właścicieli.
