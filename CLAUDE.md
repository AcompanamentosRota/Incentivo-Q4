# CLAUDE.md — guia do repositório

Instruções para qualquer sessão do Claude Code neste projeto. Leia também `README.md`, `API.md`,
`painel-q4/README.md` e, para as regras do incentivo, `painel-q4/docs/Desafio-Q4_Contexto-Regras.md`. Para o painel
Campari Club: `painel-campari/README.md` e `painel-campari/docs/regras.md`.

## 1. O que é este projeto

API de **meta x realizado de volume** da Comercial Bandeirantes, alimentada pelo **SAP Datasphere** (OData) e
publicada como JSONs estáticos no GitHub Pages, mais o **painel Desafio Q4**, que lê essa API no mesmo site.

- A API cobre 6 produtos de volume (Sucos, Powerade, Sabores, Retornáveis, Individuais e Refrigerantes) nos
  níveis cliente, rota, supervisão, gerência e empresa, com a **cobertura** (clientes que compraram: meta, realizado e
  online de hoje) em cada produto. Contrato em `API.md`.
- `missoes.json` traz o realizado das **Missões Guiadas** do mês. **Desde 18/11/2026 ele sai do cruzamento entre a
  base de clientes elegíveis e a cobertura por cliente × produto** do `AM_FAT_BND_ANALISE_META` (decisão informada
  pela Karen em 17/11/2026), e não mais do `AM_FAT_BND_GM_PROGRESSO_TAREFA`: a **primeira compra do produto pelo
  cliente no mês marca a missão**, e com isso o pilar **ganha Online (hoje)**. O resultado é o mesmo da fonte
  anterior (conferência da IM em 17/11/2026 e medição do gerador em 18/11/2026: **zero divergências** em 201 rotas).
  Toda a lógica fica em `backend/gerador/missoes.py`; a consulta, em `fontes.carregar_cobertura_missoes`, em lotes de
  20 produtos desde 24/12/2026 (o Datasphere recusa consulta acima de 1.000.000 de registros; falha vira aviso no
  `index.json` e fica o `missoes.json` anterior).
  A **base de elegíveis é montada à mão todo mês** e mora em `backend/dados/missoes/AAAAMM.csv` (CSV `;`, UTF-8,
  colunas `missao;cod_produto;cod_cliente` e, desde dezembro/2026, a quarta coluna **opcional** `medida`), dentro
  do repositório e **fora** de `frontend/` e de `api/v1/`, porque
  tem código de cliente: **nada do conteúdo dela é publicado**, só contagens por rota. Sem a base do mês o pilar fica
  "sem dados", não pontua e o painel avisa — nunca 100%, nunca zero, nunca o número do mês anterior (seção 7).
  O modelo antigo continua sendo consultado como **rede de segurança** da transição
  (`missoes.COMPARAR_COM_PROGRESSO_TAREFA`), só para comparar rota a rota; divergência é aviso. O painel Campari
  não usa este arquivo.
- O painel Desafio Q4 (`frontend/desafio-q4.html`) acompanha o incentivo do trimestre: pontos por pilar,
  gatilhos, confrontos entre supervisores e ranking.
- O painel **Campari Club** (`frontend/campari-club.html`, fontes em `painel-campari/`) acompanha o incentivo de
  out–dez/2026: dois pilares (gatilho de cobertura de Skyy e mínimo de volume de Aperitivo) e ranking por volume de
  aperitivo (agrupadores extras `Aperitivo` e `Skyy` da API). É independente do Desafio Q4 (nada importado de lá).
  Regras v1.19 (22/12/2026). **Etapa 4: a tela**, nas
  cinco abas do mockup aprovado em 08/11/2026 (Ranking GC · Supervisão · Consultor · Detalhe do mês · Regras), em
  cima da Etapa 3 (gatilho de cobertura de Skyy, posição oficial, status "Bateu!" e meta dia de cobertura) e da
  Etapa 2 (% do mês de volume, trava 130% out/nov, soma, ordem e posição). A **Etapa 4B** (regras v1.6, seções 5 e 7)
  ajustou só a apresentação das duas tabelas de ranking, a **Etapa 4C** (seção 4) trocou o Ranking GC para a
  gerência comercial agrupada (12 linhas) e pôs o bloco Aperitivo no laranja do SAC, e a **Etapa 4F** (regras v1.7,
  seção 7) fez os ajustes de tabela: centralização, coluna Dez só em dezembro, rótulos "% Acum." e "% Médio",
  quadradinho no % do mês vigente do Aperitivo, números do Aperitivo na fonte da tabela, linha do total só com
  "Total Band" e as cores do ranking também no Consultor e no Detalhe do mês. A **Etapa 4G** (regras v1.7, seção 7)
  trocou a rolagem por **navegação por páginas** (15 linhas) na Supervisão, no Consultor e no Detalhe do mês, e abriu
  o Consultor com todas as rotas. A **Etapa 4H** (regras v1.8, seções 2, 5 e 7) fez o "Bateu!" e a coluna da posição
  oficial exigirem os **dois pilares** (gatilho de Skyy **e** volume de Aperitivo); o ranking não mudou. A **Etapa 4I**
  (regras v1.9, seção 7) tirou a paginação da visão **Gerência** do Detalhe do mês (16 linhas e o Total Band numa tela
  só); a paginação fica na Supervisão, no Consultor e na visão Supervisão do Detalhe. A **Etapa 4J** (regras v1.10,
  seções 5 e 7) deixou nas duas tabelas de ranking **só a coluna da posição oficial**: a coluna "Pos." e a
  regra de pintá-la em cinza saíram da tela, sem mudar número, ordem nem status. A **Etapa 4K** (regras v1.11,
  seções 2.2, 3 e 5) trocou o gatilho de volume por um **mínimo de volume** — o % de Aperitivo do **mês vigente**
  ≥ 100%, sem média e sem soma, com a soma dos meses servindo só para ranquear —, deu à coluna da posição oficial o
  cabeçalho **"RANK"** e tirou o "GATILHO ≥ …" do cabeçalho do bloco Aperitivo. A **Etapa 4L** (regras v1.12,
  seção 10) tirou as **pendências da tela**: a lista "Dados e alertas" da aba Regras ficou só com alerta de dado, e
  as premissas a confirmar ficam no documento de regras e no checklist do PR; na mesma etapa (seção 7) o
  **% Acum. do Total Band** deixou de ser "—" e passou a mostrar a soma dos % mensais da empresa. Nenhum cálculo
  novo: a soma já vinha do motor. A **Etapa 4M** (regras v1.13, seção 7) acertou a **escala da tela** para
  **nenhuma aba rolar por dentro em notebook**: o `fit()` ganhou uma **altura-base** (930) e a conta saiu da tela
  para `escalaDoPalco` (adaptador, pura), com os dois números em `CONFIG.palco`; em janela com altura folgada a
  escala é a mesma de antes. Só escala: nenhum número, cor, coluna ou paginação muda. A **Etapa 4N** (regras
  v1.14, seções 5 e 7) trouxe o **conceito do ranking do Q4**: a coluna **RANK numera todas as linhas** (a posição
  `pos`, no lugar de só a oficial com "—") e a **linha inteira fica azul** com "✓ Bateu!"; quem bateu os dois
  pilares fora das premiadas recebe a tag **"Bateu, fora do ranking"**, sem pintar a linha. O cálculo não muda: o
  "Bateu!" segue decidido pela **posição oficial**, e no motor só `statusLinha` ganhou esse terceiro selo.
  A **Etapa 4O** (regras v1.15, seção 7) fez a arte do fundo **cobrir a largura toda do palco**: o build injetava
  `center top / 1920px auto` (tamanho fixo) e, desde a altura-base da 4M, o palco pode ficar mais largo que 1920 px
  lógicos em janela baixa (1536×640 → 2232), deixando uma faixa do azul liso nas laterais; agora é
  `center top / 100% auto`. Com o palco em 1920 px o fundo sai pixel a pixel igual; nenhum número, cor, coluna ou
  escala muda.
  A **Etapa 4P** (regras v1.16) fez o painel **ler a cobertura dos meses fechados**: o `fechado/AAAAMM.json` ganhou a
  coluna `cobertura` por rota e o bloco `totais_cobertura` (o Matheus publicou em 11/11/2026, resolvendo a pendência
  10), e `coberturaDoFechado` deixou de ser um stub que devolvia `null`. Com o seletor em **Outubro** o bloco Skyy
  mostra Meta, Real, Dif e % do mês (M. Dia e Online seguem "—", como no Aperitivo), e em **dezembro** o gatilho de
  Skyy usa a cobertura de novembro sem ficar indisponível. Só a fonte muda: gatilho, mínimo de volume, ranking,
  status, cores e layout ficam como estão, e outubro continua fora do gatilho.
  A **Etapa 4Q** (regras v1.17, seção 3.1) fez a **troca de SV em outubro**: dois supervisores de Anápolis trocaram
  de mesa em novembro, e o % de outubro do Aperitivo que entra no % Acum. de `SV.AN.2` e `SV.AN.3` passa de uma para
  a outra, nos dois sentidos. O ajuste é o `frontend/ajustes.json` → `campari.trocasSupervisao` (só por PR), o
  adaptador valida (`trocasDoAjuste` + `montarDados`), o motor troca (`trocarPercentualDeMes`, antes do ranking) e a
  tela explica a troca numa nota (`notasDasTrocas`) abaixo da tabela da Supervisão. Meta, Real, Dif., % do mês,
  Skyy, gatilho, mínimo de volume, GC, Total Band e Consultor não mudam.
  A **Etapa 4S** (regras v1.18, seção 3.1, item Tela) trocou a **marca da troca na tela**: o `*` que a 4Q punha na
  coluna Out saiu, e as duas linhas da troca ganharam ao lado do código da SV a **tag "troca out"** — caixinha
  pequena em cor neutra (fundo do `.pill.no`, texto `--sk-tit-fg` e borda `--line`, sem paleta nova), com tooltip
  de mês, outra SV e data. Etiqueta e tooltip saem do adaptador (`tagsDaTroca`, pura, lida do ajuste publicado):
  **nenhum código, mês ou data digitado na tela**. A coluna Out mostra o mesmo valor trocado, sem marcador, e a
  nota continua, sem o `*` na frente. **É só tela:** motor, leitura e validação do ajuste, números, RANK, status,
  % Acum. e ordem ficam idênticos aos da 4Q.
  A tela **não calcula nada**: lê o que o motor e o adaptador entregam. Toda regra só em `painel-campari/src/motor.js`.
  O canal das rotas e do SV é uma **cópia** do Q4 (funções de `painel-q4/src/adapter.js` e `painel-campari/data/data.json`,
  foto de 09/11/2026 da base embutida, regerada por `painel-campari/scripts/copiar_canais.py`): mudou a base de canais do
  Q4, rode o script e o build do Campari.
- **Quem usa:** o Back Office e a equipe comercial (gerências, supervisores e consultores); o painel é feito
  para tela de PC e para print. Donos do repositório: Matheus (API e back-end) e Karen (painel).
- Os dados se atualizam sozinhos: um workflow roda o gerador a cada 15 min em dias úteis e comita em `api/`.

## 2. Mapa do repositório

| Pasta / arquivo | O que é | Quem altera |
|---|---|---|
| `api/v1/` | a API publicada (JSONs) | **só o gerador**, comitado pelo Actions. Nunca à mão |
| `api/v1/fechado/` | um JSON por mês fechado (meta e realizado por rota + totais por gerência e empresa + cobertura + o bloco `missoes` daquele mês), base do acumulado do trimestre | **só o gerador**; selado quando o Back Office marca o flash, nunca apagado |
| `backend/gerador/` | consultas, contas e montagem dos JSONs | pessoas (PR) |
| `backend/gerador/exclusoes.py` | notas fiscais tiradas do Real do fechamento (lista + funções puras) | pessoas (PR) |
| `backend/gerador/missoes.py` | Missões Guiadas: carga e validação da base de elegíveis, cruzamento com a cobertura, invariante e rede de segurança (funções puras) | pessoas (PR) |
| `backend/dados/missoes/AAAAMM.csv` | base de clientes elegíveis do mês, **montada à mão**: `missao;cod_produto;cod_cliente` + `medida` (4ª coluna opcional). Tem código de cliente: nunca vai para a API | pessoas (PR), antes do dia 1 |
| `backend/odata/` | cliente OData, copiado do projeto da TI | pessoas (PR), replicando a TI |
| `backend/scripts/gerar.py` | gera a API; `_missoes` (cruzamento das Missões de um mês qualquer) e `_missoes_da_previa` (o do mês em prévia, só no dicionário dele) | pessoas (PR) |
| `backend/scripts/servir.py` | sobe o site local como no Pages | — |
| `backend/scripts/diagnosticar_real.py` | compara o Real da API com o Real do SAC; só leitura | pessoas (PR) |
| `backend/scripts/reabrir_fechado.py` | volta um mês fechado de oficial para prévia (ajuste único) | pessoas (PR) |
| `backend/tests/` | testes do back-end, sem rede | pessoas (PR) |
| `painel-q4/src/` | `motor.js` (cálculo, com a troca de apuração `trocarApuracaoDoMes` e o mês com um pilar sem fonte `mesesPilarIncompleto`/`acumuladoProvisorio`), `adapter.js` (API→motor, `CONFIG` com `pilaresConfig` e `missoesConfig`, Missões Guiadas (`missoesDoMes`, `somaDasMissoes`, `fonteDasMissoes`, `arquivoDasMissoes`, `missoesDoFechado`, **`fonteDoMesDasMissoes`** (porta única da fonte de cada mês), `estadoMissoes`, `missoesEstrat`), textos do mês provisório (`etiquetaProvisorio`, `textoProvisorioJunto`, `mesesProvisorios`, `rotuloProvisorio`, `textoRodapeProvisorio`, `linhasDoPilarIncompleto`), consulta do fechamento, pontos da Band da aba Estratégicos (`pontosBand`) e gerador de `.xlsx`), `app.tpl.html` (tela) | pessoas (PR) |
| `painel-q4/data/data.json` | base embutida: canal de cada rota e plano B sem API | `painel-q4/scripts/preparar_dados.py` |
| `painel-q4/docs/` | **fonte de verdade das regras do incentivo** | pessoas (PR) |
| `painel-q4/tests/` | testes do motor e do adaptador | pessoas (PR) |
| `frontend/desafio-q4.html` | painel pronto | **gerado** por `painel-q4/scripts/build.py` |
| `painel-campari/src/` | `motor.js` (cálculo: % do mês, trava, soma do grupo (`somarGrupo`), soma, ordem, posição, troca de SV num mês (`trocarPercentualDeMes`), gatilho de cobertura, mínimo de volume (`minimoVolume`), dois pilares (`gatilhoPilares`), posição oficial, status com os **três selos** de `STATUS` (`statusLinha`), meta dia de cobertura, exibição da meta dia de volume e cor do quadradinho do % (`corDoPercentual`)), `adapter.js` (`CONFIG` (com `gruposGC`), `localizarProdutos`, `carregarDados`, `trocasDoAjuste` (troca de SV do `ajustes.json` → `campari`), `fontesDosMeses`, `fontesDaCobertura`, `coberturaDoFechado`, `gruposDoRankingGC`, `tabelaDaLinha`, `montarDados`, `carregarRanking`, mais a formatação e os recortes da tela: `fmtVolume`, `fmtCobertura`, `fmtPct`, `mesesDoSeletor`, `valoresDoMes`, `filtrosDoPainel`, `rotasDaMesa`, `rotasDoConsultor`, `fatiar`, `linhasDoDetalhe`, `alertasDaTela`, `notasDasTrocas`, `tagsDaTroca`, `escalaDoPalco` (escala do palco, com `CONFIG.palco`); canal copiado do Q4), `app.tpl.html` (tela, cinco abas) | pessoas (PR) |
| `painel-campari/src/assets/` | `fonts.json` (só Barlow Condensed 800) e `campari-fundo.jpg` (arte do palco), embutidos pelo build | pessoas (PR) |
| `painel-campari/data/data.json` | canal de cada rota: foto da base embutida do Q4 | `painel-campari/scripts/copiar_canais.py` |
| `painel-campari/docs/regras.md` | **fonte de verdade das regras do Campari Club** | pessoas (PR) |
| `painel-campari/tests/` | testes do motor e do adaptador do Campari Club | pessoas (PR) |
| `frontend/campari-club.html` | painel Campari Club pronto | **gerado** por `painel-campari/scripts/build.py` |
| `frontend/ajustes.json` | ajustes do admin (pilares, missões do mês, canais, confrontos, agrupadores, flash de vendas fechado, **`trocasSV`**: trocas de apuração entre supervisões, **`rotasSoNaSupervisao`**: rotas virtuais sem linha própria) e a chave `campari` do Campari Club (troca de SV) | só por **PR**: do botão da Administração do Q4; `trocasSV` e a chave `campari`, editadas à mão no PR (`rotasSoNaSupervisao` também) |
| `.github/workflows/` | `atualizar-dados.yml`, `deploy-pages.yml`, `testes.yml` | pessoas (PR) |

Hoje a API tem 16 gerências e 247 rotas; 201 delas têm canal na base embutida e entram nas abas do
incentivo (Rota, Supervisão, Ranking, Detalhe, Confrontos). A aba Estratégicos é a exceção: ela mostra a
gerência inteira, somando os totais da API (`gerencias/{GC}.json` e `resumo.json`), que incluem todas as
rotas com Real.
Desde 23/11/2026 ela traz também o **quadro de pontuação da Band** (faixas no % da linha TOTAL) que, desde
02/12/2026, **vale premiação: pontos, gatilho de 40 acumulados e prêmio, só para a Band** — seção 5) e, desde 30/11/2026, o pilar **Missões Guiadas** por gerência e no Total Band
(`missoesEstrat`, somado das rotas: a API não publica o pilar nos totais — seção 5).

## 3. Comandos (todos verificados nesta máquina)

```bash
# testes do painel — 263 testes (64 do motor, 199 do adaptador); precisa de Node 18+
node --test painel-q4/tests/motor.test.js painel-q4/tests/adapter.test.js

# testes do painel Campari Club — 288 testes (85 do motor, 203 do adaptador)
node --test painel-campari/tests/motor.test.js painel-campari/tests/adapter.test.js

# testes do back-end — 307 testes, sem rede (Datasphere falso e simulado)
cd backend && python -m unittest discover -s tests -t .

# Real do Total Band da API x Real do SAC (só leitura; relatório em saida/descoberta/)
cd backend && python scripts/diagnosticar_real.py                # API publicada x último SAC informado
cd backend && python scripts/diagnosticar_real.py --sac sac.json # outra leitura do SAC (formato no script)
cd backend && python scripts/diagnosticar_real.py --datasphere   # + consulta direta ao modelo (precisa de .env)

# regera frontend/desafio-q4.html a partir de painel-q4/src e painel-q4/data
python painel-q4/scripts/build.py

# regera frontend/campari-club.html a partir de painel-campari/src e painel-campari/data
# (embute a fonte Barlow Condensed 800 e o campari-fundo.jpg; sem a imagem, cai para o azul sólido e avisa)
python painel-campari/scripts/build.py

# site local, montado como no Pages (frontend/ na raiz, api/ em /api)
cd backend && python scripts/servir.py            # http://localhost:8000/desafio-q4.html (e /campari-club.html)
cd backend && python scripts/servir.py --porta 8011
```

O gerador (`cd backend` antes). **Sempre com `--saida` para fora do repositório** quando for teste.
Abaixo, `FORA` é uma pasta temporária fora do repositório, em **caminho absoluto**: os comandos rodam de
`backend/`, então um `--saida ../alguma-coisa` cai dentro do próprio repositório.

```bash
# dados fictícios, sem tocar no Datasphere
python scripts/gerar.py --simulado --saida "$FORA/sim" --forcar

# simula a data (fechamento de mês, virada, dias úteis)
python scripts/gerar.py --simulado --hoje 2026-11-03 --saida "$FORA/sim" --forcar

# uma rota só, com dados reais (precisa de backend/.env); grava o cache das respostas
python scripts/gerar.py --rota 111 --gravar-cache "$FORA/cache" --saida "$FORA/r111" --forcar

# repete a partir do cache, sem rede e em segundos
python scripts/gerar.py --rota 111 --replay "$FORA/cache" --saida "$FORA/r111" --forcar
```

Detalhes que o `--help` não deixa óbvios:

- `--saida` tem precedência sobre a pasta que o `--rota` escolheria (`backend/saida/rota_<ROTA>/`).
- `--rota` filtra só a consulta **real**; com `--simulado` ele apenas muda a pasta de destino.
- `--replay` exige um cache gravado antes por `--gravar-cache` (que faz a consulta real).
- `--forcar` ignora a janela de horário (padrão 07:00–18:59 de Brasília); sem ele, fora da janela nada acontece.
- Saída: `0` ok, `1` erro de execução, `2` dados reprovados na validação (nada é gravado).
- `--base-dia ARQ` (o workflow usa `saida/base_dia/base.json`, no cache do Actions): depois da 1ª carga completa do dia,
  as rodadas consultam só o Online (`gerador/base_dia.py`); Real mudou, base de outro dia ou ilegível, fechamento do
  mês: carga completa. `--completa` força a carga completa e grava a base nova (push do `ajustes.json` e
  execução manual com "Carga completa" marcado; a manual sem a marca, que é a do robô que dispara o workflow a cada
  15 min porque o agendamento do GitHub falha, é incremental como a agendada). Não vale com `--rota` nem `--simulado`. Na rodada incremental os meses em prévia não são
  consultados de novo (só mudam de um dia para o outro).

## 4. Fluxo de uma mudança

1. `git fetch origin` e `git status`. Árvore suja? Pare e pergunte antes de qualquer coisa.
2. Branch a partir de `origin/main`.
3. Edite `painel-q4/src/` ou `painel-q4/data/` (ou `painel-campari/src/`).
4. Rode `python painel-q4/scripts/build.py` e **comite o `frontend/desafio-q4.html` gerado junto** (Campari Club:
   `python painel-campari/scripts/build.py` e `frontend/campari-club.html`).
   O build é determinístico: sem mudança na fonte, o HTML sai idêntico ao commitado.
5. Rode os dois conjuntos de testes.
6. Abra o PR **em rascunho**; marque pronto só com os testes passando e a branch atualizada com a main.

## 5. Regras que não mudam

A fonte de verdade é `painel-q4/docs/Desafio-Q4_Contexto-Regras.md` (v5.3, 24/12/2026). Itens marcados ⚠️ lá são
interpretações a confirmar: sinalize no painel, **não decida sozinho**. Em resumo:

- **Motor único:** pontos, gatilhos, confrontos, status e ranking são calculados só em `painel-q4/src/motor.js`.
  Nenhuma fórmula nova fora dele.
- **Faixas 90 / 100 / 105** com limites de 5 casas decimais, calculadas **sem arredondar**; na tela o %
  é **truncado**, nunca arredondado (99,96% não pode virar "100,0%").
- **Pilares nunca fixos no código:** vêm de `CONFIG.pilaresConfig` e dos ajustes do admin. Pilares de volume
  são todos, menos Missões Guiadas.
- **Missões Guiadas (10/11/2026, informada pela Karen; fonte trocada em 17/11/2026; documento de regras v4.1,
  seção 4):** em outubro entra validada em 100% (3 pontos). Em **novembro** pontua com dado real: o realizado da rota
  é a soma, no `api/v1/missoes.json`, de **duas** missões ("Aumente A Família" e "Traga De Volta"; as demais do
  arquivo não contam), a **meta da rota é 10**, e o SV soma as rotas da mesa dos dois lados (realizado somado e meta
  de 10 por rota que entra na soma — nunca 10 fixo).
  **O realizado vem do cruzamento cobertura × base de elegíveis (17/11/2026):** a primeira compra do produto pelo
  cliente no mês marca a missão, e o pilar **tem Online (hoje)** — o % é (Real + Online) ÷ Meta, como em qualquer
  pilar. A **meta dia continua fora** das Missões. Duas rotas, de propósito: a **realização** conta na **rota da
  chave da meta** (como o Real desde o PR 63) e o **elegível**, na **rota do cliente** (par elegível sem venda não
  tem chave de meta). Em novembro/26 as duas coincidem em 100% dos casos, mas isso não é garantia: quando
  divergirem, a rota que recebeu pode ficar acima dos elegíveis dela, e isso é **alerta nomeando as duas rotas**
  (`acima_dos_elegiveis`), nunca erro — nada é recalculado, porque a meta é 10 e **os elegíveis não são denominador**
  (é por isso que o campo publicado se chama `elegiveis_rota_cliente`). O invariante que vale sempre, e que o
  gerador confere: realizado + online somados em **todas** as rotas = pares elegíveis cobertos no mês. **Elegível fora do cadastro ativo que comprou conta** na rota da chave da meta (24/12/2026,
  decisão da Karen; v5.3); sem compra, é ignorado com aviso. A meta e a lista de missões ficam em `CONFIG.missoesConfig`
  (adaptador), trocáveis pelo `ajustes.json` → `missoes`: **nada fixo na lógica nem na tela**. O pilar continua
  `tipo: 'missao'` e o cálculo é o do motor, como em qualquer pilar. **Dezembro** tem **quatro** missões e meta **18** por rota
  desde 08/12/2026 (etapa 37, seção 7), com a Digital medida pela **origem do pedido**. Mês sem meta configurada, sem
  o arquivo ou sem nenhuma das missões nele fica "sem dados": o pilar não pontua e o painel avisa em
  Regras > Dados e alertas — nunca se assume 100% nem zero. Rota que não aparece no arquivo fica com realizado
  nulo ("sem dados" para ela); `EVI`, `EVM` e `EVS` existem no arquivo e não no cadastro da API: são ignoradas e
  listadas no alerta. O arquivo **não filtra por data**: escolher as missões do mês é o que define o mês.
  **Troca de produto por falta na empresa (25/11/2026, informada pela Karen; documento de regras v4.2, seção 4):**
  quando um produto sai dos pilares das missões por falta no estoque da empresa, o código sai da base de elegíveis
  e **o realizado dele não é preservado** — a missão passa a valer só pelo produto que entrou, contado do zero. O
  critério é que a base reconcilie integralmente com a cobertura do SAC: valor que não se reproduza a partir dela
  não entra. Caso de referência: em novembro/26 o **2167 saiu e o 2894 entrou** (DV NEC MANGA LT 290ML), com a
  mesma lista de 70 clientes, e os 6 realizados e 1 online do 2167 foram descartados. O **2897**, que constava
  aqui e no documento de regras até a v4.3, foi um lançamento errado na base: a correção para o 2894 é a etapa 32
  (documento de regras v4.4, informada pela IM em 30/11/2026) e **não muda a regra**, só o código que entrou.
  Trocar o CSV **basta**: o gerador não guarda realizado nenhum e o número se recompõe na rodada seguinte.
  **Produto que volta ao estoque entra como ACRÉSCIMO (07/12/2026, informada pela Karen; documento de regras v4.7,
  seção 4):** é o sentido de volta da regra acima. Produto que **retorna** ao estoque e é **recomprado** entra de
  novo na base **sem que o outro saia** — o cliente fica elegível nos **dois** produtos da missão —, e o critério
  continua sendo que a base reconcilie com a cobertura do SAC. Acrescentar par elegível **não inventa número**: ele
  só conta se a cobertura mostrar a compra, e como **nada é removido** nenhuma rota ou supervisão pode **perder**
  ponto. Caso de referência: **6 clientes da rota 421** recuperaram o **3387** em **novembro/26** (base de 3.963
  para 3.969 pares; 3387 de 101 para 107 clientes), a rota foi de 10 para 16 realizações e a supervisão dela, de 3
  para 5 pontos no pilar, sem mexer em nenhuma outra rota. O par duplo já era o padrão: 102 dos 1.879 clientes de
  "Aumente a Família" têm dois produtos, 79 deles exatamente esse par.
  Enquanto a comparação com o `AM_FAT_BND_GM_PROGRESSO_TAREFA`
  (`missoes.COMPARAR_COM_PROGRESSO_TAREFA`) estiver ligada, uma troca de produto **faz a fonte antiga divergir**,
  porque ela apura pela lista de produtos velha: é aviso esperado, não erro, e não se mexe no limiar nem na base
  para fazer as duas baterem. **Contagem:** Real e Online saem de **par distinto cliente + produto** — a base de
  origem pode trazer o mesmo par em mais de um bloco, e a chave do gerador inclui a missão, então um par repetido
  em duas missões contaria duas vezes (é o que o teste de formato da base confere).
- **Gatilho de volume:** % da categoria Refrigerantes ≥ 95% (consultor: mês; SV: acumulado do trimestre).
  **Gatilho de pontos:** SV **45** acumulados no trimestre (decisão informada pela Karen em 24/12/2026; eram 60);
  consultor **20** no mês (zera todo mês) — decisão informada
  pela Karen em 08/12/2026, **em vigor desde 24/11/2026**, no documento de regras desde a v5.0. O 20 é o **padrão do
  motor** (`REGRAS.gatilhoPontos: { SV: 45, RT: 20, BAND: 40 }`, desde a etapa 41, 08/12/2026): a regra em vigor não
  depende do `ajustes.json`, que pode faltar ou ficar ilegível.
  **O histórico fica registrado porque é ele que explica o status de meses já apurados** (documento de regras v5.0,
  seção 3): o mínimo era **20**, passou a **17** em 29/10/2026 (gerência de planejamento e IM; padrão do motor desde
  05/11/2026) e voltou a **20** em 24/11/2026, quando o `ajustes.json` publicado recebeu `gatilhoPontos.RT: 20`
  (commit "Ajuste de pontuação Min 20"). **Outubro foi apurado com 17.** Entre 24/11 e 08/12/2026 o 20 valia no
  painel só pelo arquivo publicado, com o motor ainda em 17 — arquivo ausente ou ilegível fazia o painel cair para 17
  em silêncio. Desde a etapa 41 os dois trazem 20, e por isso **nenhum número do painel mudou** nela: em
  novembro/26, **9 rotas** (todas Mista) ficam entre 17 e 19 pontos com % Refri ≥ 95% — aptas pelo 17, fora pelo 20 —
  e já apareciam assim antes da etapa.
  O valor vem de `REGRAS.gatilhoPontos` + ajustes: nunca fixo em lógica ou
  texto (na tela, `R.gatilhoPontos`; um teste varre o template atrás de 17, 20, 40, 45 e 60 fixos).
- **Pilar sem fonte num mês FECHADO não zera o mês (04/12/2026, informada pela IM; documento de regras v4.6,
  seções 4 e 8):** o pilar fica "sem dados" (não pontua, não vira zero, não assume 100%), o **mês continua somando os
  pilares de volume que tem** e o teto dele cai, e o **acumulado do trimestre do SV fica provisório**, com o mês
  nomeado em texto na Supervisão, no Ranking, no rodapé e em Regras > Dados e alertas. Como **o que falta só pode
  somar**, quem **já** bate o gatilho de pontos **mantém a posição oficial e o "Bateu!"**, e quem não bate fica em
  **"Incompleto"**, nunca "-"; sem o gatilho de **volume** o "-" continua. A **ordem** do ranking é provisória. Isso é
  **diferente de mês fechado ausente**, que continua zerando o mês (`mesesIncompletos`): o campo é outro
  (`mesesPilarIncompleto`), de propósito. Detalhe da implementação na seção 7.
- **Os pontos sempre aparecem.** Só status, posição oficial e premiação dependem dos gatilhos (26/10).
  Todas as linhas são numeradas; a posição oficial é só de quem bate os dois gatilhos (27/10).
- **Canal × segmento (28/10; Mini e Mod confirmados em 30/10; no documento de regras v3.6, seção 1):** o motor só vê o canal (Mista, Segmentada ou sem
  canal). O segmento é etiqueta: Segmentada → Mini ou Mod; sem canal → Neutraliza, Eventual, Coke Net ou Virtual; Mista
  não tem. Mini e Mod são o mesmo canal (pilares, ranking, premiação e confronto). Rota sem ajuste fica como na base.
- **Rota virtual só na supervisão (22/12/2026; documento de regras v5.1, seção 1):** rota com canal e
  sem vendedor, atendida só pelo supervisor, listada em `ajustes.json` → **`rotasSoNaSupervisao`** (hoje, T35; só por PR,
  sem formulário, preservada ao publicar). Continua em `dados.rotas` com `soNaSupervisao: true` e **soma no SV, na
  gerência e na Band**; `montarEntrada` não a põe em `pessoas` nem em `medidas`, então ela não tem linha, posição nem
  status. Quem soma linhas de rota na tela (aba Detalhe) tem de juntar `ocultasDoRecorte`. **Não** use `canal: null`
  para isso: rota sem canal sai também da soma do SV.
- **Canal do SV (29/10, ⚠️ pendência 7 do documento de regras):** cada SV aparece em **um canal só**: o do admin (`ajustes.json` → `canaisSV`) ou, sem
  ajuste, o da maioria das rotas da mesa; empate fica fora do ranking, com aviso, até o admin escolher. O SV soma
  **todas** as rotas da mesa que têm canal, dos dois canais, medidas nos pilares do canal dele (`aplicarCanalSV` no
  adaptador); cada rota continua no ranking do canal dela. As rotas **sem canal** ainda ficam fora dessa soma: a
  decisão de 30/10 de incluí-las está no documento de regras (seção 1 e pendência 9) e ainda não foi implementada.
- **Confrontos:** só entre SVs do mesmo canal, em pilar de volume, no máximo 1 desafio recebido por SV.
  O SV vencedor leva +5; quem perde não perde pontos. **As rotas da mesa não recebem o +5 (03/11/2026, informada pela
  Karen; substitui o "+5 para toda a mesa"; no documento de regras v3.6, seção 5):** no motor, rota tem
  `confrontoVencido`, `pontosConfronto` e `bonusPendente` sempre false/0, e o `conferir` acusa `RT_COM_BONUS_CONFRONTO`.
  **O +5 só entra depois do fechamento do mês (30/10/2026):** nos pontos acumulados do SV. No mês aberto o motor
  devolve o vencedor parcial e o bônus em `bonusPendente` (fora de pontos, gatilho, status e ranking), e a tela mostra
  "vencendo · +5 pts no fechamento". O mês conta como fechado já no período de fechamento da API
  (`entrada.fechamento`, de `meta.fechamento`); os meses anteriores do trimestre, sempre.
  **Em prévia o +5 é provisório (05/11/2026, informada pela Karen; documento de regras v3.6, seções 5 e 8):** ele entra
  no dia 1 do mês seguinte e é reapurado a cada rodada, com os números do momento, até o Back Office marcar o flash —
  aí o mês sela e o resultado do confronto congela. É o que o código já faz: `mesFechado` no motor vale para todo mês
  anterior ao de referência, e o gerador regrava os meses em prévia (`fechado.em_previa` + `fechado.regravar`).
  Desempate (confronto e ranking): maior % de Refrigerantes.
- **Troca de apuração entre duas supervisões (17/11/2026; documento de regras v4.0, seções 5 e 8):** quando dois
  supervisores trocam de mesa no meio do trimestre, a apuração de um mês já encerrado pode **mudar de dono** entre as
  duas supervisões. Troca **tudo do mês**: medidas e pontos de cada pilar, pontos dos pilares, o **+5 do confronto**, os
  pontos do mês e o **Refrigerantes** que alimenta os gatilhos (e com ele o acumulado do trimestre). **Não** troca
  código, nome, canal, as rotas da mesa nem os **valores das rotas**. Vale só nos meses declarados e só entre SVs do
  **mesmo canal**.
  **A ordem é a regra:** a troca é aplicada no motor (`trocarApuracaoDoMes`) **depois** de os confrontos do mês serem
  decididos com os dados **verdadeiros** e **antes** da soma do trimestre e do ranking. Trocar antes faria o motor
  reapurar os confrontos com os números trocados e mudar o resultado de quem não tem nada com a troca — medido em
  17/11/2026 nos dados reais: a `Sv. Pa.2#Mista` perderia o +5 que ganhou (24 → 19 pontos em outubro). O vencedor
  registrado do confronto **não muda**; o que muda de dono é o +5.
  Declaração: `frontend/ajustes.json` → **`trocasSV`** (`mes`, `a`, `b`, `motivo`, `solicitado_por`, `autorizado_por`,
  `em`), lida e conferida no formato por `normalizarTrocas` (adaptador); quem recusa canal diferente, SV inexistente,
  SV em duas trocas no mesmo mês e mês sem dado é o **motor** (`RECUSA_TROCA`), sempre com aviso. **Nada fixo no código
  nem na tela:** há teste varrendo o template atrás de SV, gerência ou pessoa do caso real.
  **Transparência obrigatória** (é ajuste manual num mês oficial), sempre com texto e nunca só cor: etiqueta nas duas
  linhas de supervisão (abas Supervisão e Ranking), aviso no detalhe da mesa de que o total exibido não é a soma das
  rotas listadas, nota no cartão do confronto ("+5 pts · para <SV>") e uma linha por troca em Regras > Dados e alertas,
  com motivo, quem solicitou, quem autorizou e quando. Na exportação do fechamento: coluna **"Apuração trocada"** na aba
  Supervisões e a linha da troca na aba Contexto. Os textos saem todos de funções puras do adaptador
  (`etiquetaDaTroca`, `textoDaTroca`, `celulaDaTroca`, `avisoDaMesaTrocada`, `linhasDasTrocas`).
  **Caso em vigor:** `Sv. An.2#Mista` ⇄ `Sv. An.3#Mista` em **outubro/26** — os dois supervisores trocaram de mesa a
  partir de novembro/26. Solicitado pelo **GC de Anápolis em 09/11/2026**, autorizado pela **Carol em 16/11/2026**,
  informado pela **Karen em 17/11/2026**. O `fechado/202610.json` **não é tocado**: outubro continua selado e a troca é
  um ajuste aplicado na leitura. ⚠️ No ranking do **trimestre** uma terceira supervisão pode subir ou descer uma
  posição (os números dela não mudam, só o lugar): pendência 9 do documento de regras.
- **Fechamento oficial só depois do flash de vendas (04/11/2026, informada pela Karen; ⚠️ item 6 das pendências do
  documento de regras):** o mês fechado fica em **prévia** (números ainda mudam, acumulado do SV marcado como provisório)
  até o Back Office marcar, no painel, que o flash daquele mês fechou; só então o resultado congela. Nunca sele por data
  no código. Detalhe na seção 7.
- **Medidas:** Real = até ontem, Online = hoje, Diferença = Real + Online − Meta, % = (Real + Online) ÷ Meta.
  `meta_dia` vem pronta da API — **não recalcule**.
- **Real e Online iguais ao SAC (03/11/2026, decisão da Karen; todo o trimestre desde 16/11/2026):** o gerador lê o Real
  e o Online pela chave da meta, como a story do SAC: mês, agrupador e **rota da meta** (`*_Chave_Meta_SAP`), não a rota
  do cliente. Venda sem chave de meta (mês `210012`, agrupador `--`) fica fora, as rotas `-EV` somem, e o Real de um
  produto só aparece depois que a meta dele é carregada. A META_NEG do cliente continua pela rota do cliente.
  **Outubro passou a ser calculado como novembro em 16/11/2026** (decisão informada pela Karen; documento de regras
  v3.9, seção 8): `M.REAL_PELA_META_DESDE` passou de `"202611"` para `"202610"`, o 1º mês do trimestre, e o incentivo
  inteiro sai pelo mesmo critério do SAC e do flash. O **mecanismo continua de pé** (`M.real_pela_meta` +
  `M.REAL_PELA_META_DESDE`, comparação de texto de 6 dígitos): ele documenta a virada e serve se um mês futuro precisar
  de outro corte — nada de apagar a chave do faturamento do código. A constante entra na assinatura da base do dia
  (`base_dia._config`), então trocá-la força carga completa na rodada seguinte. Outubro estava **em prévia**, então a
  regravação do `fechado/202610.json` entra sozinha na rodada seguinte ao merge; **mês já selado não é reconsultado**.
- **Contrato da API estável:** os campos de `api/v1` descritos em `API.md` não mudam de forma.
- Orçamento, custo dos prêmios e valores de premiação ficam **fora** do painel e do repositório.
  Os **volumes** dos estratégicos têm aba própria (documento de regras v3.6, seção 1: a redação antiga "fora do
  escopo do painel" foi corrigida nessa versão). Desde 02/12/2026 a aba tem **pontos, gatilho e premiação da Band**
  (v4.9, abaixo); o **valor** do prêmio continua fora do painel e do repositório.
- **Quadro de pontuação da Band (23/11/2026, etapa 30, pedido da Karen):** a aba Estratégicos tem, acima da tabela,
  uma caixa por mês do trimestre já iniciado (os fechados e o vigente) mais o **acumulado**, e o detalhe por pilar
  **só do mês vigente**. São as **faixas do incentivo aplicadas ao % de cada pilar da linha TOTAL da própria aba**
  (a empresa inteira, todas as rotas com Real). **Desde 02/12/2026 isso vale premiação** (etapa 34, abaixo). **Nenhuma regra nova:** o cálculo é `pontosBand` no adaptador, que só
  chama `motor.calcPilar` e lê `motor.REGRAS.faixas`; o máximo do mês é nº de pilares × a maior faixa (hoje 4 × 5 = 20)
  e nada disso é digitado na tela. Pilar **sem meta** não pontua, vira "–" e deixa o mês **incompleto** (nunca zero);
  mês fechado ausente, com falha ou sem `totais` no snapshot fica **indisponível** e o acumulado, incompleto — nunca se
  soma rota por rota. O selo do mês fechado é o `estadoFechado` da tela (prévia × oficial); o vigente é parcial.
- **Estratégicos passam a ter pontos, gatilho e premiação (02/12/2026, etapa 34, decisão informada pela Karen;
  documento de regras v4.9, seções 1, 3 e 8):** é **mudança de regulamento**. A frase antiga — "Estratégicos: só
  volume por gerência, sem pontos, gatilhos ou premiação" — **deixou de valer**. **Só a Band pontua:** as gerências
  continuam com volume, **sem pontos, sem status e sem posição**, e a tabela por gerência **não** ganhou coluna de
  pontos. **Só o acumulado do trimestre vale** (os pontos de cada mês continuam aparecendo, porque é assim que se lê
  o acumulado), e o gatilho é de **40 pontos acumulados** sobre os mesmos **5 pilares** da aba, **Missões Guiadas
  incluída**. O mínimo é configuração — `REGRAS.gatilhoPontos.BAND` (padrão do motor, como o `SV: 45` e o `RT: 20`),
  trocável pelo `ajustes.json` → `regras.gatilhoPontos.BAND` e pelo campo **"Mínimo da Band"** da Administração —,
  **nunca escrito na lógica nem na tela**: o teste que varre o template atrás de 17, 20 e 60 fixos passou a varrer o
  **40** também. Quem decide o estado é o motor (**`gatilhoBand`**, função pura, com os textos em `REGRAS.statusBand`);
  o adaptador só entrega o acumulado somado e o `podeSomar` em `pontosBand`. **Três estados, sempre com texto e nunca
  só cor:** **atingido** (acumulado ≥ gatilho), **não atingido** (abaixo **e** não há mais nada a somar) e
  **incompleto** (abaixo e ainda pode somar — falta mês ou pilar, mês do trimestre que nem começou, ou **o mês vigente
  ainda correndo**, que é o caso de hoje). A **assimetria** é de propósito: acumulado que **já** bate o gatilho é
  **atingido mesmo com mês faltando**, porque o que falta nunca subtrai. Na tela, a frase "não vale premiação" saiu e
  deu lugar a quem pontua (a Band), ao que decide (o acumulado) e ao mínimo, com "as gerências não pontuam" no mesmo
  lugar. **Os premiados são os cargos estratégicos** (08/12/2026, etapa 41, decisão informada pela Karen; documento
  de regras v5.0, seção 1): resolve a pendência 13 e é **só documentação** — nada de lista de pessoas, nome de cargo
  ou condição que a decisão não disse. O painel continua mostrando só pontos, gatilho e estado — **nenhum público
  premiado e nenhum valor**. ⚠️ Se há um gatilho **individual** além do da Band ainda não foi dito (pendência 14 do
  documento de regras). Nada mais muda: faixas, pontos de cada mês,
  tabela por gerência, linha TOTAL, abas Rota, Supervisão, Ranking e Confrontos e os gatilhos de SV (45 desde 24/12/2026) e
  Consultor (20, desde 24/11/2026) ficam idênticos.
- **Missões Guiadas nos Estratégicos (30/11/2026, etapa 31, decisão informada pela IM; documento de regras v4.3,
  seções 1, 4 e 8):** a aba passou a acompanhar o pilar, porque os Estratégicos são medidos nos pilares da SV Mista e
  Missões Guiadas é um deles. **Nada novo é apurado:** meta e realizado saem da **mesma fonte das rotas**
  (`fonteDasMissoes` + `linhaDasMissoes`), somados por `r.sv` e por `r.gc` de `dados.rotas` em
  **`missoesEstrat`** (adaptador, função pura) — nenhuma segunda leitura do `missoes.json`, nenhum cruzamento novo.
  A **meta** é `metaPorRota` × **as rotas que têm missão** (rota da API fora do arquivo não soma 10); rota do arquivo
  que a aba não soma (sem gerência no cadastro, ou sem canal) vira **alerta com o código**, nunca descarte em
  silêncio. O bloco entra em `montarEstrat` pela chave **`CHAVE_MISSOES`** e **nunca** vem dos totais da API, que não
  têm o pilar; ele fica **fora** da soma de volume, do **% Refri** e da conciliação, e sai como **inteiro** (é
  contagem de cliente × produto). **Estados**, sempre por extenso na tela: `validada` (outubro, em 100% pelo próprio
  `calcPilar` com `missaoValidada`), `ok`, `sem dados` (mês sem meta em `missoesConfig`) e `indisponivel` — este
  último quando o `missoes.json` **não é do mês pedido** (`anomes`), porque o arquivo é de um mês só e não congela com
  o fechamento. A **conferência** compara a soma das gerências, a das supervisões e a das rotas (Total Band esperado =
  `metaPorRota` × rotas com missão; em 30/11/2026, 2.010 = 10 × 201): diferença é **faixa amarela** e aviso em
  Regras > Dados e alertas, e **nada é ajustado**. No **quadro da Band** o pilar entra como mais um — o máximo passou
  a ser nº de pilares × a maior faixa (**5 × 5 = 25**), calculado, nunca digitado —, e a lista por pilar foi para
  **duas colunas** (`.etppl`) para a aba continuar **sem rolagem** em 1920×1080, 1920×940 e 1366×768. A consulta do
  fechamento e o `.xlsx` seguem as mesmas regras. **Rota e SV não mudam**: a MG das outras abas e `fonteDasMissoes`
  ficaram como estavam (pendências 6 e 7 do documento de regras).
  Na mesma etapa a tabela foi para **13 px** (rótulos de coluna 12 px, linhas de 27 px, altura total 515 px, sem
  rolagem em 1920×1080, 1920×940 e 1366×768), os **rótulos das colunas ficaram centralizados** (`.sl.c`, que já
  existia) e a tabela passou a usar as classes e cores da **aba Supervisão**, inclusive o **quadradinho `.pchip`**
  atrás do %, com o tier vindo de `motor.faixaPontos` (o `% Refri` continua sem quadradinho). A linha TOTAL deixou de
  ter paleta própria e usa a `.trow.gtot` compartilhada. Nenhum número da tabela mudou.

### Campari Club (fonte de verdade: `painel-campari/docs/regras.md`, v1.19 de 22/12/2026)

- **Motor único, como no Q4:** % do mês, trava, soma, ordem, posição, gatilho, mínimo de volume, posição oficial,
  status e meta dia de cobertura só em `painel-campari/src/motor.js`. O adaptador lê a API e entrega; a tela só lê o resultado.
- **Gatilho de Skyy:** cobertura de **Skyy**, média simples dos % de **novembro e dezembro**, mínimo **100%** no valor bruto
  (99,99999% não bate; a tela trunca, o cálculo não arredonda). Outubro nunca entra. Em novembro o gatilho é
  **parcial** (só novembro). `REGRAS.gatilho = { meses: [11, 12], minimo: 100 }`; na linha, `gatilho` (é o "% Médio").
- **Mínimo de volume de Aperitivo (v1.11, seção 2.2; etapa 4K, que substitui o gatilho por média da 4H):** o % de
  Aperitivo do **mês vigente** — o mês de referência da API (`mesGatilho`), **nunca** o escolhido no seletor da tela —,
  no mesmo % do ranking (`percentualMes` + `aplicarTrava`: 130% em outubro e novembro, dezembro sem trava), tem de
  chegar a **100%** no valor bruto (99,99999% não bate). **Não é média nem soma:** a soma dos % (out + nov + dez) é só
  a pontuação do ranking. Sem `parcial`. Mês vigente sem fonte dá **indisponível** ("volume indisponível"); meta nula
  ou ≤ 0 dá **indisponível** ("sem meta de volume"), nunca 0 nem 100. `REGRAS.minimoVolume = { minimo: 100 }` (sem
  `meses`), função `minimoVolume`; na linha, `minimoVolume`. Na linha agrupada do Ranking GC o % é o da soma das
  gerências (como no ranking).
- **Dois pilares (`gatilhoPilares`, etapas 4H e 4K):** junta os dois em `{ batido, indisponivel, motivo }` — batido só
  com os dois batidos; indisponível quando falta algum e nenhum falhou com valor. Na linha, `gatilhoPilares`. É ele que
  decide a coluna RANK e o "Bateu!" (`numerarOficial` e `statusLinha` leem `gatilho` + `minimoVolume`).
- **% de cobertura** = (realizado + online_hoje) ÷ meta, bruto; `online_hoje` null conta 0. Meta de cobertura null ou
  ≤ 0 dá % **null** (nunca 0 nem 100), com o motivo "sem meta de cobertura". Os blocos `cobertura` de supervisão e
  gerência da API entram **como estão** (meta só das rotas com meta; realizado e online de todas as rotas) — decisão
  de 08/11/2026, nunca recalcular a soma.
- **Fonte da cobertura é diferente da do volume (premissa P1):** o mês de referência vem dos blocos `cobertura` da API
  **inclusive no período de fechamento** da API, quando o volume já vem do `fechado/`. Mês anterior vem do
  `fechado/AAAAMM.json`, que **desde 11/2026 traz a cobertura** (coluna `cobertura` por rota e bloco
  `totais_cobertura`, nos mesmos moldes do volume; pendência 10 resolvida, etapa 4P). A porta única disso é
  `coberturaDoFechado` no adaptador: ele lê a coluna pelo **nome** em `campos` (nunca por posição fixa), tira **GC e
  Total Band só dos totais** (nunca da soma das rotas) e o **SV da soma das rotas da mesa** (meta só das rotas com
  meta; realizado de todas), com online 0 e sem meta dia. Arquivo sem a coluna, sem `totais_cobertura` ou sem o
  produto continua devolvendo `null`: o mês fica "cobertura indisponível", sem gatilho e sem posição oficial, com
  aviso — nunca um valor adivinhado.
- **Troca de SV num mês (v1.17, seção 3.1; etapa 4Q; decisão da Karen de 16/11/2026):** `frontend/ajustes.json` →
  `campari.trocasSupervisao`, lista de `{ "mes", "sv_a", "sv_b", "autorizado_em" }` com códigos de SV **da API**
  (`SV.AN.2`) e **sem nome de pessoa**; hoje uma troca, outubro, `SV.AN.2` ↔ `SV.AN.3`, autorizada em 16/11/2026. O
  painel só lê o **publicado**; a chave entra **só por PR** (não há formulário: edite à mão, mantendo um único objeto
  JSON) e a Administração do Q4 a preserva desde a 4R. Troca o **% do ranking** do mês (o `pctTravado`, já com a
  trava) entre as duas linhas, nos dois sentidos, inclusive o "sem valor"; o motor (`trocarPercentualDeMes`) roda
  **antes** de ordenar, e % Acum., posição, posição oficial e status saem com o valor trocado. **Não troca** Meta,
  Real, Dif., % do mês nem nada da Skyy, e não mexe no gatilho, no mínimo de volume, no GC, no Total Band nem no
  Consultor. Validação (nunca adivinhar): mês da vigência, SVs diferentes, data AAAA-MM-DD, SV em duas trocas do
  mesmo mês derruba **todos** os itens envolvidos, as duas SV existem na API do mês e estão no **mesmo canal** do
  ranking; item inválido é ignorado com aviso em Regras > Dados e alertas; chave ausente, nada e sem aviso. Na tela,
  a **tag "troca out"** ao lado do código das duas SV (etapa 4S, regras v1.18: `tagsDaTroca` no adaptador dá a
  etiqueta e o tooltip, do ajuste; a coluna Out fica **sem marcador**) e a nota de `notasDasTrocas` abaixo da
  tabela da Supervisão do canal da troca.
- **Posições premiadas** (só para decidir o status, nunca para mostrar prêmio): `REGRAS.premiadas = { gc: 6,
  svMista: 12, svSegmentada: 3 }`, padrão do motor como o `gatilhoPontos` do Q4 — a regra em vigor não depende de
  arquivo que pode faltar. Nada fixo em lógica nem em texto. **Prêmios não aparecem em lugar nenhum do painel.**
- **Status (v1.14):** **três selos**, todos em `motor.STATUS` (a tela não escreve nenhum): **"Bateu!"** só com os
  **dois pilares** batidos (gatilho de Skyy **e** mínimo de volume de Aperitivo) **e** posição oficial ≤ limite do
  nível; **"Bateu, fora do ranking"** com os dois pilares e posição oficial além do limite (o caso que até a v1.13
  era "-", com o motivo "suba N posições", que não mudou); "-" em qualquer outro caso. Motivos exatos, só no motor (`MOTIVOS` + `gatilhoPilares` +
  `statusLinha`): "dentro das premiadas", "cobertura em X%: precisa de 100%", "volume em X%: precisa de 100%",
  "cobertura em X% e volume em Y%: precisam de 100%" (X e Y truncados em 1 casa), "suba N posições" ("suba 1 posição"
  no singular), "cobertura indisponível", "sem meta de cobertura", "volume indisponível" e "sem meta de volume" (os dois
  indisponíveis: unidos por " e "). **Desde a v1.6 (09/11/2026) o motivo não aparece na tela:** a coluna Status das
  tabelas de ranking mostra só o selo, e o motivo continua calculado no motor. **Desde a v1.14 (10/11/2026, etapa 4N) a tela volta a numerar todas as
  linhas:** a coluna **"RANK"** mostra a posição do ranking (`pos`) de cada linha e a **linha inteira fica azul**
  quando tem "✓ Bateu!" — o conceito do ranking do Q4. A **posição oficial** (`numerarOficial`, só de quem bateu os
  dois pilares) continua calculada e é ela que decide o "Bateu!" contra o limite de premiadas; ela **não aparece na
  tela**. A coluna "Pos." segue fora das tabelas (v1.10) e a ordem continua a do % Acum. de Aperitivo. Por isso uma
  linha azul pode ter RANK maior que o limite de premiadas (⚠️ premissa da seção 5 das regras, que **não vai para a
  tela**). ⚠️ Pendência 26b (meta de volume nula deixa o mínimo indisponível) é a única premissa que
  sobrou; as pendências 24, 25, 28 e 29 foram resolvidas na v1.11.
- **Pendência não vai para a tela (v1.12, seção 10; etapa 4L, decisão da Karen de 10/11/2026):** a lista
  "Dados e alertas" da aba Regras (`alertasDaTela`) tem **só alerta de dado** — API indisponível, dados simulados,
  produtos não publicados, cobertura ou volume de um mês indisponível, mês em prévia, mês que ainda não começou,
  supervisão fora do ranking e avisos da carga. Nenhum texto dela cita "pendência" nem "premissa" (nem o motivo do
  mês de cobertura fechado, que diz só "não traz cobertura" quando o arquivo realmente não traz), e há teste varrendo a lista. As premissas a confirmar
  ficam na seção 10 das regras e no checklist do PR; o cálculo delas **não muda** (meta dia de volume só com o Real;
  meta de volume nula deixa o mínimo indisponível). Alerta novo: só de dado, e sempre em `alertasDaTela`.
- **Meta dia de cobertura** (calculada no painel, ao contrário da de volume): (Meta − Real) ÷
  `calendario.dias_uteis_restantes`, com o Real até ontem; **travada** (não desconta o Online, não muda durante o dia).
  Real ≥ Meta dá 0; 0 dias restantes dá a diferença total; exibida como **inteiro arredondado para cima** (cliente não
  se divide), com tolerância de 1e-9. A meta dia de **volume** vem pronta da API e **não se recalcula**.
- **Exibição da meta dia (v1.4, 09/11/2026; pendência 15 resolvida):** a meta dia de **volume** mostra **0** quando o
  Real passou da Meta e **0** quando a API publica valor negativo (ela publica: em 09/11/2026 havia 7 blocos
  negativos, iguais aos do SAC); não numérica (API em fechamento) vira "—". Isso é **exibição**, e mesmo assim mora no
  motor (`metaDiaVolume`), nunca na tela; o adaptador guarda o valor de origem em `metaDia` e o exibido em
  `metaDiaExib`, e o "Hoje" colorido compara com o **exibido**. A comparação usa só o Real (sem o Online) — premissa
  em aberto (pendência 22), registrada só no documento de regras e no checklist desde a v1.12.
- **"Hoje" colorido:** Online > 0 **e** Online ≥ Meta dia (`hojeAtingiu` no motor; pendência 17, confirmada em
  08/11/2026). Meta dia 0 com Online > 0 colore; meta dia nula (API em fechamento) não colore.
- **Consultor (rota)** aparece sem ranking, sem gatilho e sem status, e a aba lista **só as rotas `tipo: "normal"`**
  (decisão da Karen, 09/11/2026): `neutraliza` e `virtual` ficam fora da lista mas continuam somando no SV, então a
  linha "Total da mesa" pode ser maior que a soma das linhas visíveis — a tela conta quantas ficaram fora
  (`rotasDaMesa` + `textoDasOcultas`). Rota em `ajustes.json` → `rotasSoNaSupervisao` (a lista do Q4; hoje, T35) sai
  como `virtual` mesmo que a API a publique `normal` (22/12/2026, regras v1.19). **Total Band** (`resumo.json` → `empresa`) tem os
  números e o acumulado de cobertura, mas não tem posição oficial nem status (a empresa não tem apuração própria).
  Na tela a linha mostra só **"Total Band"** (o "· Diretoria e GP" saiu na etapa 4F) e, desde a **etapa 4L**
  (regras v1.12, seção 7; pedido da Karen de 10/11/2026), a célula **"% Acum." do Aperitivo** mostra a **soma dos %
  mensais da empresa** no lugar de "—": o mesmo `tabela.aperitivo.soma` das outras linhas, calculado pelo motor
  (`apurarMeses` → `somaRanking`, com a trava do mês) sobre os números da empresa — nunca a média nem a soma dos %
  das gerências (⚠️ premissa da seção 7), e nada somado na tela. Mês sem % deixa a soma **incompleta**, como nas
  linhas. O Total Band continua **sem RANK, sem status e fora da ordenação**.
- **A tela (Etapa 4, mockup de 08/11/2026):** cinco abas — Ranking GC · Supervisão (uma tela só, Mista ⇄ Segmentada) ·
  Consultor · Detalhe do mês · Regras. Palco de 1920 px com o `fit()` do Q4 (copiado, não importado), que desde a
  etapa 4M pede a escala ao adaptador (`escalaDoPalco`, pura: `min(largura ÷ 1920, altura ÷ altura-base)`, com
  `CONFIG.palco = { largura: 1920, alturaBase: 930 }`) — **nenhum número de escala na tela**. Abas em
  `top:148px`, vistas em `top:198px / bottom:48px`, rodapé em `bottom:10px`. As tabelas de ranking têm **18 colunas**
  em outubro e novembro e **20 em dezembro** (a coluna Dez e o "% Nov"; etapa 4F — uma a menos desde a 4J, que tirou
  a "Pos."; a que sobrou tem o cabeçalho "RANK" desde a 4K), cabem **sem rolagem horizontal**, com corpo de 14 px, cabeçalho de 13 px e linhas de 3 px de
  respiro (`.tb.rk`, etapa 4B) — nenhum texto abaixo de 13 px no palco. Com
  isso as 12 linhas agrupadas e o Total Band cabem no Ranking GC **sem rolagem** em ~1920×940 e em 1366×768; desde a
  etapa 4G as listas longas (Supervisão, Consultor e a visão Supervisão do Detalhe) são paginadas de 15 em 15, a visão
  Gerência do Detalhe cabe inteira (etapa 4I), e **nenhuma aba rola**. A **altura-base de 930** (etapa 4M, regras
  v1.13, seção 7; ⚠️ pendência 30) é o que garante isso também em janela mais baixa que 16:9 — a altura-base de 720
  deixava a Supervisão e o Consultor rolando ~1 cm no notebook. A medição de 10/11/2026 (escala 1) deu, por aba:
  Ranking GC 797 · Supervisão Mista 905 · Consultor 925 (o maior) · Detalhe Gerência 862 · Detalhe Supervisão 844;
  acima de 940 a janela maximizada (1920×940) começaria a encolher, então a altura-base fica entre 925 e 940. A
  lista "Dados e alertas" da aba Regras (`.al`, tamanho variável) é a exceção conhecida: pode rolar, e já rolava. O seletor "Mês de referência" vale no Ranking GC **e** na
  Supervisão, troca só Meta, Real, Dif e o % do mês, e mês sem dado fica desabilitado (`mesesDoSeletor`). O **mês
  vigente** é outra coisa: é o mês de referência da API (`mesesDoSeletor(...).referencia`), e é ele — nunca a escolha
  do seletor — que decide as colunas que só existem em dezembro e em qual coluna fica o quadradinho do Aperitivo.
  O conteúdo de todas as tabelas é **centralizado**, inclusive a coluna de identificação (etapa 4F).
  **Nenhum número de regra é digitado na tela** (gatilho, trava e posições premiadas saem de `motor.REGRAS`) e
  **nenhum prêmio aparece em lugar nenhum** — há testes varrendo o template e o HTML gerado.
- **Ajustes visuais das tabelas de ranking (Etapa 4B, v1.6, seções 5 e 7; decisão de 09/11/2026):** só apresentação,
  no Ranking GC e na Supervisão. Status só com o selo; **sem legenda** e sem o aviso "N fora do ranking" nessas duas
  telas (o aviso continua em `alertasDaTela` → Regras > Dados e alertas); blocos coloridos no padrão do Q4 —
  Aperitivo laranja e Skyy azul, título em tom escuro e células em tom bem claro, pelo `<colgroup>`; **Dif. negativa
  em vermelho** (`--negv`, o vermelho do Q4) nas quatro abas que mostram Dif., e o laranja fica só no `.tv` (o % real
  antes da trava); **quadradinho verde/vermelho** no "% do mês" e no "% Acum." de Skyy, pela função pura
  `corDoPercentual` do motor (verde com o valor **bruto** ≥ `REGRAS.gatilho.minimo`; `null` sem valor não desenha
  nada) — Aperitivo não tem quadradinho; fonte das duas tabelas 1 px menor (`.tb.rk`, corpo de 14 px), nada abaixo de
  13 px. Os valores de cor são **copiados** do `painel-q4/src/app.tpl.html` (o Campari não importa nada do Q4).
- **Gerência comercial agrupada do Ranking GC (v1.6, seção 4 e pendência 24; etapa 4C):** o Ranking GC tem **12
  linhas** no lugar das 16 gerências da API. Quem soma com quem está em `CONFIG.gruposGC` do adaptador (`G1`, `G2`,
  `G3`, `AP`, `AT`, `AN`, `RV` e `SL` sozinhas; `UR_RI`, `IT_MO`, `PA_DI` e `GU_PO` com duas), nunca fixo na lógica:
  gerência publicada fora do mapa vira linha própria, com aviso. A linha **soma** meta, real, online e meta dia das
  gerências do grupo (`motor.somarGrupo`) e só depois calcula — o % é o da soma, **nunca a média dos %** —, e trava,
  soma do ranking, gatilho, posição, posição oficial e status são as mesmas funções do motor. Mês que falta em alguma
  gerência do grupo deixa o mês indisponível e a linha incompleta. **`dados.gc` são as linhas agrupadas (com ranking) e
  `dados.gcApi` as 16 gerências da API (sem ranking)**, usadas pelo filtro de gerência e pelo Detalhe do mês, que não
  mudaram. Premissas ⚠️ a confirmar com a Karen: "Bateu!" nas 6 primeiras entre 12 linhas, e a M. Dia de volume do
  grupo como soma das metas dia publicadas.
- **Cor dos dois blocos (etapas 4C a 4F, 09/11/2026):** **Aperitivo** — `--ap-tit` é o laranja do SAC (`#E07B41`),
  no título do bloco e nos cabeçalhos das colunas, com texto escuro (`--ap-tit-fg`, porque branco sobre esse laranja
  dá 2,97:1); o **corpo** é `--ap-cel`, o mesmo laranja **a 18%** (escolha da Karen entre cinco tons medidos):
  `rgb(46,44,57)` na tela, branco 13,7:1 e Dif. negativa 8,1:1. Nesse tom o corpo quase não tem cor — o laranja do
  bloco vive no título e nos cabeçalhos. **Skyy** — `--sk-tit` é o azul escuro `#061C4D`, também nos cabeçalhos das
  colunas (`hd-sk`), com texto claro `--sk-tit-fg` (14,1:1); o corpo segue em `rgba(29,123,255,.20)`.
  **Mês travado mostra só o limite** (decisão da Karen de 09/11/2026, no PR da etapa 4D, onde o item foi chamado de
  "etapa 4F"): o % real do mês, que aparecia em laranja ao lado (`.tv`), saiu da tela; o motor continua devolvendo
  `pct` e `travado` e o `.tv` e o `--laranja` saíram do CSS. A v1.7 do documento de regras já não descreve aquele
  número.
  **Comentário de CSS mal fechado apaga a cor em silêncio** (aconteceu em 09/11/2026 com o bloco Skyy): há um teste
  que varre o CSS do template e do HTML gerado atrás de comentário sem par e de chave desbalanceada.
- **Ajustes de tabela (etapa 4F, v1.7, seção 7; decisão de 09/11/2026):** só apresentação e rótulos — nenhum número
  muda. Conteúdo **centralizado** em todas as tabelas das quatro abas, inclusive a coluna de identificação (a regra
  `text-align:left` do `.l` saiu; a classe ficou só como marca da coluna). A coluna **Dez** do Aperitivo só existe
  quando o mês vigente é dezembro (`mesesAp`, de `R.meses`), com `colspan` e `<colgroup>` acompanhando. Rótulos:
  "Soma" → **"% Acum."** no Aperitivo e "% Acum." → **"% Médio"** no Skyy (só texto de tela: os campos `soma` e
  `acumulado` do motor não mudam, e o gatilho continua sendo a média simples de novembro e dezembro). Os números do
  Aperitivo saem da condensada grande (`.n` / `.n.g`, que saiu do CSS) e ficam na fonte da tabela. **Quadradinho do
  % de Aperitivo** só na coluna do mês vigente, pela função pura `corDoPercentualAperitivo(valor, mes)` do motor —
  regra **diferente** da de cobertura: o limite é o da **trava do mês** e, no mês sem trava, o
  `REGRAS.corAperitivoSemTrava` (pendência 25, confirmada na v1.11); o "% Acum." e as colunas dos
  outros meses não têm quadradinho. O Consultor e o Detalhe do mês passam a usar as mesmas cores e os mesmos
  quadradinhos das tabelas de ranking, pelas classes que já existiam (nenhum CSS novo).
- **Navegação por páginas (etapa 4G, v1.7, seção 7; decisão de 09/11/2026):** só apresentação — **15 linhas por
  página** (`CONFIG.linhasPorPagina`) na Supervisão (uma paginação por canal), no Consultor e na visão Supervisão do
  Detalhe, com
  os botões `‹ 1 2 ›` no rodapé da tabela (atual em vermelho, setas desabilitadas nos extremos, nenhum botão quando
  cabe numa página só) e **sem rolagem** dentro de nenhuma aba. A conta é a função pura `fatiar` do adaptador; a
  linha de total fica **fora** da contagem e se repete em todas as páginas. O **Consultor abre em "Todas"**
  (`rotasDoConsultor`, que também dá o rótulo do total: Total Band, da gerência ou da mesa). Trocar aba, canal, mês
  ou filtro volta à página 1; a página não é lembrada ao recarregar. O Ranking GC (12 linhas) cabe numa página e
  continua sem botões. **Detalhe do mês (etapa 4I, v1.9, seção 7; pendência 27 resolvida em 09/11/2026):** a visão
  **Gerência não é paginada** — 16 linhas e o Total Band numa tela só, sem botões — e a visão Supervisão continua em
  páginas de 15 (uma paginação por visão: `det:gc` e `det:sv`; trocar a visão volta à página 1). Quem escolhe é a
  função pura `paginaDoDetalhe` do adaptador, que só decide o tamanho e chama `fatiar`; as visões sem paginação ficam
  em `CONFIG.detalheSemPaginacao` (`['gc']`), nunca na tela. A visão Supervisão do Detalhe **não** tem linha de total
  (como desde a 4G). A pendência 28 (texto "GATILHO ≥ …" no título do bloco Aperitivo) foi resolvida na v1.11:
  o texto saiu do cabeçalho na etapa 4K.
- **Desempate** (confronto nenhum aqui, só ranking): ordem alfabética do código em minúsculas, texto simples
  (`sv.g2.10` antes de `sv.g2.2`).
- **Privacidade na tela e no PR:** só códigos de rota, SV e gerência; nunca nome de vendedor, supervisor ou cliente.

## 6. Armadilhas

- **A main anda sozinha.** O workflow "Atualizar dados" comita em `api/` a cada 15 min, de segunda a sexta,
  das 07h às 18h45 (Brasília). Antes de marcar um PR como pronto, `git fetch` e atualize a branch.
- **`api/v1/` não se edita à mão** e saídas locais do gerador nunca são comitadas.
- **O botão "Atualizar dados" do `servir.py` grava em `api/`.** O `POST /atualizar` roda `gerar.py --forcar`
  sem `--saida`, ou seja, no destino padrão, que é a pasta publicada. É a forma mais fácil de sujar a árvore
  com 200+ JSONs sem perceber. O mesmo vale para `gerar.py` rodado sem `--saida`.
- **O id do SV leva o canal do SV** (`svKey`: "Sv. An.1#Mista"). Ajuste que muda o canal do SV (escolha do admin ou
  nova maioria das rotas) faz o confronto cadastrado com o id antigo não valer: a tela mostra "canal ajustado" (`confrontoInvalidadoPorAjuste`), sem apagar.
- **`trocasSV` não tem formulário na Administração.** Ela entra à mão no `frontend/ajustes.json`, por PR. Publicar pelo
  botão da Administração **não a apaga**: o Q4 copia sem mudar as chaves que não gera (`ajustesParaPublicar`, etapa 4R).
  Mexer nisso sem o teste "a Administração não edita as trocas e nunca as apaga ao publicar" quebra em silêncio.
- **`frontend/ajustes.json` só entra por PR** (botão "Publicar no GitHub (PR)" da Administração; a chave `campari`,
  do Campari Club, não tem formulário e é editada à mão no PR, só ela e o `atualizado_em`). Ele não
  existe no repositório enquanto ninguém publicou ajustes, e o painel registra um 404 dele no console —
  é esperado e inofensivo.
- **A Administração do Q4 preserva as chaves que ela não gerencia (16/11/2026, etapa 4R).** Publicar (ou baixar)
  parte do `ajustes.json` publicado que o painel leu (`publicadoBruto` de `carregarAjustes`) e só troca as chaves que
  o formulário gera; toda outra chave é copiada sem mudar nada (`ajustesParaPublicar` no adaptador — sem lista de
  chaves a preservar). A chave **`campari` é do painel Campari Club**: o Q4 não a lê e não avisa dela
  (`CAMPOS_OUTROS_PAINEIS`); chave realmente desconhecida continua com aviso. `missoes` também não é editada pela
  Administração e era apagada a cada publicação até esta etapa. Chave nova de outro painel no `ajustes.json`:
  acrescente-a a `CAMPOS_OUTROS_PAINEIS` para o Q4 não acender a faixa amarela.
- **`frontend/ajustes.json` tem de ser UM único objeto JSON.** Em 29/10/2026 ele ficou com dois e três objetos
  seguidos (texto colado depois do antigo, no editor do GitHub) e o painel ignorou o arquivo em silêncio. Hoje,
  ilegível (ou HTTP ≠ 200/404), nenhum ajuste publicado vale e o painel mostra uma **faixa vermelha** em todas as abas;
  valor inválido dentro de um arquivo válido vira **faixa amarela** e aviso em Regras > Dados e alertas.
- **Precedência dos ajustes (29/10/2026):** padrão < `ajustes.json` publicado < navegador, **item a item**
  (`carregarAjustes` no adaptador). O navegador (`localStorage["q4_ajustes"]`, formato 2) guarda **só o que difere do
  publicado**; ao abrir, o que ficou igual ao publicado sai sozinho. Para limpar o navegador: Regras > Administração >
  "Descartar todos os do navegador (usar o publicado)", ou apagar a chave `q4_ajustes` do localStorage do site.
- **Administração em tópicos (05/11/2026, etapa 15):** cabeçalho fixo (título, "Publicado: <data>", chip das alterações
  para publicar, que abre a lista, e os botões `adm-salvar`, `adm-publicar`, `adm-baixar`, `adm-descartar`, `adm-sair`),
  "Como publicar?" recolhido, e seis abas: Resumo · Confrontos · Pilares do mês · Canal das rotas · Pontuação e regras ·
  Fechamento do mês (flash de vendas + consulta). Todos os tópicos ficam no DOM e só o ativo aparece: um campo de outro
  tópico continua valendo no `lerAjustes`. Contagens e estados (Resumo, selos, mês dos confrontos, resultado do
  confronto, pilares do mês, pendências de canal) saem de funções puras do adaptador (`estadoMesApi`,
  `estadoPilaresMes`, `estadoMesesFechados`, `contagensCanal`, `pendenciasCanais`, `estadoMesConfrontos`,
  `resultadoConfrontoAdmin`, `pilaresDoTopico`, `contagemPorTopico`); o resultado do confronto é o do motor
  (`RES.confrontos`). Confrontos: mês anterior ao de referência (ou o de referência no período de fechamento da API) é
  **só leitura**; mês corrente e futuro aceitam cadastro só com os 5 pilares configurados.
  **Canal das rotas em lista empilhada (06/11/2026, etapa 21):** todos os SVs, um bloco por SV (código, nome da API,
  canal do SV e as rotas), com rolagem dentro da lista (`ajustarListaCanais`); a busca filtra a lista (`listaCanais` no
  adaptador). Texto explicativo de todo tópico fica recolhido (`sobre(...)`, fechado por padrão); avisos e alertas
  nunca entram nele.
- **A senha do admin existe só como hash** (SHA-256) dentro do HTML. Ela evita mudança por engano; não é
  proteção forte e nunca deve ser escrita em texto claro em lugar nenhum.
- **`.env` nunca é versionado** (já está no `.gitignore`). Nunca imprima credenciais. Se a autenticação no
  Datasphere falhar, pare e avise em vez de tentar contornar.
- **Dados de clientes e de pessoas** estão nos JSONs da API (nomes e códigos de clientes, nomes de vendedores
  e supervisores). Não os copie para fora do repositório, para issues, PRs ou capturas de tela.
- Use fixtures sintéticas, com nomes fictícios, em todo teste novo.
- **Fonte e fundo do Campari:** o `painel-campari/src/assets/fonts.json` tem **só Barlow Condensed 800** (~28 KB);
  onde o mockup pedia os pesos 600 e 700, o painel usa o 800. O fundo é `src/assets/campari-fundo.jpg`, embutido em
  base64 pelo build (`center top / 100% auto no-repeat` sobre `#02306B`; a largura é a **do palco**, não 1920 px
  fixos — etapa 4O, porque desde a 4M o palco pode passar de 1920 px lógicos em janela baixa e sobrava azul liso nas
  laterais): a arte traz logo, letreiro e faixa de meses nos primeiros ~148 px, e **nada é desenhado por cima deles**.
  No `build.py` a linha do fundo escreve `100%%`, o escape do `%`-formatting do Python; com `100%` o `% a` consome o
  argumento do base64 e o CSS sai quebrado, sem erro nenhum no build. Sem o arquivo, o build cai para o azul sólido e
  avisa — o painel continua funcionando. A imagem de 09/11/2026 veio em 1568 × 777 e é ampliada para 1920 (pendência
  23). Trocar a arte: grave o `.jpg` novo, rode o build e comite **imagem e HTML gerado** juntos.
- **Fontes:** o painel usa Inter (`--ff`) em todas as telas, sem baixar nada. Só entram no HTML as fontes da lista `manter`
  do `painel-q4/scripts/build.py` (base64 de `painel-q4/src/assets/fonts.json`): Anton 400 e Barlow 800 itálico do letreiro
  e Barlow Condensed 800 dos números da aba Confrontos (`--cf-num`). Nunca carregue fonte de site externo; fonte nova entra
  no `fonts.json` (woff2, subset latino, licença livre) e na lista `manter`. Cada peso custa uns 28 KB no HTML.
- **Layout de tela (feito para print):** o palco tem 1920 px de largura e a altura da janela (`fit()`); o cabeçalho é
  compacto (logo, letreiro e dados numa faixa; abas e filtros em `top:102px`) e as abas ficam em `.view` (top 150, bottom
  48). Confira sempre na **janela maximizada do navegador** (~1920×940) e em 1366×768, não só em 1920×1080 de tela cheia.
  Cabeçalho, rodapé e `.panel` são comuns a todas as abas: mude-os só em PR próprio. A aba Confrontos
  (cartões de duelo) tem de caber sem rolagem com 17 confrontos (legenda no rodapé); a distribuição, as contagens e o estado de cada
  confronto vêm de funções puras do adaptador (`distribuirConfrontos`, `resumoConfrontos`, `estadoConfronto`,
  `larguraBarra`, `lugarEtiquetas`), e o CSS dela fica todo sob `#v-confrontos` e classes `cf*`. Detalhes no
  `painel-q4/README.md`.
- **A publicação no Pages tem três tentativas (24/11/2026).** O `actions/deploy-pages` consulta a lista de artefatos
  da própria rodada **uma vez só** (`src/internal/api-client.js` → `getArtifactMetadata`) e falha na hora se o
  `github-pages` recém-enviado ainda não aparecer nela; **nenhuma versão da action repete essa busca**, nem a v5 (lá o
  backoff é do acompanhamento do deploy já criado, e as entradas `timeout` e `error_count` também valem só para ele).
  Desde 16/11/2026 essa listagem passou a vir atrasada e em 24/11/2026 derrubou 66% das publicações — dados commitados
  em `api/` e site parado, sem ninguém perceber, porque a tela mostra o `atualizado_em` do dado **publicado**. Por isso
  o `deploy-pages.yml` chama a action até **3 vezes**, com 20 s e 40 s de espera (`ESPERA_2` e `ESPERA_3`, no `env` do
  job), e **só a última tentativa derruba a rodada**; o resumo da rodada diz em que tentativa o site saiu. O **upload do
  artefato continua sendo um só**: subir `github-pages` duas vezes na mesma rodada dá conflito de nome.

## 7. Virada de mês

- O mês de referência vem da API (`index.json` → `mes_referencia.anomes`); não há mais `CONFIG.mes`. `CONFIG.ano`
  é o ano do trimestre. Mês sem os **5 pilares** em `CONFIG.pilaresConfig` (lista vazia ou só os pilares 1 a 3;
  `pilaresDoMes` devolve null): o painel mostra "Pilares de <mês> ainda não configurados" e não calcula pontos nem
  ranking (desde 03/12/2026 os três meses do Q4 têm os 5, então nenhum mês do trimestre está nesse estado); como mês
  fechado, ele deixa o acumulado do SV "incompleto". Nunca calcula com parte dos pilares. API fora do
  ar: base embutida só no mês dela, rotulada "base embutida (outubro)"; em outro mês, aviso e nada calculado. Nunca
  mostrar um mês como se fosse outro.
- **Pilares de novembro e dezembro (29/10/2026):** os pilares 1 a 3 do Back Office estão no `CONFIG` (Mista: Sabores,
  Retornáveis, Missões Guiadas; Segmentada: Sabores, Refri Single, Powerade; "Volume Individuais" = Refri Single).
  **Novembro já tem os 5:** os coringas 4 e 5 são os mesmos de outubro (Mista: Sucos e Powerade; Segmentada: Sucos e
  Missões Guiadas), decisão informada pela Karen em 04/11/2026. **Dezembro também, desde 03/12/2026** (etapa 35,
  decisão informada pela Karen): os coringas 4 e 5 repetem os de novembro, então os **três meses do Q4 têm os mesmos 5
  pilares em cada canal, na mesma ordem** — a ordem é a da tela. Os coringas do admin (`ajustes.json` → `pilares`, sem
  mês) só **trocam** os 4 e 5 do mês de referência quando ele já tem os 5 no `CONFIG`; nunca completam um mês sozinhos.
- **Missões Guiadas: publique a base de elegíveis ANTES DO DIA 1** (passo manual, 18/11/2026). Ela é montada à mão,
  não existe em modelo nenhum do Datasphere e entra por PR em `backend/dados/missoes/AAAAMM.csv` (CSV `;`, UTF-8,
  cabeçalho `missao;cod_produto;cod_cliente`, com a 4ª coluna `medida` opcional, uma linha por par elegível).
  Enquanto ela não estiver na `main`, o
  gerador grava um `missoes.json` **sem missões**, com a razão, e o pilar fica "sem dados" para todo mundo: não
  pontua, não vira zero e **nunca herda o número do mês anterior**. Conferir depois do merge: o log da rodada diz
  quantos pares entraram e quantas linhas foram ignoradas, e o painel repete isso em Regras > Dados e alertas.
  Para testar sem pôr o arquivo no repositório: `python scripts/gerar.py --base-missoes <pasta> --saida <fora>`.
- **Missões Guiadas** deixa de ser validada em 100% a partir de novembro. A fonte de **novembro** está definida
  desde 10/11/2026 (`CONFIG.missoesConfig` + `api/v1/missoes.json`; seção 5), então o mês volta a ter os 5 pilares
  valendo. **Dezembro pontua desde 08/12/2026 (etapa 37).** A base do mês tem **quatro** missões ("Traga de Volta",
  "Aumente a Família", "Digital · pedido no BandToGo" e "Mesa de Fim de Ano"; 7.035 pares elegíveis, 6.157 clientes
  distintos, 29 a 41 pares elegíveis por rota — mediana 35 —, as **201 rotas com canal** alcançadas) e **as quatro
  contam**, com **meta 18 por rota** (decisão da Karen informada em 03/12/2026; SV, gerência e Band somam as rotas que
  entram — 18 × nº de rotas, nunca 18 fixo num nível acima; no Total Band, 201 × 18 = **3.618**). As quatro missões e
  o 18 **andam juntos**: configurar três com meta 18 penalizaria toda rota com um número que parece certo, então é
  tudo ou "sem dados" — e o gerador é tudo-ou-nada (abaixo). A missão **Digital não é medida por cobertura de produto**, e
  sim pela **origem do pedido**: a coluna é **`ORIGEM_Pedido`** do `AM_FAT_BND_ANALISE_META` (Edm.String, rótulo
  "Origem"; valores no modelo em 08/12/2026: `Attende`, `B2B`, `Coke ToGo`, `Cokenet`, `EDI`, `Infocom`,
  `Pedido Basis`) e o valor do Band ToGo é **`B2B`**, confirmado **por reconciliação** com a planilha do Back Office
  (corte da manhã de 08/12/2026: **321 realizações em 154 rotas**, os dois números exatos) — `Coke ToGo` daria 432 em
  172 rotas, então **nunca se deduz esse valor pelo nome**. Não confunda com `FL_DIGITALIZADO_B2B_Clien`, que é
  atributo do cliente, nem com `META_B2B`, que é medida de meta, nem com `FONTE`, que é o sistema. A missão vale
  quando o cliente elegível tem **qualquer positivação no mês** com aquela origem, contado **uma vez só** (Real até
  ontem e Online de hoje disjuntos), e tem **invariante próprio** (`missoes.conferir_invariante_origem`): realizado
  + online de todas as rotas = clientes elegíveis **distintos** cobertos com a origem, e nenhum cliente com duas
  origens na mesma missão. A consulta é `fontes.carregar_cobertura_origem` — estreita (4 colunas), filtrada pelos
  **valores de origem** e com os elegíveis recortados em Python, numa chamada só. ⚠️ A Digital tem elegível em
  **189 das 201 rotas**: nas outras 12 nenhum cliente da rota entrou na missão, e a meta continua 18 (os elegíveis
  nunca são denominador).
- **A 4ª coluna `medida` da base de elegíveis (07/12/2026→08/12/2026, etapa 37):** `missao;cod_produto;cod_cliente`
  ganhou **`medida`**, **opcional**, porque o par elegível da Digital não tem código de produto. Cabeçalho **sem** a
  coluna, ou célula vazia, vale `produto`: outubro e novembro continuam lidos **byte a byte** como antes (o
  cabeçalho é procurado por **nome**, nunca por posição). `medida = produto` manda o par para `Base.pares` (e só
  esses vão no `$filter` da cobertura, por `Base.produtos`); `medida = origem` põe o **valor da origem** em
  `cod_produto` e manda o par para `Base.origens` (`Base.valores_origem` e `Base.missoes_por_origem`). Qualquer
  outro valor **derruba a linha** com motivo próprio: a medida nunca é adivinhada. Coluna nova e **não** valor
  sentinela de propósito — um sentinela dentro de `cod_produto` dividiria namespace com código de produto de
  verdade, e um código digitado errado viraria par da Digital (ou o contrário) sem o leitor ter como recusar nada.
  **Tudo-ou-nada do gerador (etapa 37, parte 2):** mês cuja base tem par por origem precisa das **duas**
  coberturas. Se a da origem não vier (coluna ausente do modelo), `_missoes` **não publica nada** — nem as missões
  por produto —, porque o painel somaria três missões de quatro contra a meta das quatro e o número pareceria
  certo; sem documento o pilar fica "sem dados", que o painel já trata. Missão com par por origem sem a cobertura
  dela fica **fora do documento**, com aviso (`missoes.cruzar`), inteira mesmo se também tiver par por produto:
  **meio número é número errado**. O bloco publicado ganha `base.pares_origem` **só** quando a base tem
  par por origem (API.md, por acréscimo).
- **Missões Guiadas de um mês FECHADO vêm do snapshot (04/12/2026, etapa 36, decisão informada pela IM; documento de
  regras v4.6, seções 4 e 8; pendência 6 resolvida):** o `missoes.json` é de **um mês só** e não congela com o
  fechamento. Em 03/12/2026 a API virou para dezembro e o realizado de **novembro**, já mês fechado, passou a ser lido
  do arquivo de dezembro (vazio), em silêncio: 82 pontos de Missões em 21 das 35 supervisões sumiram do acumulado do
  trimestre (medido em 04/12/2026; na API de 02/12 eram 70 em 19). Agora:
  **(1) A guarda do mês é uma só.** `fonteDoMesDasMissoes(dados, cfg, mes)` (adaptador) decide a fonte de cada mês e
  confere o `anomes`: mês corrente → `missoes.json`; mês **fechado** → o bloco `missoes` do `fechado/AAAAMM.json`;
  **outubro** → nada, porque entra validada em 100% pelo motor (`missaoValidadaMeses`). Arquivo de outro mês, sem
  `anomes` ou ausente: `indisponivel` **com motivo**, nunca número e nunca zero. `missoesEstrat` e `montarEntrada`
  usam essa porta — ninguém chama `fonteDasMissoes` direto, e há teste varrendo a tela e o código.
  **(2) O snapshot guarda o realizado.** `fechado/AAAAMM.json` ganhou o bloco opcional `missoes` (o `missoes.json`
  daquele mês, como está), gravado no mesmo fechamento do volume e da cobertura, só quando o `anomes` bate, e
  **nunca apagado** por uma regravação que não o traz (`fechado.preservar_missoes`). Formato em `API.md`, por
  acréscimo. **Desde a etapa 38 (07/12/2026) a regravação de um mês em prévia também o ESCREVE** (abaixo).
  **(3) Mês fechado sem o bloco não zera o mês.** O pilar fica "sem dados", o mês soma os pilares de volume que tem
  (o teto cai) e o acumulado do SV fica **provisório**: campo próprio `mesesPilarIncompleto` na entrada do motor e
  `acumuladoProvisorio` na saída, **nunca** `mesesIncompletos` (que é "o mês inteiro faltou" e continua zerando).
  Quem **já** bate o gatilho de pontos mantém posição oficial e "Bateu!" (o que falta só pode somar); quem não bate
  fica com `REGRAS.status.incompleto` ("Incompleto"), nunca "-". Sem o gatilho de **volume** o "-" continua, porque o
  pilar que falta soma pontos e nunca volume (é o que o `conferir` do motor exige). Na tela a marca sai do adaptador
  (`etiquetaProvisorio`, `rotuloProvisorio`, `textoRodapeProvisorio`, `linhasDoPilarIncompleto`; os dois motivos —
  mês em prévia e pilar sem fonte — saem numa cláusula só, que nomeia o mês uma vez, porque etiqueta, cabeçalho e
  rodapé são de uma linha) na Supervisão, no Ranking, no rodapé e em
  Regras > Dados e alertas, sempre com o mês nomeado.
  **Etapa 36B (07/12/2026, revisão da IM; só apresentação, nenhuma regra muda):** a **Supervisão** fica com a forma
  longa (`rotuloProvisorio` sem `curto`: "Acumulado provisório: novembro em prévia e sem Missões"), e o **Ranking**,
  cuja barra de título tem metade da largura, com a forma **curta** — **"provisório: <meses>"**
  (`rotuloProvisorio(..., curto)` + `mesesProvisorios`), com o motivo por extenso no `title`. Em troca, o título do
  bloco de Supervisões **largou o " · provisório"** (quem diz isso é a etiqueta), a barra do Ranking passou a 20 px
  (`#v-rank .tt`) e a etiqueta de lá a 15 px (`.tag.sm`): medido no painel gerado, **as 26 combinações de canal ×
  gerência cabem numa linha** em 1920×940 e em 1366×768 (na `main`, 10 delas estouravam). Na mesma etapa, a marca do
  total do SV (`provisório` / `incompleto`) desceu para a **segunda linha da própria célula** (`.trow .tp.mk`), que
  antes estourava em toda linha, e ganhou 1 px de fonte; a palavra do provisório sai de `etiquetaProvisorio()`
  (`marcaTot`, na tela). **O GRID das tabelas não muda** — a marca não entra em nenhum cálculo de coluna.
- **Mês em prévia refaz o cruzamento das Missões (07/12/2026, etapa 38; resolve a recuperação de novembro/26):** a
  regravação de um mês em prévia (`scripts/gerar.py` → `montar_mes`) passou a refazer também o **cruzamento das
  Missões daquele mês** e a pôr o documento no dicionário **daquele mês**, como `v1/missoes.json`, para
  `fechado.missoes_do_mes` gravar o bloco. Com isso um mês em prévia sem o bloco **se recompõe sozinho na primeira
  carga completa**, sem ninguém escrever em `api/v1/` à mão. Peças: `_missoes(..., anomes=, passado=True)` (o mês
  virou parâmetro) e `_missoes_da_previa` (porta única, recusa dicionário que não seja do mês pedido).
  **A armadilha, e o motivo da etapa:** o documento é de um mês PASSADO e **nunca** pode encostar no `arquivos` da
  rodada, que é o que vai para o `api/v1/missoes.json` publicado — há teste de rodada completa prendendo as duas
  coisas (publicado = mês de referência; bloco = mês dele). **Nada parcial:** base do mês ausente, ilegível ou
  cobertura vazia/indisponível **não gravam bloco nenhum** — fica o `preservar_missoes`, com aviso no log e no
  `index.json`; um bloco com zero é pior que a ausência, que o painel já sabe tratar. A **rede de segurança**
  (`missoes.COMPARAR_COM_PROGRESSO_TAREFA`) **não roda** para mês passado: ela apura pelo mês corrente e só daria
  divergência falsa. **Mês selado não é tocado** (`em_previa` nem o lista), então o bloco tem de estar lá **antes**
  do selo. **Custo:** uma consulta a mais por mês em prévia, só em **carga completa** (medido em 07/12/2026 na API
  real: 139 s → 194 s); `fechado.em_previa` continua limitando a 3 meses.
- **Acumulado do SV:** o adaptador lê os meses fechados do trimestre (`index.json` → `fechados`), cada mês é
  calculado com os pilares e os confrontos dele, e o motor recebe todos os meses até o vigente. Mês fechado ausente
  ou com falha: aviso, acumulado "incompleto" (`mesesIncompletos` na entrada do motor) e SV sem posição oficial.
- O que depende de fechamento de meses: os pontos acumulados do SV (gatilho de 45 no trimestre) somam os
  meses fechados mais o mês corrente. A própria API tem período de fechamento — do 1º dia do mês até o fim
  do 1º dia útil ela mostra o mês anterior, com `mes_referencia.fechamento = true` e `tendencia`,
  `meta_dia` e `online_hoje` nulos. Teste esse período com `--simulado --hoje` (o simulado entra em fechamento
  do dia 1 até o fim do 1º dia útil, pelos dias úteis locais).
- **Snapshot do mês fechado** (`backend/gerador/fechado.py`): em cada rodada do fechamento o gerador grava
  `api/v1/fechado/AAAAMM.json` (meta e realizado por rota e produto + `totais` por gerência e da empresa + a
  `cobertura` + o bloco **`missoes`** daquele mês, `fechamento_final: false`). `index.json` → `fechados` lista esses
  arquivos, com `oficial_em` e `fonte_selo`. A limpeza de `saida.gravar_api` não toca `fechado/`
  (`saida.PRESERVADAS`). Formato em `API.md`.
  O bloco **`missoes`** (etapa 36, 04/12/2026) é o `v1/missoes.json` **daquele mês**, guardado como está: ele só entra
  quando o `anomes` do arquivo da rodada bate com o do snapshot (`fechado.missoes_do_mes`) e **nunca é apagado** por
  uma regravação que não o traz (`fechado.preservar_missoes`), porque a reconsulta de um mês em prévia
  (`scripts/gerar.py` → `montar_mes`) traz **só o volume** e não refaz o cruzamento das missões. `fechado.conferir`
  recusa bloco de outro mês e soma por rota que não feche com o `realizado` publicado. Mês já selado não é tocado.
- **Prévia × oficial: o selo vem do flash de vendas (04/11/2026, informada pela Karen; a regra está na seção 8 do
  documento de regras v3.6, com o prazo da marcação em aberto na pendência 6; a mecânica do selo descrita abaixo é
  implementação e fica fora daquele documento):** o fechamento oficial do incentivo é depois do fechamento do **flash
  de vendas** (em torno do dia 12), porque até lá notas fiscais são canceladas e retornadas. Enquanto
  `fechamento_final` é false, o mês está em **prévia** e cada
  rodada o consulta de novo e regrava (`fechado.em_previa` + `fechado.regravar`, no máximo os 3 meses mais recentes;
  `fontes.carregar(..., ref=...)` consulta um mês encerrado). O selo (`fechamento_final: true`, `oficial_em`,
  `fonte_selo: "flash"`) sai **só** quando o Back Office marca o mês no botão da Administração, que grava
  `frontend/ajustes.json` → `flashFechado: {"202610": {"fechado": true, "em": "..."}}`, o PR é mesclado e a rodada
  seguinte lê a marca (`fechado.flash_dos_ajustes`). **Nunca sele por data nem por dia fixo no código, nem por conta
  própria.** Ajustes ilegíveis: nada é selado e a rodada registra o aviso. Reabrir um mês já oficial é um passo à parte:
  `cd backend && python scripts/reabrir_fechado.py --anomes AAAAMM --confirmar`, e o arquivo vai para o GitHub por PR
  (é a única situação em que um arquivo de `api/v1/` entra num commit de pessoa).
  No painel, mês em prévia deixa o acumulado do trimestre do SV marcado como **provisório** (Supervisão, Ranking, rodapé
  e Regras > Dados e alertas); o rótulo sai de `estadoFechado` no adaptador e **nenhuma regra de cálculo muda**.
- **Exclusão de volume de nota fiscal (13/11/2026, informada pela Karen; documento de regras v3.8, seção 8):** o
  Back Office pode tirar do fechamento de um mês o volume de uma **nota fiscal**. A lista fica em
  `backend/gerador/exclusoes.py` — **nunca no meio da lógica** — e vale só para os meses em que está declarada
  (lista vazia = comportamento de antes, byte a byte). Vale **só para o Real** (`FX_VOL_PADRAO_FAT`): não toca
  Online, META, META_NEG nem meta de cobertura. A nota é identificada pelo **número** (`NF_NRONF_Nota_Fiscal`, em
  `ColMeta.NF`): a chave mês + cliente + rota + data + agrupador **não serve** — em 13/11/2026 a R32/Powerade/31-10
  tinha **quatro notas** do mesmo cliente, mesmo dia e mesmo valor. A linha sai no **`$filter`** da consulta do Vol
  Real (lei de De Morgan, `_filtro_sem_as_notas`), não no groupby: assim rota, supervisão, gerência e empresa saem
  sem ela de uma vez e **nenhum outro número se mexe** — pôr a nota no groupby fazia 291 valores publicados oscilarem
  0,1 por ordem de soma de ponto flutuante. Uma consulta estreita à parte (`carregar_excluidas`) mede quanto saiu.
  A **cobertura** do cliente cai só quando ele **não tem outra nota** daquele produto no mês. A conferência é
  **assimétrica** (`exclusoes.conferir`): saiu **mais** que o declarado → a rodada é **reprovada** (saída 2, nada
  gravado); saiu **menos** ou nada → segue com **aviso em destaque** no log e no `index.json`. Mês já selado não é
  reconsultado, então a entrada fica inerte depois do selo — ela tem de entrar **antes** de o flash ser marcado.
  O `fechado/AAAAMM.json` e o `index.json` ganham o bloco opcional `exclusoes` (rota, agrupador, volume e motivo,
  **sem número de nota e sem código de cliente**; formato em `API.md`); o painel ainda não lê esse bloco.
  **A lista está vazia desde 16/11/2026:** a nota de outubro/26 (R32/Powerade) foi **cancelada na origem** e já não
  está no Real por nenhuma das duas chaves (NF_STATUS "Cancelada" e sem chave de meta), então a consulta estreita
  mediu 0,00 contra as 166,95 declaradas. Entrada que não acha mais a nota repete o aviso "saiu menos que o declarado"
  em toda rodada: por isso ela sai da lista, como o próprio `exclusoes.py` manda.
  **Nada do cálculo do incentivo muda:** a primeira exclusão é numa rota `virtual` e **sem canal** (R32), que não
  entra em pontos, ranking, gatilhos nem premiação — só nos totais da gerência e na aba Estratégicos.
- **Consulta do fechamento (04/11/2026),** no tópico "Fechamento do mês" de Regras > Administração: só leitura, em cima dos meses que o painel
  já carregou (`dados.fechados`). `consultaFechamento` no adaptador recorta os dados no mês escolhido (`dadosDoFechado`:
  o mês vira o "corrente", com `fechamento: true`, e os anteriores seguem no acumulado), chama `montarEntrada` e o
  **motor** — nenhuma conta nova — e `tabelaFechamento` monta as três visões (Consultor, Supervisão e Estratégicos) numa
  definição só, usada pela tela e pela planilha. Estratégicos sai dos `totais` do snapshot; sem eles, a visão diz
  "indisponível" e **não** soma rotas. Mês sem os 5 pilares não apura nada. A exportação é um `.xlsx` gerado no próprio
  navegador (`planilhaXlsx`: ZIP "stored" + XML, sem biblioteca externa), com as abas Contexto, Consultores, Supervisões
  e Estratégicos e **todas** as linhas — os filtros da tela não recortam o arquivo. Na planilha, volume é número com 1
  casa e o % é o **truncado** do motor com formato de 1 casa (o formato nunca pode arredondar o que a regra trunca).

## 8. Checklist antes do PR

1. `git fetch origin` e branch atualizada com a `main`.
2. `python painel-q4/scripts/build.py` e `python painel-campari/scripts/build.py` rodados, e `git diff --stat` mostra só a
   mudança esperada.
3. `node --test painel-q4/tests/motor.test.js painel-q4/tests/adapter.test.js` — 263 passando; e
   `node --test painel-campari/tests/motor.test.js painel-campari/tests/adapter.test.js` — 288 passando.
4. `cd backend && python -m unittest discover -s tests -t .` — 307 passando.
5. Painel aberto (`servir.py`) sem erro novo no console.
6. O diff **não** contém `api/v1/` nem `frontend/ajustes.json` (exceção: PR que muda de propósito a chave `campari`,
   e só ela mais o `atualizado_em`).
7. Nenhum `.env`, dado gerado localmente ou segredo no diff.
8. PR em rascunho, com resumo, testes rodados e resultado, conferência, o que não pôde ser testado e pendências.

## 9. Declare a máquina no começo da sessão

Verifique se existe `backend/.env` e diga em qual caso está:

- **Com `.env` (máquina da empresa):** pode consultar o Datasphere, sempre com `--saida` para uma pasta
  **fora** do repositório. Nunca use o destino padrão. Se a autenticação falhar, pare e avise.
- **Sem `.env` (Claude Code na web):** não tente acessar o Datasphere nem peça credenciais. Use a API já
  publicada (`git show origin/main:api/v1/<arquivo>`) copiada para uma pasta temporária fora do repositório,
  e `gerar.py --simulado [--hoje AAAA-MM-DD] --saida <fora do repositório>` para simular.

Em ambos os casos: capturas de tela só se o ambiente permitir e salvas fora do repositório; nunca grave em
`api/` nem em `frontend/ajustes.json`.
