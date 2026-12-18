const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const A = require('../src/adapter.js');
const M = require('../src/motor.js');

// ── fixtures sintéticas (códigos e nomes fictícios) ──
const AGR = { cervejas: 'Cervejas', heineken_600: 'Heineken - 600ml', eisenbahn_600: 'Eisenbahn - 600ml',
              cervejas_600: 'Cervejas 600ml Retornavel', sol: 'Sol Premiun', eisenbahn: 'Eisenbahn', eisenbahn_est: 'Eisenbahn Est' };
const PRODUTOS = [{ id: 'sucos', agrupadores: ['Sucos'], extra: false },
  ...Object.entries(AGR).map(([id, a]) => ({ id, nome: 'Vol. ' + id, agrupadores: [a], extra: true }))];
// bloco de produto: volume [meta, real, online, meta_dia] e cobertura [meta, real, online]
const prod = (v, c) => ({ meta: v[0], realizado: v[1], online_hoje: v[2], meta_dia: v[3],
                          cobertura: { meta: c[0], realizado: c[1], online_hoje: c[2] } });
const tudo = (v, c) => Object.fromEntries(Object.keys(AGR).map((k) => [k, prod(v, c)]));
const rota = (id, gc, sv, produtos, tipo) => ({ id, tipo: tipo || 'normal', gerencia: gc, supervisao: sv, produtos });

function api(over) {
  const r = {
    X1: tudo([10, 10, 0, 0], [10, 10, 0]),                       // Full: bate tudo
    X2: tudo([10, 5, 0, 1], [10, 5, 1]),                         // Barracuda: não bate
    X3: tudo([20, 25, 1, -2], [4, 4, 0]),                        // Segmentada: bate volume
    X9: tudo([5, 1, 0, 1], [null, 7, 0]),                        // fora da base
    Y1: tudo([10, 12, 0, 0], [10, 11, 0]),                       // Barracuda, outra gerência
    Z1: tudo([8, 8, 0, 0], [2, 2, 0]),                           // Segmentada, gerência só Segmentada
  };
  Object.assign(r, over || {});
  const g = (id, nome, svs, rotas) => ({ gerencia: { id, nome }, produtos: tudo([1, 1, 0, 0], [1, 1, 0]),
    supervisoes: svs.map((s) => ({ id: s, rotas: rotas.filter((x) => x.supervisao === s).map((x) => x.id), produtos: tudo([1, 0, 0, 0], [1, 0, 0]) })), rotas });
  return {
    ok: true, erro: null, avisos: [],
    index: { atualizado_em: '2026-12-16T10:00:00', simulado: false,
             mes_referencia: { anomes: '202612', rotulo: 'Dezembro/26', fechamento: false },
             calendario: { dias_uteis_restantes: 5 }, produtos: PRODUTOS,
             fechados: [{ anomes: '202610', arquivo: 'fechado/202610.json', fechamento_final: true },
                        { anomes: '202611', arquivo: 'fechado/202611.json', fechamento_final: false }] },
    resumo: { empresa: { produtos: tudo([100, 90, 5, 1], [50, 45, 5]) } },
    gerencias: [
      g('GX', 'Gerência X', ['SV.GX.1', 'SV.GX.2'], [rota('X1', 'GX', 'SV.GX.1', r.X1), rota('X2', 'GX', 'SV.GX.1', r.X2),
        rota('X3', 'GX', 'SV.GX.2', r.X3), rota('X9', 'GX', 'SV.GX.2', r.X9, 'virtual')]),
      g('GY', 'Gerência Y', ['SV.GY.1'], [rota('Y1', 'GY', 'SV.GY.1', r.Y1)]),
      g('GZ', 'Gerência Z', ['SV.GZ.1'], [rota('Z1', 'GZ', 'SV.GZ.1', r.Z1)]),
    ],
    fechados: {
      // outubro sem itens de cerveja (como os fechados reais de 2026); novembro com cervejas
      202610: { campos: ['rota', 'gerencia', 'supervisao', 'produtos', 'cobertura'], rotas: [['X1', 'GX', 'SV.GX.1', { sucos: [1, 1] }, { sucos: [1, 1] }]],
                totais: { empresa: { sucos: [1, 1] }, gerencias: {} }, totais_cobertura: { empresa: { sucos: [1, 1] }, gerencias: {} } },
      202611: { campos: ['rota', 'gerencia', 'supervisao', 'produtos', 'cobertura'],
                rotas: [['X1', 'GX', 'SV.GX.1', { cervejas: [10, 11] }, { cervejas: [5, 6] }], ['X2', 'GX', 'SV.GX.1', { cervejas: [10, 9] }, { cervejas: [3, 1] }]],
                totais: { empresa: { cervejas: [20, 20] }, gerencias: { GX: { cervejas: [20, 20] } } },
                totais_cobertura: { empresa: { cervejas: [8, 7] }, gerencias: { GX: { cervejas: [8, 7] } } } },
    },
  };
}
const SEG = { provisoria: false, rotas: { X1: 'Full', X2: 'Barracuda', X3: 'Segmentada', Y1: 'Barracuda', Z1: 'Segmentada' } };
const dados = (over, seg, hist) => A.montarDados(api(over), seg || SEG, undefined, hist === undefined ? null : hist);

test('CONFIG: itens, botões e a rota Full com os 5 itens (decisão de 16/12)', () => {
  assert.equal(Object.keys(A.CONFIG.itens).length, 9);
  assert.deepEqual(Object.keys(A.CONFIG.botoes), ['Barrafull', 'Barracuda', 'Segmentada']);
  assert.equal(A.CONFIG.itensDaRota.Full.length, 5);
  assert.deepEqual(A.CONFIG.itensDaRota.Barracuda, A.CONFIG.botoes.Barracuda);
  assert.deepEqual(A.CONFIG.estrategicos, A.CONFIG.botoes.Barrafull);
});

test('localizarItens: acha pelo agrupador; Heineken não publicado fica sem fonte', () => {
  const it = A.localizarItens({ produtos: PRODUTOS });
  assert.equal(it.cob_cervejas.pid, 'cervejas');
  assert.equal(it.vol_cervejas.pid, 'cervejas');
  assert.equal(it.vol_sol.pid, 'sol');
  assert.equal(it.cob_heineken.pid, null);
  assert.match(it.cob_heineken.motivo, /não publicado/);
});

test('localizarItens: agrupador em dois produtos não é adivinhado', () => {
  const it = A.localizarItens({ produtos: [...PRODUTOS, { id: 'sol2', agrupadores: ['Sol Premiun'], extra: true }] });
  assert.equal(it.vol_sol.pid, null);
  assert.match(it.vol_sol.motivo, /mais de um produto/);
});

test('classificar: classe da gerência pelas rotas da base; rota fora da base sem linha', () => {
  const d = dados();
  assert.deepEqual(d.seg.classeGC, { GX: 'Barrafull', GY: 'Barracuda', GZ: 'Segmentada' });
  assert.equal(d.seg.botaoRota.X2, 'Barracuda'); // o botão é o grupo da rota, mesmo em gerência Barrafull
  assert.equal(d.seg.botaoRota.X3, 'Segmentada');
  assert.deepEqual(d.seg.foraDaBase, ['X9']);
  assert.deepEqual(d.seg.botoesSV['SV.GX.2'], ['Segmentada']);
});

test('classificar: rota da base fora da API e grupo inválido viram alerta', () => {
  const d = dados(null, { rotas: { ...SEG.rotas, Q7: 'Full', X9: 'Outro' } });
  assert.deepEqual(d.seg.semApi, ['Q7']);
  assert.deepEqual(d.seg.invalidas, ['X9']);
  const al = A.alertasDaTela(d).join('\n');
  assert.match(al, /Q7/);
  assert.match(al, /grupo inválido/);
});

test('Rota: Full sem Heineken publicado fica Incompleto; Barracuda não depende do Heineken', () => {
  const t = A.tabelaDoNivel(dados(), { nivel: 'rota', botao: 'Barrafull' });
  assert.deepEqual(t.linhas.map((l) => l.id), ['X1']);
  assert.equal(t.linhas[0].status.estado, 'incompleto');
  const x2 = A.tabelaDoNivel(dados(), { nivel: 'rota', botao: 'Barracuda' });
  assert.deepEqual(x2.linhas.map((l) => l.id), ['X2', 'Y1']);
  assert.equal(x2.linhas[0].status.estado, 'nao');
  const y = A.tabelaDoNivel(dados({ Y1: tudo([10, 12, 0, 0], [10, 11, 0]) }), { nivel: 'rota', botao: 'Barracuda' });
  assert.equal(y.linhas.find((l) => l.id === 'Y1').status.estado, 'bateu');
});

test('Rota: com o Heineken publicado, a Full bate', () => {
  const b = api();
  b.index.produtos = [...PRODUTOS, { id: 'heineken', agrupadores: ['Heineken'], extra: true }];
  for (const g of b.gerencias) for (const r of g.rotas) r.produtos.heineken = prod([1, 1, 0, 0], [3, 3, 0]);
  const d = A.montarDados(b, SEG, undefined, null);
  const t = A.tabelaDoNivel(d, { nivel: 'rota', botao: 'Barrafull' });
  assert.equal(t.linhas[0].status.estado, 'bateu');
  assert.equal(t.linhas[0].status.texto, M.STATUS.bateu);
});

test('Rota: item sem meta não conta e não mostra realizado', () => {
  const d = dados({ Y1: { ...tudo([10, 12, 0, 0], [10, 11, 0]), eisenbahn_600: prod([0, 0, 0, 0], [null, 2, 0]) } });
  const t = A.tabelaDoNivel(d, { nivel: 'rota', botao: 'Barracuda' });
  const i = t.colunas.indexOf('cob_eisenbahn_600');
  const y1 = t.linhas.find((l) => l.id === 'Y1');
  assert.equal(y1.itens[i].temMeta, false);
  assert.equal(y1.status.estado, 'bateu');
});

test('Rota: filtros de gerência e supervisão', () => {
  assert.equal(A.tabelaDoNivel(dados(), { nivel: 'rota', botao: 'Barrafull', gc: 'GY' }).linhas.length, 0);
  assert.deepEqual(A.tabelaDoNivel(dados(), { nivel: 'rota', botao: 'Segmentada', sv: 'SV.GX.2' }).linhas.map((l) => l.id), ['X3']);
});

test('Estratégicos: meta dia = falta da meta da visão ÷ dias úteis restantes do mês vigente', () => {
  const e = A.tabelaEstrategicos(dados()); // fixture: 5 dias úteis restantes
  // 58 − 52 = 6 → 6 ÷ 5 = 1,2 → 2 (cliente não se divide); 50 − 45 = 5 → 1; item sem meta: sem meta dia
  assert.deepEqual(e.total.itens.map((i) => i.metaDia), [2, null, 1, 1, 1]);
});

test('Gerência e Estratégicos: rótulo é o código resumido da GC', () => {
  assert.deepEqual(A.tabelaDoNivel(dados(), { nivel: 'gc', botao: 'Segmentada' }).linhas.map((l) => l.rotulo), ['GC.GZ']);
  assert.equal(A.gcRotulo('G1'), 'GC.G1');
});

test('Gerência "Todas": todas as gerências, as 5 coberturas e o status pela regra do segmento de cada uma', () => {
  const d = dados();
  const t = A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Todas' });
  assert.deepEqual(t.colunas, A.CONFIG.estrategicos);
  assert.deepEqual(t.linhas.map((l) => l.id), d.estrutura.ordemGC);
  for (const l of t.linhas) {
    const b = d.seg.classeGC[l.id];
    assert.deepEqual(l.status, A.tabelaDoNivel(d, { nivel: 'gc', botao: b }).linhas.find((x) => x.id === l.id).status);
  }
  assert.deepEqual(A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Todas', gc: 'GY' }).linhas.map((l) => l.id), ['GY']);
  assert.equal(A.filtrosDoBotao(d, 'Todas').gcsClasse.length, d.estrutura.ordemGC.length);
  assert.ok(A.mesesDoSeletor(d, 'Todas', undefined, 'gc').length > 0); // não quebra a tela com "Todas"
});

test('Gerência "Todas": gerências agrupadas pelo mapa somam antes de calcular, com rótulo GC.A.B', () => {
  const d = dados();
  const cfg = Object.assign({}, A.CONFIG, { gruposGC: { YZ: ['GY', 'GZ'] } });
  const sep = A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Todas' });
  const t = A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Todas' }, cfg);
  assert.deepEqual(t.linhas.map((l) => l.rotulo), ['GC.GX', 'GC.GY.GZ']);
  const yz = t.linhas[1];
  const y = sep.linhas.find((l) => l.id === 'GY'), z = sep.linhas.find((l) => l.id === 'GZ');
  yz.itens.forEach((x, i) => {
    const metas = [y.itens[i].meta, z.itens[i].meta].filter((v) => v !== null);
    assert.equal(x.meta, metas.length ? metas.reduce((a, b) => a + b, 0) : null);
  });
  assert.deepEqual(A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Todas', gc: 'YZ' }, cfg).linhas.map((l) => l.id), ['YZ']);
});

test('Gerências agrupadas também nos botões, nos Estratégicos e nos filtros; Detalhe sem agrupar', () => {
  const d = dados();
  const cfg = Object.assign({}, A.CONFIG, { gruposGC: { YZ: ['GY', 'GZ'] } });
  // num botão o grupo leva só as gerências daquele segmento
  assert.deepEqual(A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Barracuda', agrupar: true }, cfg).linhas.map((l) => l.rotulo), ['GC.GY']);
  // Detalhe do mês (sem agrupar) continua com as gerências separadas
  assert.deepEqual(A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Barracuda' }, cfg).linhas.map((l) => l.rotulo), ['GC.GY']);
  // Estratégicos: o grupo soma as gerências
  const sep = A.tabelaEstrategicos(d), ag = A.tabelaEstrategicos(d, cfg);
  assert.deepEqual(ag.linhas.map((l) => l.rotulo), ['GC.GX', 'GC.GY.GZ']);
  const y = sep.linhas.find((l) => l.id === 'GY'), z = sep.linhas.find((l) => l.id === 'GZ');
  ag.linhas[1].itens.forEach((x, i) => {
    const ms = [y.itens[i].meta, z.itens[i].meta].filter((v) => v !== null);
    assert.equal(x.meta, ms.length ? ms.reduce((a, b) => a + b, 0) : null);
  });
  assert.deepEqual(ag.total.itens.map((x) => x.meta), sep.total.itens.map((x) => x.meta));
});

test('Gerência: filtro de gerência só deixa a escolhida e o total soma só ela', () => {
  const t = A.tabelaDoNivel(dados(), { nivel: 'gc', botao: 'Barracuda', gc: 'GY' });
  assert.deepEqual(t.linhas.map((l) => l.id), ['GY']);
  assert.equal(A.tabelaDoNivel(dados(), { nivel: 'gc', botao: 'Barracuda', gc: 'GZ' }).linhas.length, 0);
  assert.deepEqual(A.filtrosDoBotao(dados(), 'Segmentada').gcsClasse.map((g) => g.id), ['GZ']);
});

test('Rota: busca por parte do código, sem maiúscula nem espaço', () => {
  assert.deepEqual(A.tabelaDoNivel(dados(), { nivel: 'rota', botao: 'Segmentada', busca: ' x3 ' }).linhas.map((l) => l.id), ['X3']);
  assert.equal(A.tabelaDoNivel(dados(), { nivel: 'rota', botao: 'Segmentada', busca: 'nada' }).linhas.length, 0);
  assert.equal(A.casaBusca('R111', ''), true);
  assert.equal(A.casaBusca('R111', 'r 11'), true);
  assert.equal(A.casaBusca('R111', '12'), false);
});

test('Supervisão: números do bloco da API (inclui rota fora da base) e itens de todos os botões em que aparece', () => {
  const d = dados();
  const t = A.tabelaDoNivel(d, { nivel: 'sv', botao: 'Segmentada' });
  assert.deepEqual(t.linhas.map((l) => l.id), ['SV.GX.2', 'SV.GZ.1']);
  assert.equal(t.linhas[0].itens[0].meta, 1); // do bloco da supervisão na API, não da soma das linhas
  assert.deepEqual(A.itensQueContam(d, 'sv', 'SV.GX.1', 'Barrafull').sort(), [...A.CONFIG.botoes.Barrafull].sort());
});

test('Gerência: só as da classe do botão; Segmentada só a gerência só Segmentada', () => {
  assert.deepEqual(A.tabelaDoNivel(dados(), { nivel: 'gc', botao: 'Segmentada' }).linhas.map((l) => l.id), ['GZ']);
  assert.deepEqual(A.tabelaDoNivel(dados(), { nivel: 'gc', botao: 'Barracuda' }).linhas.map((l) => l.id), ['GY']);
});

test('Total da tabela: soma das linhas, % da soma e "N de M"', () => {
  const t = A.tabelaDoNivel(dados(), { nivel: 'rota', botao: 'Barracuda' }); // X2 + Y1
  const i = t.colunas.indexOf('cob_cervejas');
  assert.equal(t.total.itens[i].meta, 20);
  assert.equal(t.total.itens[i].real, 16);
  assert.equal(t.total.itens[i].pct, (16 + 1) / 20 * 100);
  assert.equal(t.total.texto, '1 de 2');
  // meta dia de cobertura do total é recalculada sobre a soma: (20 − 16) ÷ 5 = 0,8, para cima
  assert.equal(t.total.itens[i].metaDia, 1);
});

test('Período de fechamento da API: sem Hoje e sem Meta dia', () => {
  const b = api(); b.index.mes_referencia.fechamento = true;
  const t = A.tabelaDoNivel(A.montarDados(b, SEG, undefined, null), { nivel: 'rota', botao: 'Segmentada' });
  assert.equal(t.linhas[0].itens[0].hoje, null);
  assert.equal(t.linhas[0].itens[0].metaDia, null);
});

test('Meses: vigente, oficial, prévia; fechado sem cerveja fica sem itens', () => {
  const d = dados();
  assert.deepEqual(d.meses.map((m) => [m.anomes, m.estado]), [['202610', 'oficial'], ['202611', 'previa'], ['202612', 'vigente']]);
  assert.deepEqual(d.meses[0].itensDisponiveis, []);
  assert.deepEqual(d.meses[1].itensDisponiveis.sort(), ['cob_cervejas', 'vol_cervejas']);
});

test('Detalhe: mês fechado lido do fechado (SV somando as rotas do arquivo)', () => {
  const t = A.tabelaDoNivel(dados(), { nivel: 'sv', botao: 'Barrafull', anomes: '202611' });
  const x = t.linhas.find((l) => l.id === 'SV.GX.1').itens[0];
  assert.deepEqual([x.meta, x.real, x.hoje, x.metaDia], [8, 7, null, null]);
});

test('mesesDoSeletor: mês sem dado do botão fica desabilitado', () => {
  const ms = A.mesesDoSeletor(dados(), 'Barrafull');
  assert.deepEqual(ms.map((m) => [m.anomes, m.habilitado]), [['202612', true], ['202611', true], ['202610', false]]);
  assert.equal(A.mesesDoSeletor(dados(), 'Segmentada').find((m) => m.anomes === '202611').habilitado, true);
});

test('Estratégicos: soma os meses que têm o item; mês faltando deixa parcial e o Total Band Incompleto', () => {
  const e = A.tabelaEstrategicos(dados());
  assert.deepEqual(e.mesesFaltando, ['202610', '202611', '202612']); // novembro só traz cervejas; Heineken em nenhum
  assert.equal(e.parcial, true);
  const i = e.colunas.indexOf('cob_cervejas');
  assert.equal(e.total.itens[i].meta, 50 + 8);
  assert.equal(e.total.itens[i].real, 45 + 7);
  assert.equal(e.total.itens[i].hoje, 5);
  assert.equal(e.total.status.estado, 'incompleto');
  assert.equal(e.linhas.length, 3);
});

test('Estratégicos: Total Band abaixo de 100% num item completo já é "não bateu"', () => {
  const b = api();
  b.fechados[202610] = b.fechados[202611];
  b.resumo.empresa.produtos.cervejas.cobertura.realizado = 1;
  const e = A.tabelaEstrategicos(A.montarDados(b, SEG, undefined, null));
  assert.equal(e.total.status.estado, 'nao');
});

test('fatiar: páginas, extremos e lista vazia', () => {
  const l = Array.from({ length: 7 }, (_, i) => i);
  assert.deepEqual(A.fatiar(l, 2, 3), { linhas: [3, 4, 5], pagina: 2, paginas: 3, inicio: 4, fim: 6, total: 7 });
  assert.equal(A.fatiar(l, 9, 3).pagina, 3);
  assert.deepEqual(A.fatiar([], 1, 3), { linhas: [], pagina: 1, paginas: 1, inicio: 0, fim: 0, total: 0 });
});

test('casasDoItem: volume 1, cobertura 0', () => {
  assert.equal(A.casasDoItem('vol_sol'), 1);
  assert.equal(A.casasDoItem('cob_cervejas'), 0);
});

test('filtrosDoBotao: gerências e supervisões do botão', () => {
  const f = A.filtrosDoBotao(dados(), 'Segmentada');
  assert.deepEqual(f.gcs.map((g) => g.id), ['GX', 'GZ']);
  assert.deepEqual(f.svs.map((s) => s.rotulo), ['Sv. Gx.2', 'Sv. Gz.1']);
});

test('alertasDaTela: item não publicado, fechado sem cerveja, prévia e rotas fora da base', () => {
  const al = A.alertasDaTela(dados()).join('\n');
  assert.match(al, /COB HEINEKEN/);
  assert.match(al, /Outubro\/26: sem dados de/);
  assert.match(al, /Novembro\/26 está em prévia/);
  assert.match(al, /X9/);
  assert.doesNotMatch(al, /pendência|premissa/i);
});

test('API fora do ar: nada é calculado e o motivo aparece', async () => {
  const b = await A.carregarApi('./x/', async () => ({ status: 500 }));
  assert.equal(b.ok, false);
  const d = A.montarDados(b, SEG, undefined, null);
  assert.equal(d.ok, false);
  assert.match(A.alertasDaTela(d)[0], /API indisponível/);
});

test('carregarApi: lê index, resumo, gerências e só os fechados do trimestre', async () => {
  const b = api();
  const arquivos = { 'index.json': { ...b.index, gerencias: [{ id: 'GX', arquivo: 'gerencias/GX.json' }],
                                     fechados: [...b.index.fechados, { anomes: '202609', arquivo: 'fechado/202609.json' }] },
                     'resumo.json': b.resumo, 'gerencias/GX.json': b.gerencias[0], 'fechado/202611.json': b.fechados[202611] };
  const pedidos = [];
  const f = async (u) => { const k = u.replace('./api/v1/', ''); pedidos.push(k); return k in arquivos ? { status: 200, json: async () => arquivos[k] } : { status: 404 }; };
  const r = await A.carregarApi(undefined, f);
  assert.equal(r.ok, true);
  assert.ok(!pedidos.includes('fechado/202609.json'));
  assert.deepEqual(Object.keys(r.fechados), ['202611']);
  assert.match(r.avisos.join(), /Outubro\/26/);
});

test('base de segmentação do repositório: só grupos válidos, só códigos de rota', () => {
  const seg = require('../data/segmentacao.json');
  const grupos = new Set(Object.values(seg.rotas));
  for (const g of grupos) assert.ok(['Full', 'Barracuda', 'Segmentada'].includes(g));
  for (const id of Object.keys(seg.rotas)) assert.match(id, /^[A-Z0-9]{3}$/);
  // correções de 16/12/2026 (regras, seção 4)
  for (const r of ['A13', 'A14', 'A15', 'A16']) assert.equal(seg.rotas[r], 'Barracuda');
  // rotas fora da base em 16/12 (regras, seção 5)
  for (const r of ['331', 'C28', 'G11', 'I19', 'P11', 'T29']) assert.equal(seg.rotas[r], undefined);
  assert.equal(seg.provisoria, false);
  assert.equal(Object.keys(seg.rotas).length, 198);
});

// histórico do SAC: outubro só por gerência (fictício)
const HIST = { fonte: 'SAC (teste)', meses: { 202610: {
  cob_cervejas: { gerencias: { GX: [10, 12], GY: [5, 5] }, empresa: [20, 21] },
  cob_heineken: { gerencias: { GX: [4, 4] }, empresa: [4, 4] },
  cob_heineken_600: { gerencias: { GX: [2, 2] }, empresa: [2, 2] },
  cob_eisenbahn_600: { gerencias: { GX: [1, 1] }, empresa: [1, 1] },
  cob_cervejas_600: { gerencias: { GX: [3, 3] }, empresa: [3, 3] } } } };

test('histórico do SAC: mês fechado sem o item na API vem do SAC, só gerência e empresa', () => {
  const d = dados(null, null, HIST);
  assert.deepEqual(d.meses[0].doSAC.sort(), [...A.CONFIG.estrategicos].sort());
  const gc = A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Barrafull', anomes: '202610' });
  assert.deepEqual([gc.linhas[0].itens[0].meta, gc.linhas[0].itens[0].real], [10, 12]);
  // supervisão e rota sem fonte no mês do SAC: nunca zero, nunca "Bateu!"
  const sv = A.tabelaDoNivel(d, { nivel: 'sv', botao: 'Barrafull', anomes: '202610' });
  assert.equal(sv.linhas[0].itens[0].disponivel, false);
  assert.notEqual(sv.linhas[0].status.estado, 'bateu');
  assert.equal(A.mesesDoSeletor(d, 'Barrafull', undefined, 'gc').find((m) => m.anomes === '202610').habilitado, true);
  assert.equal(A.mesesDoSeletor(d, 'Barrafull', undefined, 'sv').find((m) => m.anomes === '202610').habilitado, false);
  assert.match(A.alertasDaTela(d).join('\n'), /histórico do SAC/);
});

test('histórico do SAC: fechado da API com o item continua valendo (o SAC não sobrepõe)', () => {
  const d = dados(null, null, { meses: { 202611: { cob_cervejas: { gerencias: { GX: [99, 99] }, empresa: [99, 99] } } } });
  const gc = A.tabelaDoNivel(d, { nivel: 'gc', botao: 'Barrafull', anomes: '202611' });
  assert.equal(gc.linhas[0].itens[0].meta, 8);
});

test('Estratégicos com o histórico: soma out (SAC) + nov (API) + dez; Heineken de dez faltando segura o status', () => {
  const e = A.tabelaEstrategicos(dados(null, null, HIST));
  const i = e.colunas.indexOf('cob_cervejas');
  assert.equal(e.total.itens[i].meta, 20 + 8 + 50);
  assert.deepEqual(e.doSAC, ['202610']);
  assert.ok(e.faltando.cob_heineken.includes('202612'));
  assert.equal(e.total.status.estado, 'incompleto');
});

test('historico_sac.json do repositório: out e nov, 16 gerências, soma das gerências = total', () => {
  const h = require('../data/historico_sac.json');
  assert.deepEqual(Object.keys(h.meses), ['202610', '202611']);
  for (const m of Object.values(h.meses)) {
    for (const k of A.CONFIG.estrategicos) {
      const it = m[k];
      assert.equal(Object.keys(it.gerencias).length, 16);
      for (const j of [0, 1]) assert.equal(Object.values(it.gerencias).reduce((a, p) => a + (p[j] || 0), 0), it.empresa[j]);
    }
  }
});

test('tela: nenhuma regra nem número de regra digitado no template', () => {
  const t = fs.readFileSync(path.join(__dirname, '../src/app.tpl.html'), 'utf8');
  const script = t.slice(t.lastIndexOf('<script>'));
  assert.doesNotMatch(script, /100%|>= ?1\b|\* ?100|\/ ?meta/i);
  assert.doesNotMatch(script, /Math\.(trunc|floor|round)\(x\./);
});

test('build: HTML gerado embute motor, adaptador e base, e está em dia com a fonte', () => {
  const raiz = path.join(__dirname, '..');
  const html = fs.readFileSync(path.join(raiz, '../frontend/todos-a-bordo.html'), 'utf8');
  assert.ok(html.includes(fs.readFileSync(path.join(raiz, 'src/motor.js'), 'utf8')));
  assert.ok(html.includes(fs.readFileSync(path.join(raiz, 'src/adapter.js'), 'utf8')));
  assert.doesNotMatch(html, /\/\*__[A-Z_]+__\*\//);
});

test('rota Full sem meta de Heineken vira Barracuda (botão, itens e alerta)', () => {
  const d = dados({ X1: { ...tudo([10, 10, 0, 0], [10, 10, 0]), heineken_600: prod([0, 0, 0, 0], [null, 0, 0]) } });
  assert.equal(d.seg.grupoRota.X1, 'Barracuda');
  assert.equal(d.seg.botaoRota.X1, 'Barracuda');
  assert.deepEqual(d.seg.semHNK, ['X1']);
  assert.equal(d.seg.classeGC.GX, 'Barracuda');
  assert.deepEqual(A.itensQueContam(d, 'rota', 'X1', 'Barracuda'), A.CONFIG.itensDaRota.Barracuda);
  assert.match(A.alertasDaTela(d).join('\n'), /sem meta de Heineken.*X1/);
});

test('Estratégicos, visão do mês atual: só o mês vigente, sem histórico', () => {
  const e = A.tabelaEstrategicos(dados(null, null, HIST), undefined, 'mes');
  const i = e.colunas.indexOf('cob_cervejas');
  assert.equal(e.visao, 'mes');
  assert.deepEqual(e.meses, ['202612']);
  assert.deepEqual(e.doSAC, []);
  assert.equal(e.total.itens[i].meta, 50);
  assert.equal(e.total.itens[i].hoje, 5);
  assert.equal(A.tabelaEstrategicos(dados(null, null, HIST)).visao, 'acumulado');
});
