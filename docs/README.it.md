<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, un’interfaccia moderna per FreeCAD: FreeCAD originale sullo sfondo, lo stesso passaggio con Eksen in primo piano" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: un’interfaccia moderna per FreeCAD

**Un’interfaccia chiara e moderna per FreeCAD su Windows, macOS e Linux. Strumenti con un nome, sequenza temporale, menu circolare, temi chiaro e scuro.**

<a href="#installazione"><img src="../site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#installazione"><img src="../site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#installazione"><img src="../site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/it/#support)

[**Sito e demo dal vivo**](https://bextun.github.io/FreeCAD-Eksen/) · [Installazione](#installazione) · [Cosa cambia](#cosa-cambia) · [Domande](#domande) · [Sostieni](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;**Italiano** &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

Con FreeCAD puoi fare quasi tutto. Eksen ti aiuta a trovare gli strumenti. È un componente aggiuntivo che aggiunge una nuova interfaccia a [FreeCAD](https://www.freecad.org/) 26.3: motore, formato dei file e tutti i comandi restano quelli di FreeCAD, e con un clic torni al FreeCAD normale.

## Installazione

<table>
<tr><th width="50%" align="left">Ho FreeCAD 26.3</th><th width="50%" align="left">Non ho ancora FreeCAD</th></tr>
<tr><td valign="top">

**Installa il componente aggiuntivo.** Gli stessi tre passaggi su Windows, macOS e Linux:

1. *Modifica, Preferenze, Addon Manager* (macOS: *FreeCAD, Preferenze*): premi il **+** verde sotto *Custom repositories*, incolla questo indirizzo e premi OK due volte.

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *Strumenti, Addon Manager*: cerca **Eksen**, aprilo e premi *Install*.
3. Chiudi l’Addon Manager e scegli *Restart Now*.

**Torna al FreeCAD normale:** fai clic su ≡ in alto a sinistra e scegli *Torna al FreeCAD normale*. Per rimuovere Eksen, scegli *Uninstall* nell’Addon Manager e riavvia FreeCAD. Le tue impostazioni torneranno com’erano.

</td><td valign="top">

**Usa il programma di installazione.** Scarica FreeCAD 26.3 dalla sua pagina (circa 600 MB) e configura tutto.

**Windows** 10, 11: [scarica il programma di installazione](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), aprilo e premi Installa. Non è ancora firmato, quindi Windows potrebbe mostrare prima *Ulteriori informazioni* ed *Esegui comunque*.

**macOS** 11 o successivo, nel terminale:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64 e ARM64, nel terminale:

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

Non servono un account o la password di amministratore. Per rimuoverlo, apri *Impostazioni, App* su Windows oppure aggiungi `bash -s -- remove` alla fine della stessa riga.

</td></tr>
</table>

## Su cosa puoi contare

<table>
<tr><td><b>FreeCAD resta FreeCAD</b></td><td>Sotto funziona, senza modifiche, la versione ufficiale 26.3. I tuoi progetti sono normali file <code>.FCStd</code>, che si aprono anche nel FreeCAD standard.</td></tr>
<tr><td><b>Al passo con FreeCAD</b></td><td>Eksen viene aggiornato regolarmente. Quando esce una nuova versione di FreeCAD, viene prima testata con Eksen su ogni sistema; poi arriva l’aggiornamento.</td></tr>
<tr><td><b>Le tue impostazioni restano tue</b></td><td>Il componente aggiuntivo mette da parte le impostazioni di FreeCAD mentre è in esecuzione e le ripristina alla chiusura. Il programma di installazione ha una cartella propria e non le tocca mai.</td></tr>
<tr><td><b>Ogni scaricamento viene verificato</b></td><td>Il programma di installazione scarica FreeCAD dalla sua pagina delle versioni e confronta il file con la somma SHA-256 prima di usarlo.</td></tr>
<tr><td><b>Testato prima della pubblicazione</b></td><td>Una versione viene pubblicata solo dopo che i test automatici sono riusciti con il programma reale su Windows, macOS e Linux.</td></tr>
<tr><td><b>Nessun dato che ti riguarda viene inviato</b></td><td>Nessun account, nessuna statistica. Una volta al giorno, Eksen chiede a GitHub il numero dell’ultima versione; puoi disattivare questa verifica.</td></tr>
<tr><td><b>Facile da disinstallare</b></td><td>Con un clic si apre il FreeCAD normale e Eksen si disinstalla in un solo passaggio. I tuoi progetti restano dove li hai salvati.</td></tr>
<tr><td><b>Tutto è consultabile</b></td><td>Qui trovi tutto il codice sorgente e ogni sua modifica.</td></tr>
</table>

## Cosa cambia

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Strumento Estrudi in FreeCAD Eksen: l’altezza è accanto al modello, la sequenza temporale sotto" src="../site/img/extrude-dark-1600.webp"></picture>

- **Una barra con strumenti identificati.** Il blu aggiunge materiale, il rosso lo rimuove, il giallo cambia la forma e il verde aiuta a costruire.
- **La misura è accanto al pezzo.** Scrivila o trascina la freccia. Funzionano anche espressioni come `2*12+3`.
- **Un menu circolare** attorno al puntatore con gli otto strumenti adatti alla selezione. Gli altri comandi sono nell’elenco accanto.
- **Una sequenza temporale.** Torna a un passaggio, modificalo o spostalo.
- **Cerca con S.** Scrivi `rac 3` per applicare un raccordo da 3 mm allo spigolo selezionato.
- **Schede compatte** al posto di pannelli lunghi. Le altre opzioni di FreeCAD sono a un clic.
- **Stampa 3D.** Il piano della stampante, il controllo di pareti sottili e sporgenze e l’apertura diretta in OrcaSlicer, Bambu Studio, PrusaSlicer o Cura.
- **Tutti gli ambienti di lavoro.** BIM, FEM, Draft e i componenti aggiuntivi che hai installato si aprono in una scheda accanto agli altri, con tutti i loro strumenti.
- **Disegni** con un clic, assiemi, percorsi utensile e superfici.
- **Temi chiaro e scuro** e 11 lingue.

| Schizzo | Controllo prima della stampa |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Schizzo in FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Controllo di un pezzo per la stampa 3D in FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Se usi un altro programma

Sceglilo al primo avvio o più avanti nelle impostazioni. Mouse, rotella e scorciatoie seguono insieme lo stile di **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio e PrusaSlicer**, oppure quello di FreeCAD. Puoi modificare ogni tasto. Puoi anche configurare il mouse come preferisci: esegui un gesto, tenendo premuto un pulsante laterale o un tasto se vuoi, e scegli cosa deve fare.

## Domande

**È un fork?** No. Sotto gira il FreeCAD 26.3 ufficiale e i tuoi progetti sono normali file `.FCStd`.

**Modifica il mio FreeCAD?** Solo l’aspetto mentre Eksen è aperto. Le modifiche alle impostazioni vengono annullate quando chiudi FreeCAD, anche se nel frattempo il componente aggiuntivo è stato rimosso o FreeCAD è andato in crash. I test verificano ogni impostazione, una per una, su Windows, macOS e Linux.

**Perché non è nell’elenco dell’Addon Manager?** L’elenco include solo componenti aggiuntivi che lasciano invariata l’interfaccia di FreeCAD, mentre Eksen è un’interfaccia. Con il suo indirizzo si installa allo stesso modo.

**Costa qualcosa?** No, neanche per lavoro. I progetti sono tuoi e puoi anche venderli.

**È un’alternativa gratuita a Fusion 360 o SolidWorks?** Per parti, assiemi, disegni tecnici e percorsi utensile sul tuo computer può esserlo. Non ci sono abbonamenti né cloud; i progetti di altri programmi si aprono come file STEP.

**FreeCAD diventa più lento?** Ci mette circa un quarto di secondo in più ad avviarsi. Ruotare un modello resta fluido come prima. Misurato con un pezzo su un computer Linux.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Sostieni Eksen

Eksen è gratis e resterà gratis. Se ti è utile, un caffè o un po’ di cripto mi aiuta a continuare. È un regalo: non sblocca nulla e non ti perdi niente se non lo fai.

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Offrimi un caffè" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/it/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>Indirizzi e codici QR</summary>

Controlla la rete prima di inviare. Le criptovalute inviate tramite un’altra rete andranno perse.

| Moneta | Rete | Indirizzo | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/it/#bch) |

</details>

<!-- /support -->

## Partecipa

C’è qualcosa di poco chiaro, troppo piccolo o nel posto sbagliato? [Faccelo sapere](https://github.com/bextun/FreeCAD-Eksen/issues); un’immagine aiuta. In [CONTRIBUTING.md](../CONTRIBUTING.md) trovi come avviarlo dai sorgenti e come funzionano i test.

Domande, opinioni e foto di ciò che hai creato sono benvenute nelle [discussioni](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licenza

MIT con la [Commons Clause](https://commonsclause.com/): tutti possono usare, leggere, modificare e condividere il programma gratuitamente, ma Eksen non può essere venduto. Vedi [LICENSE](../LICENSE) e [NOTICE.md](../NOTICE.md).

FreeCAD Eksen è un progetto indipendente. Non è creato, approvato o supportato dal progetto FreeCAD né dalla FreeCAD Project Association. FreeCAD è un marchio della FreeCAD Project Association. Gli altri nomi dei prodotti appartengono ai rispettivi proprietari.
