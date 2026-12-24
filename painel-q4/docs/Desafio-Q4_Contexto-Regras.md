# Desafio Q4 2026 — Regras do incentivo (Coca-Cola Bandeirantes) — v5.3 (24/12/2026)

**v5.3:** **Missões Guiadas contam a compra do cliente elegível que está fora do cadastro ativo** (decisão da Karen em
24/12/2026; seção 4), na rota da chave da meta, como no portal e no SAC. Sem compra, o par continua ignorado, com
aviso. Nenhuma outra regra muda.

**v5.2:** **o mínimo de pontos do SV passa de 60 para 45** acumulados no trimestre (decisão informada pela Karen em
24/12/2026; seções 3, 6, 7 e 8). Vale para os dois canais e para o **trimestre inteiro**, porque o gatilho do SV é um
só, no acumulado. O gatilho de volume (Refrigerantes ≥ 95%) continua obrigatório, e nada mais muda: faixas, pilares,
confrontos, ordem do ranking, posições premiadas, mínimo do Consultor (20) e mínimo da Band (40). As versões abaixo
citam o 60 porque era o mínimo de então.

**v5.1:** **rota virtual só na supervisão** (decisão de 22/12/2026; seção 1). A rota sem vendedor alocado,
atendida só pelo supervisor, **soma no SV, na gerência e na Band** e **não aparece** no acompanhamento do Consultor:
sem linha, pontos, posição ou status. A lista é configuração (`ajustes.json` → `rotasSoNaSupervisao`) e hoje tem a
**T35**. Nenhum número de supervisão, gerência ou Band muda, nem a posição oficial de nenhuma rota.

**v5.0:** duas decisões de regulamento, as duas informadas pela **Karen em 08/12/2026** (seções 1, 3, 6, 7, 8 e 9).
**(1) O mínimo de pontos do Consultor é 20 no mês**, em vigor desde **24/11/2026**: a redação das versões v3.6 a
v4.9, que dizia **17**, deixa de valer. **A história não se apaga, porque é ela que explica o status de meses já
apurados:** o mínimo era 20, passou a **17** em 29/10/2026 (decisão da gerência de planejamento e da IM) e voltou a
**20** em 24/11/2026, quando o `ajustes.json` publicado recebeu `gatilhoPontos.RT: 20`. **Outubro foi apurado com
17.** O painel aplica o 20 desde 24/11/2026, porque o ajuste publicado sobrepõe o padrão do motor; nesta versão o
**padrão do motor** também passa a 20, para a regra em vigor não depender de um arquivo que pode faltar ou ficar
ilegível (como o 17 em 05/11/2026 e o mínimo da Band na v4.9). **Nenhum número do painel muda com isso.** Em
**novembro/26**, medidas no snapshot do mês, **9 rotas** — todas da **Mista** — ficam entre **17 e 19 pontos** com o
gatilho de volume batido: eram aptas pelo 17 e não são pelo 20.
**(2) Os premiados dos Estratégicos são os cargos estratégicos**, o que resolve a **pendência 13**, aberta na v4.9.
Nada além disso foi dito: **não** há lista de pessoas, nome de cargo nem condição nova, e **se existe um gatilho
individual além do da Band continua sem resposta** (pendência 14). O **valor** do prêmio, o orçamento e o custo
seguem **fora do painel e do repositório** (seção 11), e o painel continua mostrando só pontos, gatilho e estado do
acumulado. Nenhuma outra regra muda: faixas, pilares, gatilho de volume, mínimo do SV (60), mínimo da Band (40),
confrontos, ranking e premiação ficam idênticos.

**v4.9:** **os Estratégicos passam a ter pontos, gatilho e premiação** (decisão da Karen, informada em
02/12/2026; seções 1, 3 e 8). É **mudança de regulamento**, não de tela: a frase das versões anteriores —
"Estratégicos: só volume por gerência, sem pontos, gatilhos ou premiação" — **deixa de valer**. Quatro pontos:
(1) os Estratégicos têm pontos, gatilho e premiação; (2) **só a Band pontua** — as gerências continuam só com
volume, sem pontos, sem status e sem posição, e a tabela por gerência não ganha coluna de pontos; (3) **só o
acumulado do trimestre vale** — os pontos de cada mês continuam aparecendo, porque é assim que se lê o
acumulado, mas quem decide é a soma; (4) o **gatilho é de 40 pontos acumulados**, contando **Missões Guiadas**
entre os pilares, ou seja, sobre os mesmos **5 pilares** que a aba já mostra. O mínimo é configuração
(`REGRAS.gatilhoPontos.BAND`, trocável pelo `ajustes.json`), nunca número escrito na lógica nem na tela.
O acumulado tem **três estados**, sempre com texto e nunca só cor: **atingido** (acumulado ≥ gatilho),
**não atingido** (abaixo do gatilho **e** nada mais pode somar) e **incompleto** (abaixo do gatilho e ainda
pode somar — mês ou pilar faltando, mês do trimestre que nem começou, ou **o mês vigente ainda correndo**).
A assimetria é de propósito: acumulado que **já** bate o gatilho é **atingido mesmo com mês faltando**, porque
o que falta nunca subtrai. Nenhum outro número muda: faixas, pontos de cada mês, tabela por gerência, linha
TOTAL, abas Rota, Supervisão, Ranking e Confrontos e os gatilhos de SV (60) e Consultor (17) ficam idênticos.
⚠️ **A quem a premiação se aplica** (quem recebe e em que condição) **não foi dito** e é a pendência 13.

**v4.8:** **Missões Guiadas de dezembro passa a pontuar** (decisão da Karen, informada em 03/12/2026; valor da
origem confirmado em 08/12/2026; seções 2, 4 e 9). São **quatro** missões — "Traga de Volta", "Aumente a Família",
"Digital · pedido no BandToGo" e "Mesa de Fim de Ano" — e a **meta é 18 por rota**; no SV, na gerência e no Total
Band a meta é **18 × o número de rotas que entram na soma**, nunca 18 fixo num nível acima. **As quatro andam
juntas com o 18:** configurar três missões contra a meta das quatro penalizaria toda rota com um número que
*parece* certo, então ou entram as quatro, ou o pilar fica "sem dados". Três das quatro são apuradas como em
novembro, pela **cobertura por cliente × produto**; a **Digital** é a primeira missão medida por outra coisa — a
**origem do pedido** (`ORIGEM_Pedido = 'B2B'`, o app Band ToGo) —, e vale quando o cliente elegível tem **qualquer
positivação no mês** com aquela origem, contado **uma vez só**. O valor `'B2B'` foi **confirmado por reconciliação**
com a planilha do Back Office (corte da manhã de 08/12/2026: **321 realizações em 154 rotas**, os dois números
exatos), nunca deduzido do nome: `'Coke ToGo'`, o outro candidato, daria 432 em 172 rotas. Com isso o teto do mês
volta a ser o dos **5 pilares: 25 pontos**, e a **pendência 5 está resolvida**. Nenhuma regra de cálculo muda:
faixas, gatilhos, confrontos, ranking, outubro e novembro ficam idênticos.

**v4.7:** **produto que volta ao estoque entra como ACRÉSCIMO na base das Missões Guiadas** (decisão da Karen,
informada em 07/12/2026; seção 4). É o **sentido de volta** da regra da v4.2, que trata do produto que **sai** por
falta na empresa: quando o produto **retorna** ao estoque e o cliente **recompra**, o código **entra de novo na base
de elegíveis sem que o outro saia** — o cliente fica elegível nos **dois** produtos da missão, e nenhum par
existente é removido. As duas regras são os dois sentidos do mesmo movimento e não se contradizem. O critério
**continua sendo o da v4.2**: a base tem de reconciliar integralmente com a cobertura do SAC — acrescentar um par
elegível **não cria realização nenhuma**, porque o par só conta se a cobertura mostrar que aquele cliente comprou
aquele produto no mês; se não comprou, fica elegível e não coberto, e soma zero. E como **nada é removido**,
nenhuma rota e nenhuma supervisão pode **perder** ponto por um acréscimo: só ficar igual ou subir. O próprio
formato da base já previa o caso — em novembro/26, em "Aumente a Família", **102 dos 1.879 clientes** têm dois
produtos, e **79 deles** têm exatamente o par do caso de referência. Caso de referência: **6 clientes da rota 421**
recuperaram o produto **3387** em **novembro/26** (seção 4). Nenhuma outra regra muda: faixas, pilares, gatilhos,
confrontos e ranking continuam como estão.

**v4.6:** **pilar sem fonte num mês FECHADO não zera o mês** (decisão informada pela IM em 04/12/2026; seções 4 e 8).
O arquivo das Missões Guiadas é de **um mês só** e não congela com o fechamento: em 03/12/2026 a API virou para
dezembro e o realizado de **novembro**, já mês fechado, passou a ser lido do arquivo de dezembro — que está vazio.
Medido na API de 02/12/2026, antes da virada: **70 pontos de Missões em 19 das 35 supervisões**, contra o gatilho de
60 do trimestre. A regra que passa a valer, para qualquer pilar e qualquer mês fechado:

- o pilar sem fonte fica **"sem dados"**: não pontua, **não vira zero** e nunca assume 100%;
- o **mês não zera**: ele continua somando os pilares de volume que tem, e o **teto do mês cai** (em novembro/26, 20
  pontos em vez de 25). Zerar o mês trocaria um dado que falta por um dado errado;
- o **acumulado do trimestre do SV fica provisório**, com o mês nomeado na Supervisão, no Ranking, no rodapé e em
  Regras > Dados e alertas, sempre com texto e nunca só cor. Isso é diferente de **mês fechado ausente**, que
  continua zerando o mês e tirando a posição oficial;
- **o que falta só pode SOMAR** (de 0 a 5 pontos por SV), então: quem **já** bate o gatilho de pontos **mantém a
  posição oficial e o "Bateu!"** — nenhum dado pendente desfaz o que ele já atingiu —, e quem **não** bate fica com o
  status **"Incompleto"**, nunca **"-"** ("-" diria que a pessoa não fez). Sem o gatilho de **volume** o "-" continua,
  porque o pilar que falta soma pontos e nunca volume;
- a **ordem** do ranking é provisória: as Missões valem de 0 a 5 e não o mesmo para todos, então duas supervisões
  podem trocar de lugar quando o dado voltar. A tela diz isso.

Para isso não acontecer de novo, o realizado das Missões de um mês passa a ser **guardado no snapshot do mês fechado**
(`fechado/AAAAMM.json` → bloco `missoes`), no mesmo fechamento em que o volume e a cobertura são guardados, e um mês
fechado é lido **dali**. **Outubro é exceção e não precisa de snapshot:** lá a missão entra validada em 100% pela
regra do mês. A **pendência 6 está resolvida**; a recuperação de novembro/26 saiu em 07/12/2026 (seção 8, item 6).
Nenhuma outra regra muda: faixas, pilares, gatilhos, confrontos e o ranking continuam exatamente como estão.

**v4.5:** **os coringas 4 e 5 de dezembro são os mesmos de novembro** (decisão informada pela Karen em 03/12/2026;
seção 1). Com isso os **três meses do Q4 têm os mesmos 5 pilares em cada canal**, na mesma ordem, e dezembro volta a
calcular pontos e ranking — a API virou para dezembro em 03/12/2026 e o mês estava mostrando "Pilares de dezembro
ainda não configurados" para todo o time de vendas. A **pendência 4 está resolvida**. A fonte das **Missões Guiadas de
dezembro continua em aberto** (pendência 5) e o pilar segue "sem dados": a base do mês tem **quatro** missões, a meta
por rota não foi decidida e uma delas ("Digital · pedido no BandToGo") é medida pela **origem do pedido**, não por
cobertura de produto por cliente, e o cruzamento de hoje não a apura (seção 4). Enquanto isso o teto do mês é o dos
**4 pilares de volume (20 pontos)**, nunca 100% assumido. Nenhuma outra regra muda: faixas, gatilhos, confrontos,
ranking e os meses de outubro e novembro continuam exatamente como estão.

**v4.4:** **correção do código do produto da troca de novembro** nas Missões Guiadas (informada pela IM em
30/11/2026; seção 4). Na troca por falta na empresa da v4.2, o produto que entrou no lugar do 2167 é o **2894**
(DV NEC MANGA LT 290ML), e não o 2897, que foi **lançado errado** na base de elegíveis. A exportação do SAC
(Planificador das Missões de novembro) usa o 2894 nos mesmos 70 clientes e o 2897 não tem cobertura nenhuma no mês.
**A regra da v4.2 não muda:** o 2167 continua fora e o realizado dele continua não sendo preservado — muda só o
código que entrou. Corrigido na base do mês (`backend/dados/missoes/202611.csv`, 70 linhas, mesmos 3.963 pares e os
mesmos 47 produtos); nada no código muda e o `missoes.json` é regravado pela rodada seguinte do gerador. Nenhuma
outra regra muda: faixas, pilares, meta de 10 por rota, gatilhos, confrontos e ranking continuam como estão.

**v4.3:** os **Estratégicos passam a acompanhar o pilar Missões Guiadas** (decisão informada pela IM em
30/11/2026; seções 1, 4 e 8). Os Estratégicos são medidos nos pilares da SV Mista, e Missões Guiadas é um deles:
agora ele aparece na aba por **gerência** e no **Total Band**, e entra no quadro de pontuação da Band. A meta sobe
de **rota → supervisão → gerência → Band** (10 por rota que tem missão) e o realizado é o **mesmo das rotas**, sem
nenhuma fonte nova e sem nenhum cruzamento novo. Em **outubro** o pilar conta como **validado em 100%**, a mesma
regra das rotas e dos SVs; em **novembro e dezembro** vale a regra normal do mês. Os Estratégicos continuam **sem
pontos de pessoa, sem gatilho e sem premiação**, e o quadro da Band continua sendo **leitura de volume**. Nenhuma
outra regra muda: faixas, pilares, meta de 10 por rota, gatilhos, confrontos e ranking de Rota e SV continuam
exatamente como estão.

**v4.2:** entra a **troca de produto por falta na empresa** nas Missões Guiadas (decisão informada pela Karen em
25/11/2026; seção 4) e a regra de **contagem por par distinto cliente + produto**. Quando um produto sai dos
pilares das missões por falta no estoque, o código sai da base de elegíveis e **o realizado dele não é
preservado**. Caso de referência: em novembro/26 o 2167 saiu e o 2894 entrou (o 2897, registrado na v4.2, foi
um lançamento errado na base, corrigido na v4.4). A base de novembro foi substituída na mesma data (3.963
pares, 47 produtos). Nenhuma outra regra muda: faixas, pilares, meta de 10 por rota,
gatilhos, confrontos e ranking continuam como estão, e a fonte do realizado segue sendo o cruzamento da v4.1.

**v4.1:** o realizado das **Missões Guiadas** passa a sair do **cruzamento entre a base de clientes elegíveis e a
cobertura por cliente × produto** (decisão informada pela Karen em 17/11/2026; seção 4), no lugar do relatório de
progresso de tarefa. A regra de contagem é a da cobertura — a primeira compra do produto pelo cliente no mês marca a
missão — e o resultado é **idêntico** ao da fonte anterior (conferência da IM em 17/11/2026 e medição do gerador em
18/11/2026: zero divergências). Com a troca o pilar **ganha Online (hoje)**, que a fonte antiga não enxergava. A base
de elegíveis é **montada à mão todo mês** e publicada por PR antes do dia 1; sem ela o pilar fica "sem dados" e não
pontua. Nenhuma outra regra muda: faixas, pilares, meta de 10 por rota, gatilhos, confrontos e ranking continuam
como estão.

**v4.0:** entra a **troca de apuração entre duas supervisões** (solicitada pelo GC de Anápolis em 09/11/2026,
autorizada pela Carol em 16/11/2026 e informada pela Karen em 17/11/2026; seções 5 e 8). Quando dois supervisores
trocam de mesa no meio do trimestre, a apuração de um mês já encerrado pode **mudar de dono** entre as duas
supervisões, para que cada pessoa carregue no acumulado do trimestre o resultado que ela mesma fez naquele mês.
A troca vale **só nos meses declarados** e **só entre supervisões do mesmo canal**; os valores das **rotas não mudam**.
Nenhuma outra regra muda: faixas, pilares, gatilhos, confrontos e ranking continuam como estão.

**v3.9:** **outubro passa a ser calculado como novembro** (decisão informada pela Karen em 16/11/2026; seção 8). O
Real e o Online de **todo o trimestre** saem pela **chave da meta** — mês, agrupador e rota da meta —, o mesmo
critério do SAC e do flash de vendas; até aqui outubro era o único mês pela chave do faturamento. Nenhuma regra do
incentivo muda: faixas, pilares, gatilhos, confrontos, ranking e status continuam como estão — muda só de onde o
volume de outubro é lido. Na medição de 16/11/2026 o Total Band de outubro caiu **846,5 caixas** (0,008% do Real),
nenhum consultor e nenhum SV mudou de gatilho e nenhum confronto mudou de vencedor. Nessa mesma data saiu a
**exclusão de volume de nota fiscal** de outubro (seção 8): a nota foi **cancelada na origem** e já não está no Real.

**v3.8:** entra a **exclusão de volume de nota fiscal do fechamento** (decisão informada pela Karen em
13/11/2026; seção 8). O Back Office pode tirar o volume de uma nota do fechamento de um mês: a primeira é a de
**outubro/26**, na rota **R32** (gerência RV), no agrupador de **Powerade**. Nada do cálculo do incentivo muda —
pontos, faixas, gatilhos, confrontos, ranking e status continuam como estão —, porque a R32 é rota **virtual e sem
canal**: o volume dela entra só nos totais da gerência e, por isso, na aba **Estratégicos**.

**v3.7:** **Missões Guiadas de novembro passa a pontuar com dado real** (decisão informada pela Karen em
10/11/2026; seções 4 e 9). O realizado da rota é a soma, no mês, de **duas** missões — "Aumente A Família" e
"Traga De Volta" —, a meta da rota é **10**, e o Supervisor soma as rotas da mesa dos dois lados (realizado somado e
meta de 10 por rota que entra na soma). Outubro continua validada em 100% e dezembro continua sem meta. Com isso a
**pendência 5** (fonte de Missões Guiadas) está **resolvida para novembro** e continua aberta para dezembro.

**v3.6:** o mínimo de pontos do **Consultor** passa a ser **17 no mês** (decisão da gerência de planejamento e da IM em
29/10/2026; seções 3, 6, 7 e 8). O **+5 do confronto é só do SV vencedor**: as rotas (Consultores) da mesa **não
recebem** (decisão informada pela Karen em 03/11/2026; seções 1, 5, 6 e 8), e o teto da Rota passa de 30 para **25
pontos**. Entram também, de decisões de 28/10 a 03/11/2026 já implementadas no painel: **canal × segmento** e **canal
do SV** (seções 1 e 10), os **Estratégicos** no painel (seção 1) e o **Real e o Online pela chave e pela rota da meta**
a partir de novembro/26 (seção 8). Entra também a decisão de **04/11/2026** de que o **fechamento do mês cobre os
Estratégicos**, além de Consultores e Supervisões — sempre só com volume, sem pontos nem premiação (seção 8). A
pendência "Real até ontem × faturado de hoje" está **resolvida**, e a dos **+5 do confronto no mês fechado** fica
respondida: entram no dia 1 do mês seguinte e são atualizados até o fechamento do flash, quando congelam (05/11/2026;
seções 5, 8 e 9).

**v3.5:** o **fechamento oficial** de cada mês é feito **depois do fechamento do flash de vendas** (decisão informada
pela Karen em 04/11/2026; seções 8 e 9). Até lá o mês fica em **prévia**: os números ainda mudam, porque notas fiscais
são canceladas e retornadas. Quem marca que o flash de um mês fechou é o Back Office, no painel — a data varia todo mês
e não existe dia fixo.

**v3.4:** os pilares **coringa 4 e 5 de novembro** são os mesmos de outubro (decisão informada pela Karen em
04/11/2026; seção 4). Dezembro continua com os coringas **a decidir**, e Missões Guiadas de novembro segue **sem fonte**
de meta e realizado por rota (seção 9).

**v3.3:** o status "No total" passa a se chamar **"Bateu!"** (decisão da Karen em 31/10/2026). Muda só o nome: a regra é a
mesma, e "Bateu, mas não está no total" segue como está (seções 8 e 9).

**v3.2:** o +5 do confronto só entra depois do fechamento do mês, nos pontos acumulados do SV e nos pontos daquele mês da
mesa (decisão informada pela Karen em 30/10/2026; seções 1, 5, 6, 8 e 9). A parte da **mesa** foi substituída na
v3.6: a Rota não recebe o +5.

**Hierarquia das fontes**
1. Respostas do Back Office/IM (23/10/2026): prevalecem sobre tudo e estão incorporadas abaixo.
2. `Desafio_Q4_Bandeirantes.html` (apresentação oficial).
3. `Incentivo Q4 2026.xlsx` (abas *Mecânica* e *Pilares e Premiação*): só onde o HTML é omisso.
4. O PPTX "Desafio_Q4_Bandeirantes_2026_V2" foi **descartado**.

**Vigência:** outubro, novembro e dezembro de 2026 (Q4).
**Como usar este arquivo:** é a fonte de verdade das regras. Itens marcados com ⚠️ são interpretações a confirmar (seção 9): use-os como estão descritos e sinalize uma nota no painel.

---

## 1. Visão geral

- **Participantes:** Supervisores (SV) e Consultores de Vendas (Rota/RT), em um canal: **Mista**, **Segmentada** ou **Sem canal** (ver abaixo). Cada Consultor pertence à "mesa" de um SV (campo `id_supervisor` no cadastro).
- **Canal × segmento (decisão de 28/10/2026; "Mini e Mod = Segmentada" confirmado em 30/10/2026):** para a regra existem três situações — **Mista**, **Segmentada** e **Sem canal**. O **segmento** é só etiqueta e não muda a regra: Segmentada → **Mini** ou **Mod**; Sem canal → **Neutraliza**, **Eventual**, **Coke Net** ou **Virtual**; Mista não tem segmento. **Mini e Mod são o mesmo canal** para tudo: pilares, ranking, premiação e confronto.
  - A rota **Sem canal** fica **fora dos pontos, do ranking e da premiação da Rota**, e aparece como alerta no painel, com o segmento dela.
  - **Rota virtual só na supervisão (decisão de 22/12/2026):** rota **com canal**, mas sem vendedor alocado, que só o supervisor atende. O volume e a meta dela **continuam na soma do SV, da gerência e da Band**, em todos os meses do trimestre; ela **não é Consultor**: não tem linha, pontos, posição nem premiação. Fica declarada em `ajustes.json` → `rotasSoNaSupervisao` (hoje, T35). É diferente de deixar a rota Sem canal, que hoje também a tira da soma do SV (item abaixo).
  - O **volume e a meta** da rota Sem canal **contam na soma do SV** (decisão informada em 30/10/2026). Decidido, com **implementação pendente**: hoje o painel ainda deixa essas rotas fora da soma do SV (seção 9).
- **Canal do SV (decisão de 29/10/2026) ⚠️:** cada SV aparece em **um canal só** — o escolhido pelo admin ou, sem escolha, o da **maioria das rotas da mesa**. **Empate** (mesmo número de rotas Mista e Segmentada) deixa o SV **fora do ranking**, com aviso no painel, até o admin escolher. O SV é medido nos pilares do canal dele; cada rota continua no ranking do canal dela.
- **Mecânica:** (1) pontos por desempenho em 5 pilares; (2) confrontos entre SVs (+5 pontos **só para o SV vencedor**, que só entram depois do fechamento do mês); (3) gatilhos para validar pontos e entrar na premiação; (4) ranking por cargo e canal.
- **Base de medição:** todos os pilares são avaliados em **TT mês, % sobre a meta**.
- **Estratégicos:** medidos nos pilares da SV Mista, sem confrontos. **Têm aba própria no painel**, que mostra o **volume da gerência inteira** (todas as rotas com Real).
  - **Têm pontos, gatilho e premiação desde 02/12/2026 (decisão da Karen), e só a Band pontua.** O quadro da aba aplica as faixas da seção 2 ao **%** de cada um dos **5 pilares** da linha **TOTAL** (a empresa inteira, Missões Guiadas incluída) e mostra os pontos **de cada mês** e o **acumulado do trimestre**. **Quem decide é o acumulado**: o gatilho é de **40 pontos acumulados**. As **gerências não pontuam** — a tabela por gerência continua sendo volume, sem pontos, sem status e sem posição. O valor do prêmio fica **fora do painel e do repositório** (seção 11). **Os premiados são os cargos
    estratégicos** (decisão informada pela Karen em 08/12/2026, que resolve a pendência 13): é só isso que foi dito —
    sem lista de pessoas e sem nome de cargo —, e o painel continua mostrando **só** pontos, gatilho e estado do
    acumulado, **nenhum público premiado e nenhum valor**. ⚠️ Se há um gatilho **individual** além do da Band,
    continua sem resposta: pendência 14.
  - **Missões Guiadas entra na aba (decisão informada pela IM em 30/11/2026).** Como os Estratégicos são medidos nos pilares da SV Mista e Missões Guiadas é um deles, o pilar aparece por **gerência** e no **Total Band**, ao lado dos itens de volume. A **meta** sobe de **rota → supervisão → gerência → Band**: a meta por rota da configuração do mês (hoje 10) **vezes o número de rotas que têm missão** — rota sem missão no arquivo **não soma meta**. O **realizado** é exatamente o das rotas (o cruzamento da seção 4, com o Online), somado na mesma hierarquia. Em **outubro** o pilar conta como **validado em 100%** para os Estratégicos, igual às rotas e aos SVs; em **novembro e dezembro**, a regra normal do mês (dezembro com as quatro missões e meta 18 desde 08/12/2026, v4.8). A contagem das missões **não entra** na soma de volume, no **% Refri** nem na conciliação da aba, e é mostrada como **número inteiro** (é contagem de cliente × produto, não volume). Desde 02/12/2026 (v4.9) o pilar entra também no **gatilho de 40 pontos da Band**, como os outros quatro; a pontuação continua sendo **da Band**, nunca de gerência nem de pessoa.

## 2. Pontuação por pilar (por mês)

| % do pilar sobre a meta | Limite de cálculo | Pontos |
|---|---|---|
| < 90% | até 89,99999% | 0 |
| ≥ 90% e < 100% | até 99,99999% | 2 |
| ≥ 100% e < 105% | até 104,99999% | 3 |
| ≥ 105% | — | 5 |

- Os limites têm **5 casas decimais**: 90,00000% já vale 2 pontos; 100,00000% vale 3; 105,00000% vale 5.
- Calcular com o valor **sem arredondar**. ⚠️ Ao exibir, **truncar** (não arredondar) para que 99,96% não apareça como "100,0%" valendo 2 pontos.

## 3. Gatilhos

| Cargo | Gatilho de pontos | Período |
|---|---|---|
| SV | 45 pontos | Trimestral (out, nov, dez), **acumulado** |
| Consultor (RT) | 20 pontos | **Mensal**; a pontuação zera todo mês |
| **Band (Estratégicos)** | **40 pontos** | Trimestral (out, nov, dez), **acumulado** |

- **Mínimo do Consultor = 20 pontos no mês** (decisão informada pela Karen em 08/12/2026, em vigor desde
  **24/11/2026**).
  **Histórico, porque o mínimo mudou duas vezes dentro do trimestre e é ele que explica o status de cada mês:**

  | Período | Mínimo do Consultor | Decisão |
  |---|---|---|
  | até 29/10/2026 | 20 pontos | regulamento original |
  | 29/10 a 24/11/2026 | 17 pontos | gerência de planejamento e IM (documento de regras v3.6) |
  | desde 24/11/2026 | **20 pontos** | informada pela Karen em 08/12/2026 (`ajustes.json`, commit "Ajuste de pontuação Min 20") |

  **Outubro foi apurado com 17** — um status de outubro que não bate com o critério de hoje se explica por aí.
  Novembro e dezembro valem com **20**. O valor **não é escrito na lógica nem na tela**: é o padrão do motor
  (`REGRAS.gatilhoPontos.RT`, 20 desde 08/12/2026), que o `ajustes.json` publicado e o campo **"Mínimo da Rota"** da
  Administração podem sobrepor. Ter o valor no motor é o que impede o painel de cair para outro mínimo em silêncio
  quando o `ajustes.json` falta ou está ilegível.
- **Mínimo do SV = 45 pontos acumulados no trimestre** (decisão informada pela Karen em 24/12/2026; até então eram
  **60**, o regulamento original). Vale para o trimestre inteiro e para os dois canais. É o padrão do motor
  (`REGRAS.gatilhoPontos.SV`), que o `ajustes.json` publicado e o campo **"Mínimo do SV"** da Administração podem
  sobrepor. A **consulta do fechamento** de outubro e novembro também passa a usar o 45: ela apura com a regra em
  vigor, sobre o acumulado até o mês consultado.
- **Mínimo da Band = 40 pontos acumulados no trimestre** (decisão da Karen, informada em 02/12/2026; seção 1).
  É o gatilho dos **Estratégicos**, e vale **só para a Band**: nenhuma gerência tem gatilho, pontos ou posição.
  Conta sobre os **5 pilares** da aba, **Missões Guiadas incluída**. Os pontos de cada mês continuam aparecendo,
  mas **o que decide é o acumulado**, com três estados, sempre por extenso na tela:
  - **atingido:** acumulado **≥ 40**;
  - **não atingido:** acumulado **< 40** **e** todos os meses do trimestre já começaram, fecharam e estão completos
    — ou seja, não há mais nada que possa somar;
  - **incompleto:** acumulado **< 40** e **ainda pode somar** — falta mês ou pilar (mês fechado ausente, pilar sem
    meta, Missões "sem dados"), um mês do trimestre **ainda não começou**, ou **o mês vigente está correndo**.
  - A **assimetria** é de propósito: com o acumulado **já** em 40 ou mais é **atingido mesmo com mês faltando**,
    porque o que falta só pode **somar**, nunca subtrair.

**Gatilho de volume:** para os pontos **valerem**, é necessário **≥ 95% do volume da categoria Refrigerantes** (vs meta). A medida é a da categoria Refrigerantes no SAC, e não a soma dos pilares.
- **Consultor:** % do **mês vigente**.
- **SV:** % **acumulado** do trimestre (outubro até o mês vigente).
- Enquanto o gatilho de volume não é atingido, **os pontos não valem**: o status fica **"-"** e a pessoa fica fora do ranking e da premiação. Os pontos de cada pilar, os atuais e os acumulados **continuam aparecendo** no painel (decisão de 26/10/2026; antes ficavam "-").

## 4. Pilares por cargo (iguais para SV e Consultor)

| # | Mista | Segmentada |
|---|---|---|
| 1 | Volume Sabores | Volume Sabores |
| 2 | Volume Retornáveis | Volume Refri Single |
| 3 | Missões Guiadas | Volume Powerade |
| 4 (Coringa Still) | Volume Sucos | Volume Sucos |
| 5 (Coringa Still) | Volume Powerade | Missões Guiadas |

- **Pilares 4 e 5 são "coringa" e mudam de mês para mês.** A tabela acima vale para **outubro**, para **novembro** (desde 04/11/2026) e, desde 03/12/2026, também para **dezembro**: nos três meses do Q4 os coringas acabaram sendo os mesmos. Não fixar pilares no código: ler a configuração mensal dos dados.

**Novembro** (pilares 1 a 3: decisão do Back Office, informada pela Karen em 29/10/2026; **coringas 4 e 5 iguais aos de
outubro**, informado pela Karen em 04/11/2026):

| # | Mista | Segmentada |
|---|---|---|
| 1 | Volume Sabores | Volume Sabores |
| 2 | Volume Retornáveis | Volume Refri Single ("Volume Individuais") |
| 3 | Missões Guiadas | Volume Powerade |
| 4 (Coringa) | Volume Sucos | Volume Sucos |
| 5 (Coringa) | Volume Powerade | Missões Guiadas |

**Dezembro** (pilares 1 a 3: decisão do Back Office, informada pela Karen em 29/10/2026; **coringas 4 e 5 iguais aos
de novembro**, informado pela Karen em 03/12/2026):

| # | Mista | Segmentada |
|---|---|---|
| 1 | Volume Sabores | Volume Sabores |
| 2 | Volume Retornáveis | Volume Refri Single ("Volume Individuais") |
| 3 | Missões Guiadas | Volume Powerade |
| 4 (Coringa) | Volume Sucos | Volume Sucos |
| 5 (Coringa) | Volume Powerade | Missões Guiadas |

- Os pilares 1 a 3 são os mesmos de outubro nos dois meses, e desde 03/12/2026 os coringas 4 e 5 também: as três tabelas desta seção são iguais. Mês sem os 5 pilares na configuração do painel mostra "Pilares de <mês> ainda não configurados" e não calcula pontos nem ranking — nenhum mês do Q4 está nesse estado desde 03/12/2026.
- **Missões Guiadas de dezembro pontua desde 08/12/2026** (v4.8, logo abaixo): quatro missões e meta **18** por rota, então o teto do mês é o dos **5 pilares: 25 pontos**. Enquanto a base do mês ou a apuração da missão Digital faltarem, o pilar volta a "sem dados" — não pontua, **nunca se assume 100% nem zero** — e o teto do mês cai para os **4 pilares de volume: 20 pontos**.
- **Pilares de volume** (os únicos válidos em confronto): todos, exceto Missões Guiadas.
- **Missões Guiadas:** em **outubro** entra **validada em 100%** para todos os cargos que a têm, o que vale **3 pontos**. De **novembro** em diante o pilar tem meta e realizado e pontua nas mesmas faixas dos demais.

**Missões Guiadas de novembro (decisão informada pela Karen em 10/11/2026; fonte trocada em 17/11/2026):**

| Medida | Regra |
|---|---|
| **Realizado da rota** | A soma, no mês, de **duas** missões: **"Aumente A Família"** e **"Traga De Volta"**. As demais missões **não contam**. |
| **Meta da rota** | **10**, igual para todas as rotas. |
| **Supervisor** | A soma das rotas da mesa nos **dois lados**: realizado somado e meta de **10 por rota que entra na soma do SV** (nunca 10 fixo para o SV). |
| **Online / meta dia** | O **Online existe** desde 17/11/2026 (veja abaixo). A **meta dia** continua não existindo para o pilar: a fonte não a traz e nada é suposto. |

**De onde vem o realizado (decisão informada pela Karen em 17/11/2026):** do **cruzamento entre a base de clientes
elegíveis do mês e a cobertura por cliente × produto**, e não mais do relatório de progresso de tarefa. A regra de
contagem é a da cobertura: **a primeira compra do produto pelo cliente no mês marca a missão; compras seguintes não
contam de novo**.

- **Não é aproximação, é a mesma conta por outro caminho.** A conferência da IM em 17/11/2026, com a base de novembro
  e uma exportação do SAC, reproduziu o resultado da fonte anterior **exatamente**: 1.127 realizações em 209 rotas,
  **zero divergências**. A medição de 18/11/2026, já com o gerador, repetiu: **201 rotas, zero divergências**,
  1.321 × 1.321.
- **O pilar ganha Online (hoje):** a cobertura de hoje de quem ainda não estava coberto no mês. O % passa a ser
  (Real + Online) ÷ Meta, como em qualquer pilar. A fonte anterior não enxergava o dia corrente.
- **A base de elegíveis é montada à mão todo mês** (informado pela Karen em 18/11/2026): ela não existe em modelo
  nenhum. Entra no repositório por PR, fora da API, antes do dia 1 de cada mês. Como ela tem código de cliente,
  **nada do conteúdo dela é publicado** — da API saem apenas contagens por rota.
- **Sem a base do mês o pilar fica "sem dados":** não pontua, não vira zero, não assume 100% e **nunca herda o
  número do mês anterior**. O painel avisa em Dados e alertas.
- **Duas rotas, de propósito.** A **realização** conta na **rota da chave da meta**, o mesmo critério do Real desde
  16/11/2026 (seção 8). O **elegível** conta na **rota do cliente**, porque um par elegível sem venda nenhuma não
  tem chave de meta e, portanto, não teria rota. Em novembro/26 as duas coincidem em **100%** dos casos (medido em
  18/11/2026: zero realizações em rota diferente), mas isso não é garantia: quando divergirem, a rota que recebeu
  pode ficar acima dos elegíveis dela. Isso é **alerta com as duas rotas nomeadas**, nunca erro, e **nada é
  recalculado** — a meta do pilar é 10, não os elegíveis. O invariante que vale sempre é outro: realizado + online
  somados em **todas** as rotas = pares elegíveis cobertos no mês.
- **Os elegíveis não são denominador.** Em novembro/26 há entre 18 e 22 pares elegíveis por rota (mediana 20) em 201
  rotas: com meta 10, a missão pede cerca de metade dos elegíveis e é atingível em todas.
- **Rede de segurança da transição:** enquanto durar novembro e dezembro/2026, cada rodada consulta também a fonte
  anterior e compara rota a rota. Divergência vira **aviso** em Dados e alertas, com a contagem, e nunca muda número
  nem derruba a rodada. Fica ligada por configuração, para ser desligada depois.
- **Rota que não aparece** no arquivo fica com realizado nulo: o pilar é "sem dados" para ela, não pontua e entra nos
  alertas. Nunca vira zero. Rota com elegíveis e nenhuma compra fica com **0**, que é o número certo dela.
- **Cliente da base que não está no cadastro** é ignorado, com aviso (13 linhas de 4.019 em 18/11/2026).
- **Dezembro** tem meta e lista de missões desde 08/12/2026 (bloco próprio no fim desta seção): quatro missões e
  meta **18** por rota. A base do mês também precisa estar publicada antes do dia 1.
- A meta e a lista de missões ficam na **configuração** do painel (e podem ser trocadas pelo admin), nunca fixas no
  código ou na tela.
- **Troca de produto por falta na empresa (Karen, 25/11/2026).** Quando um produto sai dos pilares das Missões
  Guiadas por falta no estoque da empresa, o código sai da base e **o realizado dele não é preservado**: a missão
  passa a valer só pelo produto que entrou, contado do zero. O critério é que a base reconcilie integralmente com a
  cobertura do SAC; valor que não possa ser reproduzido a partir dela não entra. Caso de referência: em novembro/26
  o 2167 saiu e o **2894** entrou, mesma lista de 70 clientes, e os 6 realizados e 1 online do 2167 foram
  descartados. O código **2897**, registrado aqui até a v4.3, foi um lançamento errado na base: a correção para o
  2894 é da v4.4 (informada pela IM em 30/11/2026) e **não muda a regra** — muda só o código que entrou.
- **Produto que volta ao estoque entra como acréscimo (Karen, 07/12/2026).** É o sentido de volta do item acima.
  Quando o produto que havia saído **retorna** ao estoque e o cliente **recompra**, o código **entra de novo na
  base** e **o que já estava lá não sai**: o cliente fica elegível nos **dois** produtos da missão. O critério é o
  mesmo da v4.2 — a base tem de reconciliar integralmente com a cobertura do SAC —, e por isso o acréscimo é
  seguro: um par elegível **não vira número por existir**, só conta se a cobertura mostrar a compra daquele
  cliente naquele produto no mês; sem compra, fica elegível e não coberto, somando zero. Como **nada é removido**,
  nenhuma rota e nenhuma supervisão pode **perder** ponto por causa de um acréscimo. O par duplo já é o padrão da
  base: em novembro/26, em "Aumente a Família", **102 dos 1.879 clientes** têm dois produtos e **79 deles** têm
  exatamente o par deste caso. Caso de referência: em novembro/26 **6 clientes da rota 421** voltaram a ser
  elegíveis no **3387** (a base foi de 3.963 para 3.969 pares e o 3387, de 101 para 107 clientes), **sem nenhuma
  linha removida**. Medido em 07/12/2026 na cobertura do mês: **as 6 compras existem**, a rota 421 vai de 10 para
  16 realizações e a supervisão dela, de **3 para 5 pontos** no pilar; **nenhuma outra rota muda**.
- **Contagem.** Real e Online das missões são contados por **par distinto cliente + produto**: a base de origem
  pode trazer o mesmo par em mais de um bloco.
- **Mês fechado: o número vem do snapshot (IM, 04/12/2026).** O arquivo das missões é de **um mês só** e, quando a API
  vira, ele passa a ser o do mês novo. Por isso o realizado de cada mês é guardado no **snapshot do mês fechado**
  (`fechado/AAAAMM.json`), junto com o volume e a cobertura, e um mês fechado é lido **dali** — nunca do arquivo do mês
  corrente, em nenhuma aba. O mês do arquivo é **sempre conferido** antes de qualquer número ser usado. Mês fechado
  **sem** o bloco deixa o pilar "sem dados" e o mês **provisório**, pela regra da seção 8; **outubro é exceção e não
  precisa do bloco**, porque lá a missão entra validada em 100%.
- **Nos Estratégicos (decisão informada pela IM em 30/11/2026).** O mesmo pilar é acompanhado por **gerência** e no
  **Total Band** na aba Estratégicos (seção 1). **Nada de novo é apurado**: a meta e o realizado saem da mesma fonte
  das rotas e são somados por supervisão e por gerência. Regras próprias dessa soma:
  - **Só as rotas que têm missão entram na meta.** A meta da gerência é a meta por rota × o número de rotas dela que
    aparecem no arquivo do mês; rota da API sem missão não soma. A **rota do arquivo que a aba não soma** — sem
    gerência no cadastro, ou sem canal — vira **alerta com o código** em Dados e alertas, nunca descarte em silêncio.
  - **A soma das gerências, a das supervisões e a das rotas têm de coincidir**, e o Total Band tem de ser a meta por
    rota × o número de rotas com missão. Diferença é **faixa amarela e aviso**: nada é ajustado.
  - **Só com o arquivo do próprio mês.** O `missoes.json` é de um mês só e não congela com o fechamento (pendência 5):
    nos Estratégicos, um mês cujo arquivo seja de **outro** `anomes` fica **"indisponível"** — nunca se usa o número de
    outro mês. Outubro não depende do arquivo (é validada).
  - **Meta dia continua não existindo** para o pilar, aqui também: a coluna sai da tela, como nas abas Rota e Supervisão.

**Missões Guiadas de dezembro (decisão da Karen informada em 03/12/2026; valor da origem confirmado em
08/12/2026):**

| Medida | Regra |
|---|---|
| **Realizado da rota** | A soma, no mês, das **quatro** missões da base: **"Traga de Volta"**, **"Aumente a Família"**, **"Digital · pedido no BandToGo"** e **"Mesa de Fim de Ano"**. |
| **Meta da rota** | **18**, igual para todas as rotas. |
| **Supervisor, gerência e Total Band** | A soma das rotas que entram, dos dois lados: realizado somado e meta de **18 por rota que entra na soma** (nunca 18 fixo num nível acima). No Total Band, **201 × 18 = 3.618**. |
| **Online / meta dia** | Como em novembro: o **Online existe** (inclusive na missão Digital) e a **meta dia** continua não existindo para o pilar. |

- **As quatro missões andam juntas com o 18.** Configurar três delas contra a meta das quatro penalizaria toda rota
  com um número que *parece* certo. Ou entram as quatro, ou o pilar fica **"sem dados"** — e o gerador é
  tudo-ou-nada: se a apuração de uma das quatro não vier, **nenhuma** missão do mês é publicada.
- **A base do mês** (publicada em 08/12/2026) tem **7.035 pares elegíveis** e **6.157 clientes distintos**, e
  alcança **as 201 rotas com canal** — entre **29 e 41 pares elegíveis por rota**, mediana **35** (medido em 08/12/2026
  contra o cadastro publicado; o briefing do Back Office falava em 32 a 37 tarefas por rota). Por missão: "Traga de
  Volta" 4.146 pares em 92 produtos, "Aumente a Família" 1.219 em 11 produtos, "Mesa de Fim de Ano" 734 em 5 produtos
  e "Digital · pedido no BandToGo" 936 **sem produto**. ⚠️ A Digital tem elegível em **189 das 201 rotas**: nas outras
  12 nenhum cliente da rota entrou na missão, então ela soma no máximo as outras três — a meta continua 18, porque
  é a mesma para todas as rotas (os elegíveis nunca são denominador).
- **A missão Digital é medida pela ORIGEM DO PEDIDO, não por cobertura de produto.** Ela vale quando o cliente
  elegível tem **qualquer positivação no mês** com origem `'B2B'` (o app Band ToGo), contada **uma vez só**: Real
  (até ontem) e Online (hoje) são disjuntos. É a primeira missão que não se apura por produto, e por isso a base
  ganhou uma quarta coluna **`medida`** (`produto` ou `origem`), opcional — sem ela, como em outubro e novembro,
  toda linha é produto.
- **O valor `'B2B'` foi confirmado por reconciliação, nunca deduzido do nome.** O rótulo da planilha do Back Office
  ("ORIGEM B2B") não é um valor do modelo. Medido em 08/12/2026 na coluna `ORIGEM_Pedido` do
  `AM_FAT_BND_ANALISE_META`, com `'B2B'` a missão dá **321 realizações em 154 rotas** — os dois números exatos da
  planilha do Back Office no corte da manhã daquele dia. `'Coke ToGo'`, o outro candidato plausível, daria 432 em
  172 rotas. Filtro errado aqui daria **zero para todo mundo, em silêncio**, ou um número quase certo: é por isso
  que o valor se confirma contra o número do Back Office, e não pelo nome.
- **Clientes fora do cadastro da API:** 11 pares da base (8 em "Traga de Volta", 1 em "Aumente a Família", 1 em
  "Mesa de Fim de Ano" e 1 na Digital) tinham, em 08/12/2026, cliente que não está no cadastro publicado. **Desde a
  v5.3 (24/12/2026, decisão da Karen), quem comprou conta** no realizado da **rota da chave da meta**, porque a compra
  existe no SAC e o par está na base. Quem não comprou segue **ignorado com aviso**: sem cadastro e sem venda não há
  rota para ele. A meta não muda (é por rota, e os elegíveis nunca são denominador).
- Todo o resto é **igual a novembro**: faixas, Online, as duas rotas (realização na rota da chave da meta, elegível
  na rota do cliente), o invariante, a rota que não aparece no arquivo ("sem dados", nunca zero), a base montada à
  mão e publicada por PR antes do dia 1, e a meta e a lista vindas da **configuração** do painel — nunca fixas no
  código ou na tela. A missão por origem tem um **invariante próprio**, porque sem produto para separar dois pares
  do mesmo cliente contariam a mesma positivação duas vezes: realizado + online de todas as rotas = clientes
  elegíveis **distintos** cobertos com aquela origem, e nenhum cliente com dois valores de origem na mesma missão.

## 5. Confrontos entre supervisores

1. Os confrontos são entre SVs; cada SV decide quem desafiar.
2. O desafio é registrado **na plataforma do incentivo**; depois o SV manda o vídeo no grupo. Vale o registro na plataforma e a **ordem de registro**.
3. Só vale em **pilares de volume** do cargo do SV, sempre em TT mês % sobre a meta.
4. Todo desafiado entra automaticamente no confronto.
5. **Mista só desafia Mista e Segmentada só desafia Segmentada.**
6. Cada SV pode **receber no máximo 1 desafio**.
7. Se todos forem desafiados antes, quem demorou fica sem confronto. Quem não participa perde a chance dos +5 pontos.
8. O Time de Categorias compila os desafios e entrega para a IM.

**Apuração:** vence quem tiver o melhor % sobre a meta do mês no pilar escolhido. **Quem perde não perde nada**; apenas o vencedor ganha os **+5 pontos** daquele mês.
**O +5 é só do SV (decisão informada pela Karen em 03/11/2026):** as rotas (Consultores) da mesa do SV vencedor **não recebem** os +5 pontos. Substitui a regra anterior, de "+5 para o SV e para toda a mesa". Com isso o **teto da Rota é 25 pontos no mês** (5 pilares × 5), e não 30.
**Quando os +5 entram (decisão de 30/10/2026):** **só depois do fechamento do mês**. O SV recebe os +5 nos **pontos acumulados** do trimestre. Durante o mês o vencedor é **parcial**: aparece na tela Confrontos como "vencendo", e os +5 não entram nos pontos, no gatilho de pontos, no status nem no ranking. O mês conta como fechado já no **período de fechamento da API** (do dia 1 até o fim do 1º dia útil do mês seguinte, quando o painel mostra o mês fechado, sem Online).
**Enquanto o mês está em prévia, o +5 é provisório (resposta da Karen em 05/11/2026):** os pontos do confronto entram no
**dia 1 do mês seguinte** e são **atualizados a cada rodada** até o fechamento do **flash de vendas** — o vencedor é
reapurado com os números daquele momento e **pode mudar**. Quando o Back Office marca o flash, o mês sela e o resultado
do confronto **congela** junto (seção 8).
**Troca de apuração (v4.0, 17/11/2026): o +5 vai junto, e o vencedor registrado não muda.** Quando a apuração de um
mês é trocada entre duas supervisões (seção 8), o confronto daquele mês é apurado **antes**, com os números
verdadeiros de cada mesa: o vencedor registrado continua sendo o verdadeiro e **nenhum adversário muda de resultado**.
Só depois a apuração do mês inteiro — pontos dos pilares, os +5 do confronto e o volume que alimenta os gatilhos —
passa de uma supervisão para a outra. Na tela Confrontos o cartão continua mostrando o vencedor verdadeiro, com a nota
de que os pontos foram transferidos para a outra mesa.

**Desempate (confronto e ranking):** vence o maior % de volume de Refrigerantes.
**No painel:** os confrontos do mês são cadastrados na aba Regras > Administração (mês, SV desafiante, SV desafiado e pilar),
publicados por PR no `frontend/ajustes.json` e apurados na tela **Confrontos** (botão ao lado das abas), com o % de cada lado,
o vencedor e o motivo quando o confronto não vale.

## 6. Cenários de pontos (planilha, aba Mecânica)

| Perfil | Cenário | Pilares (mês / tri) | Confrontos (mês / tri) | Total (mês / tri) |
|---|---|---|---|---|
| SV Mista | Máx. | 25 / 75 | 5 / 15 | 30 / 90 |
| SV Mista | 100% | 15 / 45 | 5 / 15 | 20 / 60 |
| SV Mista | 90% | 10 / 30 | — / 0 | 10 / 30 |
| Rota | Máx. / Méd. / Mín. | 25 · 15 · 10 | — (a Rota não recebe o +5) | 25 · 15 · 10 — gatilho: 20 (mensal) |

**Leitura (interpretação):** os cenários equivalem a todos os 5 pilares em ≥105% (25), 100–105% (15) e 90–100% (10). Os **45 pontos** do SV (50% do máximo de 90; 60 até 24/12/2026) equivalem a 100% nos 5 pilares nos 3 meses, **sem depender de confronto vencido**. O **teto da Rota é 25** pontos no mês, só de pilares, porque o +5 do confronto é só do SV (seção 5). Desde 30/10/2026 os +5 do SV só contam com o mês fechado (seção 5): durante o mês, o SV vê só os pontos dos pilares.

⚠️ A planilha mostra os cenários só para Mistas; assumir a mesma escala para Segmentada.

## 7. Premiação (HTML oficial)

**Supervisores — ranking do trimestre, mínimo de 45 pontos e gatilho de volume**

| Posição | SV Mista | SV Segmentada |
|---|---|---|
| 1º | iPhone 18 Pro Max | iPhone 18 Pro Max |
| 2º | PS5 + R$ 2.000 em produtos | PS5 + R$ 2.000 em produtos |
| 3º | PS5 + R$ 1.000 em produtos | — |
| 4º | Robô de limpeza multifuncional Xiaomi | — |
| 5º | Lava-louças 14 serviços | — |
| 6º ao 12º | Air Fryer Forno 25L + R$ 1.000 em produtos (cada) | — |

**Consultores — premiação mensal (out, nov, dez), mínimo de 20 pontos no mês e gatilho de volume**
(17 em outubro, mês apurado com o mínimo de então — seção 3)

| Canal | Premiados | Prêmio |
|---|---|---|
| Mista | 1º ao 40º do ranking | R$ 1.000 em produtos (cada) |
| Segmentada | 1º ao 10º do ranking | R$ 1.000 em produtos (cada) |

## 8. Medidas e status do painel

| Medida | Definição |
|---|---|
| **Meta** | Meta do mês (TT mês) do pilar |
| **Real** | Volume vendido **até ontem** (o faturamento entra no modelo com um dia de atraso; o volume de hoje aparece só no Online) |
| **Meta dia** | Medida pronta vinda da API (não recalcular) |
| **Online** | Venda **de hoje** (parcial, muda várias vezes ao dia) |
| **Diferença** | Real + Online − Meta |
| **%** | (Real + Online) ÷ Meta |
| **Pontos atuais** | Pontos do mês corrente: pilares. No SV, os +5 do confronto vencido só entram depois do fechamento do mês (30/10/2026); a Rota não recebe o +5 (03/11/2026) |
| **Pontos acumulados** | SV: trimestre (meses fechados, com os +5 dos confrontos vencidos neles, + pilares do mês corrente). Consultor: não se aplica, pois zera todo mês ⚠️ |

**Chave do Real e do Online (decisão da Karen em 03/11/2026; todo o trimestre desde 16/11/2026):** o Real e o Online
são lidos pela **chave da meta**, como a story do SAC: mês, agrupador e **rota da meta**, não a rota do cliente. A venda
sem chave de meta fica fora, as rotas **-EV deixam de existir** na API, e o Real de um produto só aparece depois que a
meta dele é carregada.

- **Outubro entrou nessa regra em 16/11/2026** (decisão informada pela Karen): o incentivo inteiro tem de ser calculado
  do mesmo jeito, e o critério oficial — o do SAC e o do flash de vendas — é o da chave da meta. O alinhamento é
  outubro virar novembro, nunca o contrário.
- **O que isso mudou em outubro** (medido no Datasphere em 16/11/2026, comparando o mês inteiro pelas duas chaves):
  o Real do Total Band caiu **846,5 caixas** nos 8 produtos publicados — **0,008%** —, que é exatamente o volume de
  outubro **sem chave de meta** (mês `210012`, agrupador `--`), 99,5% dele em rotas `EV*`. As 15 rotas `-EV` saem da
  API de outubro (3.184,8 caixas), mas só essas 846,5 somem de fato: o resto migra para a rota dona da meta.
- **Efeito na apuração:** 18 das 203 rotas do incentivo mudam algum valor, **3** mudam de faixa em um pilar
  (duas perdem 1 e 2 pontos, uma ganha 1), **nenhum** consultor entra ou sai do gatilho de volume ou do de pontos,
  **1** SV muda os pontos do mês (de 3 para 5) e **nenhum** confronto de outubro muda de vencedor.
- **No gerador**, o mês da virada é uma constante (`REAL_PELA_META_DESDE`, hoje `202610`, o 1º mês do trimestre) e o
  mecanismo continua existindo para o caso de um mês futuro precisar de outro corte.

**Fechamento do mês: prévia × oficial (decisão informada pela Karen em 04/11/2026)**

| Estado | O que significa |
|---|---|
| **Prévia** | O mês já encerrou, mas o resultado ainda pode mudar: até o fechamento do **flash de vendas** (o acompanhamento oficial de notas e volume da Bandeirantes, em torno do dia 12) notas fiscais são canceladas e retornadas. O painel marca o acumulado do trimestre do SV como **provisório**. |
| **Oficial** | O flash daquele mês fechou e o Back Office marcou isso no painel. O resultado do mês **congela**: não muda mais. |

- **O fechamento de cada mês cobre os três públicos** (decisão informada pela Karen em 04/11/2026): **Consultores**,
  **Supervisões** e **Estratégicos**. Para os Estratégicos vale o **volume por gerência**, **sem pontos, sem gatilhos e
  sem premiação por gerência** — desde 02/12/2026 quem tem pontos, gatilho e premiação nos Estratégicos é **só a
  Band**, no acumulado do trimestre (seção 1, v4.9), e a consulta do fechamento continua mostrando só o volume. Desde 30/11/2026 a visão Estratégicos da consulta e a planilha
  `.xlsx` trazem também **Missões Guiadas**, com as mesmas regras da aba: o pilar só vale com o `missoes.json` do
  **próprio mês** (em outubro ele é **validado em 100%**, e por isso meta e real ficam vazios), e a contagem vai como
  **número inteiro** na planilha, não como volume.
- A data do flash **varia de mês para mês**: não há dia fixo. O mês só vira oficial quando o Back Office marca, na
  Administração do painel, que o flash daquele mês fechou.
- Enquanto o mês está em prévia, os pontos, os gatilhos e o ranking continuam aparecendo e sendo calculados
  normalmente, com os números que existem naquele momento — o que muda é só o aviso de que o resultado é provisório.
- **Os +5 do confronto no mês fechado (resposta da Karen em 05/11/2026):** os pontos do confronto entram no **dia 1 do
  mês seguinte**, junto com o fechamento do mês na API, e são **atualizados até o dia do fechamento do flash de
  vendas**. Enquanto o mês está em **prévia**, o vencedor é **reapurado a cada rodada**, com os números daquele
  momento, e **pode mudar**; quando o Back Office marca o flash, o mês sela e o resultado do confronto **congela**
  junto. Isto responde a diferença que havia entre "mês fechado" para o +5 (seção 5, fechamento da API) e o fechamento
  oficial pelo flash: o +5 entra no primeiro e se fixa no segundo.
- **No painel:** a consulta do mês fechado fica em Regras > Administração, só leitura, com as três visões
  (Consultor, Supervisão e Estratégicos) e exportação em `.xlsx` (PR 29, 05/11/2026).

**Exclusão de volume de nota fiscal (decisão informada pela Karen em 13/11/2026):** o Back Office pode decidir que o
volume de uma **nota fiscal** não entra no fechamento de um mês. A regra:

- A exclusão vale **só para o Real**. Meta, META_NEG, meta de cobertura e os pedidos de hoje (Online) não mudam.
- Ela é aplicada **por linha, na consulta**, antes de qualquer soma: rota, supervisão, gerência, empresa e cobertura
  saem todas sem aquele volume de uma vez. **Nunca se subtrai de um total já montado.**
- A nota é identificada pelo **número dela**. A chave mês + cliente + rota + data + agrupador **não serve**: em
  13/11/2026, na R32/Powerade/31-10, o mesmo cliente tinha quatro notas do mesmo valor no mesmo dia.
- A **cobertura** do cliente naquele produto cai **só quando ele não tem outra nota** daquele produto no mês; quem
  tem outra continua coberto.
- O volume que saiu é **conferido** contra o valor declarado: saiu **mais** que o declarado, a rodada é **reprovada**
  e nada é gravado (tirar volume legítimo em silêncio é pior que não rodar); saiu **menos** (ou nada, se a nota foi
  cancelada na origem), a rodada segue com **aviso em destaque**.
- Mês já **selado** pelo flash não é reconsultado, então a exclusão fica inerte depois do selo. Por isso ela tem de
  entrar **antes** de o mês ser marcado no flash.
- **Nada do cálculo do incentivo muda** por causa dela: pontos, faixas, gatilhos, confrontos, ranking e status
  continuam exatamente como estão. A primeira exclusão (outubro/26, rota **R32**, agrupador **Powerade**) está numa
  rota **virtual e sem canal**, que não entra em pontos, ranking, gatilhos nem premiação — só nos totais da gerência
  e, por isso, na aba **Estratégicos**.
- A lista das notas excluídas fica na **configuração do gerador**, nunca no meio da lógica nem da tela, e o mês
  fechado publica rota, agrupador, volume e motivo — **sem número de nota e sem código de cliente**.
- **A primeira exclusão saiu da lista em 16/11/2026:** a nota de outubro/26 (R32, Powerade) foi **cancelada na
  origem** e já não está no Real por nenhuma das duas chaves, então a medição no Datasphere devolveu **0,00** contra
  as 166,95 caixas declaradas. É o caso previsto na regra acima — "saiu menos (ou nada, se a nota foi cancelada na
  origem)" —, e nele a entrada tem de sair da lista, senão o aviso se repete em toda rodada. O volume continua fora
  do fechamento de outubro, agora porque a própria nota não existe mais. A lista está **vazia**.

**Troca de apuração entre duas supervisões (decisão do GC de Anápolis em 09/11/2026, autorizada pela Carol em
16/11/2026 e informada pela Karen em 17/11/2026)**

Quando dois supervisores **trocam de mesa** no meio do trimestre, o resultado que cada um fez num mês já encerrado
fica na mesa antiga. Para que ninguém seja prejudicado, a apuração daquele mês pode ser **trocada entre as duas
supervisões**: cada pessoa carrega no acumulado do trimestre o resultado que ela mesma fez.

| Item | Regra |
|---|---|
| **O que troca** | O resultado mensal: as medidas (meta, real, %) e os pontos de cada pilar, os pontos dos pilares, o **+5 do confronto**, os pontos do mês e o volume que alimenta os gatilhos — o **Refrigerantes** do mês, e com ele o acumulado do trimestre |
| **O que não troca** | Código, nome, canal, as rotas da mesa e a contagem de rotas. **Os valores das rotas não mudam**: muda só o resultado final das duas supervisões |
| **Quando vale** | Só nos **meses declarados**. Os outros meses de cada mesa ficam como estão |
| **Entre quem** | Só entre supervisões do **mesmo canal**. Canais diferentes: a troca é recusada, com aviso, e nada é calculado pela metade |
| **Ordem** | A troca acontece **depois** de o mês estar inteiramente apurado — com os **confrontos já decididos pelos dados verdadeiros** — e **antes** da soma do trimestre e do ranking. Assim o resultado de quem está fora da troca não muda (seção 5) |
| **Quem declara** | O Back Office, no `frontend/ajustes.json` (`trocasSV`), por PR, com o motivo, quem solicitou, quem autorizou e a data. Nunca no código, nunca por supervisão fixa |
| **Mês selado** | A troca é um **ajuste aplicado na leitura**: o `fechado/AAAAMM.json` não é tocado. Mês oficial continua oficial, byte a byte |

**Transparência (obrigatória, porque é um ajuste manual num mês oficial):** a troca aparece com **texto**, nunca só
como número diferente — uma etiqueta nas duas linhas de supervisão, o aviso no detalhe da mesa de que o total exibido
não é a soma das rotas listadas, a nota no cartão do confronto e, em **Regras > Dados e alertas**, uma linha por troca
com motivo, quem solicitou, quem autorizou e quando. Na exportação do fechamento, a aba Supervisões ganha a coluna
**"Apuração trocada"** e a aba Contexto, a linha da troca.

**Caso em vigor (outubro/26, gerência de Anápolis):** a `Sv. An.2#Mista` e a `Sv. An.3#Mista` trocam a apuração de
**outubro** entre si, porque os dois supervisores trocaram de mesa a partir de **novembro/26**. Vale só para outubro e
só para essas duas.

**Status (⚠️ interpretação da regra do Back Office):**

| Situação | Status |
|---|---|
| Gatilho de volume (≥ 95% Refrigerantes) **não** atingido | **"-"** no status (os pontos aparecem, mas não valem) |
| Volume atingido, mas pontos abaixo do mínimo (SV 45 acumulados; Consultor 20 no mês) | **"-"** |
| Volume e pontos atingidos, mas **fora das posições premiadas** | **"Bateu, mas não está no total"** (engajar o time a subir) |
| Volume e pontos atingidos e **dentro das posições premiadas** | **"Bateu!"** (até a v3.2, "No total") |

**Numeração do ranking (decisão de 27/10/2026):** todas as linhas recebem posição, não só as elegíveis. Para quem bate os dois
gatilhos a posição é a oficial (a que vale para a premiação); para os demais é apenas a ordem na tela, por pontos, e aparece em
cinza. A premiação continua restrita a quem é elegível.

### Pilar sem fonte num mês fechado (04/12/2026, informada pela IM)

O arquivo das Missões Guiadas é de **um mês só** e não congela com o fechamento (seção 4, v4.6). Quando um mês
**fechado** perde a fonte de um pilar:

| O que acontece | Regra |
|---|---|
| O pilar | **"sem dados"**: não pontua, não vira zero, não assume 100% |
| O mês | **não zera**: soma os pilares de volume que tem, e o **teto do mês cai** |
| O acumulado do trimestre do SV | **provisório**, com o mês nomeado (Supervisão, Ranking, rodapé e Dados e alertas) |
| SV que **já** bate o gatilho de pontos | mantém a **posição oficial** e o **"Bateu!"**: o que falta só pode somar |
| SV que **não** bate o gatilho de pontos | sem posição oficial, status **"Incompleto"** — nunca "-" |
| SV sem o gatilho de **volume** | continua em **"-"**: o pilar que falta soma pontos, nunca volume |
| A ordem do ranking | **provisória**: o pilar vale de 0 a 5 e não o mesmo para todos |

Isso é **diferente de mês fechado ausente** (arquivo que falta ou falha), que continua zerando o mês e tirando a
posição oficial de todo mundo. Para o pilar não perder a fonte de novo, o realizado das Missões de cada mês passa a
ser guardado no **snapshot do mês fechado**, junto com o volume e a cobertura.

## 9. Pontos em aberto ⚠️

1. **Nome do status:** em 31/10/2026 "No total" virou **"Bateu!"** (decisão da Karen); "Bateu, mas não está no total" segue como está. A regra não mudou (a tabela da seção 8 é a leitura adotada).
2. **Pontos acumulados da Rota:** assumido como não aplicável (zera todo mês).
3. **Confrontos:** prazo de registro em cada mês.
4. ~~**Coringas 4 e 5 de dezembro:** ainda não decididos.~~ **RESOLVIDA em 03/12/2026** (decisão informada pela Karen): são os mesmos de novembro, e dezembro voltou a calcular pontos e ranking (seção 1, v4.5).
5. ~~**Fonte de Missões Guiadas de dezembro.**~~ **RESOLVIDA em 08/12/2026** (decisão da Karen informada em
   03/12/2026; valor da origem confirmado em 08/12/2026; seção 4, v4.8). O mês entrou com **quatro** missões e meta
   **18 por rota** — as quatro andam juntas com o 18 —, e os dois bloqueios de 03/12/2026 caíram:
   (a) a **meta por rota** é 18, contra os **29 a 41 pares elegíveis por rota** da base, mediana 35 (em novembro
   eram 10, com 18 a 22 pares por rota); (b) a missão **Digital** passou a ser apurada pela **origem do pedido**
   (`ORIGEM_Pedido = 'B2B'`, o app Band ToGo), e não por cobertura de produto: a base ganhou a quarta coluna
   **`medida`** (`produto` ou `origem`, opcional — sem ela toda linha é produto, e outubro e novembro continuam
   lidos byte a byte como antes) e o gerador ganhou a consulta da positivação por origem, com invariante próprio.
   A base publicada em 08/12/2026 tem **7.035 pares elegíveis**, **6.157 clientes distintos** e alcança **as 201
   rotas com canal**: "Traga de Volta" 4.146 pares em **92 produtos**, "Aumente a Família" 1.219 em **11 produtos**,
   "Mesa de Fim de Ano" 734 em **5 produtos** e "Digital · pedido no BandToGo" **936 sem produto**. O valor da
   origem foi confirmado **por reconciliação** com a planilha do Back Office (corte da manhã de 08/12/2026: **321
   realizações em 154 rotas**, os dois números exatos), e não pelo nome: `'Coke ToGo'` daria 432 em 172 rotas.
   **Nada parcial:** se a apuração de uma das quatro não vier, o gerador não publica missão nenhuma do mês e o
   pilar fica "sem dados" — três missões contra a meta das quatro seria um número que *parece* certo.
   ⚠️ **Em aberto:** a Digital tem elegível em **189 das 201 rotas** (nas outras 12 nenhum cliente da rota entrou
   na missão), então nessas 12 a meta de 18 só pode ser atingida pelas outras três missões; a meta continua 18 para
   todas, porque os elegíveis nunca são denominador. ⚠️ **Passo manual da virada (18/11/2026), que continua:** a
   base de clientes elegíveis é montada à mão e publicada por PR em `backend/dados/missoes/AAAAMM.csv`, e falta
   combinar **quem publica e até quando** — enquanto a base do mês não chegar, o pilar fica "sem dados" para todo
   mundo. ⚠️ Em aberto também: o `missoes.json` é de **um mês só**, então um mês cujo arquivo foi gerado antes da
   troca de fonte não tem o Online; isso não muda nenhum número já apurado, só o que a tela mostra como Online.

6. ~~**Missões Guiadas de um mês fechado nas abas Rota e Supervisão (30/11/2026).**~~ **RESOLVIDA em 04/12/2026**
   (decisão informada pela IM; seção 4, v4.6): o realizado do pilar passa a ser guardado no **snapshot do mês fechado**
   (`fechado/AAAAMM.json` → bloco `missoes`) e um mês fechado é lido dali, com o `anomes` sempre conferido; mês fechado
   **sem** o bloco deixa o pilar "sem dados", **não zera o mês** (o teto dele cai) e marca o acumulado do SV como
   **provisório**, com o mês nomeado. Quem já bate o gatilho de pontos mantém a posição oficial, porque o que falta só
   pode somar. ~~⚠️ Falta recuperar novembro/26.~~ **RESOLVIDO em 07/12/2026** (implementação, nenhuma regra nova):
   a regravação de um mês em **prévia** passou a refazer o **cruzamento das Missões daquele mês**, então novembro se
   recompõe sozinho na primeira **carga completa** — medido na API de 07/12/2026: os **82 pontos de Missões em 21 das
   35 supervisões** voltam e a soma dos 35 acumulados vai de **957 para 1039**. Um mês já **selado** não se recompõe
   (o arquivo oficial não é mais tocado), então **o selo de novembro só pode ser marcado depois que o bloco estiver
   lá**. ⚠️ Falta também decidir se o `-` do status quando **o gatilho de
   volume** não bate deve virar "Incompleto": hoje não vira, porque o pilar que falta soma pontos e nunca volume, e o
   `conferir` do motor exige "-" sem o gatilho de volume.
7. **Missões Guiadas com casa decimal nas abas Rota e Supervisão (30/11/2026):** nos **Estratégicos** e na planilha a
   contagem aparece como **inteiro** (é contagem de cliente × produto). Nas abas **Rota** e **Supervisão** ela continua
   saindo no formato de volume ("10,0"). ⚠️ Falta confirmar se as duas devem ficar iguais; não foi mexido para não
   alterar essas abas.
8. **Fechamento oficial pelo flash de vendas (04/11/2026):** quem marca que o flash de um mês fechou é o Back Office, no painel, e é isso que congela o mês. Falta definir o prazo combinado para essa marcação depois de cada flash.
9. **Canal do SV (29/10/2026):** "um canal só por SV, o do admin ou o da maioria das rotas da mesa" (seção 1) é a leitura adotada e já está no painel; falta a confirmação do Back Office/IM.
10. **Canal das rotas e mesas de novembro:** falta confirmar se o canal das rotas e a composição das mesas mudam no mês. O canal ainda vem da base embutida e dos ajustes do admin, não da API.
11. **Troca de apuração (17/11/2026):** a troca leva **tudo** do mês, inclusive o +5 do confronto e o volume dos gatilhos (confirmado pela Karen em 17/11/2026). ⚠️ Em aberto: no **ranking do trimestre** (aba Supervisão e aba Ranking, do mês de referência) uma **terceira** supervisão pode subir ou descer uma posição, porque as duas trocadas passam a ter outro total de pontos e outro % acumulado de Refrigerantes, que é o desempate — os números dela não mudam, só o lugar na lista. No ranking do **mês trocado** isso não acontece: as duas apenas trocam de posição entre si.
12. **Soma do SV com as rotas Sem canal (30/10/2026):** está decidido que o volume e a meta dessas rotas contam para o SV (seção 1); a implementação no painel está pendente.
13. ~~⚠️ **A quem a premiação dos Estratégicos se aplica (02/12/2026):** a decisão diz que os Estratégicos passam a ter **premiação** e fixa o **gatilho em 40 pontos acumulados da Band**, mas **não diz quem recebe**.~~ **RESOLVIDO em 08/12/2026** (decisão informada pela Karen): **os premiados são os cargos estratégicos** (seção 1). Nada além disso foi dito — sem lista de pessoas e sem nome de cargo —, e o painel segue mostrando **só** os pontos, o gatilho e o estado do acumulado: **nenhum público premiado e nenhum valor aparece**, e o valor do prêmio continua fora do painel e do repositório (seção 11). A parte da pergunta sobre **em que condição** virou a pendência 14.
14. ⚠️ **Gatilho individual na premiação dos Estratégicos (08/12/2026):** com os premiados definidos (os cargos estratégicos, pendência 13), falta saber se a premiação exige **algum gatilho da própria pessoa**, como os de SV e Consultor, ou se o gatilho de **40 pontos acumulados da Band** é a única condição. A decisão de 08/12/2026 não tocou nesse ponto. Enquanto não for dito, o painel **não afirma nenhuma das duas coisas**: mostra os pontos, o gatilho da Band e o estado do acumulado, e nada sobre a pessoa.

**Resolvidos:** **pilar sem fonte num mês fechado**, que deixa o pilar "sem dados" sem zerar o mês, marca o acumulado
do SV como provisório e mantém a posição oficial de quem já bateu o gatilho, com o realizado das Missões guardado no
snapshot do mês fechado (IM, 04/12/2026, seções 4 e 8); **Missões Guiadas de dezembro** com quatro missões e meta 18 por rota, com a Digital medida pela **origem do pedido** (`ORIGEM_Pedido = 'B2B'`, confirmado por reconciliação) — Karen, 03/12/2026 e 08/12/2026, seção 4; **Missões Guiadas nos Estratégicos**, por gerência e no Total Band, com outubro validado em 100% e
o pilar no quadro da Band (IM, 30/11/2026, seções 1, 4 e 8); **fonte das Missões Guiadas pelo cruzamento cobertura × base de elegíveis**, com Online (hoje) e resultado idêntico ao da fonte anterior (17/11/2026, seção 4); **Missões Guiadas de novembro** com dado real — duas missões ("Aumente A Família" e "Traga De Volta"), meta 10 por rota e, no SV, a soma das rotas da mesa (10/11/2026, seção 4); mínimo de pontos do Consultor = **20 no mês** desde 24/11/2026 (Karen, informada em 08/12/2026), depois de ter sido **17** de 29/10 a 24/11/2026 (gerência de planejamento e IM) — **outubro foi apurado com 17** (seção 3); **premiados dos Estratégicos = os cargos estratégicos** (Karen, 08/12/2026, seção 1); **+5 do confronto só para o SV vencedor**, sem extensão à mesa (03/11/2026); +5 do confronto só depois do fechamento do mês, nos pontos acumulados do SV, com o vencedor parcial durante o mês (30/10/2026), entrando no dia 1 do mês seguinte e atualizados até o fechamento do flash, quando congelam (05/11/2026);
**Real = até ontem × faturado de hoje:** medido em 28/10/2026 com `backend/scripts/diagnosticar_real.py --datasphere`, o faturado de hoje aparece **só no Online** (conferido de novo em 05/11/2026 contra a exportação do SAC de novembro: Meta, Real, Online e meta dia batem no total da empresa e rota a rota, com diferenças de 0,1 por arredondamento de 1 casa);
**Real e Online pela chave e pela rota da meta**, como o SAC (03/11/2026), em **todo o trimestre** desde 16/11/2026; **Mini e Mod = Segmentada**, com o segmento como etiqueta (28/10/2026, confirmado em 30/10/2026); **Estratégicos no painel**, em aba própria, com o volume da gerência e, desde 02/12/2026, **pontos, gatilho de 40 acumulados e premiação só para a Band** (as gerências seguem sem pontos); fechamento oficial só depois do fechamento do flash de vendas, marcado pelo Back Office no painel, com o mês em prévia até lá (04/11/2026); numeração do ranking em todas as linhas, com a posição oficial só para os elegíveis (27/10/2026);
cadastro dos confrontos na Administração do painel (27/10/2026); limites de faixa; Missões Guiadas (outubro validada em 100%; novembro e dezembro com meta); pontos aparecem mesmo antes do gatilho de volume, só o status fica "-" (26/10/2026); desempate pelo maior % de Refrigerantes para todos; coringa mensal (coringas 4 e 5 de novembro iguais aos de outubro, 04/11/2026, e os de dezembro iguais aos de novembro, 03/12/2026: os três meses do Q4 ficaram iguais); itens "Cob. Sprite SS" e "Cob. KS CCTM" (ignorar, resquício da planilha); volume de Refrigerantes = categoria do SAC; Meta dia vinda da API; Mista só contra Mista; quem perde não perde pontos.

## 10. Glossário

- **SV:** Supervisor. **RT:** Rota (Consultor de Vendas). **IM:** Inteligência de Mercado. **Mesa:** Consultores de um SV.
- **Mista / Segmentada / Sem canal:** o canal define os pilares, o ranking e a premiação (seção 1).
- **Segmento:** etiqueta dentro do canal, que não muda a regra — Mini e Mod (Segmentada); Neutraliza, Eventual, Coke Net e Virtual (Sem canal). Mini e Mod são o mesmo canal.
- **TT mês:** total do mês (interpretação), sempre em % sobre a meta.
- **Missões Guiadas:** pilar de execução comprovada por pedido, foto ou formulário; não é de volume.

## 11. Intencionalmente fora deste arquivo

Orçamento, custo dos prêmios e valores de premiação dos estratégicos (constam na planilha original) não fazem parte do contexto, para evitar que apareçam em relatórios ou no repositório.
