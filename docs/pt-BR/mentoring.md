[English](../mentoring.md) | **Português**

# Guia de mentoria: Desmatamento por município

Leia primeiro o README. Use o [simulador](https://sophie-pyxis.github.io/case-deforestation-monitoring/pt/#simulator). Responda sem ajuda, e só depois leia o que uma boa resposta precisa ter.

## Engenheiro sênior

| Pergunta | Uma boa resposta contém |
|---|---|
| Um alerta cruza a divisa. Quando você mede a área? | Depois do recorte. A soma dos pedaços precisa ser igual ao alerta, e um teste prova isso. |
| Dois satélites relatam um lugar com bordas um pouco diferentes. O que você conta? | A área unida, uma vez. Também diz que a união fica um pouco maior que a verdade, porque as bordas só crescem. |
| Um arquivo tem um alerta sem data. O que acontece? | A execução para e cita o alerta. Deixar de fora em silêncio é pior que parar. |
| As áreas parecem certas, mas os pontos estão no Atlântico. O que houve? | Latitude e longitude foram trocadas. A área sozinha não mostra; uma conferência do lugar mostra. |
| Como você testa um cálculo de área? | Com uma segunda régua que não divide o código: o elipsoide, ou um número oficial. |

## Principal engineer

| Pergunta | Uma boa resposta contém |
|---|---|
| O total difere da verdade em 0,3%. O sistema é bom? | Ainda não se sabe. Pede a área que falta e a área falsa em separado, porque erros de sinais opostos se cancelam. |
| Como você escolhe a área mínima do alerta? | Mostra as duas curvas, pergunta quanto custam um corte perdido e uma visita inútil, e não ajusta o tamanho até o total ficar bonito. |
| Como você rodaria isto para o país inteiro todo dia? | Células de grade, um índice, fechamento por célula e da soma, e um plano para polígonos na borda das células. Mede antes de contratar um banco. |
| Uma correção de agosto chega em outubro. O que muda? | Todos os meses a partir de agosto, porque vale o primeiro mês. Guarda a versão publicada e explica a diferença. |
| Você usaria H3 aqui? | Para agrupar e desenhar mapas, sim. Para uma área legal, não: cita o erro medido nas bordas. |

## Arquiteto principal

| Pergunta | Uma boa resposta contém |
|---|---|
| Um prefeito contesta o número. O que você precisa ter guardado? | Arquivos de entrada com versão, regras, versão do código, valores deixados de fora e quem aprovou a publicação. |
| Quem decide que um alerta é crime? | Não este sistema. Cita a autoridade, a evidência necessária e o dano de um alarme falso público. |
| O ranking usa a proporção do território. Quem ganha e quem perde? | Lugares pequenos sobem, lugares grandes com muitos hectares descem. Mostra as duas colunas e diz a que decisão cada uma serve. |
| Duas propriedades declaram a mesma área. Quem resolve? | O órgão fundiário. O sistema informa os hectares comuns e não inventa uma divisa. |
| Uma correlação com o PIB ajuda aqui? | Pode levantar uma pergunta. Não prova causa, e o erro de área pode variar entre regiões. |

## Um exercício de uma hora

1. No simulador, encontre uma escolha com total a menos de 1% da verdade.
2. Escreva a frase que um jornal publicaria sobre esse total.
3. Agora leia os hectares que faltam e os que nunca foram desmatados. Escreva a frase de novo.
