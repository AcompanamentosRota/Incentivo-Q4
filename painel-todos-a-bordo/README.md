# Painel Todos a Bordo 3.0

Painel de acompanhamento do incentivo **Todos a Bordo 3.0 — Campanha de Cervejas** (out–dez/2026). Regra
"bateu, levou": a rota, a supervisão e a gerência batem com **100% ou mais em todos os itens que têm meta**. Sem
pontos, ranking ou premiação por posição. É **independente** do Desafio Q4 e do Campari Club: nada é importado de lá.

Regras: [`docs/regras.md`](docs/regras.md) (v1.0, 16/12/2026). Itens ⚠️ são interpretações a confirmar: o código
segue o que o documento descreve e **não decide** sozinho. Layout: mockup v5 aprovado em 16/12/2026.

## Arquivos

| Arquivo | O que é |
|---|---|
| `src/motor.js` | **todas as regras**: medidas do item (%, Dif, Meta dia), "Bateu!", soma de blocos, exibição truncada |
| `src/adapter.js` | `CONFIG` (itens, botões, itens da rota, Estratégicos), leitura da API, classificação pela base, montagem das tabelas e alertas |
| `src/app.tpl.html` | a tela (nenhum cálculo) |
| `src/assets/` | fundo e logos — as versões reduzidas embutidas no mockup aprovado |
| `data/segmentacao.json` | **base de segmentação**: grupo de cada rota (`Full`, `Barracuda`, `Segmentada`) |
| `scripts/build.py` | gera `frontend/todos-a-bordo.html` (determinístico) |
| `tests/` | testes do motor e do adaptador, com dados fictícios |

```bash
node --test painel-todos-a-bordo/tests/motor.test.js painel-todos-a-bordo/tests/adapter.test.js
python painel-todos-a-bordo/scripts/build.py
cd backend && python scripts/servir.py   # http://localhost:8000/todos-a-bordo.html
```

## Como o painel lê os dados

- **Itens** (regras, seção 11): achados em `index.json → produtos` pelo **agrupador** (grafia exata), nunca por id.
  Cobertura lê o bloco `cobertura` do produto; volume, o próprio produto. Item cujo agrupador não está publicado
  (hoje: **Heineken**) fica sem números, com aviso, e a unidade em que ele conta fica **"Incompleto"** — nunca
  "Bateu!" sem ele. Publicar o agrupador `Heineken` nos agrupadores extras do `ajustes.json` basta: o painel o acha
  sozinho.
- **Grupos** (seção 3): a rota tem o grupo da base. A gerência é **Barrafull** se tem rota Full, **Barracuda** se tem
  rota Barracuda e nenhuma Full, **Segmentada** se só tem rotas Segmentada. O botão de uma rota é o grupo **dela**
  (Full → Barrafull, Barracuda → Barracuda, Segmentada → Segmentada), mesmo dentro de gerência Barrafull, e rota Full
  da base **sem meta de Heineken** no mês é tratada como Barracuda (decisões de 16/12/2026), com aviso. A supervisão aparece em todos os botões das rotas dela.
- **O que conta no "Bateu!"**: rota — os itens do grupo dela (`CONFIG.itensDaRota`); gerência — os itens do botão;
  supervisão — os itens de todos os botões em que aparece (⚠️ supervisão mista, seção 3).
- **Números de supervisão, gerência e Total Band** vêm dos blocos da API como estão (incluem as rotas fora da base,
  seção 5). Mês fechado: `fechado/AAAAMM.json` (supervisão = soma das rotas do arquivo).
- **Linha de total** das tabelas: soma das linhas, com o % da soma, e "N de M" que bateram.
- **Estratégicos**: meta e realizado somados nos meses do trimestre que têm o item; mês faltando deixa a tabela
  **parcial** e o Total Band "Incompleto" (o mês que falta soma meta **e** realizado, então a parcial não decide).

## Dados de fora da API

- `data/segmentacao.json`: aba "Base segmentação" da planilha "Mecânica Todos a bordo" (16/12/2026), com as correções
  de 16/12 (A13–A16 Barracuda; Gc. At só Segmentada; Gc. Gu Barracuda). Só a classificação das rotas (198): gerência
  e supervisão vêm da API.
- `data/historico_sac.json`: meta e realizado das 5 coberturas **por gerência** em outubro e novembro de 2026,
  exportados do SAC em 16/12/2026 18:58, porque os `fechado/AAAAMM.json` da API não trazem os itens de cerveja. Vale
  só para mês fechado cujo fechado da API não traz o item; supervisão e rota desse mês ficam sem dados. O bloco
  `conferencia_202612` é a foto de dezembro do mesmo export, guardada só para conferência (não é lida pelo painel).

## Pendências desta versão

1. **COB HEINEKEN** do mês vigente não publicado na API (pendência 1 das regras): outubro e novembro vêm do SAC.
2. ~~Meta de cobertura diferente entre a API e o SAC em dezembro~~ — **decidido em 16/12/2026: vale a meta da API**
   (o Real bate em tudo). Para o registro: Eisenbahn 600ml 500 × 264 no total; Cervejas 600ml +39 (AN, G2, G3);
   Cervejas +8 (AN, G3, PA). O histórico do SAC continua só para out e nov, que não estão na API.
3. **Onde a IM marca o mês como fechado** (seção 9): a definir. O painel só lê prévia × oficial do `index.json`.
