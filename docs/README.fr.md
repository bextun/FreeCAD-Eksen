<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, une interface moderne pour FreeCAD : FreeCAD d’origine à l’arrière, la même étape avec Eksen au premier plan" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen : une interface moderne pour FreeCAD

**Une interface claire et moderne pour FreeCAD sous Windows, macOS et Linux. Des outils nommés, une chronologie, un menu circulaire, en thème clair ou sombre.**

<a href="#installation"><img src="../site/img/support/get-addon.svg" alt="Add-on" height="56"></a> <a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="56"></a> <a href="#installation"><img src="../site/img/support/get-mac.svg" alt="macOS" height="56"></a> <a href="#installation"><img src="../site/img/support/get-linux.svg" alt="Linux" height="56"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)
[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%99%A5-ea4aaa?logo=buymeacoffee&logoColor=white)](https://bextun.github.io/FreeCAD-Eksen/fr/#support)

[**Site et démo en direct**](https://bextun.github.io/FreeCAD-Eksen/) · [Installation](#installation) · [Ce qui change](#ce-qui-change) · [Questions](#questions) · [Soutenir](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;**Français** &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;[Português](README.pt-BR.md)<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

</div>

FreeCAD peut presque tout faire. Eksen vous aide à trouver les bons outils. Cette extension ajoute une nouvelle interface devant [FreeCAD](https://www.freecad.org/) 26.3 : le moteur, le format de fichier et toutes les commandes restent ceux de FreeCAD, et un clic vous ramène au FreeCAD normal.

## Installation

<table>
<tr><th width="50%" align="left">J’ai FreeCAD 26.3</th><th width="50%" align="left">Je n’ai pas encore FreeCAD</th></tr>
<tr><td valign="top">

**Installez l’extension.** Les trois mêmes étapes sous Windows, macOS et Linux :

1. *Édition, Préférences, Gestionnaire des extensions* (macOS : *FreeCAD, Préférences*) : cliquez sur le **+** vert sous *Dépôts personnalisés*, collez cette adresse et cliquez deux fois sur OK.

   ```
   https://github.com/bextun/FreeCAD-Eksen
   ```

2. *Outils, Gestionnaire des extensions* : recherchez **Eksen**, ouvrez-le et cliquez sur *Installer*.
3. Fermez le Gestionnaire des extensions et choisissez *Redémarrer maintenant*.

**Revenir au FreeCAD normal :** cliquez sur ≡ en haut à gauche, puis sur *Revenir au FreeCAD normal*. Pour supprimer Eksen, choisissez *Désinstaller* dans le Gestionnaire des extensions et redémarrez FreeCAD. Vos réglages personnels seront alors rétablis.

</td><td valign="top">

**Utilisez l’installateur.** Il télécharge FreeCAD 26.3 depuis sa propre page (environ 600 Mo) et installe le tout.

**Windows** 10, 11 : [téléchargez l’installateur](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), ouvrez-le et cliquez sur Installer. Il n’est pas encore signé ; Windows peut donc afficher d’abord *Informations complémentaires* et *Exécuter quand même*.

**macOS** 11 ou ultérieur, dans le terminal :

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh | bash
```

**Linux** x86-64 et ARM64, dans le terminal :

```
curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh | bash
```

Pas de compte ni de mot de passe administrateur. Pour le supprimer, ouvrez *Paramètres, Applications* sous Windows ou ajoutez `bash -s -- remove` à la fin de la même commande.

</td></tr>
</table>

## Ce sur quoi vous pouvez compter

<table>
<tr><td><b>FreeCAD reste FreeCAD</b></td><td>La version officielle 26.3 fonctionne en dessous, sans modification. Vos modèles sont de simples fichiers <code>.FCStd</code>, qui s’ouvrent aussi dans FreeCAD standard.</td></tr>
<tr><td><b>Suit le rythme de FreeCAD</b></td><td>Eksen est régulièrement mis à jour. À la sortie d’une nouvelle version de FreeCAD, elle est d’abord testée avec Eksen sur chaque système ; la mise à jour suit.</td></tr>
<tr><td><b>Vos réglages restent les vôtres</b></td><td>L’extension met de côté vos réglages FreeCAD pendant son fonctionnement et les restaure à la fermeture. L’installateur utilise son propre dossier et n’y touche jamais.</td></tr>
<tr><td><b>Chaque téléchargement est vérifié</b></td><td>L’installateur récupère FreeCAD sur sa propre page des versions et vérifie sa somme SHA-256 avant de l’utiliser.</td></tr>
<tr><td><b>Testé avant publication</b></td><td>Une version n’est publiée qu’une fois les tests automatiques passés avec le vrai programme sous Windows, macOS et Linux.</td></tr>
<tr><td><b>Aucune donnée vous concernant n’est envoyée</b></td><td>Pas de compte, pas de statistiques. Une fois par jour, Eksen demande à GitHub le numéro de la dernière version ; vous pouvez désactiver cette vérification.</td></tr>
<tr><td><b>Facile à désinstaller</b></td><td>Un clic ouvre le FreeCAD normal, et Eksen se désinstalle en une étape. Vos modèles restent là où vous les avez enregistrés.</td></tr>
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
- **Tous les ateliers.** BIM, FEM, Draft et les extensions que vous avez installées s’ouvrent dans un onglet à côté des autres, avec tous leurs outils.
- **Dessins** en un clic, assemblages, parcours d’outil et surfaces.
- **Thèmes sombre et clair**, et 11 langues.

| Esquisse | Vérifier avant d’imprimer |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Esquisse dans FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Vérification d’une pièce pour l’impression 3D dans FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Vous venez d’un autre logiciel

Choisissez-le au premier démarrage ou plus tard dans les réglages. La souris, la molette et les raccourcis adoptent ensemble les habitudes de **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio et PrusaSlicer**, ou celles de FreeCAD. Vous pouvez modifier chaque touche. Vous pouvez aussi configurer la souris comme vous le souhaitez : effectuez un geste, en maintenant une touche ou un bouton latéral enfoncé si vous le souhaitez, puis choisissez l’action correspondante.

## Questions

**Est-ce un fork ?** Non. C’est le FreeCAD 26.3 officiel qui tourne en dessous, et vos modèles restent de simples fichiers `.FCStd`.

**Est-ce que cela modifie mon FreeCAD ?** Seule son apparence change pendant qu’Eksen est ouvert. Les changements apportés à vos réglages sont annulés à la fermeture de FreeCAD, même si l’extension a été supprimée ou si FreeCAD a planté entre-temps. Les tests vérifient chaque réglage sous Windows, macOS et Linux.

**Pourquoi Eksen ne figure-t-il pas dans la liste du Gestionnaire des extensions ?** Cette liste n’accepte que les extensions qui laissent l’interface de FreeCAD telle quelle, alors qu’Eksen est lui-même une interface. Son adresse permet de l’installer tout aussi simplement.

**Est-ce payant ?** Non, y compris au travail. Vos modèles vous appartiennent, vous pouvez aussi les vendre.

**Est-ce une alternative gratuite à Fusion 360 ou SolidWorks ?** Pour créer des pièces, des assemblages, des dessins techniques et des parcours d’outil sur votre ordinateur, cela peut convenir. Il n’y a ni abonnement ni cloud ; les modèles d’autres logiciels s’importent au format STEP.

**Est-ce que FreeCAD devient plus lent ?** Le démarrage prend environ un quart de seconde de plus. La rotation d’un modèle reste aussi fluide qu’avant. Mesure faite avec une pièce sur un ordinateur Linux.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Soutenir Eksen

Eksen est gratuit et le restera. S’il vous aide, un café ou un peu de crypto m’aide à continuer. C’est un cadeau : rien ne se débloque en échange, et vous ne manquez de rien sans lui.

<table><tr><td align="center"><br>
<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Offrez-moi un café" height="52"></a><br><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="36"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="36"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/fr/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="36"></a>
<br><br></td></tr></table>

<details><summary>Adresses et codes QR</summary>

Vérifiez le réseau avant d’envoyer. Les cryptomonnaies envoyées via un autre réseau sont perdues.

| Monnaie | Réseau | Adresse | |
| --- | --- | --- | --- |
| Bitcoin (BTC) | Bitcoin | `bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#btc) |
| Ethereum (ETH, BNB) | Ethereum · BNB Smart Chain · EVM | `0xf72959aFF3a745D304a7F899A9792dc97226832D` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#eth) |
| Solana (SOL) | Solana | `4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#sol) |
| TRON (TRX) | TRON | `TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#trx) |
| TON | TON | `UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#ton) |
| Litecoin (LTC) | Litecoin | `ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#ltc) |
| Dogecoin (DOGE) | Dogecoin | `DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#doge) |
| Bitcoin Cash (BCH) | Bitcoin Cash | `bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x` | [QR](https://bextun.github.io/FreeCAD-Eksen/fr/#bch) |

</details>

<!-- /support -->

## Participer

Quelque chose n’est pas clair, est trop petit ou mal placé ? [Dites-le-nous](https://github.com/bextun/FreeCAD-Eksen/issues), une capture d’écran aide. Pour lancer le programme depuis les sources et connaître le fonctionnement des tests, consultez [CONTRIBUTING.md](../CONTRIBUTING.md).

Vos questions, avis et photos de vos créations sont les bienvenus dans les [discussions](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licence

MIT avec la [Commons Clause](https://commonsclause.com/) : tout le monde peut utiliser, lire, modifier et transmettre le logiciel gratuitement, mais Eksen lui-même ne peut pas être vendu. Voir [LICENSE](../LICENSE) et [NOTICE.md](../NOTICE.md).

FreeCAD Eksen est un projet indépendant. Il n’est ni créé, ni approuvé ni soutenu par le projet FreeCAD ou la FreeCAD Project Association. FreeCAD est une marque de la FreeCAD Project Association. Les autres noms de produits appartiennent à leurs propriétaires.
