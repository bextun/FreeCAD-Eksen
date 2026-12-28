<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, современный интерфейс FreeCAD: сзади обычный FreeCAD, впереди тот же этап в Eksen" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: современный интерфейс FreeCAD

**Понятный современный интерфейс FreeCAD для Windows, macOS и Linux. Инструменты с названиями, временная шкала, кольцевое меню, светлая и тёмная темы.**

<a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="46"></a>
<a href="#установка"><img src="../site/img/support/get-macos.svg" alt="macOS" height="46"></a>
<a href="#установка"><img src="../site/img/support/get-linux.svg" alt="Linux" height="46"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

[**Сайт и демонстрация**](https://bextun.github.io/FreeCAD-Eksen/) · [Установка](#установка) · [Что меняется?](#что-меняется) · [Вопросы](#вопросы) · [Поддержать](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;**Русский** &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

В FreeCAD можно сделать почти всё. Eksen помогает быстро найти нужные инструменты. Это дополнение добавляет новый интерфейс поверх [FreeCAD](https://www.freecad.org/) 26.3: движок, формат файлов и все команды остаются от FreeCAD, а ваша обычная установка не меняется.

## Установка

Установщик загружает FreeCAD 26.3 с его собственного сайта (около 600 МБ) и настраивает всё рядом с уже установленным FreeCAD, если он у вас есть.

| Система | Как |
| --- | --- |
| **Windows** 10, 11 | [Скачайте установщик](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), откройте его и нажмите *Установить*. Установщик пока не подписан, поэтому Windows может сначала показать *Подробнее* и *Выполнить в любом случае*. |
| **macOS** 11 или новее | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

Учётная запись и пароль администратора не нужны. Чтобы удалить программу, откройте в Windows *Параметры, Приложения* или добавьте `bash -s -- remove` в конец той же команды.

## На что можно рассчитывать

<table>
<tr><td><b>FreeCAD остаётся FreeCAD</b></td><td>В основе работает неизменённая официальная версия FreeCAD 26.3. Ваши проекты — обычные файлы <code>.FCStd</code>, которые открываются и в обычном FreeCAD.</td></tr>
<tr><td><b>Ваша установка FreeCAD не меняется</b></td><td>У Eksen своя папка и свои настройки.</td></tr>
<tr><td><b>Каждая загрузка проверяется</b></td><td>FreeCAD загружается с официальной страницы выпусков FreeCAD. Перед использованием установщик сверяет файл с контрольной суммой SHA-256.</td></tr>
<tr><td><b>Проверка перед публикацией</b></td><td>Версию публикуют, только если автоматические тесты прошли на настоящей программе в Windows, macOS и Linux.</td></tr>
<tr><td><b>Ваши данные никуда не отправляются</b></td><td>Без учётной записи и сбора статистики. Раз в день Eksen запрашивает у GitHub номер последней версии; эту проверку можно отключить.</td></tr>
<tr><td><b>Легко удалить</b></td><td>Программу можно удалить за один шаг, а проекты останутся там, где вы их сохранили.</td></tr>
<tr><td><b>Всё доступно для чтения</b></td><td>Здесь есть весь исходный код и все его изменения.</td></tr>
</table>

## Что меняется?

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Выдавливание в FreeCAD Eksen: высота рядом с моделью, временная шкала внизу" src="../site/img/extrude-dark-1600.webp"></picture>

- **Лента с названиями инструментов.** Синие добавляют материал, красные удаляют, жёлтые меняют форму, зелёные помогают строить.
- **Размер показывается рядом с деталью.** Введите его или потяните за стрелку. Работают и выражения вроде `2*12+3`.
- **Кольцевое меню** вокруг указателя показывает восемь инструментов для выбранного объекта. Остальные команды находятся в списке рядом.
- **Временная шкала.** Вернитесь к любому этапу, измените его или переместите.
- **Поиск клавишей S.** Введите `скр 3`, чтобы применить к выбранному ребру инструмент «Скругление» радиусом 3 мм.
- **Небольшие карточки** вместо длинных панелей. До остальных параметров FreeCAD можно добраться одним щелчком.
- **3D-печать.** Стол принтера, проверка тонких стенок и свесов, а также быстрый запуск в OrcaSlicer, Bambu Studio, PrusaSlicer или Cura.
- **Чертежи** одним щелчком, сборки, траектории инструмента и поверхности: доступны все рабочие среды.
- **Светлая и тёмная темы** и 11 языков.

| Эскиз | Проверка перед печатью |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Создание эскиза в FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Проверка детали для 3D-печати в FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Если вы переходите с другой программы

Выберите её при первом запуске или позже в настройках. Мышь, колесо и сочетания клавиш вместе подстраиваются под **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio и PrusaSlicer** или под FreeCAD. Любую клавишу можно переназначить. Можно также настроить мышь под себя: выполните жест, при желании удерживая боковую кнопку или клавишу, и выберите, что он будет делать.

## Вопросы

**Это форк?** Нет. В основе работает официальный FreeCAD 26.3, а ваши проекты остаются обычными файлами `.FCStd`.

**Это платно?** Нет, в том числе для работы. Проекты принадлежат вам, и вы можете их продавать.

**Это бесплатная замена Fusion 360 или SolidWorks?** Для деталей, сборок, чертежей и траекторий инструмента на собственном компьютере — возможно. Подписки и облака нет; проекты из других программ открываются как файлы STEP.

**FreeCAD станет медленнее?** Запуск занимает примерно на одну десятую секунды больше. Модель вращается так же плавно, как раньше. Замер сделан на одном Linux-компьютере с одной деталью.

**Что будет при выходе новой версии FreeCAD?** Eksen тестируется с одной версией FreeCAD за раз. Когда следующая версия будет готова для Eksen, обновление установит обе.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Поддержать Eksen

Eksen бесплатный и останется бесплатным. Если он вам полезен, чашка кофе или немного криптовалюты помогут мне продолжать. Это подарок: за него не открываются новые функции, а без него вы ничего не теряете.

<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Угостить меня кофе" height="52"></a>

<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="40"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/ru/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="40"></a>

<details><summary><b>Адреса и QR-коды</b></summary>

Перед отправкой проверьте сеть. Криптовалюта, отправленная через другую сеть, будет потеряна.

<table>
<tr><td align="center"><img src="../site/img/support/coin-btc.svg" alt="" width="32"></td><td><b>Bitcoin (BTC)</b><br>Сеть: Bitcoin

```
bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj
```

</td><td><img src="../site/img/support/qr-btc.svg" alt="QR-код адреса" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-eth.svg" alt="" width="32"></td><td><b>Ethereum (ETH, BNB)</b><br>Сеть: Ethereum · BNB Smart Chain · EVM

```
0xf72959aFF3a745D304a7F899A9792dc97226832D
```

</td><td><img src="../site/img/support/qr-eth.svg" alt="QR-код адреса" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-sol.svg" alt="" width="32"></td><td><b>Solana (SOL)</b><br>Сеть: Solana

```
4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4
```

</td><td><img src="../site/img/support/qr-sol.svg" alt="QR-код адреса" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-trx.svg" alt="" width="32"></td><td><b>TRON (TRX)</b><br>Сеть: TRON

```
TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw
```

</td><td><img src="../site/img/support/qr-trx.svg" alt="QR-код адреса" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ton.svg" alt="" width="32"></td><td><b>TON</b><br>Сеть: TON

```
UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF
```

</td><td><img src="../site/img/support/qr-ton.svg" alt="QR-код адреса" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ltc.svg" alt="" width="32"></td><td><b>Litecoin (LTC)</b><br>Сеть: Litecoin

```
ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d
```

</td><td><img src="../site/img/support/qr-ltc.svg" alt="QR-код адреса" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-doge.svg" alt="" width="32"></td><td><b>Dogecoin (DOGE)</b><br>Сеть: Dogecoin

```
DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi
```

</td><td><img src="../site/img/support/qr-doge.svg" alt="QR-код адреса" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-bch.svg" alt="" width="32"></td><td><b>Bitcoin Cash (BCH)</b><br>Сеть: Bitcoin Cash

```
bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x
```

</td><td><img src="../site/img/support/qr-bch.svg" alt="QR-код адреса" width="120"></td></tr>
</table>
</details>

<!-- /support -->

## Участие в проекте

Что-то непонятно, слишком мелко или не на месте? [Напишите нам](https://github.com/bextun/FreeCAD-Eksen/issues), скриншот поможет. О запуске из исходного кода и работе тестов читайте в [CONTRIBUTING.md](../CONTRIBUTING.md).

Вопросы, мнения и фотографии ваших работ приветствуются в [обсуждениях](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Лицензия

MIT с [Commons Clause](https://commonsclause.com/): пользоваться программой, читать, изменять и передавать её можно бесплатно, но сам Eksen продавать нельзя. См. [LICENSE](../LICENSE) и [NOTICE.md](../NOTICE.md).

FreeCAD Eksen — независимый проект. Он не создан, не одобрен и не поддерживается проектом FreeCAD или FreeCAD Project Association. FreeCAD — товарный знак FreeCAD Project Association. Названия других продуктов принадлежат их владельцам.
