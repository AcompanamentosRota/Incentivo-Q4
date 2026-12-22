# Painel Desafio Q4 2026 (Coca-Cola Bandeirantes)

Painel de acompanhamento do incentivo, em um único HTML para tela de PC e compartilhamento por print.

**Para usar:** abra o painel no site do metas-produtos (`.../desafio-q4.html`) ou, na sua máquina, rode
`python backend/scripts/servir.py` e abra `http://localhost:8000/desafio-q4.html`. Os dados vêm da API do
metas-produtos (atualizada a cada 15 min em dias úteis). Aberto direto do computador, sem a API, o painel usa a base
embutida (`data/data.json`) só se ainda estivermos no mês dela, com o rótulo "base embutida (outubro)" no rodapé; em
outro mês ele avisa e não calcula nada.

**Topo (compacto, desde 30/10/2026):** numa faixa só, o logo à esquerda, o letreiro "DESAFIO Q4" ao centro e, à direita,
"Dados de" e "Mês de referência" (ou "Fechamento de <mês>" no 1º dia útil do mês seguinte) e, a partir de novembro,
"Acumulado do trimestre (SV): out–<mês>" com o estado de cada mês fechado usado ("out prévia ✓" ou "out oficial ✓") ou o
aviso "incompleto"; logo abaixo, as abas
(sob o logo) e os filtros. Assim cada aba sai inteira num print da **janela maximizada do navegador** (1920×1080 de tela,
~1920×940 de página) e num notebook 1366×768. **Rodapé:** origem dos dados (API ou base embutida) e o corte; na aba
Confrontos, a legenda dos cartões fica no lugar do texto da esquerda.

## Abas
- **Rota:** uma linha por rota, com Meta, Meta dia, Real, Hoje (online), Diferença, % e Pontos por pilar, total e status.
- **Supervisão:** mesma estrutura por supervisor (soma de todas as rotas da mesa, nos pilares do canal do SV; provisório).
  Cada SV aparece em um canal só; a etiqueta "2 canais" marca a mesa com rotas Mista e Segmentada.
- **Estratégicos:** uma linha por gerência com as mesmas colunas das abas Rota e Supervisão (Meta, M. dia, Real, Hoje,
  Diferença e %) para os itens dos dois canais juntos, mais o % da categoria Refrigerantes. **Refri Single fica de
  fora**, por já estar dentro da coluna % Refri. Desde 30/11/2026 (etapa 31) a aba traz também o pilar
  **Missões Guiadas**, por gerência e no Total Band, em cinco colunas (Meta, Real, Hoje, Dif e %): ele **não tem
  M. dia**, como nas abas Rota e Supervisão. A linha **TOTAL** da empresa vem logo depois da última gerência e
  continua visível quando as gerências precisam rolar. É a tabela mais larga do painel (31 colunas).
  Ao contrário das abas Rota e Supervisão, que são do incentivo, esta mostra a **gerência inteira**: os números são os
  totais que a própria API já traz (`gerencias/{GC}.json` → `produtos` e `resumo.json` → `empresa.produtos`), com
  **todas as rotas que têm Real** — também as de fora do incentivo (sem canal, Neutraliza, virtuais e eventuais) e os
  itens sem meta na rota. É o mesmo corte dos cards de Diretoria e de Gerência do Desempenho de Rotas. A nota abaixo
  Desde 23/11/2026 (etapa 30) o **corpo da tabela é de 13 px** (cabeçalho de grupo e rótulo de coluna em 12 px,
  linhas de 27 px): as 16 gerências e o TOTAL cabem **sem rolagem** em 1920×1080, em 1920×940 e em 1366×768.
  Os **rótulos das colunas são centralizados** e a tabela usa as mesmas classes e cores da aba Supervisão,
  inclusive o **quadradinho (`.pchip`) atrás do %**, cuja faixa sai de `motor.faixaPontos` — em Estratégicos
  ele diz em que faixa o % da **gerência** caiu, e é leitura de volume, não pontuação de pessoa.
  Acima da tabela fica o **quadro de pontuação da Band** (ver abaixo).
  **Missões Guiadas é a exceção ao parágrafo acima:** a API não publica o pilar nos totais por gerência, então ele é
  o único item **somado das rotas** — a mesma fonte das abas Rota e Supervisão, agregada por supervisão e por
  gerência em `missoesEstrat()`. Por ser **contagem de cliente × produto**, aparece como **número inteiro**, e fica
  **fora** da soma de volume, do **% Refri** e da conciliação da nota. O estado do pilar no mês aparece sempre por
  extenso no cabeçalho da aba — "validada 100,0% (sem meta)" em outubro, "sem dados" num mês sem meta configurada e
  "indisponível" quando o `missoes.json` é de outro mês —, e o detalhe (conferência das somas rota × supervisão ×
  gerência e os avisos) fica em **Regras > Dados e alertas**.
  da tabela concilia os dois recortes: quanto do Refrigerantes da empresa está nas rotas do incentivo (em 28/10/2026,
  2.723.545,6 de 4.698.930,3 cx, 57,9%). Sem a API, a aba volta a somar só as rotas do incentivo e avisa na nota;
  as duas origens nunca se misturam na mesma tabela.
- **Ranking:** as duas listas premiadas lado a lado (rotas e supervisões), com posição, % de Refrigerantes, pontos,
  status e a linha de corte das posições premiadas. Feita para print.
- **Detalhe:** totais do grupo filtrado e a rota selecionada, pilar a pilar. Com uma supervisão no filtro, a lista traz
  **todas as rotas da mesa** (também as do outro canal, marcadas) e os cards mostram os totais do SV calculados pelo
  motor, nos pilares do canal do SV: os mesmos números da aba Supervisão. Os cards do topo trazem os cinco pilares
  e mais um de **Refrigerantes**, com o gatilho do mês.
- **Regras:** pontuação, gatilhos, pilares, premiação, dados e alertas, pendências, anotações livres e **Administração**.
- **Confrontos** (botão ao lado das abas): os desafios entre supervisores do mês em **cartões de duelo**, com o % de cada
  lado, o vencedor e o bônus, ou o motivo quando o confronto não vale. Feita para print: com 17 confrontos (outubro) cabe
  inteira, sem rolagem, na janela maximizada do navegador (~1920×940) e num notebook 1366×768. Detalhes em "Aba
  Confrontos" abaixo.

Nas abas Rota e Supervisão, os pontos de cada pilar e o total aparecem sempre, e **todas as linhas são numeradas**; só o
status, a posição oficial e a premiação dependem do gatilho de Refrigerantes (quem está fora aparece em cinza).

Os volumes aparecem sempre com **uma casa decimal**. Nas tabelas de Rota, Supervisão e Estratégicos a largura de cada
coluna é medida pelo maior valor que ela recebe, e o painel usa o maior corpo de fonte (16 a 10 px) em que tudo ainda
cabe na tela.

**Cores das faixas de pontos** (valem no chip de Pts, na barra dos cards e no quadro do %): **azul** em 105% ou mais
(5 pontos), **amarelo** de 100% a 104,99% (3 pontos), **vermelho fechado** de 90% a 99,99% (2 pontos) e cinza abaixo
disso (0). O quadro do % usa a mesma cor da faixa, bem mais apagada, para o chip de Pts continuar sendo o destaque da
linha. Diferença negativa aparece em vermelho e positiva em verde.

Nas tabelas de Rota, Supervisão e Estratégicos, passar o mouse **acende a linha e a coluna** sob o cursor, junto com o
rótulo da coluna no cabeçalho, para ajudar a ler de ponta a ponta sem perder a linha.

## Aba Confrontos (cartões de duelo)
Só a aparência mudou (etapa 11): vencedor, %, bônus e motivo continuam vindo do motor (`RES.confrontos`), e o cabeçalho
do painel e o cartão (`.panel`) são os mesmos das outras abas; no rodapé, a legenda entra no lugar do texto da esquerda.
- **Cabeçalho do cartão:** título com o mês e a situação (mês corrente, fechado, provisório), o seletor de mês ao centro e
  as contagens à direita (cadastrados, válidos, com vencedor).
- **Linha de cada confronto:** número (posição na lista do mês), pílula do pilar (mesma cor dos cabeçalhos das outras abas,
  classes `g0` a `g5`), cartão do desafiante (vermelho) × cartão do desafiado (azul) e a caixa de resultado. Cada cartão
  traz o nome do SV, "canal · unidade", o % do pilar (truncado, como em todo o painel) e uma barra que vai até 100%.
  Etiquetas de segmento: **uma** (Mini, Mod ou "2 canais") fica ao lado do nome; **duas ou mais** vão para a linha do
  subtexto, que então usa a largura toda do cartão, e o % sobe para a linha do nome (26 px).
- **Resultado:** S1 **Vencedor** (taça, nome e `+<bônus> pts · SV`, ou `· desempate` quando decidido pelo % de
  Refrigerantes, com o motivo no `title`). No **mês aberto** o S1 é **parcial**: "Vencendo" e `+<bônus> pts · no
  fechamento`, porque o bônus só entra depois do fechamento do mês (regra de 30/10/2026; o motor diz isso em
  `mesFechado`), e as contagens e a legenda falam em "vencendo"; S2 **Sem vencedor** (empate sem vencedor ou sem dado, com o motivo); S3
  **Não vale** (motivo do motor ou "canal ajustado: ..."; até 3 linhas, texto inteiro no `title` e no `aria-label`); S4
  **SV não encontrado** (nome do id cadastrado, "não encontrado" e "–"). Em S2, S3 e S4 os cartões ficam neutros (cinza),
  para não parecer apuração válida. A cor nunca é a única informação: sempre há texto (e a taça no vencedor).
- **Distribuição:** duas colunas, na ordem do motor, numeradas em sequência: k = ⌈n/2⌉ na esquerda e o resto na direita
  (17 dá 9 + 8). A altura da linha é o que sobra dividido por k, de 62 a 84 px; abaixo de 62 px as duas colunas rolam
  juntas (limite: 60 confrontos).
- **Legenda (fora do quadro, no rodapé da página):** desafiante/desafiado/vencedor e quantos confrontos há **por canal** (o
  do desafiante; SV não encontrado = "Sem canal") e **por pilar**, do maior para o menor. São contagens de linhas que o
  motor já apurou. Sem confronto no mês, não há legenda.
- Sem confronto no mês: "Nenhum confronto cadastrado em <mês>. Inclua na aba Regras > Administração."
- A lógica de tela fica em funções puras do `src/adapter.js`, testadas: `distribuirConfrontos`, `resumoConfrontos`,
  `estadoConfronto`, `larguraBarra` e `lugarEtiquetas`. O `renderConfrontos` (no template) só monta o HTML.
- **Fontes:** o texto é Inter, como no resto do painel; só os números grandes (% de cada lado e número da linha) usam
  **Barlow Condensed 800**, embutida (subset latino, licença OFL, do pacote npm `@fontsource/barlow-condensed`, +28 KB no
  HTML). O "×" usa a Barlow 800 itálico do letreiro. Nenhuma fonte vem de site externo.

## Troca de apuração entre duas supervisões (17/11/2026)

Quando dois supervisores **trocam de mesa** no meio do trimestre, o resultado que cada um fez num mês já encerrado fica
na mesa antiga. O `frontend/ajustes.json` pode então declarar, em **`trocasSV`**, que a apuração daquele mês **muda de
dono** entre as duas supervisões:

```json
"trocasSV": [
  { "mes": 10, "a": "Sv. An.2#Mista", "b": "Sv. An.3#Mista",
    "motivo": "os dois supervisores trocaram de mesa a partir de novembro/26",
    "solicitado_por": "GC de Anápolis", "autorizado_por": "Carol", "em": "2026-11-16" }
]
```

- **Troca tudo do mês:** medidas e pontos de cada pilar, pontos dos pilares, o **+5 do confronto**, os pontos do mês e o
  **Refrigerantes** que alimenta os gatilhos (e, com ele, o acumulado do trimestre).
- **Não troca** código, nome, canal, as rotas da mesa nem os **valores das rotas**: muda só o resultado final das duas.
- **Ordem (é a regra):** a troca acontece no motor, **depois** de os confrontos do mês serem decididos com os dados
  **verdadeiros** e **antes** da soma do trimestre e do ranking. Por isso nenhum adversário de confronto muda de
  resultado, e o cartão da aba Confrontos continua mostrando o vencedor verdadeiro — com a nota de que os pontos foram
  transferidos.
- **Recusa, sempre com aviso:** canais diferentes, SV que não existe no mês, o mesmo SV em duas trocas do mesmo mês, os
  dois lados iguais e mês do trimestre sem dado. Nada é calculado pela metade.
- **Mês selado continua selado:** a troca é um ajuste aplicado **na leitura**; o `api/v1/fechado/AAAAMM.json` não é
  tocado.
- **Onde aparece na tela:** etiqueta "troca &lt;mês&gt;" nas duas linhas de supervisão (abas Supervisão e Ranking), aviso no
  detalhe da mesa de que o total não é a soma das rotas listadas, a nota no cartão do confronto e, em
  **Regras > Dados e alertas**, uma linha por troca com motivo, quem solicitou, quem autorizou e quando. Na exportação
  do fechamento: coluna **"Apuração trocada"** na aba Supervisões e a linha da troca na aba Contexto.
- **Nada fixo:** a troca é declarada em configuração, nunca no código ou na tela; vale para qualquer par de SVs e
  qualquer mês do trimestre. Um teste varre o template atrás de supervisão, gerência ou pessoa do caso real.

## Rotas só na supervisão (22/12/2026)

Rota **virtual**, sem vendedor alocado, que só o supervisor atende: declarada em `frontend/ajustes.json`, por PR.

```json
"rotasSoNaSupervisao": ["T35"]
```

- **Continua somando** no SV (mês corrente e fechados), na gerência e na Band, sem mudar nenhum número deles.
- **Não aparece** nas abas Rota, Ranking e Detalhe nem na aba Consultores do fechamento exportado: ela não vira pessoa no
  motor (`montarEntrada`), então não ocupa posição. No Detalhe, o total da mesa ou da gerência continua com o volume
  dela, com a etiqueta "total inclui 1 rota virtual". Regras > Dados e alertas diz quais são.
- **O canal da rota não muda.** Não a passe para "Sem canal – Virtual" na Administração: rota sem canal ainda fica fora
  da soma do SV. A Administração marca a rota com "Só na supervisão" e não edita nem apaga a lista ao publicar.

## Administração (aba Regras)
Protegida por senha (fale com o Back Office). Permite ajustar, sem mexer no código: faixas de pontos, gatilho de
Refrigerantes, mínimos de pontos, bônus do confronto, posições premiadas, pilares coringa do mês, o **canal das rotas**
(canal e segmento de cada rota e o canal do SV), os **agrupadores extras**, os **confrontos do mês** e o **flash de vendas
fechado** de cada mês, além da **consulta do fechamento do mês**, que é só leitura.
- **Tópicos (etapa 15, 05/11/2026).** A Administração deixou de ser uma rolagem única. O **cabeçalho** fica fixo no topo:
  título, "Publicado: <data>" (o `atualizado_em` do `ajustes.json` lido), o chip das alterações ("N alterações para
  publicar" ou "Nada difere do publicado"), que abre e fecha a lista "Alterações para publicar (publicado → novo
  valor)", e os botões Salvar neste navegador · Publicar no GitHub (PR) · Baixar ajustes.json · Descartar todos os do
  navegador · Sair. O passo a passo da publicação fica no link **"Como publicar?"** (fechado por padrão), com o alerta de
  **substituir** o conteúdo do arquivo. Abaixo, o estado em uso e o quadro do `ajustes.json` lido (como antes) e as
  **abas**: Resumo · Confrontos · Pilares do mês · Canal das rotas · Pontuação e regras · Fechamento do mês. Só o tópico
  ativo aparece (o navegador lembra o último); o selo azul na aba conta as alterações para publicar daquele tópico.
  - **Resumo** (só leitura): quatro cartões com estado em cor e texto — Mês da API (o `mes_referencia` × o mês do
    calendário; no período de fechamento, o anterior), Pilares do mês (5 pilares nos dois canais e a fonte das Missões
    Guiadas quando o mês tem meta), Meses fechados (ok, incompleto ou indisponível) e Canal e supervisão (SVs sem canal,
    em empate ou com a mesa toda sem canal; rotas sem canal; rotas sem SV; confrontos do mês). "Pendente" no último só
    quando há SV em empate, que é o que pede escolha do admin.
  - **Confrontos:** Out · Nov · Dez com setas, cada mês com o estado Fechado, Em andamento ou Futuro; abre no mês de
    referência. Uma linha por desafio: desafiante × desafiado, canal, pilar, % de cada lado (truncado) e o resultado do
    motor ("Venceu", "Parcial: … à frente", "Empate no pilar", "Não vale: <motivo>"). O mês do novo desafio é o mês
    aberto. **Mês fechado** (anterior ao de referência, ou o de referência no período de fechamento da API) é **só
    leitura**; mês corrente e futuro aceitam "+ Novo desafio" só quando o mês tem os 5 pilares (desde 03/12/2026 os
    três meses do Q4 têm; mês sem os coringas fica bloqueado com o aviso). Mês fechado sem o arquivo: "Dados do mês
    fechado indisponíveis", sem apurar.
  - **Pilares do mês:** mês e canal escolhem o quadro; cada pilar com a etiqueta Fixo, Coringa ou "Validada em 100%".
    Só os coringas 4 e 5 do mês de referência são editáveis, como antes; mês sem os 5 pilares mostra o aviso dourado, e a
    linha "Missões Guiadas: fonte de meta e realizado — Não definida" aparece quando o mês tem meta e não há fonte.
    Os **agrupadores extras** ficam aqui, com o botão "+ Agrupador extra".
  - **Canal das rotas** (lista empilhada desde a etapa 21, 06/11/2026): abre com uma linha de contexto, os filtros, a
    busca e a lista; a explicação (canal × segmento, coluna Origem, regras da v3.6 com o ⚠️ do canal do SV e o filtro
    Pendências) fica no link recolhido "Como funciona o canal das rotas?". A lista mostra **todos** os SVs, um bloco
    por SV na ordem do código: cabeçalho com o código, o **nome** (de `gerencias/{GC}.json` → `supervisoes[].nome`), a
    gerência, o nº de rotas, a etiqueta de pendência e o "Canal do SV"; abaixo, as rotas da mesa com canal, segmento,
    origem e as etiquetas "Sem canal" e "Difere do SV" (só informativa). A **busca filtra a lista** por código, nome
    ou gerência; "Todas" e "Pendências (n)" (SVs sem canal ou com rota sem canal na mesa) continuam. A **rolagem fica
    dentro da lista**: cabeçalho, abas, filtros e busca ficam parados. As rotas sem SV no cadastro ficam no último
    bloco, "Sem supervisão no cadastro", com canal e segmento ainda editáveis. O vínculo rota → SV não se edita. A
    origem do canal (base de segmentação) fica numa linha abaixo da lista. Montar a lista inteira (48 SVs, 233 rotas)
    leva ~40–80 ms.
  - **Textos explicativos recolhidos (etapa 21):** em Confrontos ("Como funcionam os confrontos?"), nos agrupadores
    extras ("Sobre os agrupadores extras"), no flash de vendas ("Como funciona o flash de vendas?") e na consulta
    ("Como funciona a consulta?"). Avisos e alertas (⚠️, valores inválidos, prévia) continuam sempre visíveis.
  - **Pontuação e regras:** três quadros — faixas de pontos, gatilhos (Refrigerantes, mínimo do SV e da Rota) e
    confronto e premiação (bônus e posições premiadas). Mesmos campos e ids de antes.
  - **Fechamento do mês:** o flash de vendas e a consulta do fechamento, como antes.
  As contagens e os estados saem de funções puras do `src/adapter.js` (testadas); o template só monta o HTML.
- **Fechamento do mês (consulta e exportação)**, decisão de 04/11/2026: confere o resultado de um mês já fechado e
  exporta em **.xlsx**. Um seletor escolhe o mês entre os fechados que o painel carregou (abre no mais recente; mês
  que fechou mas não pôde ser lido aparece como "indisponível" e nada é apurado). O cabeçalho de corte traz o mês, o
  estado (**Prévia**, com o aviso de que os números mudam até o fechamento do flash, ou **Oficial**, com a data do
  selo), o `gerado_em` e o `atualizado_em` do arquivo e a origem (`api/v1/fechado/AAAAMM.json`). São três visões, por
  botão: **Consultor** (uma linha por rota), **Supervisão** (uma por SV, com o acumulado do trimestre até aquele mês)
  e **Estratégicos** (uma por gerência, com o volume dos totais guardados no snapshot mais o pilar
  **Missões Guiadas** — sem pontos, sem gatilhos e sem premiação; se o arquivo do mês não tiver esses totais, a visão
  diz "Estratégicos indisponível" e **não** soma rotas por conta própria). Missões Guiadas segue aqui as mesmas
  regras da aba: só vale com o `missoes.json` do **próprio mês** (em outubro ela é **validada em 100%**, e por isso
  meta e real ficam vazios) e vai para a planilha como **inteiro**, não como volume. Filtros de canal e busca por código valem **só na tela**: o botão **Exportar .xlsx** baixa
  `fechamento-<anomes>-<previa|oficial>.xlsx` com quatro abas — Contexto, Consultores, Supervisões e Estratégicos —
  sempre com **todas** as linhas. A aba Contexto registra mês, estado, data do selo, `gerado_em`, `atualizado_em`, a
  origem dos dados, as regras em uso e, na prévia, a advertência de que os números ainda mudam, para a planilha nunca
  circular sem contexto. Nada é consultado ao vivo e nada é recalculado fora do motor: pontos, %, gatilhos, status e
  ranking saem de `motor.js`, com os dados e os pilares daquele mês (mês sem os 5 pilares não apura nada). A planilha
  é gerada no próprio navegador, sem biblioteca externa (um .xlsx é um ZIP de XMLs: `planilhaXlsx` no adaptador).
- **Flash de vendas (fechamento oficial)**, decisão de 04/11/2026: uma linha por mês fechado, com o estado na API
  (prévia ou oficial, com a data do selo) e a caixa "Flash de vendas de <mês> fechado". Marcar pede confirmação
  ("isto congela o resultado de <mês>") e grava `flashFechado` nos ajustes; **salvar neste navegador** vale só para
  você, e só o **PR publicado** faz o gerador selar o mês na rodada seguinte — até lá, para o resto da empresa o mês
  continua em prévia, e a tela diz isso ao lado da caixa. Desmarcar volta o mês para prévia **enquanto ele ainda não
  foi selado**; depois de oficial, desmarcar não reabre nada: a reabertura é um passo à parte, no servidor
  (`cd backend && python scripts/reabrir_fechado.py --anomes AAAAMM --confirmar`, e o arquivo vai para o GitHub por
  PR). Nunca há dia fixo de flash no código: a data varia todo mês e quem decide é o Back Office.
- **Segmentação da supervisão** (decisão de 28/10/2026): encontre o SV na lista (a busca filtra pelo código que o painel
  mostra, ex. "Sv. An.1", pelo da API, "SV.AN.1", pelo nome ou pela gerência; as rotas sem SV ficam no bloco final "Sem supervisão no cadastro") e ajuste cada
  rota da mesa entre **Mista · Segmentada – Mini · Segmentada – Mod · Sem canal – Neutraliza · Sem canal – Eventual ·
  Sem canal – Coke Net · Sem canal – Virtual**. A tabela mostra canal e segmento atuais e a origem ("base",
  "publicado" ou "este navegador"); há "aplicar a todas as rotas desta mesa" e "restaurar padrão" (por rota e pela mesa), as duas com
  confirmação quando valem para a mesa. O campo **Canal do SV** define em qual canal a supervisão aparece (uma só):
  "Padrão" é o canal da maioria das rotas da mesa; empate deixa o SV fora do ranking, com aviso, até alguém escolher.
  O SV soma todas as rotas da mesa, medidas nos pilares do canal dele; cada rota continua no ranking do canal dela
  (o +5 do confronto é só do SV). O bloco avisa quando a mesa tem rotas de canais diferentes e "restaurar
  padrão desta mesa" também volta o canal do SV ao padrão. Antes de salvar ou publicar, confira o resumo
  "Alterações para publicar" (o chip do cabeçalho da Administração abre a lista).
  O **canal** é o que o motor usa (Mista, Segmentada ou sem canal); o **segmento** é só etiqueta, ao lado do canal nas
  abas Rota, Supervisão, Ranking e Detalhe, na tela Confrontos e, para as rotas sem canal, na lista de alertas.
  Rota sem ajuste fica exatamente como está na base (nada é renomeado). Desde a etapa 15 isto fica no tópico
  **Canal das rotas** (acima). No documento de regras v3.6 (seção 1): Mini e
  Mod são o canal Segmentada (mesmos pilares, ranking e premiação; Mini × Mod é confronto válido); a rota Sem canal fica
  fora de pontos, ranking e premiação, e o volume e a meta dela contam na soma do SV (decisão de 30/10, implementação
  pendente: a tela diz isso). ⚠️ O canal do SV continua a confirmar (pendência 7 do documento de regras).
- **Confrontos:** cadastre SV desafiante, SV desafiado e pilar no mês aberto no tópico Confrontos (mês fechado é só leitura). O pilar segue o canal do desafiante, e o painel
  recusa desafio entre canais diferentes, autodesafio, repetição e segundo desafio ao mesmo SV no mês. O resultado é
  apurado na tela Confrontos; o +5 vale só para o SV vencedor (as rotas da mesa não recebem, 03/11/2026), só depois do fechamento do mês. Se um ajuste de canal tirar a mesa do
  canal do confronto, ele continua cadastrado e a tela Confrontos (e a lista da Administração) mostra "canal ajustado"
  com as rotas que mudaram.
- **Agrupadores extras:** inclua ou exclua agrupadores do Datasphere (o campo sugere os que têm meta no mês, de
  `api/v1/agrupadores.json`). Cada um vira o pilar "Volume <nome>", com cor própria, e pode ser escolhido como pilar
  coringa 4 ou 5. Depois do merge do PR, o gerador da API passa a buscá-lo (cerca de 3 minutos). Os 6 agrupadores
  fixos não podem ser excluídos.
- **Publicado × navegador (decisão de 29/10/2026).** Vale, item a item: padrão < `frontend/ajustes.json` publicado <
  ajustes deste navegador. O navegador guarda e aplica **só o que difere do publicado**: ao abrir o painel, o que ficou
  igual ao publicado sai do navegador sozinho, e a etiqueta "Ajustes do admin · N ajustes só neste navegador" some
  quando não sobra diferença. No topo da Administração aparecem a data do `ajustes.json` lido (`atualizado_em`, lido
  sem cache) e a lista exata do que só vale neste navegador (ajuste, valor publicado → valor do navegador), com
  "Descartar este" e "Descartar todos os do navegador (usar o publicado)"; se o ajuste do navegador foi salvo antes do
  publicado, o painel avisa "ajuste do navegador anterior ao publicado". Ajustes salvos antes desta regra (uma cópia
  completa do arquivo) continuam valendo só no que a cópia tem e difere do publicado; o que foi publicado depois vale.
- **Formulário:** abre com o estado em uso (publicado + navegador). Campo que difere do publicado fica com contorno azul
  e o valor publicado ao lado. "Alterações para publicar" lista só o que a tela muda em relação ao publicado.
- **Salvar neste navegador:** vale na hora, só para quem salvou; guarda só as diferenças do publicado.
- **Publicar no GitHub (PR):** abre o `frontend/ajustes.json` no GitHub já preenchido (ou copia o conteúdo para
  colar, se o arquivo já existe). **No GitHub, selecione tudo e substitua o conteúdo do arquivo; não cole depois do
  texto antigo.** Em *Commit changes*, escolha "Create a new branch for this commit and start a pull request": alguém
  revisa e faz o merge, e só então os ajustes valem para todos. Para voltar todos ao padrão, apague o
  `frontend/ajustes.json`, também por PR. "Baixar ajustes.json" continua disponível.
- **Chaves que a Administração não gerencia são preservadas (16/11/2026, etapa 4R):** o arquivo publicado (e o
  baixado) parte do `ajustes.json` **publicado que o painel leu**, inteiro, e só troca as chaves que a Administração
  gera (`versao`, `atualizado_em`, `regras`, `pilares`, `canais`, `canaisSV`, `agrupadores`, `confrontos`,
  `flashFechado`). Toda outra chave vai copiada sem mudar nada, depois delas e na ordem em que estava
  (`ajustesParaPublicar` no adaptador; o critério é "o que o formulário não gera", sem lista de chaves a preservar).
  Hoje isso cobre `campari` (do painel Campari Club) e `missoes` (Missões Guiadas, que a Administração não edita):
  antes desta etapa, publicar apagava as duas sem aviso, e `missoes` aparecia como "alteração para publicar".
  Sem chave extra no publicado, o arquivo sai igual ao de antes. Com o formulário todo no padrão e uma chave extra,
  o arquivo leva as chaves gerenciadas vazias e a extra — nunca é preciso apagar o arquivo e perder a do outro painel.
  O Q4 **não lê** a chave `campari` e **não avisa** dela (`CAMPOS_OUTROS_PAINEIS`); chave realmente desconhecida
  continua com aviso (faixa amarela).
- **`ajustes.json` ilegível:** o arquivo tem de ser **um único objeto JSON**. Se o publicado existe mas não pode ser
  lido (por exemplo, dois objetos seguidos, como em 29/10/2026), nenhum ajuste publicado vale e o painel mostra uma
  **faixa vermelha** abaixo das abas, com o motivo. Valor inválido dentro de um arquivo válido (ex.: mínimo de pontos
  só com RT) é ignorado nesse item, com **faixa amarela** e a lista em Regras > Dados e alertas. Nunca em silêncio.
- **Limpar o navegador:** Administração > "Descartar todos os do navegador (usar o publicado)" (funciona também sem
  a senha), ou apague a chave `q4_ajustes` do armazenamento local do site nas ferramentas do navegador.
- A senha fica embaralhada (hash) dentro do HTML, mas o site é público: ela evita mudança por engano, não é proteção
  forte. Publicar para todos exige acesso ao repositório.

## Estrutura
```
../frontend/desafio-q4.html  painel pronto (gerado; publicado no Pages junto com a API)
src/app.tpl.html             tela (HTML, CSS e lógica de exibição)
src/motor.js                 motor de cálculo (pontos, gatilhos, confronto, status, ranking)
src/adapter.js               lê a API (mês corrente e meses fechados) e liga os dados ao motor; CONFIG com os pilares por mês;
                             consulta do fechamento (consultaFechamento, tabelaFechamento) e o gerador de .xlsx (planilhaXlsx)
src/assets/                  fontes (fonts.json) e o logo; o resto do painel usa Inter/fonte do sistema
data/data.json               base embutida (10/2026): canal das rotas e plano B sem a API
scripts/build.py             monta o HTML final; embute só as fontes da lista `manter`
scripts/preparar_dados.py    gera data.json a partir dos dois Excel do SAP
tests/                       63 testes do motor e 193 do adaptador (fixtures/: regressão de outubro, do ajustes.json antigo e do status "Bateu!";
                             as duas de outubro foram gravadas com o mínimo do Consultor em 20 — o mesmo padrão de hoje,
                             desde 24/11/2026 — e são comparadas com esse mínimo, fixado para não depender do padrão)
docs/                        regras do incentivo (fonte de verdade)
```

**Fontes embutidas** (`src/assets/fonts.json`, entradas `{fam, w, st, b64}` em woff2): o `build.py` só embute as da lista
`manter`: Anton 400 ("DESAFIO Q4"), Barlow 800 itálico (faixa vermelha e "×" dos confrontos) e Barlow Condensed 800 (números
da aba Confrontos). As outras entradas do `fonts.json` (Barlow 500 a 800 e itálicos 700 e 900) ficam fora do HTML; trazer a
Barlow para o texto custaria cerca de +115 KB. Nunca carregue fonte de site externo.

## Dados
- **API** (`../api/v1/index.json` e `gerencias/*.json`): meta (META_VOLUME), real (faturado no mês **até ontem**:
  o modelo carrega o faturamento com um dia de atraso, e o volume de hoje aparece só no online — conferido em
  28/10/2026 com `backend/scripts/diagnosticar_real.py --datasphere`), online (pedidos de hoje ainda não
  faturados) e meta dia de cada rota, nos agrupadores Sucos, Powerade,
  Sabores Tt, Refrigerantes Retornavel e Refrigerantes Individual. Conferido em 26/10/2026: metas iguais às do SAC
  nas 201 rotas, nos 5 agrupadores. Em 30/10/2026, no Total Band: meta igual nos 6 produtos e Real até 0,04% acima
  do SAC.
- **Gatilho de 95% e desempate:** categoria Refrigerantes do SAC = agrupador `Refrigerantes` da API, com todos os
  itens de refri (descartável, retornável, lata...). Só na base embutida, que não tem a categoria, o painel volta à
  soma provisória de Individual + Retornável e mostra o selo "provisório".
- **Base embutida:** o canal Mista/Segmentada (e o subtipo Mini/Mod) de cada rota, que a API ainda não traz. Rota sem
  canal na base fica fora do ranking (aba Regras > Dados e alertas).
- **Canal no `ajustes.json`** (`canais`): `{"<rota>": {"canal": "Mista" | "Segmentada" | null, "sub": ..., "segmento": ...}}`.
  `segmento` é Mini ou Mod na Segmentada e Neutraliza, Eventual, Coke Net ou Virtual com `canal: null`; `sub` é o campo
  antigo (Mini/Mod), que o painel continua escrevendo na Segmentada. Um arquivo antigo, só com `canal` e `sub`, dá o
  mesmo resultado de antes. **Canal do SV** (`canaisSV`): `{"Sv. An.1": "Mista" | "Segmentada"}`; SV fora da lista
  fica no canal da maioria das rotas da mesa (também nos meses fechados). Ao carregar, canal inválido descarta o ajuste da rota e segmento que não é do canal descarta
  só o segmento, **sempre com aviso** no rodapé, em Regras > Dados e alertas e na Administração. A lógica (filtro por
  SV, aplicar à mesa, restaurar, resumo, validação e confronto invalidado) fica em funções puras do `src/adapter.js`.
- **Mês:** vem da API (`index.json` → `mes_referencia.anomes`). Os pilares de cada mês ficam em
  `CONFIG.pilaresConfig` (`src/adapter.js`); mês sem os 5 pilares (lista vazia ou só os pilares 1 a 3) não está
  configurado, e o painel mostra "Pilares de <mês> ainda não configurados" sem calcular pontos nem ranking (a aba
  Regras > Pilares mostra o que já foi definido e o que falta). Como mês fechado, ele deixa o acumulado do SV
  "incompleto": nunca é calculado com parte dos pilares. API fora do ar: base embutida só no mês dela ("base embutida
  (outubro)").
- **Pilares de novembro e dezembro (Back Office, 29/10/2026):** 1 a 3 iguais aos de outubro (Mista: Sabores,
  Retornáveis, Missões Guiadas; Segmentada: Sabores, Refri Single, Powerade; "Volume Individuais" = Refri Single).
  **Novembro tem os 5 pilares:** os coringas 4 e 5 são os mesmos de outubro (Mista: Sucos e Powerade; Segmentada:
  Sucos e Missões Guiadas), informado pela Karen em 04/11/2026. **Dezembro também, desde 03/12/2026** (etapa 35,
  informado pela Karen): os coringas 4 e 5 são os mesmos de novembro, então os três meses do Q4 têm os mesmos 5
  pilares em cada canal, na mesma ordem. Mês sem os 5 no `CONFIG` fica "ainda não configurado" e não calcula nada.
  Os coringas da Administração só trocam os 4 e 5 de um mês que já tem os 5 pilares no `CONFIG`.
- **Prévia × oficial (decisão de 04/11/2026):** o fechamento oficial do incentivo é depois do fechamento do **flash de
  vendas** (em torno do dia 12), porque até lá notas são canceladas e retornadas. Mês fechado com
  `fechamento_final: false` está em **prévia** (o gerador o regrava a cada rodada); com `true`, é **oficial** e traz
  `oficial_em`. O rótulo de cada mês sai de `estadoFechado` no adaptador ("Prévia (pode mudar até o fechamento do
  flash)" ou "Oficial, selado em dd/mm/aaaa") e o acumulado do trimestre do SV que use algum mês em prévia aparece como
  **provisório** na Supervisão, no Ranking, no rodapé e em Regras > Dados e alertas (`meta.acumulado.previa`).
  **Nenhuma regra de cálculo muda:** pontos, gatilhos, confrontos e ranking continuam saindo do motor; só o rótulo muda.
  Quem sela é o gerador, quando o Back Office marca o flash na Administração e o PR é mesclado.
- **Meses fechados:** o adaptador lê `index.json` → `fechados` e carrega os `fechado/AAAAMM.json` dos meses do
  trimestre anteriores ao de referência (meta e realizado por rota, online = 0). A entrada do motor tem todos os meses
  até o vigente: cada mês com os pilares e os confrontos dele; a mesa do SV em cada mês é a supervisão da rota naquele
  mês, o canal da rota é o da base de segmentação atual (provisório) e o canal do SV é o do mês corrente. Pontos acumulados do SV = soma mês a mês; gatilho de
  volume do SV = Σ(Real + Online) ÷ Σ Meta de Refrigerantes de outubro ao mês vigente; consultor = só o mês vigente.
  Mês fechado que falte ou falhe: aviso, acumulado do SV marcado "incompleto" (o mês não soma nada) e SV sem posição
  oficial até o dado chegar.
- **Missões Guiadas:** em outubro, validada em 100% (3 pontos). Em novembro e dezembro pontua com meta, real e online
  quando houver fonte (`CONFIG.missoesConfig` + `api/v1/missoes.json`); sem fonte, aparece "sem dados" e não pontua.
  **Dezembro não tem entrada em `missoesConfig` (decisão da IM em 03/12/2026, etapa 35):** a base do mês traz quatro
  missões, a meta por rota não foi decidida e uma delas ("Digital · pedido no BandToGo") é medida pela **origem do
  pedido**, não por cobertura de produto por cliente — o cruzamento de hoje não a apura e daria zero em silêncio.
  Enquanto isso o pilar fica "sem dados" e o teto do mês é o dos 4 pilares de volume (20 pontos), nunca 100% assumido.
  **Desde 18/11/2026 o arquivo vem do cruzamento entre a base de clientes elegíveis e a cobertura por cliente ×
  produto** (decisão informada pela Karen em 17/11/2026): com isso o pilar **tem Online (hoje)**, e o adaptador
  (`linhaDasMissoes`) passa a preencher a medida — o % é (Real + Online) ÷ Meta, pelo motor, como em qualquer pilar.
  A **meta dia continua fora** do pilar. O arquivo antigo, sem `rotas_online`, continua sendo lido: `somaDasMissoes`
  devolve `temOnline: false` e o Online fica nulo, como antes. `estadoMissoes` entrega para a tela, só como
  apresentação, qual base foi carregada (`baseDeElegiveis`: arquivo, pares, linhas ignoradas e o motivo), o resultado
  da conferência com a fonte anterior (`comparacao`) e as rotas que receberam mais realizações do que têm elegíveis
  próprios (`acimaDosElegiveis`, que nomeia a rota da meta **e** a rota do cliente). Os elegíveis **não são
  denominador**: a meta continua vindo de `missoesConfig`.
- **Missões Guiadas de um mês FECHADO vêm do snapshot (04/12/2026, etapa 36):** o `missoes.json` é de **um mês só** e
  não congela com o fechamento — em 03/12/2026 a API virou para dezembro e o realizado de novembro, já fechado, passou
  a ser lido do arquivo de dezembro (vazio), em silêncio. A guarda do mês agora é **uma só**:
  `fonteDoMesDasMissoes(dados, cfg, mes)` escolhe a fonte e confere o `anomes` — mês corrente → `missoes.json`; mês
  fechado → o bloco `missoes` do `fechado/AAAAMM.json` (`missoesDoFechado`); outubro → nada, porque entra validada em
  100% pelo motor. Arquivo de outro mês, sem `anomes` ou ausente: **indisponível com motivo**, nunca número e nunca
  zero. `missoesEstrat` e `montarEntrada` usam essa porta, e há teste varrendo a tela e o código atrás de quem chame
  `fonteDasMissoes` direto. Mês fechado **sem** o bloco não zera o mês: o pilar fica "sem dados", o mês soma os pilares
  de volume que tem (o teto cai) e o acumulado do SV fica **provisório** — campo próprio `mesesPilarIncompleto` na
  entrada do motor e `acumuladoProvisorio` na saída, **nunca** `mesesIncompletos` (que é "o mês inteiro faltou" e
  continua zerando). Quem **já** bate o gatilho de pontos mantém posição oficial e "Bateu!" (o que falta só pode
  somar); quem não bate fica em `REGRAS.status.incompleto` ("Incompleto"), nunca "-"; sem o gatilho de **volume** o "-"
  continua. Os textos da tela saem do adaptador (`etiquetaProvisorio`, `textoProvisorioCurto`, `textoProvisorioJunto`,
  `rotuloProvisorio`, `textoRodapeProvisorio`, `linhasDoPilarIncompleto`) e aparecem na Supervisão, no Ranking, no
  rodapé e em Regras > Dados e alertas, sempre com o mês nomeado. Como etiqueta, cabeçalho e rodapé são de **uma
  linha**, os dois motivos (mês em prévia e pilar sem fonte) saem numa cláusula só, que nomeia o mês uma vez.
- **Etapa 36B (07/12/2026) — só apresentação, nenhum número muda.** Duas correções de tela da revisão da IM:
  **(1) a barra de título do Ranking.** Os dois quadros do Ranking dividem a largura, então aquela barra tem metade
  do espaço das outras abas, e título e etiqueta disputavam a mesma linha: com **Segmentada** ela já estourava na
  `main` (`scrollHeight` 52 contra `clientHeight` 43) e com a etiqueta nova estourava também com gerência filtrada.
  Agora o título **largou o " · provisório"** e quem diz isso é a etiqueta, na forma curta do adaptador —
  `rotuloProvisorio(previa, prov, pilar, true)` → **"provisório: novembro"** (os meses dos dois motivos, sem repetir,
  por `mesesProvisorios`), com o motivo por extenso no `title`. Mais o título do Ranking em 20 px (`#v-rank .tt`) e a
  etiqueta de lá em 15 px (`.tag.sm`). Medido no painel gerado, nas **26 combinações de canal × gerência**: 0
  estouram, em 1920×940 e em 1366×768 (na `main`, 10). A **Supervisão**, cuja barra é larga, continua com a forma
  longa.
  **(2) a marca do total do SV.** `provisório` (e `incompleto`) ficavam coladas ao número, em 9 px, e estouravam a
  célula em toda linha (`clientWidth` 47 contra `scrollWidth` 52). Agora a marca desce para a **segunda linha dentro
  da própria célula** (`.trow .tp.mk`, `flex-direction:column`) e vai a 10 px: 47 × 47, nenhuma linha estoura, e o
  **GRID das tabelas não muda** — a marca não entra em nenhum cálculo de coluna. A palavra do provisório sai de
  `etiquetaProvisorio()` (`marcaTot`), e não mais de um literal na tela.
- **Confrontos:** cada um é apurado com os dados do mês dele (fechado ou corrente); a tela Confrontos tem a escolha do mês.
  **O +5 só entra com o mês fechado (30/10/2026):** os meses anteriores do trimestre e, no período de fechamento da API
  (`meta.fechamento`), o próprio mês de referência. O SV soma o +5 no acumulado. **As rotas da mesa não recebem o +5
  (03/11/2026):** no motor, `confrontoVencido`, `pontosConfronto` e `bonusPendente` da rota ficam sempre false/0.
  No mês aberto o motor devolve o bônus em `bonusPendente`, fora dos pontos, do gatilho, do status e do ranking.
- **Totais da aba Estratégicos:** o adaptador expõe `totaisGerencia` (de `gerencias/{GC}.json` → `produtos`) e
  `totalEmpresa` (de `resumo.json` → `empresa.produtos`); se o `resumo.json` falhar, o total vira a soma das
  gerências e o painel registra o motivo em `meta.aviso`. A montagem das linhas fica em `montarEstrat()`, no
  adaptador — é só soma de volume: pontos, gatilhos e ranking continuam só no motor.
- **Quadro de pontuação da Band (23/11/2026, etapa 30):** acima da tabela da aba Estratégicos, mostra uma caixa por
  mês do trimestre já iniciado (os fechados e o vigente) mais o **acumulado**, e, à direita, o detalhe por pilar **só do
  mês vigente**. São as **faixas do incentivo aplicadas ao % de cada pilar da linha TOTAL da própria aba** — a empresa
  inteira, com todas as rotas que tiveram Real. **Desde 02/12/2026 (decisão da Karen; documento de regras v5.0) os
  Estratégicos têm pontos, gatilho e premiação, e só a Band pontua:** o quadro mostra os pontos de cada mês e o
  **acumulado do trimestre**, que é o que decide, contra o **mínimo de `REGRAS.gatilhoPontos.BAND`** (40 por padrão,
  trocável pelo `ajustes.json` e pelo campo "Mínimo da Band" da Administração — nenhum número de regra na tela). O
  estado do acumulado sai de **`motor.gatilhoBand`** e aparece por extenso: **atingido** (≥ o mínimo), **não
  atingido** (abaixo e sem mais nada a somar) ou **incompleto** (abaixo e ainda pode somar — mês ou pilar faltando,
  mês que nem começou, ou o mês vigente ainda correndo). Acumulado que **já** bate o mínimo é **atingido mesmo com
  mês faltando**: o que falta só soma. As **gerências não pontuam** — a tabela abaixo continua sendo volume, sem
  pontos e sem status —, o quadro diz isso em texto, na tela, e **o valor do prêmio não aparece em lugar nenhum**
  (**os premiados são os cargos estratégicos**, decisão informada pela Karen em 08/12/2026, que resolveu a pendência
  13 do documento de regras; o painel não nomeia público premiado nem valor. ⚠️ Se há um gatilho **individual** além
  do da Band é a pendência 14).
  O cálculo é de `pontosBand()` no adaptador, que só chama `motor.calcPilar`, `motor.gatilhoBand` e lê
  `motor.REGRAS.faixas`:
  **nenhuma faixa nova e nenhuma conta na tela**. O máximo do mês é nº de pilares × a maior faixa (hoje 5 × 5 = 25,
  desde que **Missões Guiadas** entrou na aba em 30/11/2026). Com 5 pilares a lista por pilar fica em **duas
  colunas** (`.etppl`), para a aba continuar sem rolagem em 1920×1080, 1920×940 e 1366×768.
  Pilar **sem meta** no mês não pontua, aparece como "–" e deixa o mês **incompleto** (nunca somado como zero); mês
  fechado que falte, não carregue ou não traga `totais` no snapshot fica **indisponível** (nunca se soma rota por
  rota) e o acumulado sai incompleto. O selo de cada mês fechado é o mesmo da tela (prévia × oficial,
  `estadoFechado`); o mês vigente é **parcial** e muda até o fechamento.
- **Missões Guiadas nos Estratégicos (30/11/2026, etapa 31):** `missoesEstrat(dados, cfg, mes)` é a função pura que
  soma o pilar por gerência e para o Total Band, a partir de `fonteDasMissoes` + `linhaDasMissoes` — a **mesma** fonte
  das rotas, sem nenhuma segunda leitura do `missoes.json`. A meta é `metaPorRota` × as rotas que **têm** missão
  (rota da API fora do arquivo não soma); rota do arquivo que a aba não soma (sem gerência no cadastro, ou sem canal)
  vira **alerta com o código**. O bloco entra em `montarEstrat()` pela chave `CHAVE_MISSOES` — nunca dos totais da
  API — e em `pontosBand()` como mais um pilar, com **outubro validado em 100%** pelo próprio `motor.calcPilar`
  (`missaoValidada`), nunca por um número escrito. Estados: `validada`, `ok`, `sem dados` (mês sem meta em
  `missoesConfig`) e `indisponivel` (o `missoes.json` **não é do mês pedido**: o arquivo é de um mês só e não congela
  com o fechamento). A conferência compara a soma das gerências, a das supervisões e a das rotas: diferença é **faixa
  amarela** e aviso em Dados e alertas, e **nada é ajustado**.

## Comandos
```
python scripts/build.py                                         # regenera ../frontend/desafio-q4.html
node --test tests/motor.test.js tests/adapter.test.js           # testes (Node 18+)
python scripts/preparar_dados.py Infos_modelo.xlsx base.xlsx    # atualiza a base embutida (pip install openpyxl pandas)
```

## Pontos a confirmar (também na aba Regras > Pendências)
1. Meta e realizado do Supervisor: usando a soma de todas as rotas da mesa nos pilares do canal do SV; 4 supervisões têm
   rotas nos dois canais e ficam no canal da maioria (Mista), salvo escolha do admin.
2. Refri Single = Refrigerantes Individual na Segmentada.
3. Rotas sem canal e em dois segmentos (6); Real vazio tratado como dado ausente.
4. Canal Mista/Segmentada ainda vem da base embutida, não da API (ou do ajuste do admin).
5. Regras do Back Office: prazo dos confrontos, +5 sem gatilho de volume, % acumulado de Refri do SV, desempate do SV,
   e se o período de fechamento da API já conta como mês fechado para o +5 do confronto (adotado: conta).
6. Segmentação da supervisão (28/10): Mini e Mod como canal Segmentada, e Sem canal fora dos pontos, do ranking e da
   premiação da Rota — no documento de regras desde a v3.6 (seção 1). Falta implementar a soma do SV com as rotas Sem
   canal (decisão de 30/10; pendência 9 do documento de regras).

Resolvido (05/11/2026): a aba Regras (pendência 4, resolvida, e a lista de dados) diz que o Real é o faturado até ontem
e que o faturado de hoje aparece só no Online, como mostrou a medição de 28/10/2026. Os textos da aba Regras e da
Administração citam o documento de regras v3.6.

Resolvido: a categoria Refrigerantes do gatilho de 95% vem da API (agrupador `Refrigerantes`, todos os itens de refri).

Resolvido (30/10/2026): Real do Total Band da API x Real do SAC. Com o SAC das 15:20 e a API das 15:15, a meta é igual
nos 6 produtos e o Real da API fica de 0,006% a 0,036% acima, sem mudar faixa de pontos nem gatilho. O desvio de 1,38%
do Refri Single visto em 28/10 coincidiu com 24 rotas que tinham Real e ainda não tinham meta nesse pilar; com a meta
carregada, ele sumiu (`backend/scripts/diagnosticar_real.py`).
