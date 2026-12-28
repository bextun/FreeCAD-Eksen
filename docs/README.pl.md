<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, nowoczesny interfejs do FreeCAD: z tyłu zwykły FreeCAD, z przodu ten sam etap z Eksen" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: nowoczesny interfejs do FreeCAD

**Czytelny, nowoczesny interfejs FreeCAD dla Windows, macOS i Linux. Nazwane narzędzia, oś czasu, menu kołowe, jasny i ciemny motyw.**

[**Strona i demo na żywo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalacja](#instalacja) · [Co się zmienia?](#co-się-zmienia) · [Pytania](#pytania)

[English](../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Italiano](README.it.md) · **Polski** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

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

**Jakie dane wysyła?** Raz dziennie pyta GitHub o numer najnowszej wersji. Możesz to wyłączyć. Żadne inne dane nie opuszczają komputera.

**A co z nową wersją FreeCAD?** Eksen jest testowany z jedną wersją FreeCAD naraz. Gdy kolejna będzie gotowa do pracy z Eksen, aktualizacja przyniesie obie.

## Udział w projekcie

Coś jest niejasne, za małe albo w złym miejscu? [Daj nam znać](https://github.com/bextun/FreeCAD-Eksen/issues); przyda się zrzut ekranu. Jak uruchomić program z kodu źródłowego i jak działają testy, opisano w [CONTRIBUTING.md](../CONTRIBUTING.md).

Pytania, opinie i zdjęcia Twoich projektów są mile widziane w [dyskusjach](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licencja

MIT z [Commons Clause](https://commonsclause.com/): każdy może bezpłatnie używać, czytać, zmieniać i przekazywać program dalej, ale samego Eksen nie wolno sprzedawać. Zobacz [LICENSE](../LICENSE) i [NOTICE.md](../NOTICE.md).

FreeCAD Eksen to niezależny projekt. Nie został stworzony, zatwierdzony ani wsparty przez projekt FreeCAD ani FreeCAD Project Association. FreeCAD jest znakiem towarowym FreeCAD Project Association. Pozostałe nazwy produktów należą do ich właścicieli.
