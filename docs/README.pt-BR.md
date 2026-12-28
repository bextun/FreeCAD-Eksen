<div align="center">

<picture><source media="(prefers-color-scheme: light)" srcset="../site/img/social-light.png"><img alt="FreeCAD Eksen, uma interface moderna para o FreeCAD: o FreeCAD original atrás e a mesma etapa com o Eksen na frente" src="../site/img/social.png" width="900"></picture>

# FreeCAD Eksen: uma interface moderna para o FreeCAD

**Uma interface clara e moderna para o FreeCAD no Windows, macOS e Linux. Ferramentas identificadas, linha do tempo, menu circular e temas claro e escuro.**

<a href="https://github.com/bextun/FreeCAD-Eksen/releases/latest/download/FreeCAD-Eksen-Setup.exe"><img src="../site/img/support/get-windows.svg" alt="Windows" height="46"></a>
<a href="#instalação"><img src="../site/img/support/get-macos.svg" alt="macOS" height="46"></a>
<a href="#instalação"><img src="../site/img/support/get-linux.svg" alt="Linux" height="46"></a>

[![Tests](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/bextun/FreeCAD-Eksen/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/bextun/FreeCAD-Eksen?label=Eksen&color=1f6feb)](https://github.com/bextun/FreeCAD-Eksen/releases/latest)
[![FreeCAD 26.3](https://img.shields.io/badge/FreeCAD-26.3-1f6feb)](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3)

[**Site e demonstração ao vivo**](https://bextun.github.io/FreeCAD-Eksen/) · [Instalação](#instalação) · [O que muda](#o-que-muda) · [Dúvidas](#dúvidas) · [Apoiar](#support)

<img src="flags/en.svg" alt="" width="20">&nbsp;[English](../README.md) &nbsp; <img src="flags/tr.svg" alt="" width="20">&nbsp;[Türkçe](README.tr.md) &nbsp; <img src="flags/de.svg" alt="" width="20">&nbsp;[Deutsch](README.de.md) &nbsp; <img src="flags/fr.svg" alt="" width="20">&nbsp;[Français](README.fr.md) &nbsp; <img src="flags/es.svg" alt="" width="20">&nbsp;[Español](README.es.md) &nbsp; <img src="flags/pt-BR.svg" alt="" width="20">&nbsp;**Português**<br>
<img src="flags/it.svg" alt="" width="20">&nbsp;[Italiano](README.it.md) &nbsp; <img src="flags/pl.svg" alt="" width="20">&nbsp;[Polski](README.pl.md) &nbsp; <img src="flags/ru.svg" alt="" width="20">&nbsp;[Русский](README.ru.md) &nbsp; <img src="flags/zh-CN.svg" alt="" width="20">&nbsp;[简体中文](README.zh-CN.md) &nbsp; <img src="flags/ja.svg" alt="" width="20">&nbsp;[日本語](README.ja.md)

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

## No que você pode confiar

<table>
<tr><td><b>O FreeCAD continua sendo o FreeCAD</b></td><td>A versão oficial 26.3 roda por baixo, sem alterações. Seus projetos são arquivos <code>.FCStd</code> comuns, que também abrem no FreeCAD padrão.</td></tr>
<tr><td><b>Sua instalação do FreeCAD fica intacta</b></td><td>O Eksen tem uma pasta e configurações próprias.</td></tr>
<tr><td><b>Cada download é verificado</b></td><td>O FreeCAD vem da página oficial de lançamentos. Antes de usá-lo, o instalador compara o arquivo com sua soma de verificação SHA-256.</td></tr>
<tr><td><b>Testado antes de ser publicado</b></td><td>Uma versão só é publicada depois que os testes automáticos passam com o programa real no Windows, macOS e Linux.</td></tr>
<tr><td><b>Nenhum dado seu é enviado</b></td><td>Sem conta, sem estatísticas. Uma vez por dia, o Eksen consulta o GitHub para saber o número da versão mais recente; você pode desativar essa verificação.</td></tr>
<tr><td><b>Fácil de desinstalar</b></td><td>A desinstalação é feita em uma etapa, e seus projetos ficam onde você os salvou.</td></tr>
<tr><td><b>Tudo pode ser lido</b></td><td>Todo o código-fonte está aqui, junto com cada alteração.</td></tr>
</table>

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

**E quando sair uma nova versão do FreeCAD?** O Eksen é testado com uma versão do FreeCAD por vez. Quando a próxima estiver pronta para o Eksen, a atualização traz as duas.

<!-- support: made by tools/support.py -->
<a id="support"></a>

## Apoie Eksen

O Eksen é grátis e continuará grátis. Se o Eksen te ajuda, um café ou um pouco de cripto me ajuda a continuar. É um presente: não libera nenhum recurso, e nada faz falta se você não contribuir.

<a href="https://buymeacoffee.com/bextun"><img src="../site/img/support/coffee.svg" alt="Me pague um café" height="52"></a>

<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#btc"><img src="../site/img/support/button-btc.svg" alt="Bitcoin (BTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#eth"><img src="../site/img/support/button-eth.svg" alt="Ethereum (ETH, BNB)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#sol"><img src="../site/img/support/button-sol.svg" alt="Solana (SOL)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#trx"><img src="../site/img/support/button-trx.svg" alt="TRON (TRX)" height="40"></a><br>
<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#ton"><img src="../site/img/support/button-ton.svg" alt="TON" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#ltc"><img src="../site/img/support/button-ltc.svg" alt="Litecoin (LTC)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#doge"><img src="../site/img/support/button-doge.svg" alt="Dogecoin (DOGE)" height="40"></a>
<a href="https://bextun.github.io/FreeCAD-Eksen/pt-BR/#bch"><img src="../site/img/support/button-bch.svg" alt="Bitcoin Cash (BCH)" height="40"></a>

<details><summary><b>Endereços e códigos QR</b></summary>

Confira a rede antes de enviar. As criptomoedas enviadas por outra rede serão perdidas.

<table>
<tr><td align="center"><img src="../site/img/support/coin-btc.svg" alt="" width="32"></td><td><b>Bitcoin (BTC)</b><br>Rede: Bitcoin

```
bc1qp8eyyqvz2ztq9xmcv6mgguwcywmk3p9l4s47wj
```

</td><td><img src="../site/img/support/qr-btc.svg" alt="Código QR do endereço" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-eth.svg" alt="" width="32"></td><td><b>Ethereum (ETH, BNB)</b><br>Rede: Ethereum · BNB Smart Chain · EVM

```
0xf72959aFF3a745D304a7F899A9792dc97226832D
```

</td><td><img src="../site/img/support/qr-eth.svg" alt="Código QR do endereço" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-sol.svg" alt="" width="32"></td><td><b>Solana (SOL)</b><br>Rede: Solana

```
4KvJxd75rkLjtACWfwcwtQCQdDyEfSEv3JJQtAnHt8F4
```

</td><td><img src="../site/img/support/qr-sol.svg" alt="Código QR do endereço" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-trx.svg" alt="" width="32"></td><td><b>TRON (TRX)</b><br>Rede: TRON

```
TB5gMxjxFiKQHwqz7Au5MPMawXLuRY44Cw
```

</td><td><img src="../site/img/support/qr-trx.svg" alt="Código QR do endereço" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ton.svg" alt="" width="32"></td><td><b>TON</b><br>Rede: TON

```
UQBjlRRtr6wUV6EzSgbYB1FcBguMpZzkkk6WAkjcNb7amkPF
```

</td><td><img src="../site/img/support/qr-ton.svg" alt="Código QR do endereço" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-ltc.svg" alt="" width="32"></td><td><b>Litecoin (LTC)</b><br>Rede: Litecoin

```
ltc1qy3gn7sjkumszwlxeyzveu97zzqh4zckqfphu8d
```

</td><td><img src="../site/img/support/qr-ltc.svg" alt="Código QR do endereço" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-doge.svg" alt="" width="32"></td><td><b>Dogecoin (DOGE)</b><br>Rede: Dogecoin

```
DQ93tyE9kuHDcWzNkeQXr28NLD26cwomHi
```

</td><td><img src="../site/img/support/qr-doge.svg" alt="Código QR do endereço" width="120"></td></tr>
<tr><td align="center"><img src="../site/img/support/coin-bch.svg" alt="" width="32"></td><td><b>Bitcoin Cash (BCH)</b><br>Rede: Bitcoin Cash

```
bitcoincash:qzep7arzz0jjjkjwujsh5u3emxeqmgk25uamwms62x
```

</td><td><img src="../site/img/support/qr-bch.svg" alt="Código QR do endereço" width="120"></td></tr>
</table>
</details>

<!-- /support -->

## Participar

Algo não está claro, ficou pequeno demais ou está no lugar errado? [Conte pra gente](https://github.com/bextun/FreeCAD-Eksen/issues); uma imagem ajuda. O [CONTRIBUTING.md](../CONTRIBUTING.md) explica como executar a partir do código-fonte e como funcionam os testes.

Perguntas, opiniões e fotos do que você criou são bem-vindas nas [discussões](https://github.com/bextun/FreeCAD-Eksen/discussions).

## Licença

MIT com a [Commons Clause](https://commonsclause.com/): qualquer pessoa pode usar, ler, modificar e compartilhar, mas o Eksen não pode ser vendido. Consulte [LICENSE](../LICENSE) e [NOTICE.md](../NOTICE.md).

O FreeCAD Eksen é um projeto independente. Não é criado, endossado nem apoiado pelo projeto FreeCAD ou pela FreeCAD Project Association. FreeCAD é uma marca da FreeCAD Project Association. Os outros nomes de produtos pertencem aos respectivos proprietários.
