<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, una interfaz moderna para FreeCAD: FreeCAD original detrás y el mismo paso con Eksen delante" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: una interfaz moderna para FreeCAD

**Una interfaz clara y moderna para FreeCAD en Windows, macOS y Linux. Herramientas con nombre, línea de tiempo, menú circular y temas claro y oscuro.**

<a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="46"></a>
<a href="#instalación"><img src="../site/img/support/get-macos.svg" alt="macOS" height="46"></a>
<a href="#instalación"><img src="../site/img/support/get-linux.svg" alt="Linux" height="46"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

[**Web y demostración en directo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalación](#instalación) · [Qué cambia](#qué-cambia) · [Preguntas](#preguntas) · [Apoyar](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;**Español** &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD sirve para casi todo. Eksen facilita encontrar las herramientas. Es un complemento que añade una interfaz nueva a [FreeCAD](https://www.freecad.org/) 26.3: el motor, el formato de archivo y todos los comandos siguen siendo los de FreeCAD, y tu instalación habitual queda intacta.

## Instalación

El instalador descarga FreeCAD 26.3 desde su propia página (unos 600 MB) y lo deja listo junto al FreeCAD que quizá ya tengas.

| Sistema | Cómo |
| --- | --- |
| **Windows** 10, 11 | [Descarga el instalador](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), ábrelo y pulsa *Instalar*. Como aún no está firmado, Windows puede mostrar primero *Más información* y *Ejecutar de todas formas*. |
| **macOS** 11 o posterior | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

No hace falta una cuenta ni una contraseña de administrador. Para quitarlo, abre *Configuración, Aplicaciones* en Windows o añade `bash -s -- remove` al final del mismo comando.

## Lo que puedes dar por seguro

<table>
<tr><td><b>FreeCAD sigue siendo FreeCAD</b></td><td>Debajo funciona la versión oficial 26.3, sin cambios. Tus diseños son archivos <code>.FCStd</code> normales que también se abren en el FreeCAD de siempre.</td></tr>
<tr><td><b>Tu instalación de FreeCAD queda intacta</b></td><td>Eksen tiene su propia carpeta y sus propios ajustes.</td></tr>
<tr><td><b>Se comprueban todas las descargas</b></td><td>FreeCAD se descarga desde su página oficial de versiones. Antes de usarlo, el instalador compara el archivo con su suma de comprobación SHA-256.</td></tr>
<tr><td><b>Se prueba antes de publicarlo</b></td><td>Una versión solo se publica cuando las pruebas automáticas con el programa real han dado resultado en Windows, macOS y Linux.</td></tr>
<tr><td><b>No se envían datos sobre ti</b></td><td>Sin cuenta ni estadísticas. Una vez al día, Eksen consulta a GitHub el número de la versión más reciente; puedes desactivar esa comprobación.</td></tr>
<tr><td><b>Fácil de desinstalar</b></td><td>Se desinstala en un solo paso y tus diseños se quedan donde los guardaste.</td></tr>
<tr><td><b>Todo se puede consultar</b></td><td>Aquí está todo el código fuente, junto con cada uno de sus cambios.</td></tr>
</table>

## Qué cambia

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Herramienta Extruir en FreeCAD Eksen: la altura aparece junto al modelo y la línea de tiempo debajo" src="../site/img/extrude-dark-1600.webp"></picture>

- **Una cinta con herramientas identificadas.** El azul añade material, el rojo lo quita, el amarillo cambia la forma y el verde ayuda a construir.
- **La medida aparece junto a la pieza.** Escríbela o arrastra la flecha. También funcionan operaciones como `2*12+3`.
- **Un menú circular** alrededor del puntero con las ocho herramientas adecuadas para lo que hayas elegido. Los demás comandos están en la lista de al lado.
- **Una línea de tiempo.** Vuelve a cualquier paso, cámbialo o muévelo.
- **Busca con S.** Escribe `red 3` para aplicar un redondeo de 3 mm a la arista elegida.
- **Tarjetas pequeñas** en vez de paneles largos. Las demás opciones de FreeCAD están a un clic.
- **Impresión 3D.** La base de la impresora, una comprobación de paredes finas y voladizos, y acceso directo a OrcaSlicer, Bambu Studio, PrusaSlicer o Cura.
- **Dibujos técnicos** con un clic, ensamblajes, trayectorias de herramienta y superficies: están disponibles todos los bancos de trabajo.
- **Temas claro y oscuro** y 11 idiomas.

| Croquis | Comprobar antes de imprimir |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Dibujo de un croquis en FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Comprobación de una pieza para impresión 3D en FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Si vienes de otro programa

Elígelo al iniciar por primera vez o más adelante en ajustes. El ratón, la rueda y los atajos se adaptan a la vez a **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio y PrusaSlicer**, o a los de FreeCAD. Puedes cambiar cualquier tecla. También puedes configurar el ratón a tu gusto: haz un gesto, con un botón lateral o una tecla pulsados si quieres, y elige qué hace.

## Preguntas

**¿Es una bifurcación?** No. Por debajo funciona el FreeCAD 26.3 oficial, y tus diseños son archivos `.FCStd` normales.

**¿Cuesta algo?** No, tampoco para trabajar. Tus diseños son tuyos y también puedes venderlos.

**¿Es una alternativa gratuita a Fusion 360 o SolidWorks?** Para diseñar piezas, ensamblajes, dibujos y trayectorias de herramienta en tu propio ordenador, puede serlo. No hay suscripción ni nube; los diseños de otros programas se abren como archivos STEP.

**¿Hace que FreeCAD vaya más lento?** Tarda alrededor de una décima de segundo más en arrancar. Girar un modelo sigue siendo igual de fluido. La medición se hizo con una pieza en un ordenador Linux.

**¿Y cuando sale una versión nueva de FreeCAD?** Eksen se prueba con una sola versión de FreeCAD cada vez. Cuando la siguiente está lista para Eksen, la actualización incluye las dos.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Apoya a Eksen

Eksen es gratis y seguirá siéndolo. Si te sirve, invitarme a un café o aportar un poco de cripto me ayuda a seguir. Es un regalo: no desbloquea nada ni te pierdes nada si no lo haces.

<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Invítame a un café" height="52"></a>

<a href="https://bextun.github.io/FreeCAD-Eksen/es/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="40"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="40"></a>

<details><summary><b>Direcciones y códigos QR</b></summary>

Comprueba la red antes de enviar. Las monedas enviadas por otra red se pierden.

<table>
<tr><td align="center"><img src="../site/img/support/coin-btc.svg" alt="" width="32"></td><td><b>Bitcoin (BTC)</b><br>Red: Bitcoin

```
bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj
```

</td><td><img src="../site/img/support/qr-btc.svg" alt="Código QR de la dirección" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-eth.svg" alt="" width="32"></td><td><b>Ethereum (ETH, BNB)</b><br>Red: Ethereum · BNB Smart Chain · EVM

```
0xf72959aFF3a745D304a7F899A9792dc97226832D
```

</td><td><img src="../site/img/support/qr-eth.svg" alt="Código QR de la dirección" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-sol.svg" alt="" width="32"></td><td><b>Solana (SOL)</b><br>Red: Solana

```
4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4
```

</td><td><img src="../site/img/support/qr-sol.svg" alt="Código QR de la dirección" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-trx.svg" alt="" width="32"></td><td><b>TRON (TRX)</b><br>Red: TRON

```
TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw
```

</td><td><img src="../site/img/support/qr-trx.svg" alt="Código QR de la dirección" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ton.svg" alt="" width="32"></td><td><b>TON</b><br>Red: TON

```
UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF
```

</td><td><img src="../site/img/support/qr-ton.svg" alt="Código QR de la dirección" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ltc.svg" alt="" width="32"></td><td><b>Litecoin (LTC)</b><br>Red: Litecoin

```
ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d
```

</td><td><img src="../site/img/support/qr-ltc.svg" alt="Código QR de la dirección" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-doge.svg" alt="" width="32"></td><td><b>Dogecoin (DOGE)</b><br>Red: Dogecoin

```
DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi
```

</td><td><img src="../site/img/support/qr-doge.svg" alt="Código QR de la dirección" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-bch.svg" alt="" width="32"></td><td><b>Bitcoin Cash (BCH)</b><br>Red: Bitcoin Cash

```
bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x
```

</td><td><img src="../site/img/support/qr-bch.svg" alt="Código QR de la dirección" width="120"></td></tr>
</table>
</details>

<!-- /support -->

## Participar

¿Hay algo que no se entiende, es demasiado pequeño o está mal colocado? [Cuéntanoslo](https://github.com/bextun/FreeCAD-Eksen/issues); una imagen ayuda. En [CONTRIBUTING.md](../CONTRIBUTING.md) se explica cómo ejecutarlo desde el código fuente y cómo funcionan las pruebas.

En los [debates](https://github.com/bextun/FreeCAD-Eksen/discussions) son bienvenidas tus preguntas, opiniones y fotos de lo que has hecho.

## Licencia

MIT con la [Commons Clause](https://commonsclause.com/): todo el mundo puede usar, leer, modificar y compartir el programa gratis, pero no se puede vender Eksen. Consulta [LICENSE](../LICENSE) y [NOTICE.md](../NOTICE.md).

FreeCAD Eksen es un proyecto independiente. No está creado, respaldado ni mantenido por el proyecto FreeCAD ni por la FreeCAD Project Association. FreeCAD es una marca registrada de la FreeCAD Project Association. Los demás nombres de productos pertenecen a sus propietarios.
