<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, un’interfaccia moderna per FreeCAD: FreeCAD originale sullo sfondo, lo stesso passaggio con Eksen in primo piano" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: un’interfaccia moderna per FreeCAD

**Un’interfaccia chiara e moderna per FreeCAD su Windows, macOS e Linux. Strumenti con un nome, sequenza temporale, menu circolare, temi chiaro e scuro.**

[**Sito e demo dal vivo**](https://bextun.github.io/FreeCAD-Eksen/) · [Installazione](#installazione) · [Cosa cambia](#cosa-cambia) · [Domande](#domande)

[English](../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · **Italiano** · [Polski](README.pl.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

</div>

Con FreeCAD puoi fare quasi tutto. Eksen ti aiuta a trovare gli strumenti. È un componente aggiuntivo che aggiunge una nuova interfaccia a [FreeCAD](https://www.freecad.org/) 26.3: motore, formato dei file e tutti i comandi restano quelli di FreeCAD, mentre la tua installazione abituale non viene modificata.

## Installazione

Il programma di installazione scarica FreeCAD 26.3 dalla sua pagina (circa 600 MB) e configura tutto accanto alla versione di FreeCAD che potresti già avere.

| Sistema | Come fare |
| --- | --- |
| **Windows** 10, 11 | [Scarica il programma di installazione](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), aprilo e premi *Installa*. Non è ancora firmato, quindi Windows potrebbe mostrare prima *Ulteriori informazioni* e *Esegui comunque*. |
| **macOS** 11 o successivo | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

Non servono un account o la password di amministratore. Per rimuoverlo, apri *Impostazioni, App* su Windows oppure aggiungi `bash -s -- remove` alla fine della stessa riga.

## Cosa cambia

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Strumento Estrudi in FreeCAD Eksen: l’altezza è accanto al modello, la sequenza temporale sotto" src="../site/img/extrude-dark-1600.webp"></picture>

- **Una barra con strumenti identificati.** Il blu aggiunge materiale, il rosso lo rimuove, il giallo cambia la forma e il verde aiuta a costruire.
- **La misura è accanto al pezzo.** Scrivila o trascina la freccia. Funzionano anche espressioni come `2*12+3`.
- **Un menu circolare** attorno al puntatore con gli otto strumenti adatti alla selezione. Gli altri comandi sono nell’elenco accanto.
- **Una sequenza temporale.** Torna a un passaggio, modificalo o spostalo.
- **Cerca con S.** Scrivi `rac 3` per applicare un raccordo da 3 mm allo spigolo selezionato.
- **Schede compatte** al posto di pannelli lunghi. Le altre opzioni di FreeCAD sono a un clic.
- **Stampa 3D.** Il piano della stampante, il controllo di pareti sottili e sporgenze e l’apertura diretta in OrcaSlicer, Bambu Studio, PrusaSlicer o Cura.
- **Disegni tecnici** con un clic, assiemi, percorsi utensile e superfici: tutti gli ambienti di lavoro sono disponibili.
- **Temi chiaro e scuro** e 11 lingue.

| Schizzo | Controllo prima della stampa |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Schizzo in FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Controllo di un pezzo per la stampa 3D in FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Se usi un altro programma

Sceglilo al primo avvio o più avanti nelle impostazioni. Mouse, rotella e scorciatoie seguono insieme lo stile di **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio e PrusaSlicer**, oppure quello di FreeCAD. Puoi modificare ogni tasto. Puoi anche configurare il mouse come preferisci: esegui un gesto, tenendo premuto un pulsante laterale o un tasto se vuoi, e scegli cosa deve fare.

## Domande

**È un fork?** No. Sotto gira il FreeCAD 26.3 ufficiale e i tuoi progetti sono normali file `.FCStd`.

**Costa qualcosa?** No, neanche per lavoro. I progetti sono tuoi e puoi anche venderli.

**È un’alternativa gratuita a Fusion 360 o SolidWorks?** Per parti, assiemi, disegni tecnici e percorsi utensile sul tuo computer può esserlo. Non ci sono abbonamenti né cloud; i progetti di altri programmi si aprono come file STEP.

**Rende FreeCAD più lento?** Si avvia con circa un decimo di secondo di ritardo. La rotazione del modello è fluida come prima. La misura è stata fatta con un pezzo su un computer Linux.

**Quali dati invia?** Una volta al giorno chiede a GitHub il numero dell’ultima versione. Puoi disattivare la verifica. Dal computer non esce altro.

**E quando esce una nuova versione di FreeCAD?** Eksen viene testato con una sola versione di FreeCAD alla volta. Quando la successiva è pronta per Eksen, l’aggiornamento le porta entrambe.

## Partecipa

C’è qualcosa di poco chiaro, troppo piccolo o nel posto sbagliato? [Faccelo sapere](https://github.com/bextun/FreeCAD-Eksen/issues); un’immagine aiuta. In [CONTRIBUTING.md](../CONTRIBUTING.md) trovi come avviarlo dai sorgenti e come funzionano i test.

Domande, opinioni e foto di ciò che hai creato sono benvenute nelle [discussioni](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licenza

MIT con la [Commons Clause](https://commonsclause.com/): tutti possono usare, leggere, modificare e condividere il programma gratuitamente, ma Eksen non può essere venduto. Vedi [LICENSE](../LICENSE) e [NOTICE.md](../NOTICE.md).

FreeCAD Eksen è un progetto indipendente. Non è creato, approvato o supportato dal progetto FreeCAD né dalla FreeCAD Project Association. FreeCAD è un marchio della FreeCAD Project Association. Gli altri nomi dei prodotti appartengono ai rispettivi proprietari.
