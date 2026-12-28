<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, une interface moderne pour FreeCAD : FreeCAD d’origine à l’arrière, la même étape avec Eksen au premier plan" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen : une interface moderne pour FreeCAD

**Une interface claire et moderne pour FreeCAD sous Windows, macOS et Linux. Des outils nommés, une chronologie, un menu circulaire, en thème clair ou sombre.**

<a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="46"></a>
<a href="#installation"><img src="../site/img/support/get-macos.svg" alt="macOS" height="46"></a>
<a href="#installation"><img src="../site/img/support/get-linux.svg" alt="Linux" height="46"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

[**Site et démo en direct**](https://bextun.github.io/FreeCAD-Eksen/) · [Installation](#installation) · [Ce qui change](#ce-qui-change) · [Questions](#questions) · [Soutenir](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;**Français** &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD peut presque tout faire. Eksen vous aide à trouver les bons outils. Ce module complémentaire ajoute une nouvelle interface devant [FreeCAD](https://www.freecad.org/) 26.3 : le moteur, le format de fichier et toutes les commandes restent ceux de FreeCAD, et votre installation habituelle n’est pas modifiée.

## Installation

L’installateur télécharge FreeCAD 26.3 depuis son propre site (environ 600 Mo) et installe le tout à côté de la version de FreeCAD déjà présente, le cas échéant.

| Système | Marche à suivre |
| --- | --- |
| **Windows** 10, 11 | [Téléchargez l’installateur](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), ouvrez-le et cliquez sur *Installer*. Comme il n’est pas encore signé, Windows peut d’abord afficher *Informations complémentaires* et *Exécuter quand même*. |
| **macOS** 11 ou ultérieur | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

Pas de compte ni de mot de passe administrateur. Pour le supprimer, ouvrez *Paramètres, Applications* sous Windows ou ajoutez `bash -s -- remove` à la fin de la même commande.

## Ce sur quoi vous pouvez compter

<table>
<tr><td><b>FreeCAD reste FreeCAD</b></td><td>La version officielle 26.3 fonctionne en dessous, sans modification. Vos modèles sont de simples fichiers <code>.FCStd</code>, qui s’ouvrent aussi dans FreeCAD standard.</td></tr>
<tr><td><b>Votre installation de FreeCAD reste intacte</b></td><td>Eksen a son propre dossier et ses propres réglages.</td></tr>
<tr><td><b>Chaque téléchargement est vérifié</b></td><td>FreeCAD est téléchargé depuis sa page officielle des versions. Avant de l’utiliser, l’installateur compare le fichier à sa somme de contrôle SHA-256.</td></tr>
<tr><td><b>Testé avant publication</b></td><td>Une version n’est publiée qu’une fois les tests automatiques passés avec le vrai programme sous Windows, macOS et Linux.</td></tr>
<tr><td><b>Aucune donnée vous concernant n’est envoyée</b></td><td>Pas de compte, pas de statistiques. Une fois par jour, Eksen demande à GitHub le numéro de la dernière version ; vous pouvez désactiver cette vérification.</td></tr>
<tr><td><b>Facile à désinstaller</b></td><td>La désinstallation se fait en une étape, et vos modèles restent à l’endroit où vous les avez enregistrés.</td></tr>
<tr><td><b>Tout peut être lu</b></td><td>Le code source complet est ici, avec chaque modification.</td></tr>
</table>

## Ce qui change

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Outil Extruder dans FreeCAD Eksen : la hauteur s’affiche à côté du modèle, la chronologie en dessous" src="../site/img/extrude-dark-1600.webp"></picture>

- **Un ruban avec des outils nommés.** Le bleu ajoute de la matière, le rouge en retire, le jaune change la forme et le vert aide à construire.
- **La cote s’affiche près de la pièce.** Saisissez-la ou faites glisser la flèche. Les calculs comme `2*12+3` fonctionnent aussi.
- **Un menu circulaire** autour du pointeur avec les huit outils adaptés à votre sélection. Les autres commandes se trouvent dans la liste à côté.
- **Une chronologie.** Revenez à n’importe quelle étape, modifiez-la ou déplacez-la.
- **Recherchez avec S.** Saisissez `con 3` pour appliquer un congé de 3 mm à l’arête choisie.
- **De petites cartes** à la place de longs panneaux. Les autres options de FreeCAD restent accessibles en un clic.
- **Impression 3D.** Le plateau de l’imprimante, le contrôle des parois fines et des porte-à-faux, puis l’ouverture directe dans OrcaSlicer, Bambu Studio, PrusaSlicer ou Cura.
- **Dessins techniques** en un clic, assemblages, parcours d’outil et surfaces : tous les ateliers sont là.
- **Thèmes sombre et clair**, et 11 langues.

| Esquisse | Vérifier avant d’imprimer |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Esquisse dans FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Vérification d’une pièce pour l’impression 3D dans FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Vous venez d’un autre logiciel

Choisissez-le au premier démarrage ou plus tard dans les réglages. La souris, la molette et les raccourcis adoptent ensemble les habitudes de **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio et PrusaSlicer**, ou celles de FreeCAD. Vous pouvez modifier chaque touche. Vous pouvez aussi configurer la souris comme vous le souhaitez : effectuez un geste, en maintenant une touche ou un bouton latéral enfoncé si vous le souhaitez, puis choisissez l’action correspondante.

## Questions

**Est-ce un fork ?** Non. C’est le FreeCAD 26.3 officiel qui tourne en dessous, et vos modèles restent de simples fichiers `.FCStd`.

**Est-ce payant ?** Non, y compris au travail. Vos modèles vous appartiennent, vous pouvez aussi les vendre.

**Est-ce une alternative gratuite à Fusion 360 ou SolidWorks ?** Pour créer des pièces, des assemblages, des dessins techniques et des parcours d’outil sur votre ordinateur, cela peut convenir. Il n’y a ni abonnement ni cloud ; les modèles d’autres logiciels s’importent au format STEP.

**Est-ce que FreeCAD devient plus lent ?** Le démarrage prend environ un dixième de seconde de plus. La rotation d’un modèle reste aussi fluide qu’avant. Mesure faite avec une pièce sur un ordinateur Linux.

**Que se passe-t-il à la sortie d’une nouvelle version de FreeCAD ?** Eksen est testé avec une seule version de FreeCAD à la fois. Quand la suivante est prête pour Eksen, la mise à jour installe les deux.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Soutenir Eksen

Eksen est gratuit et le restera. S’il vous aide, un café ou un peu de crypto m’aide à continuer. C’est un cadeau : rien ne se débloque en échange, et vous ne manquez de rien sans lui.

<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Offrez-moi un café" height="52"></a>

<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="40"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="40"></a>

<details><summary><b>Adresses et codes QR</b></summary>

Vérifiez le réseau avant d’envoyer. Les cryptomonnaies envoyées via un autre réseau sont perdues.

<table>
<tr><td align="center"><img src="../site/img/support/coin-btc.svg" alt="" width="32"></td><td><b>Bitcoin (BTC)</b><br>Réseau: Bitcoin

```
bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj
```

</td><td><img src="../site/img/support/qr-btc.svg" alt="Code QR de l’adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-eth.svg" alt="" width="32"></td><td><b>Ethereum (ETH, BNB)</b><br>Réseau: Ethereum · BNB Smart Chain · EVM

```
0xf72959aFF3a745D304a7F899A9792dc97226832D
```

</td><td><img src="../site/img/support/qr-eth.svg" alt="Code QR de l’adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-sol.svg" alt="" width="32"></td><td><b>Solana (SOL)</b><br>Réseau: Solana

```
4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4
```

</td><td><img src="../site/img/support/qr-sol.svg" alt="Code QR de l’adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-trx.svg" alt="" width="32"></td><td><b>TRON (TRX)</b><br>Réseau: TRON

```
TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw
```

</td><td><img src="../site/img/support/qr-trx.svg" alt="Code QR de l’adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ton.svg" alt="" width="32"></td><td><b>TON</b><br>Réseau: TON

```
UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF
```

</td><td><img src="../site/img/support/qr-ton.svg" alt="Code QR de l’adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ltc.svg" alt="" width="32"></td><td><b>Litecoin (LTC)</b><br>Réseau: Litecoin

```
ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d
```

</td><td><img src="../site/img/support/qr-ltc.svg" alt="Code QR de l’adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-doge.svg" alt="" width="32"></td><td><b>Dogecoin (DOGE)</b><br>Réseau: Dogecoin

```
DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi
```

</td><td><img src="../site/img/support/qr-doge.svg" alt="Code QR de l’adresse" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-bch.svg" alt="" width="32"></td><td><b>Bitcoin Cash (BCH)</b><br>Réseau: Bitcoin Cash

```
bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x
```

</td><td><img src="../site/img/support/qr-bch.svg" alt="Code QR de l’adresse" width="120"></td></tr>
</table>
</details>

<!-- /support -->

## Participer

Quelque chose n’est pas clair, est trop petit ou mal placé ? [Dites-le-nous](https://github.com/bextun/FreeCAD-Eksen/issues), une capture d’écran aide. Pour lancer le programme depuis les sources et connaître le fonctionnement des tests, consultez [CONTRIBUTING.md](../CONTRIBUTING.md).

Vos questions, avis et photos de vos créations sont les bienvenus dans les [discussions](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licence

MIT avec la [Commons Clause](https://commonsclause.com/) : tout le monde peut utiliser, lire, modifier et transmettre le logiciel gratuitement, mais Eksen lui-même ne peut pas être vendu. Voir [LICENSE](../LICENSE) et [NOTICE.md](../NOTICE.md).

FreeCAD Eksen est un projet indépendant. Il n’est ni créé, ni approuvé ni soutenu par le projet FreeCAD ou la FreeCAD Project Association. FreeCAD est une marque de la FreeCAD Project Association. Les autres noms de produits appartiennent à leurs propriétaires.
