[English](../architecture.md) | **Português**

# Arquitetura: Desmatamento por município

## Quem lê o quê

Organizada como a ISO/IEC/IEEE 42010 sugere: um leitor, sua preocupação e a visão que responde.

| Leitor | Preocupação | Visão |
|---|---|---|
| Fiscal | O que o número significa para mim? | [Contexto](#contexto) e [a vida de um alerta](#a-vida-de-um-alerta) |
| Analista de SIG | A área está certa? | [Erros de mapa](#erros-de-mapa) e [a área mínima](#a-armadilha-da-área-mínima) |
| Engenheiro de dados | Quando para, e por quê? | [Passos e recusas](#passos-e-recusas) e [falha e recuperação](#falha-e-recuperação) |
| Arquiteto | Qual é o contrato? | [Modelo de dados](#modelo-de-dados) e as [decisões](adr) |
| Gestor | Qual erro custa mais? | [README, resultados](../../README.pt-BR.md#resultados) |

### Contexto

![Alertas e cadastros alimentam a medição; um analista lê e aciona uma equipe de campo](../img/pt/context.svg)

O programa termina em um número. A confirmação é de pessoas com evidência de campo.

### Passos e recusas

![Sete passos dos arquivos ao relatório, com quatro pontos em que a execução pode parar](../img/pt/pipeline.svg)

As regras em `measure.py` não sabem nada de arquivos, páginas ou da floresta sintética. Essa separação se paga aqui: a mesma função serve à linha de comando, ao estudo e aos testes. Não há outra camada, porque não há banco nem serviço para trocar.

### Modelo de dados

![Alertas e lugares alimentam o relatório](../img/pt/model.svg)

`total` conta cada hectare uma vez. As linhas somam `total - outside + shared`. Quem soma as linhas sempre consegue explicar a diferença.

### Falha e recuperação

![Eixos trocados são recusados, corrigidos, e então dão a área oficial](../img/pt/axes.svg)

A execução só grava no fim, então uma execução recusada não deixa nada para limpar. Corrija o arquivo e rode de novo.

### Erros de mapa

![UTM fuso 22 e Web Mercator contra o elipsoide](../img/pt/maps.svg)

### A armadilha da área mínima

![Hectares que faltam e hectares falsos se cruzam perto de 7 hectares](../img/pt/minimum.svg)

### A vida de um alerta

![Estados de um alerta, de visto a confirmado ou não clareira](../img/pt/life.svg)

## Atributos de qualidade

Atributo sem evidência é desejo.

| Atributo | Como o desenho garante | Evidência |
|---|---|---|
| Total correto | Todo, pedaços e resto são medidos de três jeitos, no mapa e no elipsoide | `ReconciliationError`; `test_our_area_equals_the_area_that_inpe_publishes` |
| Nada se perde em silêncio | Entrada ruim é recusada pelo nome; alertas pequenos são listados | `test_an_alert_without_a_day_is_refused_by_name`, `test_the_minimum_size_says_what_it_dropped` |
| Lugar correto | Divisas se curvam, datums antigos são convertidos, eixos são conferidos | `test_a_long_border_stays_on_its_parallel`, `test_an_old_datum_is_moved_and_not_ignored`, `test_swapped_axes_are_refused` |
| Sem contagem dupla | Alertas são unidos, e vale o primeiro mês | `test_overlapping_alerts_count_once`, `test_ground_seen_in_two_months_belongs_to_the_first` |
| Velocidade | Índice espacial e partes pequenas | 6.000 alertas e 99 lugares em menos de 2 s em um Apple M4; a versão 1 levou 30,7 s |
| Repetível | Sementes fixas, pacotes travados e formas em uma grade de um milímetro | `test_the_committed_results_are_what_the_study_gives`; ARM e x86 deram arquivos idênticos no macOS |
| Privacidade | Sem proprietário, sem cadastro, sem propriedade identificável | `test_the_public_clip_has_no_owner_or_property_fields` |
| Isolamento | O pacote não usa rede; os testes recusam outros computadores | `test_the_suite_cannot_leave_this_computer` |

## Custo e escala

Executar não custa nada, porque roda em um computador. O limite é a memória: todas as formas ficam nela ao mesmo tempo. Em escala nacional, divida por célula de grade, feche cada célula e feche a soma. A [ADR 0007](adr/0007-few-dependencies.md) diz quando GeoParquet e um banco espacial começam a se pagar.

## O que este estudo não reproduz

- **Satélites reais.** Nuvens, erros de posição e passagens são inventados e mais simples que a natureza. Não há fumaça, sombra, rebrota nem degradação lenta.
- **Um serviço em operação.** Não há agenda, controle de acesso, trilha de auditoria nem guarda de relatórios antigos. Um número público precisa dos quatro.
- **Validação.** Aqui a verdade é conhecida. Na vida real ela precisa ser estimada com amostras de referência.
- **Uma nuvem de computação.** Não há versão em cloud, e nenhuma é prometida.

## Onde se encaixa em um método corporativo

| Documento | Fase do TOGAF ADM |
|---|---|
| README, *Em um minuto* | A, Visão de Arquitetura |
| Visões acima | B, C e D, Negócio, Sistemas de Informação e Tecnologia |
| Registros de decisão | E, Oportunidades e Soluções |
| CI e testes | G, Governança da Implementação |
| *Hora de mudar* em cada decisão | H, Gestão de Mudanças da Arquitetura |
