/*
 * Adaptador — Incentivo Todos a Bordo 3.0 (regras v1.0, docs/regras.md).
 * Lê a API publicada (./api/v1/) e a base de segmentação (data/segmentacao.json, embutida pelo build), monta as
 * linhas de cada aba e entrega ao motor. Nenhuma regra de cálculo aqui: % , diferença, meta dia, "Bateu!", soma e
 * formatação são do motor (window.MotorTAB). A tela só lê o que este arquivo devolve.
 * Independente do Desafio Q4 e do Campari Club: nada é importado de lá.
 */

const CONFIG = {
  api: './api/v1/',
  ano: 2026,
  /** Meses do incentivo (seção 1): o Estratégicos soma out + nov + dez. */
  meses: [10, 11, 12],
  /**
   * Itens do incentivo (seção 11). O produto da API é achado pelo AGRUPADOR (grafia exata do Datasphere, com
   * "extra": true), nunca por id fixo. Cobertura lê o bloco `cobertura` do produto; volume, o próprio produto.
   */
  itens: {
    cob_cervejas:      { rotulo: 'COB CERVEJAS',        agrupador: 'Cervejas',                  medida: 'cobertura' },
    cob_heineken:      { rotulo: 'COB HEINEKEN',        agrupador: 'Heineken',                  medida: 'cobertura' },
    cob_heineken_600:  { rotulo: 'COB HEINEKEN 600ml',  agrupador: 'Heineken - 600ml',          medida: 'cobertura' },
    cob_eisenbahn_600: { rotulo: 'COB EISENBAHN 600ml', agrupador: 'Eisenbahn - 600ml',         medida: 'cobertura' },
    cob_cervejas_600:  { rotulo: 'COB CERVEJAS 600ml',  agrupador: 'Cervejas 600ml Retornavel', medida: 'cobertura' },
    vol_cervejas:      { rotulo: 'VOL CERVEJAS',        agrupador: 'Cervejas',                  medida: 'volume' },
    vol_sol:           { rotulo: 'VOL SOL',             agrupador: 'Sol Premiun',               medida: 'volume' },
    vol_eisenbahn:     { rotulo: 'VOL EISENBAHN',       agrupador: 'Eisenbahn',                 medida: 'volume' },
    vol_eisenbahn_est: { rotulo: 'VOL EISENBAHN EST',   agrupador: 'Eisenbahn Est',             medida: 'volume' },
  },
  /** Botões de grupo (seção 3): quem aparece e quais colunas. A ordem é a da tela. */
  botoes: {
    Barrafull:  ['cob_cervejas', 'cob_heineken', 'cob_heineken_600', 'cob_eisenbahn_600', 'cob_cervejas_600'],
    Barracuda:  ['cob_cervejas', 'cob_eisenbahn_600', 'cob_cervejas_600'],
    Segmentada: ['vol_cervejas', 'vol_sol', 'vol_eisenbahn', 'vol_eisenbahn_est'],
  },
  /** Itens que contam no "Bateu!" da ROTA, pelo grupo dela na base (seção 3: a rota Full tem os 5). */
  itensDaRota: {
    Full:       ['cob_cervejas', 'cob_heineken', 'cob_heineken_600', 'cob_eisenbahn_600', 'cob_cervejas_600'],
    Barracuda:  ['cob_cervejas', 'cob_eisenbahn_600', 'cob_cervejas_600'],
    Segmentada: ['vol_cervejas', 'vol_sol', 'vol_eisenbahn', 'vol_eisenbahn_est'],
  },
  /** Estratégicos (seção 6): as 5 coberturas, soma dos meses do trimestre. */
  estrategicos: ['cob_cervejas', 'cob_heineken', 'cob_heineken_600', 'cob_eisenbahn_600', 'cob_cervejas_600'],
  // aba Gerência abre em "Todas" (pedido de 18/12/2026): todas as gerências com as 5 coberturas; o botão do
  // segmento filtra depois
  todas: 'Todas',
  // na visão "Todas" as gerências comerciais aparecem agrupadas (pedido de 18/12/2026), no mesmo mapa do Ranking GC
  // do Campari Club (copiado, não importado). Gerência publicada fora do mapa vira linha própria.
  gruposGC: {
    G1: ['G1'], G2: ['G2'], G3: ['G3'], AP: ['AP'], AT: ['AT'], AN: ['AN'], RV: ['RV'], SL: ['SL'],
    UR_RI: ['UR', 'RI'], IT_MO: ['IT', 'MO'], PA_DI: ['PA', 'DI'], GU_PO: ['GU', 'PO'],
  },
};

const MotorAqui = () => (typeof MotorTAB !== 'undefined' ? MotorTAB : require('./motor.js'));
const SegAqui = () => (typeof BASE_SEGMENTACAO_TAB !== 'undefined' ? BASE_SEGMENTACAO_TAB : require('../data/segmentacao.json'));
const HistAqui = () => (typeof HISTORICO_SAC_TAB !== 'undefined' ? HISTORICO_SAC_TAB : require('../data/historico_sac.json'));

const NOMES_MES = ['', 'janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro',
                   'outubro', 'novembro', 'dezembro'];
const anomesDe = (ano, mes) => String(ano) + String(mes).padStart(2, '0');
const mesDe = (anomes) => Number(String(anomes).slice(4, 6));
const maiusc1 = (s) => String(s).charAt(0).toUpperCase() + String(s).slice(1);
const nomeDoMes = (anomes) => maiusc1(NOMES_MES[mesDe(anomes)] || String(anomes)) + '/' + String(anomes).slice(2, 4);
const ehObjeto = (v) => !!v && typeof v === 'object' && !Array.isArray(v);
const numero = (v) => typeof v === 'number' && Number.isFinite(v);
const TRACO = '–';
const TOTAL_BAND = 'Total Band';

/* ═══ itens: agrupador → produto da API ═════════════════════════════════════════════════════════════════════ */

/**
 * Acha o produto de cada item pelo agrupador, em index.json → produtos. Devolve { chave: { pid, motivo } }:
 * pid null quando o agrupador não está publicado (o item fica "sem fonte", nunca zero).
 */
function localizarItens(index, cfg) {
  cfg = cfg || CONFIG;
  const produtos = index && Array.isArray(index.produtos) ? index.produtos : [];
  const out = {};
  for (const [chave, it] of Object.entries(cfg.itens)) {
    const achados = produtos.filter((p) => p && Array.isArray(p.agrupadores) && p.agrupadores.length === 1
                                          && p.agrupadores[0] === it.agrupador && typeof p.id === 'string');
    if (achados.length === 1) out[chave] = { pid: achados[0].id, motivo: null };
    else if (achados.length > 1) out[chave] = { pid: null, motivo: `agrupador "${it.agrupador}" em mais de um produto da API` };
    else out[chave] = { pid: null, motivo: `agrupador "${it.agrupador}" não publicado na API` };
  }
  return out;
}

/* ═══ base de segmentação ═══════════════════════════════════════════════════════════════════════════════════ */

/**
 * Classificação a partir da base (seção 3): grupo de cada rota (Full, Barracuda, Segmentada) e classe de cada
 * gerência (Barrafull se tem rota Full; senão Barracuda se tem rota Barracuda; senão Segmentada).
 * Rota fora da base não tem linha (seção 5), mas continua no total da supervisão e da gerência, que vem da API.
 *   rotasApi: [{ id, gc, sv }]
 * Devolve { grupoRota: {id: grupo}, classeGC: {gc: botão}, botoesSV: {sv: [botões]}, botaoRota: {id: botão},
 *           foraDaBase: [ids], semApi: [ids], invalidas: [ids] }.
 */
function classificar(seg, rotasApi, cfg, temHNK) {
  cfg = cfg || CONFIG;
  const base = ehObjeto(seg) && ehObjeto(seg.rotas) ? seg.rotas : {};
  const validos = Object.keys(cfg.itensDaRota);
  const grupoRota = {};
  const invalidas = [];
  for (const [id, g] of Object.entries(base)) {
    if (validos.includes(g)) grupoRota[id] = g; else invalidas.push(id);
  }
  // Rota Full sem meta de Heineken é Barracuda (decisão de 16/12/2026). Só se confere quando a função
  // existe (há ao menos um item de Heineken publicado).
  const semHNK = [];
  if (typeof temHNK === 'function') {
    for (const r of rotasApi) if (grupoRota[r.id] === 'Full' && !temHNK(r)) { grupoRota[r.id] = 'Barracuda'; semHNK.push(r.id); }
  }
  semHNK.sort();
  const naApi = new Set(rotasApi.map((r) => r.id));
  const semApi = Object.keys(grupoRota).filter((id) => !naApi.has(id)).sort();
  const foraDaBase = rotasApi.filter((r) => !grupoRota[r.id]).map((r) => r.id).sort();

  const porGC = {};
  for (const r of rotasApi) {
    const g = grupoRota[r.id];
    if (!g) continue;
    (porGC[r.gc] = porGC[r.gc] || new Set()).add(g);
  }
  const classeGC = {};
  for (const [gc, gs] of Object.entries(porGC)) {
    classeGC[gc] = gs.has('Full') ? 'Barrafull' : gs.has('Barracuda') ? 'Barracuda' : 'Segmentada';
  }
  const botaoRota = {};
  const botoesSV = {};
  for (const r of rotasApi) {
    const g = grupoRota[r.id];
    if (!g) continue;
    // o botão da rota é o grupo DELA (decisão de 16/12/2026): Barracuda de gerência Barrafull fica em Barracuda
    const b = { Full: 'Barrafull', Barracuda: 'Barracuda', Segmentada: 'Segmentada' }[g];
    botaoRota[r.id] = b;
    const l = (botoesSV[r.sv] = botoesSV[r.sv] || []);
    if (!l.includes(b)) l.push(b);
  }
  const ordem = Object.keys(cfg.botoes);
  for (const sv of Object.keys(botoesSV)) botoesSV[sv].sort((a, b) => ordem.indexOf(a) - ordem.indexOf(b));
  return { grupoRota, classeGC, botoesSV, botaoRota, foraDaBase, semApi, invalidas, semHNK };
}

/* ═══ leitura dos blocos da API ═════════════════════════════════════════════════════════════════════════════ */

/** Bloco do item num `produtos` da API do mês vigente. pid null: null (sem fonte). Produto ausente: sem meta. */
function blocoVigente(produtos, pid, medida) {
  if (!pid) return null;
  const p = ehObjeto(produtos) ? produtos[pid] : null;
  if (!p) return { meta: null, real: null, online: null, metaDia: null };
  if (medida === 'cobertura') {
    const c = ehObjeto(p.cobertura) ? p.cobertura : {};
    return { meta: c.meta, real: c.realizado, online: c.online_hoje, metaDia: null };
  }
  return { meta: p.meta, real: p.realizado, online: p.online_hoje, metaDia: p.meta_dia };
}

/** Bloco do item num par [meta, realizado] do fechado. Sem Hoje e sem Meta dia (mês fechado). */
const blocoDoPar = (par) => (Array.isArray(par) ? { meta: par[0], real: par[1], online: null, metaDia: null }
                                                : { meta: null, real: null, online: null, metaDia: null });

/** Unidades do mês vigente: rotas, supervisões, gerências e empresa, cada uma com o `produtos` da API. */
function unidadesVigentes(resumo, gerencias) {
  const rotas = [];
  const svs = {};
  const gcs = {};
  for (const g of gerencias) {
    if (!g || !ehObjeto(g.gerencia)) continue;
    gcs[g.gerencia.id] = { id: g.gerencia.id, nome: g.gerencia.nome, produtos: g.produtos };
    for (const s of g.supervisoes || []) svs[s.id] = { id: s.id, gc: g.gerencia.id, produtos: s.produtos };
    for (const r of g.rotas || []) rotas.push({ id: r.id, gc: r.gerencia || g.gerencia.id, sv: r.supervisao, tipo: r.tipo, produtos: r.produtos });
  }
  return { rotas, svs, gcs, empresa: resumo && ehObjeto(resumo.empresa) ? resumo.empresa.produtos : null };
}

/**
 * Lê um fechado/AAAAMM.json para um item: { disponivel, rotas: {id: bloco}, svs: {sv: bloco}, gcs: {gc: bloco},
 * empresa: bloco }. Colunas lidas pelo NOME em `campos`. Item fora do fechado (o produto não estava publicado
 * naquele mês): disponivel false — nunca zero.
 */
function itemDoFechado(f, pid, medida) {
  const nada = { disponivel: false, rotas: {}, svs: {}, gcs: {}, empresa: null };
  if (!ehObjeto(f) || !pid || !Array.isArray(f.campos) || !Array.isArray(f.rotas)) return nada;
  const col = f.campos.indexOf(medida === 'cobertura' ? 'cobertura' : 'produtos');
  const tot = medida === 'cobertura' ? f.totais_cobertura : f.totais;
  if (col < 0 || !ehObjeto(tot) || !ehObjeto(tot.empresa) || !(pid in tot.empresa)) return nada;
  const iR = f.campos.indexOf('rota');
  const iG = f.campos.indexOf('gerencia');
  const iS = f.campos.indexOf('supervisao');
  const rotas = {};
  const porSV = {};
  for (const linha of f.rotas) {
    const par = ehObjeto(linha[col]) ? linha[col][pid] : null;
    const b = blocoDoPar(par);
    rotas[linha[iR]] = b;
    (porSV[linha[iS]] = porSV[linha[iS]] || { gc: linha[iG], blocos: [] }).blocos.push(b);
  }
  const M = MotorAqui();
  const svs = {};
  for (const [sv, x] of Object.entries(porSV)) svs[sv] = M.somar(x.blocos);
  const gcs = {};
  for (const [gc, prods] of Object.entries(ehObjeto(tot.gerencias) ? tot.gerencias : {})) gcs[gc] = blocoDoPar(prods[pid]);
  return { disponivel: true, rotas, svs, gcs, empresa: blocoDoPar(tot.empresa[pid]) };
}

/**
 * Item de um mês fechado a partir do histórico do SAC (data/historico_sac.json): só GERÊNCIA e EMPRESA (o SAC
 * exportado é por Gerência Comercial). Supervisão e rota ficam sem fonte nesse mês (nunca zero).
 * Sem o mês ou o item no histórico: null.
 */
function itemDoHistorico(hist, anomes, chave) {
  const m = ehObjeto(hist) && ehObjeto(hist.meses) ? hist.meses[anomes] : null;
  const it = ehObjeto(m) ? m[chave] : null;
  if (!ehObjeto(it) || !ehObjeto(it.gerencias) || !Array.isArray(it.empresa)) return null;
  const gcs = {};
  for (const [gc, par] of Object.entries(it.gerencias)) gcs[gc] = blocoDoPar(par);
  return { disponivel: true, fonte: 'SAC', niveis: ['gc'], rotas: {}, svs: {}, gcs, empresa: blocoDoPar(it.empresa) };
}

/* ═══ carga ═════════════════════════════════════════════════════════════════════════════════════════════════ */

async function lerJson(fetchFn, url) {
  const r = await fetchFn(url, { cache: 'no-cache' });
  if (!r || r.status !== 200) throw new Error(`HTTP ${r ? r.status : '?'}`);
  const j = await r.json();
  if (!ehObjeto(j)) throw new Error('conteúdo não é um objeto JSON');
  return j;
}

/**
 * Lê a API: index, resumo, uma gerência por arquivo e os fechados do trimestre. Falha no index, no resumo ou numa
 * gerência: ok false com o motivo (nada inventado). Falha num fechado: o mês fica indisponível, com aviso.
 */
async function carregarApi(base, fetchFn, cfg) {
  cfg = cfg || CONFIG;
  base = base || cfg.api;
  fetchFn = fetchFn || (typeof fetch === 'function' ? fetch : null);
  const bruto = { ok: false, erro: null, index: null, resumo: null, gerencias: [], fechados: {}, avisos: [] };
  try {
    if (!fetchFn) throw new Error('fetch indisponível');
    bruto.index = await lerJson(fetchFn, base + 'index.json');
    bruto.resumo = await lerJson(fetchFn, base + 'resumo.json');
    const lista = Array.isArray(bruto.index.gerencias) ? bruto.index.gerencias : [];
    bruto.gerencias = await Promise.all(lista.map((g) => lerJson(fetchFn, base + g.arquivo)));
  } catch (e) {
    bruto.erro = `API indisponível (${e.message})`;
    return bruto;
  }
  const doTri = new Set(cfg.meses.map((m) => anomesDe(cfg.ano, m)));
  for (const f of Array.isArray(bruto.index.fechados) ? bruto.index.fechados : []) {
    if (!f || !doTri.has(String(f.anomes))) continue;
    try { bruto.fechados[f.anomes] = await lerJson(fetchFn, base + f.arquivo); }
    catch (e) { bruto.avisos.push(`fechamento de ${nomeDoMes(f.anomes)}: ${e.message}`); }
  }
  bruto.ok = true;
  return bruto;
}

/**
 * Monta os dados do painel a partir do bruto da API e da base de segmentação. Pura.
 * Devolve { ok, erro, avisos, atualizadoEm, simulado, ref, calendario, itens, seg, meses, estrutura, porMes }:
 *   meses: [{ anomes, rotulo, estado: 'vigente'|'previa'|'oficial'|'sem fechamento'|'futuro', fechado }]
 *   estrutura: rotas/svs/gcs do mês vigente (quem aparece e onde), nomes de gerência;
 *   porMes[anomes][chave]: { disponivel, rotas, svs, gcs, empresa } com os blocos do item.
 */
function montarDados(bruto, seg, cfg, hist) {
  cfg = cfg || CONFIG;
  hist = hist === undefined ? HistAqui() : hist;
  const M = MotorAqui();
  if (!bruto || !bruto.ok) return { ok: false, erro: (bruto && bruto.erro) || 'API indisponível', avisos: [] };
  const index = bruto.index;
  const ref = ehObjeto(index.mes_referencia) ? index.mes_referencia : {};
  const itens = localizarItens(index, cfg);
  const viv = unidadesVigentes(bruto.resumo, bruto.gerencias);
  const pidsHNK = ['cob_heineken', 'cob_heineken_600'].filter((k) => cfg.itens[k]).map((k) => itens[k].pid).filter(Boolean);
  const temHNK = pidsHNK.length
    ? (r) => pidsHNK.some((pid) => { const b = blocoVigente(r.produtos, pid, 'cobertura'); return !!b && numero(b.meta) && b.meta > 0; })
    : null;
  const classe = classificar(seg, viv.rotas, cfg, temHNK);

  const porMes = {};
  // mês de referência da API (inclusive no período de fechamento, quando ela mostra o mês anterior)
  const anomesRef = String(ref.anomes || '');
  porMes[anomesRef] = {};
  for (const [chave, it] of Object.entries(cfg.itens)) {
    const pid = itens[chave].pid;
    if (!pid) { porMes[anomesRef][chave] = { disponivel: false, rotas: {}, svs: {}, gcs: {}, empresa: null }; continue; }
    const rotas = {}; const svs = {}; const gcs = {};
    for (const r of viv.rotas) rotas[r.id] = blocoVigente(r.produtos, pid, it.medida);
    for (const s of Object.values(viv.svs)) svs[s.id] = blocoVigente(s.produtos, pid, it.medida);
    for (const g of Object.values(viv.gcs)) gcs[g.id] = blocoVigente(g.produtos, pid, it.medida);
    porMes[anomesRef][chave] = { disponivel: true, rotas, svs, gcs, empresa: blocoVigente(viv.empresa, pid, it.medida) };
  }

  const fechadosIdx = {};
  for (const f of Array.isArray(index.fechados) ? index.fechados : []) if (f) fechadosIdx[String(f.anomes)] = f;
  const meses = cfg.meses.map((m) => {
    const anomes = anomesDe(cfg.ano, m);
    if (anomes === anomesRef) {
      return { anomes, rotulo: nomeDoMes(anomes), estado: 'vigente', fechado: ref.fechamento === true };
    }
    if (anomes > anomesRef) return { anomes, rotulo: nomeDoMes(anomes), estado: 'futuro', fechado: false };
    const f = bruto.fechados[anomes];
    if (!f) return { anomes, rotulo: nomeDoMes(anomes), estado: 'sem fechamento', fechado: true, doSAC: [] };
    porMes[anomes] = {};
    for (const [chave, it] of Object.entries(cfg.itens)) {
      const daApi = itemDoFechado(f, itens[chave].pid, it.medida);
      // o fechado da API não traz o item (outubro e novembro de 2026): histórico do SAC, só gerência e empresa
      porMes[anomes][chave] = daApi.disponivel ? daApi : (itemDoHistorico(hist, anomes, chave) || daApi);
    }
    const oficial = (fechadosIdx[anomes] || {}).fechamento_final === true || f.fechamento_final === true;
    const doSAC = Object.keys(cfg.itens).filter((k) => porMes[anomes][k].fonte === 'SAC');
    return { anomes, rotulo: nomeDoMes(anomes), estado: oficial ? 'oficial' : 'previa', fechado: true, doSAC };
  });
  for (const m of meses) {
    const pm = porMes[m.anomes];
    m.itensDisponiveis = pm ? Object.keys(cfg.itens).filter((k) => pm[k].disponivel) : [];
  }

  return {
    ok: true, erro: null, avisos: (bruto.avisos || []).slice(),
    atualizadoEm: index.atualizado_em || null, simulado: index.simulado === true,
    ref: { anomes: anomesRef, rotulo: ref.rotulo || nomeDoMes(anomesRef), fechamento: ref.fechamento === true },
    calendario: ehObjeto(index.calendario) ? index.calendario : {},
    historico: ehObjeto(hist) ? (hist.fonte || null) : null,
    itens, seg: { provisoria: !!(seg && seg.provisoria), fonte: (seg && seg.fonte) || null, ...classe },
    meses,
    estrutura: {
      rotas: viv.rotas.map((r) => ({ id: r.id, gc: r.gc, sv: r.sv, tipo: r.tipo })),
      nomesGC: Object.fromEntries(Object.values(viv.gcs).map((g) => [g.id, g.nome])),
      ordemGC: Object.keys(viv.gcs),
      svGC: Object.fromEntries(Object.values(viv.svs).map((s) => [s.id, s.gc])),
    },
    porMes,
  };
}

/* ═══ tabelas ═══════════════════════════════════════════════════════════════════════════════════════════════ */

const ordenarCodigo = (a, b) => String(a).localeCompare(String(b), 'pt-BR', { numeric: true });
const svRotulo = (sv) => String(sv).replace(/^SV\.([A-Z0-9]+)\.(\w+)$/, (_, g, n) => `Sv. ${g.charAt(0)}${g.slice(1).toLowerCase()}.${n}`);

/** Contexto do motor para um mês: fechado (sem Hoje e Meta dia) e dias úteis restantes. */
function ctxDoMes(dados, anomes) {
  const m = (dados.meses || []).find((x) => x.anomes === anomes);
  return { fechado: !m || m.fechado, diasRestantes: (dados.calendario || {}).dias_uteis_restantes };
}

/** Itens que contam no "Bateu!" de uma unidade (seção 3). */
function itensQueContam(dados, nivel, id, botao, cfg) {
  cfg = cfg || CONFIG;
  if (nivel === 'rota') return cfg.itensDaRota[dados.seg.grupoRota[id]] || [];
  if (nivel === 'sv') {
    // ⚠️ supervisão mista segue a gerência mista: vê e conta os itens de todos os botões em que aparece
    const bs = dados.seg.botoesSV[id] || [botao];
    return [...new Set(bs.flatMap((b) => cfg.botoes[b]))];
  }
  return cfg.botoes[botao] || [];
}

/** Uma linha: os itens das colunas (calculados pelo motor) e o status pelos itens que contam. */
function montarLinha(dados, anomes, nivel, id, rotulo, colunas, contam, cfg) {
  const M = MotorAqui();
  const ctx = ctxDoMes(dados, anomes);
  const pm = dados.porMes[anomes] || {};
  const chaveNivel = { rota: 'rotas', sv: 'svs', gc: 'gcs' }[nivel];
  const calc = (k) => {
    const it = pm[k];
    const temNivel = it && it.disponivel && (!it.niveis || it.niveis.includes(nivel));
    const bloco = temNivel ? (it[chaveNivel][id] || { meta: null, real: null, online: null, metaDia: null }) : null;
    return M.calcItem(bloco, cfg.itens[k].medida, ctx);
  };
  const itens = colunas.map(calc);
  const status = M.statusUnidade(contam.map(calc));
  return { id, rotulo, nivel, itens, status };
}

/** Linha de total: soma as linhas (motor.somar) e calcula; a meta dia de volume é a soma das exibidas. */
/**
 * Busca por rota (pedido de 17/12/2026): parte do código, sem diferenciar maiúscula e sem espaços.
 * Busca vazia deixa tudo passar.
 */
function casaBusca(id, busca) {
  const n = (t) => String(t == null ? '' : t).toLowerCase().replace(/\s+/g, '');
  const b = n(busca);
  return !b || n(id).includes(b);
}

/**
 * Grupos de gerência da visão "Todas": o mapa `cfg.gruposGC` na ordem das gerências da API; só entram as
 * gerências publicadas, e gerência publicada fora do mapa vira grupo próprio. Rótulo: "GC.IT.MO".
 */
function gruposDaVisaoTodas(dados, cfg) {
  cfg = cfg || CONFIG;
  const ordem = dados.estrutura.ordemGC;
  const mapa = cfg.gruposGC || {};
  const usadas = new Set();
  const grupos = [];
  for (const gc of ordem) {
    if (usadas.has(gc)) continue;
    const entrada = Object.entries(mapa).find(([, ms]) => ms.includes(gc));
    const membros = entrada ? entrada[1].filter((m) => ordem.includes(m)) : [gc];
    membros.forEach((m) => usadas.add(m));
    grupos.push({ id: entrada ? entrada[0] : gc, membros, rotulo: 'GC.' + membros.join('.') });
  }
  return grupos;
}

/** O mesmo grupo só com algumas gerências (as de um segmento); o rótulo acompanha: "GC.PA". */
function subgrupo(g, membros) { return { id: g.id, membros, rotulo: 'GC.' + membros.join('.') }; }

/** Gerências que um valor do filtro de gerência cobre: as do grupo, ou só ela. */
function membrosDoFiltro(dados, id, cfg) {
  const g = gruposDaVisaoTodas(dados, cfg).find((x) => x.id === id);
  return g ? g.membros : [id];
}

/**
 * Linha de um grupo: soma meta, real e online das gerências do grupo e só depois calcula (o % é o da soma, nunca a
 * média). Status: os itens do segmento de cada gerência do grupo, juntos, medidos na soma.
 */
function linhaDoGrupo(dados, anomes, g, colunas, cfg) {
  if (g.membros.length === 1) {
    const gc = g.membros[0];
    return montarLinha(dados, anomes, 'gc', gc, g.rotulo, colunas, cfg.botoes[dados.seg.classeGC[gc]] || [], cfg);
  }
  const M = MotorAqui();
  const ctx = ctxDoMes(dados, anomes);
  const pm = dados.porMes[anomes] || {};
  const calc = (k) => {
    const it = pm[k];
    const temNivel = it && it.disponivel && (!it.niveis || it.niveis.includes('gc'));
    const blocos = temNivel ? g.membros.map((m) => { const b = it.gcs[m] || { meta: null, real: null, online: null, metaDia: null };
      return { meta: b.meta, real: b.real, online: b.online, metaDia: null }; }) : null;
    return M.calcItem(blocos ? M.somar(blocos) : null, cfg.itens[k].medida, ctx);
  };
  const contam = [...new Set(g.membros.flatMap((m) => cfg.botoes[dados.seg.classeGC[m]] || []))];
  return { id: g.id, rotulo: g.rotulo, nivel: 'gc', itens: colunas.map(calc), status: M.statusUnidade(contam.map(calc)) };
}

/** Rótulo da gerência nas tabelas (pedido de 18/12/2026): o código resumido, "GC.G1". */
function gcRotulo(id) { return 'GC.' + id; }

function linhaTotal(dados, anomes, linhas, colunas, rotulo, cfg) {
  const M = MotorAqui();
  const ctx = ctxDoMes(dados, anomes);
  const itens = colunas.map((k, i) => {
    const blocos = linhas.map((l) => l.itens[i]).map((x) => (x.disponivel ? { meta: x.meta, real: x.real, online: x.hoje, metaDia: x.metaDia } : null));
    const s = M.somar(blocos);
    return M.calcItem(s, cfg.itens[k].medida, ctx);
  });
  const c = M.contarBateu(linhas.map((l) => l.status));
  return { id: rotulo, rotulo, nivel: 'total', itens, status: null, contagem: c, texto: `${c.bateu} de ${c.total}` };
}

/**
 * Tabela de uma aba de nível (Rota, Supervisão, Gerência) ou do Detalhe do mês.
 *   filtro: { nivel: 'rota'|'sv'|'gc', botao, gc, sv, busca, anomes }
 *   gc filtra também o nível gerência (filtro da aba Gerência); busca vale só para rota (parte do código).
 * Devolve { colunas: [chaves], linhas, total, nome } — todas as linhas (a página é recortada por `fatiar`).
 */
function tabelaDoNivel(dados, filtro, cfg) {
  cfg = cfg || CONFIG;
  const { nivel, botao } = filtro;
  const anomes = filtro.anomes || dados.ref.anomes;
  const est = dados.estrutura;
  const seg = dados.seg;
  const todas = botao === cfg.todas;
  // "Todas" (só no nível gerência): as 5 coberturas nas colunas e o status de cada gerência pela regra do segmento
  // dela (o mesmo "Bateu!" de quando se filtra pelo botão)
  const colunas = todas ? cfg.estrategicos : cfg.botoes[botao];
  let linhas = [];
  // filtro de gerência: pode ser um grupo ("IT_MO") ou uma gerência ("IT"); vale para todas as gerências dele
  const naGerencia = (gc) => !filtro.gc || membrosDoFiltro(dados, filtro.gc, cfg).includes(gc);
  if (nivel === 'gc' && (todas || filtro.agrupar)) {
    // gerências agrupadas (pedido de 18/12/2026): em "Todas" o grupo inteiro; num botão, só as gerências do grupo
    // que são daquele segmento. O Detalhe do mês não agrupa (não passa `agrupar`).
    linhas = gruposDaVisaoTodas(dados, cfg)
      .filter((g) => !filtro.gc || g.id === filtro.gc || g.membros.includes(filtro.gc))
      .map((g) => (todas ? g : subgrupo(g, g.membros.filter((m) => seg.classeGC[m] === botao))))
      .filter((g) => g.membros.length)
      .map((g) => linhaDoGrupo(dados, anomes, g, colunas, cfg));
  } else if (nivel === 'rota') {
    linhas = est.rotas
      .filter((r) => seg.botaoRota[r.id] === botao && naGerencia(r.gc) && (!filtro.sv || r.sv === filtro.sv)
        && casaBusca(r.id, filtro.busca))
      .sort((a, b) => ordenarCodigo(a.id, b.id))
      .map((r) => montarLinha(dados, anomes, 'rota', r.id, r.id, colunas, itensQueContam(dados, 'rota', r.id, botao, cfg), cfg));
  } else if (nivel === 'sv') {
    linhas = Object.keys(seg.botoesSV)
      .filter((sv) => seg.botoesSV[sv].includes(botao) && naGerencia(est.svGC[sv]))
      .sort(ordenarCodigo)
      .map((sv) => montarLinha(dados, anomes, 'sv', sv, svRotulo(sv), colunas, itensQueContam(dados, 'sv', sv, botao, cfg), cfg));
  } else {
    linhas = est.ordemGC
      .filter((gc) => seg.classeGC[gc] === botao && naGerencia(gc))
      .map((gc) => montarLinha(dados, anomes, 'gc', gc, gcRotulo(gc), colunas, itensQueContam(dados, 'gc', gc, botao, cfg), cfg));
  }
  const nome = { rota: 'rotas', sv: 'supervisões', gc: 'gerências' }[nivel];
  return { colunas, linhas, total: linhaTotal(dados, anomes, linhas, colunas, 'Total', cfg), nome, anomes };
}

/**
 * Estratégicos (seção 6): gerências e Total Band, com meta e realizado SOMADOS nos meses do trimestre até o
 * vigente. Mês sem o item (fechado sem cervejas, item não publicado) fica fora da soma e deixa a tabela PARCIAL:
 * o Total Band não ganha "Bateu!" enquanto faltar mês (estado 'incompleto'). Total Band = resumo da empresa (todas
 * as rotas com meta no item, inclusive Segmentada e fora da base: ⚠️ seção 6).
 */
function tabelaEstrategicos(dados, cfg, visao) {
  cfg = cfg || CONFIG;
  const M = MotorAqui();
  const colunas = cfg.estrategicos;
  // visão 'mes' (pedido de 17/12/2026): só o mês vigente, para acompanhar o mês. O que vale para o
  // incentivo continua sendo o acumulado (seção 6); o status dessa visão é só do mês.
  const soMes = visao === 'mes';
  const meses = dados.meses.filter((m) => (soMes ? m.estado === 'vigente' : m.estado !== 'futuro'));
  const faltando = {};
  for (const k of colunas) faltando[k] = meses.filter((m) => !(dados.porMes[m.anomes] && dados.porMes[m.anomes][k] && dados.porMes[m.anomes][k].disponivel)).map((m) => m.anomes);
  const vig = dados.meses.find((m) => m.estado === 'vigente');
  // meta dia (pedido de 18/12/2026): o que falta da meta da visão (do trimestre no acumulado, do mês no "Mês
  // atual") dividido pelos dias úteis restantes do mês vigente, com a mesma regra de cobertura do motor
  const ctx = { fechado: !vig || vig.fechado, diasRestantes: (dados.calendario || {}).dias_uteis_restantes };
  const somaDe = (k, pega) => {
    const usados = meses.filter((m) => !faltando[k].includes(m.anomes));
    if (!usados.length) return null;
    const blocos = usados.map((m) => pega(dados.porMes[m.anomes][k]) || { meta: null, real: null, online: null, metaDia: null });
    return M.somar(blocos);
  };
  const linhaDe = (id, rotulo, pega) => {
    const itens = colunas.map((k) => M.calcItem(somaDe(k, pega), cfg.itens[k].medida, ctx));
    // mês faltando num item: a soma parcial não decide nada (o mês que falta soma meta E realizado), então o
    // item conta como sem fonte no status
    const paraStatus = colunas.map((k, i) => (faltando[k].length ? M.calcItem(null, cfg.itens[k].medida, ctx) : itens[i]));
    return { id, rotulo, itens, status: M.statusUnidade(paraStatus) };
  };
  // gerências agrupadas (pedido de 18/12/2026): o grupo soma as gerências dele em cada mês antes de calcular
  const vazio = { meta: null, real: null, online: null, metaDia: null };
  const linhas = gruposDaVisaoTodas(dados, cfg).map((g) => linhaDe(g.id, g.rotulo,
    (it) => (g.membros.length === 1 ? it.gcs[g.membros[0]] : M.somar(g.membros.map((m) => Object.assign({}, it.gcs[m] || vazio, { metaDia: null }))))));
  const total = linhaDe(TOTAL_BAND, TOTAL_BAND, (it) => it.empresa);
  const mesesFaltando = [...new Set(Object.values(faltando).flat())].sort();
  const faltas = colunas.filter((k) => faltando[k].length)
    .map((k) => `${cfg.itens[k].rotulo} sem ${faltando[k].map(nomeDoMes).join(' e ')}`);
  const doSAC = meses.filter((m) => (m.doSAC || []).some((k) => colunas.includes(k))).map((m) => m.anomes);
  return { visao: soMes ? 'mes' : 'acumulado', colunas, linhas, total, nome: 'gerências', meses: meses.map((m) => m.anomes), faltando, mesesFaltando,
           parcial: mesesFaltando.length > 0, faltas, doSAC };
}

/* ═══ recortes e textos da tela (puros) ═════════════════════════════════════════════════════════════════════ */

/** Página `pagina` (1..n) de `tamanho` linhas. Devolve { linhas, pagina, paginas, inicio, fim, total }. */
function fatiar(linhas, pagina, tamanho) {
  const total = linhas.length;
  const t = Math.max(1, Math.floor(tamanho) || 1);
  const paginas = Math.max(1, Math.ceil(total / t));
  const p = Math.min(Math.max(1, Math.floor(pagina) || 1), paginas);
  const ini = (p - 1) * t;
  const parte = linhas.slice(ini, ini + t);
  return { linhas: parte, pagina: p, paginas, inicio: total ? ini + 1 : 0, fim: ini + parte.length, total };
}

/** Casas de exibição do item (seção 8). */
const casasDoItem = (chave, cfg) => MotorAqui().REGRAS.casas[(cfg || CONFIG).itens[chave].medida];

/** Opções dos filtros do nível: gerências e supervisões que aparecem no botão. */
function filtrosDoBotao(dados, botao, gc) {
  const est = dados.estrutura;
  const nome = (ms) => ms.map((m) => est.nomesGC[m] || m).join(' + ');
  const grupos = gruposDaVisaoTodas(dados);
  const doFiltro = gc ? membrosDoFiltro(dados, gc) : null;
  const rotas = est.rotas.filter((r) => dados.seg.botaoRota[r.id] === botao);
  // gerências agrupadas também nos filtros (pedido de 18/12/2026): um grupo aparece com as gerências dele que têm
  // rota no botão
  const gcs = grupos.map((g) => subgrupo(g, g.membros.filter((m) => rotas.some((r) => r.gc === m))))
    .filter((g) => g.membros.length).map((g) => ({ id: g.id, rotulo: nome(g.membros) }));
  const svs = [...new Set(rotas.filter((r) => !doFiltro || doFiltro.includes(r.gc)).map((r) => r.sv))].sort(ordenarCodigo)
    .map((s) => ({ id: s, rotulo: svRotulo(s) }));
  // aba Gerência: as linhas da tabela (em "Todas" o grupo inteiro; num botão, as gerências do segmento)
  const gcsClasse = grupos.map((g) => (botao === CONFIG.todas ? g : subgrupo(g, g.membros.filter((m) => dados.seg.classeGC[m] === botao))))
    .filter((g) => g.membros.length).map((g) => ({ id: g.id, rotulo: nome(g.membros) }));
  return { gcs, svs, gcsClasse };
}

/**
 * Meses do seletor do Detalhe: do mais recente ao mais antigo; mês sem nenhum item do botão NO NÍVEL escolhido fica
 * desabilitado (o histórico do SAC só tem gerência).
 */
function mesesDoSeletor(dados, botao, cfg, nivel) {
  cfg = cfg || CONFIG;
  return dados.meses.filter((m) => m.estado !== 'futuro').slice().reverse().map((m) => {
    const pm = dados.porMes[m.anomes] || {};
    const tem = (botao === cfg.todas ? cfg.estrategicos : cfg.botoes[botao] || []).some((k) => pm[k] && pm[k].disponivel && (!nivel || !pm[k].niveis || pm[k].niveis.includes(nivel)));
    const sufixo = m.estado === 'vigente' ? '' : m.estado === 'previa' ? ' (prévia)' : m.estado === 'oficial' ? ' (oficial)' : '';
    return { anomes: m.anomes, rotulo: m.rotulo + sufixo + (tem ? '' : ' · sem dados'), habilitado: tem };
  });
}

function fmtDataHora(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(String(s || ''));
  return m ? `${m[3]}/${m[2]}/${m[1]} ${m[4]}:${m[5]}` : TRACO;
}

/**
 * Lista "Dados e alertas" da aba Regras: só alerta de DADO (fonte faltando, base provisória, mês sem fechamento).
 */
function alertasDaTela(dados, cfg) {
  cfg = cfg || CONFIG;
  if (!dados || !dados.ok) return [`API indisponível: ${(dados && dados.erro) || 'sem resposta'}. Nenhum número é mostrado.`];
  const a = [];
  if (dados.simulado) a.push('Dados SIMULADOS (a API publicada está em modo de teste).');
  if (dados.ref.fechamento) a.push(`A API está no período de fechamento: mostra ${dados.ref.rotulo}, sem Hoje e sem Meta dia.`);
  const semFonte = Object.entries(dados.itens).filter(([, v]) => !v.pid);
  for (const [k, v] of semFonte) {
    a.push(`${cfg.itens[k].rotulo}: ${v.motivo}. O item fica sem números e as unidades em que ele conta ficam "${MotorAqui().STATUS.incompleto}" em vez de "${MotorAqui().STATUS.bateu}".`);
  }
  if (dados.seg.provisoria) a.push(`Base de segmentação provisória — ${dados.seg.fonte}`);
  if (dados.seg.semApi.length) a.push(`Rotas da base de segmentação que não estão na API: ${dados.seg.semApi.join(', ')}.`);
  if (dados.seg.semHNK.length) a.push(`Rotas Full na base sem meta de Heineken no mês, tratadas como Barracuda: ${dados.seg.semHNK.join(', ')}.`);
  if (dados.seg.invalidas.length) a.push(`Rotas da base com grupo inválido (ignoradas): ${dados.seg.invalidas.join(', ')}.`);
  if (dados.seg.foraDaBase.length) {
    a.push(`${dados.seg.foraDaBase.length} rotas da API fora da base, sem linha própria (contam no total da supervisão e da gerência): ${dados.seg.foraDaBase.join(', ')}.`);
  }
  for (const m of dados.meses) {
    if (m.estado === 'sem fechamento') a.push(`${m.rotulo}: o fechamento do mês não está na API.`);
    else if (m.estado !== 'futuro' && m.estado !== 'vigente') {
      if (m.doSAC.length) a.push(`${m.rotulo}: o fechamento da API não traz ${m.doSAC.map((k) => cfg.itens[k].rotulo).join(', ')}; esses itens vêm do histórico do SAC, só por gerência (${dados.historico}). Supervisões e rotas desse mês ficam sem dados.`);
      const falta = Object.keys(cfg.itens).filter((k) => !m.itensDisponiveis.includes(k));
      if (falta.length) a.push(`${m.rotulo}: sem dados de ${falta.map((k) => cfg.itens[k].rotulo).join(', ')} (nem no fechamento da API nem no histórico do SAC).`);
      if (m.estado === 'previa') a.push(`${m.rotulo} está em prévia: os números ainda podem mudar até o fechamento oficial.`);
    }
  }
  for (const av of dados.avisos) a.push(av);
  return a;
}

if (typeof module === 'object' && module.exports) {
  module.exports = { CONFIG, TRACO, TOTAL_BAND, localizarItens, classificar, blocoVigente, itemDoFechado, unidadesVigentes,
                     carregarApi, montarDados, itemDoHistorico, ctxDoMes, itensQueContam, tabelaDoNivel, tabelaEstrategicos, fatiar,
                     casasDoItem, filtrosDoBotao, casaBusca, gcRotulo, gruposDaVisaoTodas, mesesDoSeletor, fmtDataHora, alertasDaTela, nomeDoMes, svRotulo };
}
