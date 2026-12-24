/*
 * Motor de cálculo — Desafio Q4 2026 (Coca-Cola Bandeirantes) — regras v3.3
 * Roda em Node (testes) e no navegador (painel HTML): window.MotorQ4.
 *
 * Princípios:
 *  - Todas as regras ficam na tabela REGRAS (um único lugar).
 *  - Pilares por cargo/canal/mês vêm da entrada (pilaresConfig). Nada fixo no código.
 *  - Faixas comparadas por multiplicação cruzada (total*100 >= limite*meta):
 *    nenhum arredondamento nem erro de ponto flutuante nos limites de 5 casas.
 *  - O % só é truncado para EXIBIÇÃO.
 *  - Nada é suposto: dado ausente/meta zero vira alerta, sem pontos.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MotorQ4 = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // ───────────────────────── REGRAS (fonte única) ─────────────────────────
  const REGRAS = {
    versao: '3.3',
    meses: [10, 11, 12],
    faixas: [ // ordem decrescente; limite inferior inclusivo, em % sobre a meta
      { min: 105, pontos: 5 },
      { min: 100, pontos: 3 },
      { min: 90, pontos: 2 },
      { min: 0, pontos: 0 },
    ],
    missaoValidadaMeses: [10], // out: Missões Guiadas entra validada em 100%
    missaoValidadaPct: 100,
    pilarRefri: 'Refrigerantes', // categoria do SAC (gatilho de volume e desempate)
    gatilhoVolumePct: 95,
    // SV: trimestre acumulado; RT: mês (zera todo mês).
    // Mínimo do Consultor = 20 desde 24/11/2026 (decisão informada pela Karen em 08/12/2026; documento de regras
    // v5.0, seção 3). A história, que explica status de meses já apurados: eram 20 até 29/10/2026, passaram a 17
    // naquele dia (gerência de planejamento e IM) e voltaram a 20 em 24/11/2026, quando o `ajustes.json` publicado
    // recebeu `gatilhoPontos.RT: 20` (commit "Ajuste de pontuação Min 20"). OUTUBRO foi apurado com 17.
    // O valor fica aqui, e não só no `ajustes.json`, pelo mesmo motivo do 17 em 05/11/2026 e do BAND no PR #81:
    // a regra em vigor não pode depender de um arquivo que pode faltar ou ficar ilegível. O `ajustes.json`
    // continua podendo sobrepor, item a item, pela validação do adaptador.
    // Mínimo do SV = 45 acumulados no trimestre desde 24/12/2026 (decisão informada pela Karen; documento de regras
    // v5.2, seção 3). Até então eram 60. Vale para o trimestre inteiro, porque o gatilho do SV é um só, no acumulado.
    // BAND: Estratégicos, no ACUMULADO do trimestre (decisão da Karen, 02/12/2026; documento de regras v4.9,
    // seções 1 e 8). Os Estratégicos passaram a ter pontos, gatilho e premiação, e quem pontua é SÓ a Band: as
    // gerências continuam só com volume. Os pontos de cada mês seguem aparecendo, mas quem decide é a soma do
    // trimestre, sobre os mesmos 5 pilares da aba (com Missões Guiadas).
    gatilhoPontos: { SV: 45, RT: 20, BAND: 40 },
    bonusConfronto: 5,
    premiadas: { SV: { Mista: 12, Segmentada: 2 }, RT: { Mista: 40, Segmentada: 10 } },
    cargos: ['SV', 'RT'],
    canais: ['Mista', 'Segmentada'],
    // textos exibidos ("Bateu!" desde 31/10/2026, só o nome mudou); as chaves (nenhum, fora, dentro)
    // e as classes da tela (no, bat, tot) não mudam.
    // 'incompleto' (04/12/2026, decisão da IM): o SV não bate o gatilho de pontos, mas um mês do trimestre está
    // com um PILAR sem fonte (`mesesPilarIncompleto`), e o que falta só pode SOMAR pontos. Dizer '-' afirmaria
    // que a pessoa não fez; 'Incompleto' diz que falta dado nosso. Quem já bate o gatilho não vira incompleto:
    // nenhum ponto que falta desfaz o que ele já atingiu.
    status: { nenhum: '-', fora: 'Bateu, mas não está no total', dentro: 'Bateu!', incompleto: 'Incompleto' },
    // Estratégicos (02/12/2026): os três estados do ACUMULADO da Band, sempre com TEXTO (nunca só cor).
    // 'incompleto' não é um "não": o que ainda falta (mês fechado ausente, pilar sem meta, Missões sem dados, mês
    // do trimestre que nem começou ou o mês vigente ainda correndo) só pode SOMAR. 'nao' é o único veredito, e só
    // quando não há mais nada a somar. A assimetria é de propósito: acumulado que JÁ bate o mínimo é 'atingido'
    // mesmo com mês faltando, porque o que falta nunca subtrai.
    statusBand: { atingido: 'gatilho atingido', incompleto: 'ainda pode somar', nao: 'gatilho não atingido' },
    // Itens ainda pendentes de confirmação do Back Office (aparecem no painel)
    notasPendentes: [
      'Prazo de registro dos confrontos em cada mês: todos os confrontos registrados estão sendo considerados.',
      'Confronto vencido vale +5 para o SV mesmo se ele não bateu o gatilho de volume (o gatilho só valida a pontuação final).',
      'O +5 do confronto só entra depois do fechamento do mês (30/10/2026): o mês conta como fechado já no período de fechamento da API (do dia 1 até o fim do 1º dia útil do mês seguinte); até lá o vencedor é parcial.',
      '% acumulado de Refrigerantes do SV = Σ(Real+Online) ÷ Σ Meta, de out até o mês vigente.',
      'Desempate no ranking do SV usa o % acumulado de Refrigerantes do trimestre (no confronto, o % do mês).',
      'Mês do trimestre sem dado (mês fechado ausente na API): o acumulado do SV aparece como incompleto e o SV fica sem posição oficial até o dado chegar.',
      'Canal (Mista/Segmentada) e mesas dos meses fechados: o canal é o da base de segmentação atual; a mesa de cada mês é a supervisão da rota naquele mês.',
    ],
  };

  // ───────────────────────── utilitários ─────────────────────────
  const num = (v) => {
    if (v === null || v === undefined || v === '') return null;
    const n = typeof v === 'number' ? v : Number(v);
    return Number.isFinite(n) ? n : null;
  };

  /** Pontos de um pilar. total e meta em volume; sem divisão, sem arredondamento. */
  function faixaPontos(total, meta) {
    if (!(meta > 0) || !(total >= 0)) return 0;
    for (const f of REGRAS.faixas) if (total * 100 >= f.min * meta) return f.pontos;
    return 0;
  }

  const pctDe = (total, meta) => (meta > 0 && total !== null ? (total / meta) * 100 : null);

  /** Trunca para 1 casa (exibição). O epsilon cobre só ruído de ponto flutuante (< 1e-9). */
  function truncar1(pct) {
    if (pct === null || pct === undefined) return null;
    return Math.floor(pct * 10 + 1e-9) / 10;
  }
  function fmtPct(pct) {
    const t = truncar1(pct);
    return t === null ? '-' : t.toFixed(1).replace('.', ',') + '%';
  }
  /** Volume para exibição: sempre com 1 casa decimal e ponto de milhar. */
  function fmtVolume(v) {
    if (v === null || v === undefined) return '-';
    const [i, d] = Math.abs(v).toFixed(1).split('.');
    return (v < 0 ? '-' : '') + i.replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ',' + d;
  }

  // ───────────────────────── pilar ─────────────────────────
  /**
   * @param {{meta,real,online}} m  medidas do pilar (online ausente = 0)
   * @param {{missaoValidada?:boolean}} opts
   */
  function calcPilar(m, opts) {
    const o = opts || {};
    const meta = num(m && m.meta);
    const real = num(m && m.real);
    const online = m && m.online !== undefined && m.online !== null ? num(m.online) : 0;
    const alertas = [];
    const base = { meta, real, online, total: null, diferenca: null, pct: null, pctTexto: '-', pontos: 0, validada: false, alertas };

    if (o.missaoValidada) {
      return Object.assign(base, {
        total: real === null ? null : real + (online || 0),
        pct: REGRAS.missaoValidadaPct,
        pctTexto: fmtPct(REGRAS.missaoValidadaPct),
        pontos: faixaPontos(REGRAS.missaoValidadaPct, 100),
        validada: true,
      });
    }
    if (meta === null) alertas.push('META_AUSENTE');
    else if (meta === 0) alertas.push('META_ZERO');
    else if (meta < 0) alertas.push('META_NEGATIVA');
    if (real === null) alertas.push('REAL_AUSENTE');
    if (online === null) alertas.push('ONLINE_INVALIDO');
    if (alertas.length) return base; // não pontua, não supõe valor

    const total = real + online;
    base.total = total;
    base.diferenca = total - meta;
    base.pct = pctDe(total, meta);
    base.pctTexto = fmtPct(base.pct);
    base.pontos = faixaPontos(total, meta);
    return base;
  }

  /*
   * ───────────── Gatilho dos Estratégicos (decisão da Karen, 02/12/2026) ─────────────
   * Os Estratégicos passaram a ter pontos, gatilho e premiação — e quem pontua é SÓ a Band, no ACUMULADO do
   * trimestre, sobre os mesmos 5 pilares que a aba já mostra (Missões Guiadas entre eles). As gerências
   * continuam sem pontos, sem status e sem posição: nada aqui recebe gerência.
   * Função pura: recebe o acumulado já somado pelo adaptador (`pontosBand`) e devolve o estado. Nenhum número
   * escrito aqui — o mínimo é `REGRAS.gatilhoPontos.BAND` e os textos são `REGRAS.statusBand`.
   *   acumulado.pontos    pontos somados dos meses apurados (null/ausente conta 0)
   *   acumulado.podeSomar ainda há ponto por vir: mês fechado ausente, pilar sem meta ou sem dados, mês do
   *                       trimestre que nem começou, ou o mês vigente ainda correndo.
   * Os três estados, nesta ordem: já bateu -> 'atingido' (mesmo faltando mês: o que falta não subtrai); não
   * bateu e ainda pode somar -> 'incompleto'; não bateu e não há mais nada a somar -> 'nao'.
   */
  function gatilhoBand(acumulado) {
    const minimo = REGRAS.gatilhoPontos.BAND;
    const valor = num(acumulado && acumulado.pontos) || 0;
    const podeSomar = !!(acumulado && acumulado.podeSomar);
    const atingido = valor >= minimo;
    const estado = atingido ? 'atingido' : podeSomar ? 'incompleto' : 'nao';
    return { minimo, valor, atingido, podeSomar, estado, texto: REGRAS.statusBand[estado],
             faltam: atingido ? 0 : minimo - valor };
  }

  // ───────────────────────── confrontos ─────────────────────────
  function apurarConfrontos(mes, confrontos, svPorId, pilaresDoSV, pctPilar, pctRefri) {
    const resultado = {}; // idSV -> {venceu, adversarioId, pilar}
    const detalhes = [];
    const desafiados = new Set();
    const lista = (confrontos || [])
      .filter((c) => c.mes === mes)
      .map((c, i) => ({ c, i }))
      .sort((a, b) => (num(a.c.ordem_registro) ?? Infinity) - (num(b.c.ordem_registro) ?? Infinity) || a.i - b.i)
      .map((x) => x.c);

    for (const c of lista) {
      const a = svPorId[c.id_sv_desafiante];
      const b = svPorId[c.id_sv_desafiado];
      const det = { mes, desafiante: c.id_sv_desafiante, desafiado: c.id_sv_desafiado, pilar: c.pilar, valido: false, motivo: null, vencedor: null };
      detalhes.push(det);
      if (!a || !b) { det.motivo = 'SV_NAO_ENCONTRADO'; continue; }
      if (a.id === b.id) { det.motivo = 'AUTODESAFIO'; continue; }
      if (a.canal !== b.canal) { det.motivo = 'CANAIS_DIFERENTES'; continue; }
      const pil = (pilaresDoSV(a) || []).find((p) => p.nome === c.pilar);
      if (!pil || pil.tipo !== 'volume') { det.motivo = 'PILAR_NAO_VOLUME'; continue; }
      if (desafiados.has(b.id)) { det.motivo = 'DESAFIADO_JA_RECEBEU'; continue; }
      desafiados.add(b.id); // todo desafiado entra automaticamente; máx. 1 desafio recebido
      det.valido = true;

      const pa = pctPilar(a.id, c.pilar), pb = pctPilar(b.id, c.pilar);
      Object.assign(det, { pctDesafiante: pa, pctDesafiado: pb }); // % do mês do confronto (a tela mostra o mês apurado)
      if (pa === null || pb === null) { det.motivo = 'SEM_DADO_PARA_APURAR'; continue; }
      let vencedor = null;
      if (pa !== pb) vencedor = pa > pb ? a.id : b.id;
      else {
        const ra = pctRefri(a.id), rb = pctRefri(b.id); // desempate: maior % de Refrigerantes
        if (ra !== null && rb !== null && ra !== rb) { vencedor = ra > rb ? a.id : b.id; det.motivo = 'DESEMPATE_REFRI'; }
        else det.motivo = 'EMPATE_SEM_VENCEDOR';
      }
      det.vencedor = vencedor;
      for (const id of [a.id, b.id]) {
        const prev = resultado[id];
        resultado[id] = { venceu: (prev && prev.venceu) || vencedor === id, pilar: c.pilar, adversario: id === a.id ? b.id : a.id };
      }
    }
    return { resultado, detalhes };
  }

  // ───────────────────────── troca de apuração entre dois SVs ─────────────────────────
  /*
   * Troca de apuração (decisão do GC de Anápolis em 09/11/2026, autorizada pela Carol em 16/11/2026 e informada pela
   * Karen em 17/11/2026): num mês declarado, o resultado mensal de DOIS supervisores do mesmo canal muda de dono,
   * para que quem trocou de mesa carregue no trimestre o resultado que fez naquele mês.
   *
   * Quando: DEPOIS de o mês estar inteiramente apurado — com os confrontos já resolvidos pelos dados VERDADEIROS —
   * e ANTES da soma do trimestre e do ranking. Essa ordem é a regra: trocar antes faria o motor reapurar os
   * confrontos do mês com os números trocados e mudar o resultado de supervisões que não têm nada com a troca.
   *
   * O que troca: a apuração do mês (medidas, % e pontos de cada pilar, Refrigerantes do mês e o resultado do
   * confronto daquele mês, de onde sai o +5). O que não troca: código, nome, canal, as rotas da mesa, os meses não
   * declarados e o VENCEDOR registrado do confronto (`detalhes`), que continua o verdadeiro.
   *
   * Nada é calculado aqui: só se trocam as entradas de que os passos seguintes já se serviam.
   */
  const RECUSA_TROCA = {
    MESMO_SV: 'os dois lados são o mesmo supervisor',
    SV_NAO_ENCONTRADO: 'supervisor não encontrado no mês',
    CANAIS_DIFERENTES: 'supervisores de canais diferentes',
    SV_JA_TROCADO: 'supervisor em mais de uma troca no mesmo mês',
    MES_SEM_DADO: 'mês sem dado para trocar',
    MES_AINDA_NAO_APURADO: 'mês ainda não apurado',
    MES_FORA_DO_TRIMESTRE: 'mês fora do trimestre',
  };

  /** Declaração -> detalhe da troca (os campos declarados passam adiante, para a tela e a planilha). */
  const detalheTroca = (t) => ({ mes: t.mes, a: t.a, b: t.b, aplicada: false, recusa: null,
    motivo: t.motivo || null, solicitado_por: t.solicitado_por || null,
    autorizado_por: t.autorizado_por || null, em: t.em || null });

  /**
   * Aplica as trocas de um mês. Função pura no que importa: só troca, entre os dois SVs, a entrada `calc[id][mes]`
   * (pilares + Refrigerantes do mês) e a entrada `resultado[id]` do confronto do mês (de onde vem o +5).
   * @returns {Array} um detalhe por troca declarada naquele mês ({aplicada, recusa, ...}).
   */
  function trocarApuracaoDoMes(mes, trocas, svPorId, calc, resultado, semDado) {
    const detalhes = [], usados = new Set();
    for (const t of (trocas || []).filter((x) => x && x.mes === mes)) {
      const det = detalheTroca(t);
      detalhes.push(det);
      if (t.a === t.b) { det.recusa = 'MESMO_SV'; continue; }
      const a = svPorId[t.a], b = svPorId[t.b];
      if (!a || !b) { det.recusa = 'SV_NAO_ENCONTRADO'; continue; }
      if (a.canal !== b.canal) { det.recusa = 'CANAIS_DIFERENTES'; continue; }
      if (usados.has(a.id) || usados.has(b.id)) { det.recusa = 'SV_JA_TROCADO'; continue; }
      if (semDado) { det.recusa = 'MES_SEM_DADO'; continue; }
      const mA = calc[a.id][mes]; calc[a.id][mes] = calc[b.id][mes]; calc[b.id][mes] = mA;
      const rA = resultado[a.id], rB = resultado[b.id];
      if (rB === undefined) delete resultado[a.id]; else resultado[a.id] = rB;
      if (rA === undefined) delete resultado[b.id]; else resultado[b.id] = rA;
      det.aplicada = true;
      usados.add(a.id); usados.add(b.id);
    }
    return detalhes;
  }

  /** Trocas aplicadas que tocam um SV: [{mes, com, ...}]. `com` é o outro lado. */
  function trocasDoSV(trocas, id) {
    return (trocas || []).filter((t) => t.aplicada && (t.a === id || t.b === id))
      .map((t) => Object.assign({}, t, { com: t.a === id ? t.b : t.a }));
  }

  // ───────────────────────── cálculo principal ─────────────────────────
  /**
   * @param {object} e
   * @param {number} e.mesRef                 10, 11 ou 12
   * @param {string} [e.dataCorte]            data/hora de corte (metadata.json)
   * @param {Array}  e.pessoas                {id,nome,cargo:'SV'|'RT',canal,id_supervisor,unidade}
   * @param {Array}  e.pilaresConfig          {mes,canal,pilares:[{nome,tipo:'volume'|'missao'}]}
   * @param {Array}  e.medidas                {id,mes,pilar,meta,real,online}  (inclui pilar 'Refrigerantes')
   * @param {Array}  e.confrontos             {mes,id_sv_desafiante,id_sv_desafiado,pilar,ordem_registro}
   * @param {Array}  [e.trocasSV]            {mes,a,b,motivo,solicitado_por,autorizado_por,em}: a apuração do mês
   *                                     muda de dono entre os dois SVs (depois dos confrontos, antes do trimestre)
   * @param {Array}  [e.mesesIncompletos]     {mes,motivo}: meses do trimestre SEM DADO NENHUM (mês fechado que
   *                                     faltou ou falhou): o mês não soma nada e o SV sai do ranking oficial
   * @param {Array}  [e.mesesPilarIncompleto] {mes,motivo,pilar}: meses COMPLETOS EM VOLUME em que um pilar está
   *                                     sem fonte (ex.: Missões Guiadas de um mês fechado sem snapshot). O mês
   *                                     SOMA os pilares que tem (o teto dele cai), o pilar sem fonte não pontua
   *                                     e não vira zero, e o acumulado do SV fica PROVISÓRIO: o que falta só
   *                                     pode somar, então quem já bate o gatilho mantém a posição oficial e
   *                                     quem não bate fica 'Incompleto', nunca '-' (decisão da IM, 04/12/2026)
   * @param {boolean} [e.fechamento]          o mês de referência já fechou (período de fechamento da API)
   */
  function calcular(e) {
    if (!REGRAS.meses.includes(e.mesRef)) throw new Error('mesRef fora do Q4: ' + e.mesRef);
    const alertasGlobais = [];
    const meses = REGRAS.meses.filter((m) => m <= e.mesRef);
    // mês do trimestre sem dado: o acumulado do SV fica incompleto (nunca soma só o que existe sem avisar)
    const incompletos = (e.mesesIncompletos || []).filter((x) => meses.includes(x.mes));
    // mês com um PILAR sem fonte: o mês continua somando o que tem (nunca zera) e o acumulado fica provisório.
    // Mês já sem dado nenhum não entra aqui de novo: `mesesIncompletos` é o caso mais forte e manda.
    const pilarIncompleto = (e.mesesPilarIncompleto || [])
      .filter((x) => meses.includes(x.mes) && !incompletos.some((y) => y.mes === x.mes));

    // cadastro: sem duplicados, com canal/cargo válidos
    const vistos = new Set();
    const pessoas = [];
    for (const p of e.pessoas || []) {
      if (vistos.has(p.id)) { alertasGlobais.push({ codigo: 'PESSOA_DUPLICADA', id: p.id }); continue; }
      vistos.add(p.id);
      if (!REGRAS.canais.includes(p.canal)) { alertasGlobais.push({ codigo: 'SEM_CANAL', id: p.id }); continue; }
      if (!REGRAS.cargos.includes(p.cargo)) { alertasGlobais.push({ codigo: 'CARGO_INVALIDO', id: p.id }); continue; }
      pessoas.push(p);
    }
    const svPorId = {};
    pessoas.filter((p) => p.cargo === 'SV').forEach((p) => (svPorId[p.id] = p));

    // medidas indexadas (duplicata: mantém a primeira e alerta)
    const idx = new Map();
    for (const m of e.medidas || []) {
      const k = m.id + '|' + m.mes + '|' + m.pilar;
      if (idx.has(k)) { alertasGlobais.push({ codigo: 'MEDIDA_DUPLICADA', chave: k }); continue; }
      idx.set(k, m);
    }
    const cfg = (mes, canal) => (e.pilaresConfig || []).find((c) => c.mes === mes && c.canal === canal);
    const pilaresDe = (p, mes) => { const c = cfg(mes, p.canal); return c ? c.pilares : null; };

    // 1) pilares e Refrigerantes por pessoa/mês
    const calc = {}; // id -> mes -> {pilares, refri, alertas}
    for (const p of pessoas) {
      calc[p.id] = {};
      for (const mes of meses) {
        const lista = pilaresDe(p, mes);
        const alertas = [];
        if (!lista) alertas.push('CONFIG_PILARES_AUSENTE');
        const validada = REGRAS.missaoValidadaMeses.includes(mes);
        const pilares = (lista || []).map((pl) => {
          const r = calcPilar(idx.get(p.id + '|' + mes + '|' + pl.nome), { missaoValidada: pl.tipo === 'missao' && validada });
          r.alertas.forEach((a) => alertas.push(a + ':' + pl.nome));
          return Object.assign({ nome: pl.nome, tipo: pl.tipo }, r);
        });
        const refri = calcPilar(idx.get(p.id + '|' + mes + '|' + REGRAS.pilarRefri));
        refri.alertas.forEach((a) => alertas.push(a + ':' + REGRAS.pilarRefri));
        calc[p.id][mes] = { pilares, refri, alertas };
      }
    }

    // 2) confrontos por mês. O +5 só entra depois do fechamento do mês (decisão de 30/10/2026): os meses anteriores do
    //    trimestre já fecharam; o de referência, só no período de fechamento da API ⚠️. Até lá o vencedor é parcial.
    const mesFechado = (mes) => mes < e.mesRef || !!e.fechamento;
    const confrontoMes = {}; // mes -> {resultado, detalhes}
    const todosDetalhes = [];
    for (const mes of meses) {
      const pctPilar = (id, nome) => { const pl = calc[id] && calc[id][mes].pilares.find((x) => x.nome === nome); return pl ? pl.pct : null; };
      const pctRefri = (id) => (calc[id] ? calc[id][mes].refri.pct : null);
      confrontoMes[mes] = apurarConfrontos(mes, e.confrontos, svPorId, (sv) => pilaresDe(sv, mes), pctPilar, pctRefri);
      confrontoMes[mes].detalhes.forEach((d) => { d.mesFechado = mesFechado(mes); });
      todosDetalhes.push(...confrontoMes[mes].detalhes);
    }

    // 2.5) troca de apuração entre dois SVs, mês a mês. Vem DEPOIS dos confrontos (apurados com os dados
    //      verdadeiros) e ANTES da soma do trimestre e do ranking: nenhum adversário de confronto muda por causa dela.
    const trocas = [];
    for (const mes of meses) {
      trocas.push(...trocarApuracaoDoMes(mes, e.trocasSV, svPorId, calc, confrontoMes[mes].resultado,
                                         incompletos.some((x) => x.mes === mes)));
    }
    for (const t of (e.trocasSV || []).filter((x) => x && !meses.includes(x.mes))) {
      trocas.push(Object.assign(detalheTroca(t), {
        recusa: REGRAS.meses.includes(t.mes) ? 'MES_AINDA_NAO_APURADO' : 'MES_FORA_DO_TRIMESTRE' }));
    }
    // troca declarada e não aplicada é sempre avisada; o mês do trimestre que ainda não chegou é só espera, não erro
    trocas.filter((t) => t.recusa && t.recusa !== 'MES_AINDA_NAO_APURADO')
      .forEach((t) => alertasGlobais.push({ codigo: 'TROCA_' + t.recusa, mes: t.mes, a: t.a, b: t.b }));

    // 3) pontos por mês, agregados e gatilhos
    const saida = pessoas.map((p) => {
      const supervisor = p.cargo === 'RT' ? svPorId[p.id_supervisor] : null;
      const alertas = [];
      // id_supervisor vazio = cadastro ainda sem vínculo (nota global); preenchido e não encontrado = alerta da pessoa
      if (p.cargo === 'RT' && p.id_supervisor != null && !supervisor) alertas.push('SUPERVISOR_NAO_ENCONTRADO');

      const porMes = meses.map((mes) => {
        // mês sem dado não soma nada (nem a Missões validada de outubro): o acumulado fica marcado como incompleto
        if (incompletos.some((x) => x.mes === mes)) return { mes, semDado: true, pontosPilares: 0, confrontoVencido: false, pontosConfronto: 0, bonusPendente: 0, pontosMes: 0 };
        const c = calc[p.id][mes];
        const pontosPilares = c.pilares.reduce((s, x) => s + x.pontos, 0);
        // o bônus do confronto é só do SV (decisão de 03/11/2026): as rotas da mesa não recebem, nem pendente
        const venceu = p.cargo === 'SV' && !!(confrontoMes[mes].resultado[p.id] && confrontoMes[mes].resultado[p.id].venceu);
        // o +5 entra nos pontos (e daí no acumulado do SV) só com o mês fechado
        const pontosConfronto = venceu && mesFechado(mes) ? REGRAS.bonusConfronto : 0;
        const bonusPendente = venceu && !mesFechado(mes) ? REGRAS.bonusConfronto : 0;
        c.alertas.forEach((a) => alertas.push('M' + mes + ':' + a));
        return { mes, pontosPilares, confrontoVencido: venceu, pontosConfronto, bonusPendente, pontosMes: pontosPilares + pontosConfronto };
      });
      const mesAtual = porMes[porMes.length - 1];
      const atual = calc[p.id][e.mesRef];

      // gatilho de volume
      let volume;
      if (p.cargo === 'RT') {
        const r = atual.refri;
        volume = { escopo: 'mês', pct: r.pct, pctTexto: r.pctTexto, atingido: r.total !== null && r.total * 100 >= REGRAS.gatilhoVolumePct * r.meta };
      } else {
        let st = 0, sm = 0, ok = true;
        for (const mes of meses) { const r = calc[p.id][mes].refri; if (r.total === null) ok = false; else { st += r.total; sm += r.meta; } }
        const pct = ok ? pctDe(st, sm) : null;
        volume = { escopo: 'trimestre acumulado', pct, pctTexto: fmtPct(pct), atingido: ok && sm > 0 && st * 100 >= REGRAS.gatilhoVolumePct * sm };
      }

      // gatilho de pontos
      const acumulado = porMes.reduce((s, x) => s + x.pontosMes, 0);
      const valorGatilho = p.cargo === 'SV' ? acumulado : mesAtual.pontosMes;
      const minimo = REGRAS.gatilhoPontos[p.cargo];
      const gatilhoPontos = { minimo, valor: valorGatilho, atingido: valorGatilho >= minimo };

      const r = {
        id: p.id, nome: p.nome, cargo: p.cargo, canal: p.canal, unidade: p.unidade, id_supervisor: p.id_supervisor || null,
        mesRef: e.mesRef,
        pilares: atual.pilares,
        refri: atual.refri,
        porMes,
        pontosPilares: mesAtual.pontosPilares,
        pontosConfronto: mesAtual.pontosConfronto,
        bonusPendente: mesAtual.bonusPendente, // +5 de confronto que o SV está vencendo e que só entra no fechamento (rota: 0)
        pontosMes: mesAtual.pontosMes, // valor interno (sempre numérico)
        pontosAcumulados: p.cargo === 'SV' ? acumulado : undefined, // Consultor: não se aplica
        acumuladoIncompleto: p.cargo === 'SV' ? incompletos.map((x) => x.mes) : undefined,
        // mês do trimestre com um pilar sem fonte: o acumulado é PROVISÓRIO (só pode crescer), não incompleto
        acumuladoProvisorio: p.cargo === 'SV' ? pilarIncompleto.map((x) => x.mes) : undefined,
        volume,
        gatilhoPontos,
        alertas,
      };
      // exibição (decisão de 26/10/2026): os pontos aparecem mesmo sem o gatilho de volume;
      // só status, ranking e premiação dependem dele
      r.pontosAtuaisExibidos = r.pontosMes;
      if (p.cargo === 'SV') r.pontosAcumuladosExibidos = acumulado;
      // SV com mês do trimestre sem dado não entra no ranking oficial: o acumulado não está completo ⚠️
      // Mês com um pilar sem fonte NÃO tira a posição oficial (decisão da IM, 04/12/2026): o que falta só pode
      // somar pontos, então quem já bate o gatilho bateu, e nenhum dado pendente desfaz isso.
      r.elegivel = volume.atingido && gatilhoPontos.atingido && !(p.cargo === 'SV' && incompletos.length);
      r.status = REGRAS.status.nenhum;
      // ...e quem NÃO bate o gatilho de pontos com um mês provisório fica 'Incompleto', nunca '-': o '-' diria que
      // a pessoa não fez. Só o SV tem acumulado, e só vale quando o que falta AINDA PODE mudar o resultado: o pilar
      // que falta soma pontos, nunca volume, então sem o gatilho de volume o '-' é definitivo e continua (é também o
      // que o `conferir` exige). Mês sem dado nenhum é o caso mais forte e manda ('-' + acumulado incompleto).
      if (p.cargo === 'SV' && pilarIncompleto.length && !incompletos.length
          && volume.atingido && !gatilhoPontos.atingido) r.status = REGRAS.status.incompleto;
      r.posicao = null;
      r.premiada = false;
      return r;
    });

    // 4) ranking por cargo × canal (só elegíveis); desempate: maior % de Refrigerantes
    const ranking = {};
    for (const cargo of REGRAS.cargos) for (const canal of REGRAS.canais) {
      const grupo = saida.filter((r) => r.cargo === cargo && r.canal === canal && r.elegivel);
      grupo.sort((a, b) => b.gatilhoPontos.valor - a.gatilhoPontos.valor || b.volume.pct - a.volume.pct || (a.id < b.id ? -1 : 1));
      const limite = REGRAS.premiadas[cargo][canal];
      grupo.forEach((r, i) => {
        r.posicao = i + 1;
        r.premiada = r.posicao <= limite;
        r.status = r.premiada ? REGRAS.status.dentro : REGRAS.status.fora;
        const viz = [grupo[i - 1], grupo[i + 1]].filter(Boolean);
        if (viz.some((v) => v.gatilhoPontos.valor === r.gatilhoPontos.valor && v.volume.pct === r.volume.pct)) r.alertas.push('EMPATE_TOTAL_NO_RANKING');
      });
      ranking[cargo + '|' + canal] = { limite, elegiveis: grupo.length, premiados: grupo.filter((r) => r.premiada).map((r) => r.id) };
    }

    return {
      meta: { mesRef: e.mesRef, dataCorte: e.dataCorte || null, regras: REGRAS.versao },
      pessoas: saida,
      ranking,
      confrontos: todosDetalhes,
      trocas,
      alertas: alertasGlobais,
      mesesIncompletos: incompletos,
      mesesPilarIncompleto: pilarIncompleto,
      semVinculoSupervisor: pessoas.filter((p) => p.cargo === 'RT' && p.id_supervisor == null).length,
      notasPendentes: REGRAS.notasPendentes,
      avisoOutubro: e.mesRef === 10
        ? `Em outubro o teto do mês é 30 pontos e o gatilho do SV é ${REGRAS.gatilhoPontos.SV} acumulados: nenhum SV atinge o gatilho de pontos neste mês.`
        : null,
    };
  }

  // ───────────────────────── conferências automáticas ─────────────────────────
  /** Recalcula do zero e compara com o exibido. Retorna lista de falhas ([] = tudo certo). */
  function conferir(resultado, entrada) {
    const falhas = [];
    for (const r of resultado.pessoas) {
      if (r.pontosPilares + r.pontosConfronto !== r.pontosMes) falhas.push('SOMA_PONTOS:' + r.id);
      for (const p of r.pilares) {
        if (p.validada || p.total === null) continue;
        if (p.diferenca !== p.real + p.online - p.meta) falhas.push('DIFERENCA:' + r.id + ':' + p.nome);
        if (p.pct !== ((p.real + p.online) / p.meta) * 100) falhas.push('PCT:' + r.id + ':' + p.nome);
        if (p.pontos !== faixaPontos(p.real + p.online, p.meta)) falhas.push('PONTOS_PILAR:' + r.id + ':' + p.nome);
      }
      if (r.pilares.reduce((s, x) => s + x.pontos, 0) !== r.pontosPilares) falhas.push('SOMA_PILARES:' + r.id);
      if (!r.volume.atingido && (r.status !== '-' || r.posicao !== null)) falhas.push('SEM_GATILHO_VOLUME_COM_STATUS:' + r.id);
      if (r.cargo === 'RT' && 'pontosAcumulados' in r && r.pontosAcumulados !== undefined) falhas.push('RT_COM_ACUMULADO:' + r.id);
      if (r.cargo === 'RT' && r.porMes.some((m) => m.confrontoVencido || m.pontosConfronto || m.bonusPendente)) falhas.push('RT_COM_BONUS_CONFRONTO:' + r.id);
    }
    const vistosTroca = new Set();
    for (const t of (resultado.trocas || []).filter((x) => x.aplicada)) {
      for (const id of [t.a, t.b]) {
        const k = t.mes + '|' + id;
        if (vistosTroca.has(k)) falhas.push('TROCA_REPETIDA:' + k);
        vistosTroca.add(k);
      }
    }
    const ids = resultado.pessoas.map((r) => r.id);
    if (new Set(ids).size !== ids.length) falhas.push('PESSOA_DUPLICADA');
    if (entrada) {
      const cad = {}, out = {};
      (entrada.pessoas || []).forEach((p) => { if (REGRAS.canais.includes(p.canal)) cad[p.cargo + p.canal] = (cad[p.cargo + p.canal] || 0) + 1; });
      resultado.pessoas.forEach((r) => (out[r.cargo + r.canal] = (out[r.cargo + r.canal] || 0) + 1));
      if (JSON.stringify(Object.entries(cad).sort()) !== JSON.stringify(Object.entries(out).sort())) falhas.push('CONTAGEM_POR_CANAL');
    }
    return falhas;
  }

  return { REGRAS, RECUSA_TROCA, calcular, calcPilar, faixaPontos, gatilhoBand, apurarConfrontos, trocarApuracaoDoMes,
           trocasDoSV, conferir, truncar1, fmtPct, fmtVolume };
});
