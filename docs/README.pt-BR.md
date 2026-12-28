<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, uma interface moderna para o FreeCAD: o FreeCAD original atrás e a mesma etapa com o Eksen na frente" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: uma interface moderna para o FreeCAD

**Uma interface clara e moderna para o FreeCAD no Windows, macOS e Linux. Ferramentas identificadas, linha do tempo, menu circular e temas claro e escuro.**

[**Site e demonstração ao vivo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalação](#instalação) · [O que muda](#o-que-muda) · [Dúvidas](#dúvidas)

[English](../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · **Português** · [Italiano](README.it.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

</div>

O FreeCAD faz quase tudo. O Eksen facilita encontrar as ferramentas. É um complemento que adiciona uma nova interface ao [FreeCAD](https://www.freecad.org/) 26.3: o mecanismo, o formato dos arquivos e todos os comandos continuam sendo do FreeCAD; sua instalação normal fica intacta.

## Instalação

O instalador baixa o FreeCAD 26.3 na página do próprio FreeCAD (cerca de 600 MB) e configura tudo ao lado da versão que você talvez já tenha.

| Sistema | Como |
| --- | --- |
| **Windows** 10, 11 | [Baixe o instalador](https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe), abra e clique em *Instalar*. Como ainda não tem assinatura, o Windows pode mostrar primeiro *Mais informações* e *Executar assim mesmo*. |
| **macOS** 11 ou mais recente | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/mac.sh \| bash` |
| **Linux** x86-64, ARM64 | `curl -fsSL https://bextun.github.io/FreeCAD-Eksen/linux.sh \| bash` |

Não precisa de conta nem de senha de administrador. Para remover, abra *Configurações, Aplicativos* no Windows ou acrescente `bash -s -- remove` ao fim da mesma linha.

## O que muda

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/extrude-light-1600.webp"><img alt="Ferramenta Extrudar no FreeCAD Eksen: a altura aparece ao lado do modelo e a linha do tempo fica abaixo" src="../site/img/extrude-dark-1600.webp"></picture>

- **Uma faixa com ferramentas identificadas.** O azul adiciona material, o vermelho remove, o amarelo muda a forma e o verde ajuda a construir.
- **A medida fica ao lado da peça.** Digite ou arraste a seta. Expressões como `2*12+3` também funcionam.
- **Um menu circular** ao redor do ponteiro, com as oito ferramentas adequadas à seleção. Os outros comandos ficam na lista ao lado.
- **Uma linha do tempo.** Volte a qualquer etapa, altere ou mova.
- **Pesquise com S.** Digite `arr 3` para aplicar o recurso Arredondar à aresta selecionada, com 3 mm.
- **Cartões pequenos** no lugar de painéis longos. As outras opções do FreeCAD ficam a um clique.
- **Impressão 3D.** A mesa da impressora, a verificação de paredes finas e balanços e acesso direto ao OrcaSlicer, Bambu Studio, PrusaSlicer ou Cura.
- **Desenhos técnicos** com um clique, montagens, trajetórias de ferramenta e superfícies: todos os ambientes de trabalho estão disponíveis.
- **Temas claro e escuro** e 11 idiomas.

| Esboço | Confira antes de imprimir |
| --- | --- |
| <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/sketch-light-1000.webp"><img alt="Esboço no FreeCAD Eksen" src="../site/img/sketch-dark-1000.webp"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="../site/img/print-light-1000.webp"><img alt="Verificação de uma peça para impressão 3D no FreeCAD Eksen" src="../site/img/print-dark-1000.webp"></picture> |

## Vindo de outro programa

Escolha na primeira inicialização ou depois, nas configurações. O mouse, a roda e os atalhos acompanham juntos o estilo do **Fusion, SolidWorks, Inventor, Onshape, Blender, SketchUp, Tinkercad, Bambu Studio e PrusaSlicer**, ou o do próprio FreeCAD. Você pode alterar qualquer tecla. Você também pode configurar o mouse do seu jeito: faça um gesto, mantendo um botão lateral ou uma tecla pressionada se quiser, e escolha a ação correspondente.

## Dúvidas

**É uma versão derivada?** Não. O FreeCAD 26.3 oficial roda por baixo, e seus projetos são arquivos `.FCStd` comuns.

**Tem algum custo?** Não, nem para uso profissional. Os projetos são seus e você também pode vendê-los.

**É uma alternativa gratuita ao Fusion 360 ou ao SolidWorks?** Para peças, montagens, desenhos técnicos e trajetórias de ferramenta no seu próprio computador, pode ser. Não há assinatura nem nuvem; projetos de outros programas são abertos como arquivos STEP.

**O FreeCAD fica mais lento?** Ele demora cerca de um décimo de segundo a mais para iniciar. Girar um modelo continua tão fluido quanto antes. A medição foi feita com uma peça em um computador Linux.

**O que ele envia?** Uma vez por dia, consulta o GitHub para saber o número da versão mais recente. Você pode desativar isso. Nenhum outro dado sai do computador.

**E quando sair uma nova versão do FreeCAD?** O Eksen é testado com uma versão do FreeCAD por vez. Quando a próxima estiver pronta para o Eksen, a atualização traz as duas.

## Participar

Algo não está claro, ficou pequeno demais ou está no lugar errado? [Conte pra gente](https://github.com/bextun/FreeCAD-Eksen/issues); uma imagem ajuda. O [CONTRIBUTING.md](../CONTRIBUTING.md) explica como executar a partir do código-fonte e como funcionam os testes.

Perguntas, opiniões e fotos do que você criou são bem-vindas nas [discussões](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licença

MIT com a [Commons Clause](https://commonsclause.com/): qualquer pessoa pode usar, ler, modificar e compartilhar, mas o Eksen não pode ser vendido. Consulte [LICENSE](../LICENSE) e [NOTICE.md](../NOTICE.md).

O FreeCAD Eksen é um projeto independente. Não é criado, endossado nem apoiado pelo projeto FreeCAD ou pela FreeCAD Project Association. FreeCAD é uma marca da FreeCAD Project Association. Os outros nomes de produtos pertencem aos respectivos proprietários.
