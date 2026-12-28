<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, una interfaz moderna para FreeCAD: FreeCAD original detrás y el mismo paso con Eksen delante" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: una interfaz moderna para FreeCAD

**Una interfaz clara y moderna para FreeCAD en Windows, macOS y Linux. Herramientas con nombre, línea de tiempo, menú circular y temas claro y oscuro.**

[**Web y demostración en directo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalación](#instalación) · [Qué cambia](#qué-cambia) · [Preguntas](#preguntas)

[English](../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Español** · [Português](README.pt-BR.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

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

**¿Qué datos envía?** Una vez al día consulta a GitHub el número de la versión más reciente. Puedes desactivar esa consulta. No sale nada más del ordenador.

**¿Y cuando sale una versión nueva de FreeCAD?** Eksen se prueba con una sola versión de FreeCAD cada vez. Cuando la siguiente está lista para Eksen, la actualización incluye las dos.

## Participar

¿Hay algo que no se entiende, es demasiado pequeño o está mal colocado? [Cuéntanoslo](https://github.com/bextun/FreeCAD-Eksen/issues); una imagen ayuda. En [CONTRIBUTING.md](../CONTRIBUTING.md) se explica cómo ejecutarlo desde el código fuente y cómo funcionan las pruebas.

En los [debates](https://github.com/bextun/FreeCAD-Eksen/discussions) son bienvenidas tus preguntas, opiniones y fotos de lo que has hecho.

## Licencia

MIT con la [Commons Clause](https://commonsclause.com/): todo el mundo puede usar, leer, modificar y compartir el programa gratis, pero no se puede vender Eksen. Consulta [LICENSE](../LICENSE) y [NOTICE.md](../NOTICE.md).

FreeCAD Eksen es un proyecto independiente. No está creado, respaldado ni mantenido por el proyecto FreeCAD ni por la FreeCAD Project Association. FreeCAD es una marca registrada de la FreeCAD Project Association. Los demás nombres de productos pertenecen a sus propietarios.
