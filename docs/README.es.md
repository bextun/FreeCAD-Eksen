<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, una interfaz moderna para FreeCAD: FreeCAD original detrás y el mismo paso con Eksen delante" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: una interfaz moderna para FreeCAD

**Una interfaz clara y moderna para FreeCAD en Windows, macOS y Linux. Herramientas con nombre, línea de tiempo, menú circular y temas claro y oscuro.**

<a href="#instalación"><img src="../site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#instalación"><img src="../site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#instalación"><img src="../site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/es/#support)

[**Web y demostración en directo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalación](#instalación) · [Qué cambia](#qué-cambia) · [Preguntas](#preguntas) · [Apoyar](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;**Español** &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD sirve para casi todo. Eksen facilita encontrar las herramientas. Es un complemento que añade una interfaz nueva a [FreeCAD](https://www.freecad.org/) 26.3: el motor, el formato de archivo y todos los comandos siguen siendo los de FreeCAD, y un clic te devuelve al FreeCAD normal.

## Instalación

<table>
<tr><th width="50%" align="left">Tengo FreeCAD 26.3</th><th width="50%" align="left">Aún no tengo FreeCAD</th></tr>
<tr><td valign="top">

**Instala el complemento.** Los mismos tres pasos en Windows, macOS y Linux:

1. *Editar, Preferencias, Addon Manager* (macOS: *FreeCAD, Preferencias*): pulsa el **+** verde de *Custom repositories*, pega esta dirección y pulsa Aceptar dos veces.

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *Herramientas, Addon Manager*: busca **Eksen**, ábrelo y pulsa *Install*.
3. Cierra el Addon Manager y elige *Restart Now*.

**Volver al FreeCAD normal:** haz clic en ≡, arriba a la izquierda, y elige *Volver al FreeCAD normal*. Para quitar Eksen, pulsa *Uninstall* en el Addon Manager y vuelve a iniciar FreeCAD. Tus ajustes quedarán como estaban.

</td><td valign="top">

**Usa el instalador.** Descarga FreeCAD 26.3 desde su propia página (unos 600 MB) y lo deja todo listo.

**Windows** 10, 11: [descarga el instalador](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), ábrelo y pulsa Install. Aún no está firmado, así que Windows quizá te pida confirmarlo primero: *More info*, *Run anyway*.

**macOS** 11 o posterior, en el terminal:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64 y ARM64, en el terminal:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

No hace falta una cuenta ni una contraseña de administrador. Para quitarlo, abre *Configuración, Aplicaciones* en Windows o añade `bash -s -- remove` al final del mismo comando.

</td></tr>
</table>

## Lo que puedes dar por seguro

<table>
<tr><td><b>FreeCAD sigue siendo FreeCAD</b></td><td>Debajo funciona la versión oficial 26.3, sin cambios. Tus diseños son archivos <code>.FCStd</code> normales que también se abren en el FreeCAD de siempre.</td></tr>
<tr><td><b>Al día con FreeCAD</b></td><td>Eksen se actualiza con regularidad. Cuando sale una nueva versión de FreeCAD, primero se prueba con Eksen en cada sistema; después llega la actualización.</td></tr>
<tr><td><b>Tus ajustes siguen siendo tuyos</b></td><td>El complemento aparta tus ajustes de FreeCAD mientras está abierto y los restaura al cerrarlo. El instalador tiene su propia carpeta y no los toca.</td></tr>
<tr><td><b>Se comprueban todas las descargas</b></td><td>El instalador descarga FreeCAD desde su propia página de versiones y compara el archivo con su suma SHA-256 antes de usarlo.</td></tr>
<tr><td><b>Se prueba antes de publicarlo</b></td><td>Una versión solo se publica cuando las pruebas automáticas con el programa real han dado resultado en Windows, macOS y Linux.</td></tr>
<tr><td><b>No se envían datos sobre ti</b></td><td>Sin cuenta ni estadísticas. Una vez al día, Eksen consulta a GitHub el número de la versión más reciente; puedes desactivar esa comprobación.</td></tr>
<tr><td><b>Fácil de desinstalar</b></td><td>Un clic abre el FreeCAD normal y Eksen se desinstala en un solo paso. Tus diseños se quedan donde los guardaste.</td></tr>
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
- **Todos los entornos de trabajo.** BIM, FEM, Draft y los complementos que hayas instalado se abren en una pestaña junto a los demás, con todas sus herramientas.
- **Dibujos** con un clic, ensamblajes, trayectorias de herramienta y superficies.
- **Temas claro y oscuro** y 11 idiomas.

| Croquis | Comprobar antes de imprimir |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Dibujo de un croquis en FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Comprobación de una pieza para impresión 3D en FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Si vienes de otro programa

Elígelo al iniciar por primera vez o más adelante en ajustes. El ratón, la rueda y los atajos se adaptan a la vez a **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio y PrusaSlicer**, o a los de FreeCAD. Puedes cambiar cualquier tecla. También puedes configurar el ratón a tu gusto: haz un gesto, con un botón lateral o una tecla pulsados si quieres, y elige qué hace.

## Preguntas

**¿Es una bifurcación?** No. Por debajo funciona el FreeCAD 26.3 oficial, y tus diseños son archivos `.FCStd` normales.

**¿Cambia mi FreeCAD?** Solo cambia su aspecto mientras Eksen está abierto. Los cambios en los ajustes se revierten al cerrar FreeCAD, incluso si se ha eliminado el complemento o FreeCAD se ha bloqueado entretanto. Las pruebas lo comprueban ajuste por ajuste en Windows, macOS y Linux.

**¿Por qué no aparece en la lista del Addon Manager?** Esa lista solo admite complementos que dejan intacta la interfaz propia de FreeCAD, y Eksen es una interfaz. Se instala igual con su dirección.

**¿Cuesta algo?** No, tampoco para trabajar. Tus diseños son tuyos y también puedes venderlos.

**¿Es una alternativa gratuita a Fusion 360 o SolidWorks?** Para diseñar piezas, ensamblajes, dibujos y trayectorias de herramienta en tu propio ordenador, puede serlo. No hay suscripción ni nube; los diseños de otros programas se abren como archivos STEP.

**¿Hace que FreeCAD vaya más lento?** Tarda alrededor de un cuarto de segundo más en arrancar. Girar un modelo sigue siendo igual de fluido. La medición se hizo con una pieza en un ordenador Linux.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Apoya a Eksen

Eksen es gratis y seguirá siéndolo. Si te sirve, invitarme a un café o aportar un poco de cripto me ayuda a seguir. Es un regalo: no desbloquea nada ni te pierdes nada si no lo haces.

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Invítame a un café" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/es/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>Direcciones y códigos QR</summary>

Comprueba la red antes de enviar. Las monedas enviadas por otra red se pierden.

| Moneda | Red | Dirección | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/es/#bch) |

</details>

<!-- /support -->

## Participar

¿Hay algo que no se entiende, es demasiado pequeño o está mal colocado? [Cuéntanoslo](https://github.com/bextun/FreeCAD-Eksen/issues); una imagen ayuda. En [CONTRIBUTING.md](../CONTRIBUTING.md) se explica cómo ejecutarlo desde el código fuente y cómo funcionan las pruebas.

En los [debates](https://github.com/bextun/FreeCAD-Eksen/discussions) son bienvenidas tus preguntas, opiniones y fotos de lo que has hecho.

## Licencia

MIT con la [Commons Clause](https://commonsclause.com/): todo el mundo puede usar, leer, modificar y compartir el programa gratis, pero no se puede vender Eksen. Consulta [LICENSE](../LICENSE) y [NOTICE.md](../NOTICE.md).

FreeCAD Eksen es un proyecto independiente. No está creado, respaldado ni mantenido por el proyecto FreeCAD ni por la FreeCAD Project Association. FreeCAD es una marca registrada de la FreeCAD Project Association. Los demás nombres de productos pertenecen a sus propietarios.
