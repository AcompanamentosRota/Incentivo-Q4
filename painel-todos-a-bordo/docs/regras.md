# Incentivo Todos a Bordo 3.0 — Regras (v1.0, 16/12/2026)

Fonte de verdade das regras deste incentivo. Itens ⚠️ são interpretações a confirmar: sinalizar, não decidir.
Destino no repositório: `painel-todos-a-bordo/docs/regras.md` (⚠️ nome de pasta proposto).

**Fontes, em ordem de prevalência**
1. Decisões de 16/12/2026 (Karen, registradas no checklist e no chat).
2. Planilha "Mecânica Todos a bordo" (abas Incentivo e Base segmentação).
3. Layout anterior no SAC (só referência).

**Layout:** mockup v5 aprovado por Karen em 16/12/2026 (dados fictícios).

## 1. Vigência e níveis

| Nível | Período mostrado | Status |
|---|---|---|
| Rota, Supervisão, Gerência | mês vigente | "Bateu!" por linha |
| Estratégicos | out + nov + dez/2026 | "Bateu!" só no Total Band |
| Detalhe do mês | mês vigente, com seleção de meses anteriores | "Bateu!" por linha |

Não há pontos, ranking nem premiação por posição. Rota = Consultor.

## 2. Mecânica: bateu, levou

- Vale para rota, supervisão e gerência.
- "Bateu!" = **100% ou mais em todos os itens que têm meta**. Item sem meta não conta.
- Unidade sem nenhum item com meta não tem status.
- Comparação no valor bruto, sem arredondar.

## 3. Grupos e itens

A classificação vem da Base segmentação, com as correções da seção 4.

| Botão | Quem aparece | Itens |
|---|---|---|
| Barrafull | gerências Full e gerências Barracuda com rotas Full, com as suas rotas | as 5 coberturas |
| Barracuda | gerências Barracuda sem rotas Full | COB CERVEJAS, COB EISENBAHN 600ml, COB CERVEJAS 600ml |
| Segmentada | rotas, supervisões e gerência Segmentada | VOL CERVEJAS, VOL SOL, VOL EISENBAHN, VOL EISENBAHN EST |

- O gerente de gerência mista vê todos os itens que têm meta, e todos contam no 100%.
- A rota Full tem os 5 itens. A decisão de 16/12 substitui a planilha, que punha os 600ml de Eisenbahn e Cervejas só em Barracuda.
- ⚠️ A supervisão mista segue a mesma regra da gerência mista (ex.: SV.AN.1, Segmentada, com as rotas A13 a A16 Barracuda).
- ⚠️ Gerências Barracuda ou Barrafull que também têm rotas Segmentada (AN, AP, G1, G2): proposta é contar só as coberturas; os volumes ficam só no grupo Segmentada.

## 4. Correções na Base segmentação (16/12/2026)

- A13, A14, A15 e A16: **Barracuda** (a base também as listava em Segmentada). A SV.AN.1 continua Segmentada, com A11 e A12.
- Gc. At: **somente Segmentada** (a linha em Barracuda sai).

## 5. Rotas sem linha própria e realizado sem meta

- Rotas fora da base (virtuais) contam no total da supervisão e da gerência, mas não têm linha. Em 16/12: 331, C28, G11, I19, P11, P41, P42, R11, T07, T17, T24, T29, T30, T31, T35, T37, T39, T40, T59, T61. A API as marca como `normal`: o painel as identifica por não estarem na base, não pelo tipo.
- Rota sem meta num item, mas com realizado: o realizado entra só no total da supervisão ou gerência, se ali houver meta.

## 6. Estratégicos

- Consolidado trimestral das gerências: meta e realizado são a **soma dos 3 meses**.
- Itens: as 5 coberturas.
- O que vale é a linha **Total Band**.
- A cobertura conta o cliente uma vez por mês; a soma do trimestre pode contar o mesmo cliente até 3 vezes.
- ⚠️ O Total Band soma todas as rotas com meta no item, inclusive Segmentada e virtuais (em 16/12 há rotas Segmentada com meta de COB CERVEJAS).

## 7. Medidas

| Medida | Definição |
|---|---|
| Meta | meta do mês |
| Real | até ontem (D-1) |
| Hoje | vendas/pedidos de hoje; na cobertura, só clientes ainda não cobertos no mês |
| Dif | Real + Hoje − Meta |
| % | (Real + Hoje) ÷ Meta |
| Meta dia, volume | vem pronta da API (`meta_dia`); não recalcular |
| Meta dia, cobertura | (Meta − Real) ÷ dias úteis restantes; último dia = diferença total; meta batida = 0 |

- Meta dia desconta só o Real e não muda durante o dia.
- ⚠️ Meta dia de cobertura arredondada para cima.
- Mês fechado: sem Hoje e sem Meta dia; % = Real ÷ Meta.

## 8. Números na tela

- Volume com **1 casa, truncado**; cobertura sem casa; **% truncado**. O cálculo nunca arredonda.
- Diferença negativa fica em vermelho claro até bater 100%, mesmo quando aparece como -0,0.
- Números centralizados e em negrito.
- Substitui o pedido da planilha de números sem casas decimais.
- O SAC arredonda o %, então pode haver diferença de 1 ponto na conferência.

## 9. Fechamento

- Quem marca o mês como fechado: **Inteligência de Mercado**.
- ⚠️ Onde a marca é feita no painel: a definir. Nunca selar por data.

## 10. Tela

- Abas: Rota, Supervisão, Gerência, Detalhe do mês, Regras; **Estratégicos** em botão separado.
- Na mesma linha: Barrafull, Barracuda, Segmentada e os filtros do nível.
- Totais em todas as tabelas, repetidos em cada página. Sem rolagem: paginação.
- Quadro do mesmo tamanho em todas as abas.
- Imagens: fundo azul com o trem; logo Todos a Bordo 3.0 sem brilho ao centro; Coca-Cola Bandeirantes (menor) e IM à esquerda.

## 11. Dados

API do repositório (`api/v1/`, do modelo `AM_FAT_BND_ANALISE_META`). Conferido no corte de 16/12/2026 17:00.

| Item | id na API | Agrupador |
|---|---|---|
| CERVEJAS (volume e cobertura) | `cervejas` | Cervejas |
| HEINEKEN (cobertura) | **não publicado** | Heineken |
| HEINEKEN 600ml | `heineken_600` | Heineken - 600ml |
| EISENBAHN 600ml | `eisenbahn_600` | Eisenbahn - 600ml |
| CERVEJAS 600ml | `cervejas_600` | Cervejas 600ml Retornavel |
| SOL | `sol` | Sol Premiun (⚠️ confirmar que é o VOL SOL) |
| EISENBAHN | `eisenbahn` | Eisenbahn |
| EISENBAHN EST | `eisenbahn_est` | Eisenbahn Est |

## 12. Pendências

1. Publicar o agrupador **Heineken** na API (COB HEINEKEN).
2. Histórico de outubro e novembro: `fechado/202610.json` e `202611.json` não têm itens de cerveja e já estão como oficiais. Definir a fonte com o Matheus (SAC ou back-end).
3. Itens ⚠️ das seções 3, 6, 7, 9 e 11.
4. Conferir meta e realizado contra o SAC no mesmo corte.
5. Autorização do Matheus para mudança no `backend/`.

## Histórico

- v1.0 (16/12/2026): primeira versão, após aprovação do mockup.
