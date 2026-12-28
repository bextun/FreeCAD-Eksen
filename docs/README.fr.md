<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, une interface moderne pour FreeCAD : FreeCAD d’origine à l’arrière, la même étape avec Eksen au premier plan" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen : une interface moderne pour FreeCAD

**Une interface claire et moderne pour FreeCAD sous Windows, macOS et Linux. Des outils nommés, une chronologie, un menu circulaire, en thème clair ou sombre.**

[**Site et démo en direct**](https://bextun.github.io/FreeCAD-Eksen/) · [Installation](#installation) · [Ce qui change](#ce-qui-change) · [Questions](#questions)

[English](../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · **Français** · [Español](README.es.md) · [Português](README.pt-BR.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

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

**Quelles données sont envoyées ?** Une fois par jour, Eksen demande à GitHub le numéro de la dernière version. Vous pouvez désactiver cette vérification. Rien d’autre ne quitte l’ordinateur.

**Que se passe-t-il à la sortie d’une nouvelle version de FreeCAD ?** Eksen est testé avec une seule version de FreeCAD à la fois. Quand la suivante est prête pour Eksen, la mise à jour installe les deux.

## Participer

Quelque chose n’est pas clair, est trop petit ou mal placé ? [Dites-le-nous](https://github.com/bextun/FreeCAD-Eksen/issues), une capture d’écran aide. Pour lancer le programme depuis les sources et connaître le fonctionnement des tests, consultez [CONTRIBUTING.md](../CONTRIBUTING.md).

Vos questions, avis et photos de vos créations sont les bienvenus dans les [discussions](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licence

MIT avec la [Commons Clause](https://commonsclause.com/) : tout le monde peut utiliser, lire, modifier et transmettre le logiciel gratuitement, mais Eksen lui-même ne peut pas être vendu. Voir [LICENSE](../LICENSE) et [NOTICE.md](../NOTICE.md).

FreeCAD Eksen est un projet indépendant. Il n’est ni créé, ni approuvé ni soutenu par le projet FreeCAD ou la FreeCAD Project Association. FreeCAD est une marque de la FreeCAD Project Association. Les autres noms de produits appartiennent à leurs propriétaires.
