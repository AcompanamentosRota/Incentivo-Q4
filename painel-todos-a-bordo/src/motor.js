/*
 * Motor de cálculo — Incentivo Todos a Bordo 3.0 (Coca-Cola Bandeirantes) — regras v1.0 (docs/regras.md)
 * Roda em Node (testes) e no navegador (painel HTML): window.MotorTAB.
 *
 * Toda regra de cálculo do painel fica só aqui: nenhuma fórmula no adaptador nem na tela.
 * O que mora aqui:
 *   - as medidas de um item (seção 7): Dif = Real + Hoje − Meta, % = (Real + Hoje) ÷ Meta, bruto;
 *   - a meta dia de cobertura (calculada) e a exibição da meta dia de volume (vem pronta da API);
 *   - o "bateu, levou" (seção 2): 100% ou mais em TODOS os itens que têm meta; item sem meta não conta;
 *     unidade sem nenhum item com meta não tem status;
 *   - a soma de blocos (Estratégicos e linhas de total): soma as medidas e só depois calcula, nunca a média dos %;
 *   - a exibição truncada (seção 8): volume com 1 casa, cobertura sem casa, % inteiro — sempre TRUNCADO.
 * Nada aqui conhece gerência, rota, grupo ou item: isso é configuração do adaptador.
 * Este painel é independente do Desafio Q4 e do Campari Club: nada é importado de lá (o que veio de lá é cópia,
 * marcada no comentário da função).
 */
(function (raiz, fabrica) {
  if (typeof module === 'object' && module.exports) module.exports = fabrica();
  else raiz.MotorTAB = fabrica();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const REGRAS = Object.freeze({
    versao: 'v1.0 (16/12/2026)',
    /** "Bateu!" = 100% ou mais em todos os itens com meta (seção 2). Comparação no valor bruto. */
    minimoPct: 100,
    /** Casas na tela (seção 8): volume 1, cobertura 0, % 0 — sempre truncado. */
    casas: Object.freeze({ volume: 1, cobertura: 0, pct: 0 }),
  });

  /** Os três estados da coluna Status. A tela não escreve nenhum deles. */
  const STATUS = Object.freeze({
    bateu: 'Bateu!',
    nao: '—',
    semStatus: '—',
    incompleto: 'Incompleto',
  });

  const numero = (v) => typeof v === 'number' && Number.isFinite(v);
  /** Limpa o ruído de ponto flutuante de uma soma (0,1 + 0,2), sem arredondar nada que a regra trunca. */
  const limpar = (v) => (numero(v) ? Math.round(v * 1e6) / 1e6 : v);

  /** Meta "existe" quando é número maior que zero. Meta nula, zero ou negativa: item sem meta (não conta). */
  const temMeta = (meta) => numero(meta) && meta > 0;

  /** % bruto = (Real + Hoje) ÷ Meta × 100; Hoje nulo conta 0. Sem meta: null (nunca 0 nem 100). */
  function percentual(meta, real, hoje) {
    if (!temMeta(meta) || !numero(real)) return null;
    return ((real + (numero(hoje) ? hoje : 0)) / meta) * 100;
  }

  /** Dif = Real + Hoje − Meta; sem meta: null. */
  function diferenca(meta, real, hoje) {
    if (!temMeta(meta) || !numero(real)) return null;
    return limpar(real + (numero(hoje) ? hoje : 0) - meta);
  }

  /**
   * Meta dia de COBERTURA (seção 7): (Meta − Real) ÷ dias úteis restantes, com o Real até ontem (não desconta o
   * Hoje, não muda durante o dia). Meta batida: 0. Sem dias restantes (último dia): a diferença total.
   * ⚠️ arredondada para cima (cliente não se divide), com tolerância de 1e-9. Cópia de painel-campari/src/motor.js.
   */
  function metaDiaCobertura(meta, real, diasRestantes) {
    if (!temMeta(meta) || !numero(real) || !numero(diasRestantes)) return null;
    const falta = meta - real;
    if (falta <= 0) return 0;
    return Math.ceil((diasRestantes > 0 ? falta / diasRestantes : falta) - 1e-9);
  }

  /**
   * Meta dia de VOLUME (seção 7): vem pronta da API e não se recalcula; aqui só a exibição.
   * Meta já batida pelo Real (até ontem): 0. Valor negativo publicado pela API: 0. Não numérico: null.
   * Cópia de painel-campari/src/motor.js (metaDiaVolume).
   */
  function metaDiaVolume(metaDia, real, meta) {
    if (!numero(metaDia)) return null;
    if (numero(real) && numero(meta) && real >= meta) return 0;
    if (metaDia < 0) return 0;
    return metaDia;
  }

  /**
   * As medidas de um item numa linha.
   *   valores: { meta, real, online, metaDia } (online e metaDia podem ser null) ou null (item sem fonte);
   *   medida: 'volume' | 'cobertura';
   *   ctx: { fechado: bool, diasRestantes: number }.
   * Mês fechado (seção 7): sem Hoje e sem Meta dia; % = Real ÷ Meta.
   * Devolve { disponivel, temMeta, meta, real, hoje, dif, pct, metaDia, bateu }.
   */
  function calcItem(valores, medida, ctx) {
    ctx = ctx || {};
    if (!valores) {
      return { disponivel: false, temMeta: false, meta: null, real: null, hoje: null, dif: null, pct: null,
               metaDia: null, bateu: null };
    }
    const meta = numero(valores.meta) ? valores.meta : null;
    const real = numero(valores.real) ? valores.real : null;
    const hoje = ctx.fechado ? null : (numero(valores.online) ? valores.online : null);
    const comMeta = temMeta(meta);
    const pct = comMeta ? percentual(meta, real === null ? 0 : real, hoje) : null;
    let metaDia = null;
    if (!ctx.fechado && comMeta) {
      metaDia = medida === 'cobertura'
        ? metaDiaCobertura(meta, real === null ? 0 : real, ctx.diasRestantes)
        : metaDiaVolume(valores.metaDia, real, meta);
    }
    return {
      disponivel: true, temMeta: comMeta, meta, real, hoje,
      dif: comMeta ? diferenca(meta, real === null ? 0 : real, hoje) : null,
      pct, metaDia,
      bateu: comMeta ? pct >= REGRAS.minimoPct : null,
    };
  }

  /**
   * Cor do "Hoje" (pedido de 18/12/2026): verde quando o Hoje (online) chega à meta dia, vermelho quando não chega.
   * Meta dia 0 (meta já batida): verde mesmo sem venda hoje (pedido de 18/12/2026). Sem meta ou sem meta dia (mês
   * fechado): sem cor (null), nunca adivinhar.
   */
  function corDoHoje(x) {
    if (!x || !x.disponivel || !x.temMeta || !numero(x.metaDia)) return null;
    const h = numero(x.hoje) ? x.hoje : 0;
    if (x.metaDia <= 0) return 'verde';
    return h > 0 && h >= x.metaDia ? 'verde' : 'vermelho';
  }

  /**
   * "Bateu, levou" (seção 2), a partir dos itens que CONTAM para a unidade (resultado de calcItem).
   *   - algum item com meta abaixo de 100%: 'nao' (já não bate, falte o que faltar);
   *   - algum item que conta sem fonte (não publicado na API, mês sem o item): 'incompleto' — nunca "Bateu!" com
   *     um item que pode ter meta e não foi lido;
   *   - nenhum item com meta: 'semStatus';
   *   - todos os itens com meta em 100% ou mais: 'bateu'.
   * Devolve { estado, texto }.
   */
  function statusUnidade(itens) {
    const lista = Array.isArray(itens) ? itens : [];
    const comMeta = lista.filter((x) => x && x.disponivel && x.temMeta);
    let estado;
    if (comMeta.some((x) => !x.bateu)) estado = 'nao';
    else if (lista.some((x) => !x || !x.disponivel)) estado = 'incompleto';
    else if (!comMeta.length) estado = 'semStatus';
    else estado = 'bateu';
    return { estado, texto: STATUS[estado] };
  }

  /**
   * Soma blocos { meta, real, online, metaDia } (linhas de total, Estratégicos). A meta soma só os números (a
   * cobertura de supervisão e gerência já vem assim da API: meta só das rotas com meta, realizado de todas).
   * Algum bloco null (sem fonte): a soma é null — nunca meio número.
   */
  function somar(blocos) {
    if (!Array.isArray(blocos) || !blocos.length || blocos.some((b) => !b)) return null;
    const s = (k) => {
      const vs = blocos.map((b) => b[k]).filter(numero);
      return vs.length ? limpar(vs.reduce((a, b) => a + b, 0)) : null;
    };
    return { meta: s('meta'), real: s('real'), online: s('online'), metaDia: s('metaDia') };
  }

  /** Quantas linhas bateram (texto do total das tabelas: "N de M"). */
  function contarBateu(statusLista) {
    const l = (statusLista || []).filter(Boolean);
    return { bateu: l.filter((s) => s.estado === 'bateu').length, total: l.length };
  }

  /* ─── exibição (seção 8): TRUNCADO, nunca arredondado ─────────────────────────────────────────────────────── */

  /** Trunca em `casas` (com tolerância de 1e-9 contra o ruído do ponto flutuante: 0,3 não pode virar 0,2). */
  function truncar(v, casas) {
    if (!numero(v)) return null;
    const f = 10 ** casas;
    return Math.trunc(v * f + Math.sign(v) * 1e-9) / f;
  }

  /**
   * Número na tela: pt-BR, `casas` truncadas. Negativo que trunca para zero continua com o sinal ("-0,0"), porque
   * a diferença negativa fica vermelha até bater 100% (seção 8).
   */
  function formatar(v, casas) {
    if (!numero(v)) return null;
    const t = truncar(v, casas);
    const txt = Math.abs(t).toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });
    return (v < 0 ? '-' : '') + txt;
  }

  /** % na tela: inteiro truncado (99,96% é "99%", nunca "100%"). */
  function formatarPct(pct) {
    if (!numero(pct)) return null;
    return formatar(pct, REGRAS.casas.pct) + '%';
  }

  /** Diferença negativa em vermelho (seção 8): enquanto Real + Hoje < Meta, mesmo que apareça "-0,0". */
  const difNegativa = (item) => !!item && numero(item.dif) && item.dif < 0;

  return { versaoRegras: REGRAS.versao, REGRAS, STATUS, corDoHoje, temMeta, percentual, diferenca, metaDiaCobertura,
           metaDiaVolume, calcItem, statusUnidade, somar, contarBateu, truncar, formatar, formatarPct, difNegativa };
});
