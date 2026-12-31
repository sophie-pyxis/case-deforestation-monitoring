[English](README.md) | **Português**

![Um satélite varre a borda de uma clareira em uma floresta à noite](docs/img/pt/hero.svg)

# Desmatamento por município

Medir a área desmatada sem contar um hectare duas vezes, e saber o tamanho de cada erro.

<!-- portfolio:top -->
[![Página interativa](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/pagina-interativa.svg)](https://sophie-pyxis.github.io/case-deforestation-monitoring/pt/)
[![In English](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/in-english.svg)](https://sophie-pyxis.github.io/case-deforestation-monitoring/)
[![Testes](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/case-deforestation-monitoring/ci.yml?branch=main&style=for-the-badge&label=testes&labelColor=0b0a09)](https://github.com/sophie-pyxis/case-deforestation-monitoring/actions/workflows/ci.yml)
[![Licença MIT](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/licenca-mit.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Estudo de caso para mentoria.** Inspirado em desafios de contratação que fiz e em processos que conduzi, no setor de tecnologia geoespacial. Reescrito do zero com dados sintéticos e sem vínculo com nenhuma empresa. Tenho mais de 12 anos em dados, incluindo pesquisa, e já liderei e contratei times de dados.

> **Por que este repositório foi refeito.** Ele substitui uma versão anterior minha. Em 2026, refiz a arquitetura, o código, os testes e a documentação com os padrões que aprendi na prática e que hoje ensino em mentorias. O resultado é um case para estudar, apresentar e discutir.

**[Abra a página interativa](https://sophie-pyxis.github.io/case-deforestation-monitoring/pt/)**: figuras, o código explicado linha por linha e um simulador em que você publica o número.

## Em um minuto

Alertas de satélite precisam virar um número por município, para que a fiscalização saiba aonde ir. Esse número é fácil de obter e fácil de errar. Dois satélites relatam a mesma clareira. Uma divisa corta o alerta em dois. O mapa estica a área. Nuvens escondem um corte por semanas.

Este repositório cria uma floresta sintética em que cada corte é conhecido. Depois comete cada erro de propósito e o mede em hectares.

**O maior erro** é somar alertas sem uni-los: +85,5%. **O mais perigoso** é mais discreto. Com área mínima de 7 ha por alerta, o relatório fica a só 11,0 ha (0,7%) da verdade, enquanto faltam 101,8 ha de desmatamento real e 112,8 ha nunca foram desmatados. O total parece certo porque dois erros se cancelam. Outras dez florestas sintéticas mostram a mesma armadilha, cada uma no seu tamanho.

**Alerta não é prova.** O programa mede formas. Ele não tem como saber quem cortou, por que, nem com qual autorização.

![Barras com o tamanho de cada erro de medição em hectares](docs/img/pt/budget.svg)

## Como executar

Você precisa de Python 3.12 ou mais novo. A primeira execução baixa os pacotes travados; depois disso, nada precisa de internet, conta ou Docker.

```sh
git clone https://github.com/sophie-pyxis/case-deforestation-monitoring.git
cd case-deforestation-monitoring
make up            # ou: python3 tasks.py up
```

O comando mostra os números principais e serve a página em `http://127.0.0.1:8150`, até você apertar Ctrl+C. As outras tarefas:

| Tarefa | Sem make | O que faz |
|---|---|---|
| `make test` | `python3 tasks.py test` | Todos os testes, sem internet |
| `make demo` | `python3 tasks.py demo` | Refaz o estudo e grava `docs/results.json` |
| `make docs` | `python3 tasks.py docs` | Redesenha as figuras e as duas páginas |
| `make lint` | `python3 tasks.py lint` | Estilo, tipos e uma explicação para cada linha de código |

Meça seus próprios arquivos GeoJSON. Alertas precisam de `id` e `seen` (uma data); lugares precisam de `id`:

```sh
.venv/bin/python -m deforestation measure alerts.geojson places.geojson --min-ha 3
```

No Windows, a primeira parte é `.venv\Scripts\python`.

## Como funciona

![Sete passos dos arquivos ao relatório, com quatro pontos em que a execução pode parar](docs/img/pt/pipeline.svg)

## Decisões

| ADR | Decisão | Por quê |
|---|---|---|
| [0001](docs/pt-BR/adr/0001-equal-area-projection.md) | Medir em uma projeção de área equivalente | Um só fuso UTM distorce um país largo |
| [0002](docs/pt-BR/adr/0002-cut-then-measure.md) | Recortar na divisa e só depois medir | A outra ordem paga duas vezes o alerta da divisa |
| [0003](docs/pt-BR/adr/0003-refuse-unknown-crs.md) | Recusar camada sem sistema de coordenadas | Um palpite move o mapa em silêncio |
| [0004](docs/pt-BR/adr/0004-published-projection-code.md) | Usar o EPSG:10857 e conferir o lugar | Um texto próprio ignorava o datum de mapas antigos |
| [0005](docs/pt-BR/adr/0005-first-month-wins.md) | Dar cada hectare ao seu primeiro mês | Um lugar não pode perder 200% de si mesmo |
| [0006](docs/pt-BR/adr/0006-report-shared-ground.md) | Informar a área comum em vez de parar | Cadastros de propriedades se sobrepõem |
| [0007](docs/pt-BR/adr/0007-few-dependencies.md) | Três bibliotecas, e nenhum banco espacial | As outras foram medidas e recusadas |
| [0008](docs/pt-BR/adr/0008-public-clip.md) | Incluir um pequeno recorte público | Um número de fora confere a régua |

## Resultados

`make demo` grava todos os números abaixo em [docs/results.json](docs/results.json), e um teste compara esta página com esse arquivo.

| Medida | Resultado |
|---|---|
| Desmatado de fato | 1.588,1 ha |
| Relatado pelas regras daqui (alertas de 3 ha ou mais) | 1.699,0 ha |
| Espera mediana por um alerta, meses secos e chuvosos | 6,5 e 13 dias |
| Cortes nunca vistos nem pela metade nesse tamanho | 16 de 64 |
| Área vista que cai em um mês posterior ao do corte | 33,4% |
| Escondido por nuvens em 2026-01-02 | 63,5 ha |
| Área declarada por duas propriedades | 39,9 ha |
| Areia do rio que parece clareira | 20,5 ha |
| Dez outras florestas: área mínima com o melhor total | 3 a 8 ha |
| Dez outras florestas: área errada por trás desse total | 14,3% a 18,4% da verdade |
| Recorte do PRODES: área oficial e a nossa | 694,57 e 694,58 ha |
| O mesmo recorte com os eixos trocados | 404,36 ha |

Uma escolha errada por vez, contra a referência:

| Escolha | Relatado | Contra a referência |
|---|---|---|
| Todos os alertas somados | 3.151,7 ha | +1.452,7 ha (+85,5%) |
| Alerta inteiro a cada vizinho | 2.120,9 ha | +421,9 ha (+24,8%) |
| Sem área mínima | 1.818,4 ha | +119,4 ha (+7,0%) |
| Mínimo de 25 ha | 1.207,5 ha | -491,5 ha (-28,9%) |
| Medido em: UTM fuso 22 | 1.702,2 ha | +3,2 ha (+0,2%) |
| Medido em: UTM fuso 23 | 1.738,9 ha | +39,9 ha (+2,3%) |
| Medido em: Web Mercator | 1.786,7 ha | +87,7 ha (+5,2%) |
| Medido em: Graus quadrados | 1.747,7 ha | +48,7 ha (+2,9%) |

![Hectares que faltam e hectares falsos se cruzam perto de 7 hectares](docs/img/pt/minimum.svg)

A área mínima, em hectares:

| Menor alerta | Relatado | Faltou | Nunca desmatado |
|---|---|---|---|
| 0 | 1.818,4 | 20,1 | 250,4 |
| 0,5 | 1.797,7 | 22,7 | 232,4 |
| 1 | 1.769,9 | 30,0 | 211,8 |
| 2 | 1.734,9 | 37,9 | 184,7 |
| 3 | 1.699,0 | 49,3 | 160,2 |
| 5 | 1.634,7 | 77,3 | 123,8 |
| 6,25 | 1.617,6 | 89,4 | 118,9 |
| 7 | 1.599,1 | 101,8 | 112,8 |
| 8 | 1.569,0 | 111,5 | 92,5 |
| 10 | 1.559,2 | 121,0 | 92,1 |
| 15 | 1.499,2 | 168,7 | 79,8 |
| 20 | 1.361,3 | 297,2 | 70,4 |
| 25 | 1.207,5 | 435,7 | 55,1 |

## O que a versão 1 errava

A versão 1 prometia falhar se alguma área se perdesse. Uma segunda leitura mostrou que não era assim. Cada linha abaixo agora é um teste.

| Entrada | O que a versão 1 fazia |
|---|---|
| Um alerta sem mês | Deixava fora do total, sem mensagem |
| O mesmo lugar em dois meses | Mostrava 200% do território no ranking |
| Dois municípios com o mesmo nome | Somava os dois e depois quebrava no ranking |
| Vizinhos com pontos diferentes na mesma divisa | Parava: 23.688,56 ha entram, 33.563,19 ha saem |
| Uma divisa longa ao longo de um paralelo | Dava 84% de uma clareira ao lado errado |
| Um mapa no antigo SAD69 | Dava 48,7 ha ao município errado |
| Latitude antes da longitude | Devolvia uma tabela vazia, sem mensagem |
| Uma forma que cruza o meridiano de 180 graus | Relatava 23.575,5 ha fora, sem mensagem |
| Uma forma ausente | Deixava de fora, sem mensagem |
| Uma linha, ou um contorno com ponta solta | Quebrava dentro de uma biblioteca |
| Dois lugares que se sobrepõem | Parava, sem dar saída |
| Dez vezes mais alertas | Levava 100 vezes mais tempo |

## Limites

- Floresta, satélites, nuvens e propriedades são inventados. Os percentuais são desta floresta, não do Brasil. Outra semente dá outros números e a mesma lição.
- O último dígito pode mudar entre processadores. As formas ficam em uma grade de um milímetro para evitar isso, e o teste aceita 0,1 ha de diferença nos resultados medidos; contagens precisam ser iguais.
- O recorte público confere a régua, não os alertas: 57 polígonos em um quadro pequeno.
- Se um corte dentro de uma reserva é legal depende de fatos que não estão no mapa.
- Com dados reais a verdade é desconhecida. A acurácia então exige amostras de referência, de campo ou de imagens melhores (Olofsson et al., 2014).
- A projeção e a conferência do lugar cobrem o Brasil em terra.
- O mês segue a data da imagem, não a data do corte.

## Ordem de leitura do código

O código e seus comentários existem em inglês britânico. A página interativa mostra em português as explicações dos três primeiros arquivos.

1. [measure.py](src/deforestation/measure.py): as regras, sem arquivos e sem rede
2. [projection.py](src/deforestation/projection.py): sistemas de coordenadas e a conferência do lugar
3. [errors.py](src/deforestation/errors.py) e [geojson.py](src/deforestation/geojson.py): recusas e entrada
4. [world.py](src/deforestation/world.py) e [satellite.py](src/deforestation/satellite.py): a floresta e quem a observa
5. [experiments.py](src/deforestation/experiments.py): cada erro, cometido de propósito
6. [test_measure.py](tests/test_measure.py): os defeitos da versão 1

## Para estudar

| Documento | Para quê |
|---|---|
| [Arquitetura](docs/pt-BR/architecture.md) | Visões por leitor, atributos de qualidade e suas evidências |
| [Decisões](docs/pt-BR/adr) | Contexto, decisão, opções recusadas e quando mudar |
| [Guia de mentoria](docs/pt-BR/mentoring.md) | Perguntas para sêniores, principal engineers e arquitetos, e as mesmas ideias em outros repositórios |
| [Fontes](docs/pt-BR/references.md) | Artigos, uma tese, padrões e documentação oficial |

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## Mais deste portfólio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/IAG_USP-GRARED-v2/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/IAG_USP-GRARED-v2/main/docs/img/pt/hero.svg" width="100%" alt="Um gravímetro sobre um morro à noite: a Lua puxa a leitura, e um corpo denso se esconde sob a rocha"></a><br><b><a href="https://github.com/sophie-pyxis/IAG_USP-GRARED-v2/blob/main/README.pt-BR.md">GRARED</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-beverage-sales-lakehouse/main/docs/img/pt/hero.svg" width="100%" alt="Garrafas passam por um portal iluminado e saem por três faixas ao lado de um lago"></a><br><b><a href="https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/README.pt-BR.md">Lakehouse de vendas de bebidas</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-promotion-experiment/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-promotion-experiment/main/docs/img/pt/hero.svg" width="100%" alt="Duas barracas de feira ao anoitecer; a mais cheia perde moedas por um buraco, e uma cortina esconde a balança"></a><br><b><a href="https://github.com/sophie-pyxis/case-promotion-experiment/blob/main/README.pt-BR.md">Qual desconto compensa?</a></b></td>
</tr></table>

[Todos os projetos](https://github.com/sophie-pyxis/sophie-pyxis/blob/main/README.pt-BR.md#projetos-em-destaque) · [Site](https://sophie-pyxis.github.io/?lang=pt) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Artigos](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licença e créditos

Código e textos: [MIT](LICENSE). Escrito por Sophie Pyxis. O arquivo `data/prodes_clip.geojson` é adaptado do PRODES, do INPE, sob [CC BY-SA 4.0](data/README.pt-BR.md). O trabalho vai direto para `main` em commits pequenos, e o CI confere cada um.
