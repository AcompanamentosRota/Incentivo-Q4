const test = require('node:test');
const assert = require('node:assert/strict');
const M = require('../src/motor.js');

const ctx = { fechado: false, diasRestantes: 10 };
const vol = (meta, real, online, metaDia) => M.calcItem({ meta, real, online, metaDia }, 'volume', ctx);
const cob = (meta, real, online) => M.calcItem({ meta, real, online, metaDia: null }, 'cobertura', ctx);

test('REGRAS: mínimo de 100% e casas da tela', () => {
  assert.equal(M.REGRAS.minimoPct, 100);
  assert.deepEqual({ ...M.REGRAS.casas }, { volume: 1, cobertura: 0, pct: 0 });
});

test('calcItem: % e Dif com Real + Hoje', () => {
  const x = vol(200, 150, 30, 5);
  assert.equal(x.pct, 90);
  assert.equal(x.dif, -20);
  assert.equal(x.bateu, false);
  assert.equal(x.temMeta, true);
});

test('calcItem: 100% exato bate; 99,99999% não bate (valor bruto)', () => {
  assert.equal(cob(100, 90, 10).bateu, true);
  assert.equal(vol(100000, 99999.99, 0, 1).bateu, false);
});

test('calcItem: Hoje nulo conta 0', () => {
  const x = cob(10, 5, null);
  assert.equal(x.pct, 50);
  assert.equal(x.hoje, null);
});

test('calcItem: meta nula, zero ou negativa = item sem meta (não conta)', () => {
  for (const meta of [null, 0, -3]) {
    const x = cob(meta, 4, 1);
    assert.equal(x.temMeta, false);
    assert.equal(x.pct, null);
    assert.equal(x.dif, null);
    assert.equal(x.bateu, null);
  }
});

test('calcItem: sem fonte (null) = indisponível, nunca zero', () => {
  const x = M.calcItem(null, 'cobertura', ctx);
  assert.equal(x.disponivel, false);
  assert.equal(x.pct, null);
});

test('calcItem: mês fechado não tem Hoje nem Meta dia; % = Real ÷ Meta', () => {
  const x = M.calcItem({ meta: 100, real: 80, online: 30, metaDia: 4 }, 'volume', { fechado: true, diasRestantes: 3 });
  assert.equal(x.hoje, null);
  assert.equal(x.metaDia, null);
  assert.equal(x.pct, 80);
});

test('metaDiaCobertura: (Meta − Real) ÷ dias, para cima; meta batida 0; último dia = diferença total', () => {
  assert.equal(M.metaDiaCobertura(100, 50, 10), 5);
  assert.equal(M.metaDiaCobertura(100, 51, 10), 5);
  assert.equal(M.metaDiaCobertura(100, 49, 10), 6);
  assert.equal(M.metaDiaCobertura(100, 100, 10), 0);
  assert.equal(M.metaDiaCobertura(100, 120, 10), 0);
  assert.equal(M.metaDiaCobertura(100, 93, 0), 7);
  assert.equal(M.metaDiaCobertura(100, 50, null), null);
});

test('calcItem: meta dia de cobertura desconta só o Real (não o Hoje)', () => {
  assert.equal(cob(100, 50, 40).metaDia, 5);
});

test('metaDiaVolume: vem da API; negativo ou meta batida mostram 0', () => {
  assert.equal(M.metaDiaVolume(12.3, 50, 100), 12.3);
  assert.equal(M.metaDiaVolume(-4, 50, 100), 0);
  assert.equal(M.metaDiaVolume(3, 100, 100), 0);
  assert.equal(M.metaDiaVolume(null, 50, 100), null);
});

test('statusUnidade: todos os itens com meta em 100% = Bateu!', () => {
  const s = M.statusUnidade([cob(10, 10, 0), vol(5, 6, 0, 0), cob(null, 3, 0)]);
  assert.equal(s.estado, 'bateu');
  assert.equal(s.texto, M.STATUS.bateu);
});

test('statusUnidade: um item abaixo de 100% = não bateu, mesmo com item sem fonte', () => {
  assert.equal(M.statusUnidade([cob(10, 9, 0), cob(10, 10, 0)]).estado, 'nao');
  assert.equal(M.statusUnidade([cob(10, 9, 0), M.calcItem(null, 'cobertura', ctx)]).estado, 'nao');
});

test('statusUnidade: item sem fonte impede o Bateu! (Incompleto)', () => {
  const s = M.statusUnidade([cob(10, 10, 0), M.calcItem(null, 'cobertura', ctx)]);
  assert.equal(s.estado, 'incompleto');
  assert.equal(s.texto, M.STATUS.incompleto);
});

test('statusUnidade: nenhum item com meta = sem status', () => {
  assert.equal(M.statusUnidade([cob(null, 3, 0), cob(0, 0, 0)]).estado, 'semStatus');
  assert.equal(M.statusUnidade([]).estado, 'semStatus');
});

test('somar: soma as medidas (meta só dos números) e limpa o ruído do ponto flutuante', () => {
  const s = M.somar([{ meta: 0.1, real: 0.2, online: null, metaDia: 1 }, { meta: 0.2, real: 0.1, online: 2, metaDia: null }]);
  assert.deepEqual(s, { meta: 0.3, real: 0.3, online: 2, metaDia: 1 });
  assert.equal(M.somar([{ meta: null, real: 1, online: 0, metaDia: null }]).meta, null);
});

test('somar: bloco sem fonte derruba a soma (nunca meio número)', () => {
  assert.equal(M.somar([{ meta: 1, real: 1 }, null]), null);
  assert.equal(M.somar([]), null);
});

test('contarBateu: "N de M"', () => {
  assert.deepEqual(M.contarBateu([{ estado: 'bateu' }, { estado: 'nao' }, { estado: 'bateu' }]), { bateu: 2, total: 3 });
});

test('formatar: trunca, nunca arredonda', () => {
  assert.equal(M.formatar(1234.56, 1), '1.234,5');
  assert.equal(M.formatar(12.99, 0), '12');
  assert.equal(M.formatar(0.3, 1), '0,3');
  assert.equal(M.formatar(null, 1), null);
});

test('formatar: negativo que trunca para zero mantém o sinal (-0,0)', () => {
  assert.equal(M.formatar(-0.04, 1), '-0,0');
  assert.equal(M.formatar(-12.39, 1), '-12,3');
});

test('formatarPct: inteiro truncado (99,96% é 99%)', () => {
  assert.equal(M.formatarPct(99.96), '99%');
  assert.equal(M.formatarPct(100), '100%');
  assert.equal(M.formatarPct(null), null);
});

test('difNegativa: vermelho enquanto não bate, mesmo em -0,0', () => {
  assert.equal(M.difNegativa(vol(100, 99.96, 0, 0)), true);
  assert.equal(M.difNegativa(vol(100, 100, 0, 0)), false);
  assert.equal(M.difNegativa(cob(null, 3, 0)), false);
});

test('corDoHoje: verde quando o Hoje chega à meta dia ou a meta dia é 0, vermelho quando não, sem cor sem meta dia', () => {
  const x = (hoje, metaDia, extra) => Object.assign({ disponivel: true, temMeta: true, hoje, metaDia }, extra);
  assert.equal(M.corDoHoje(x(5, 4)), 'verde');
  assert.equal(M.corDoHoje(x(4, 4)), 'verde');
  assert.equal(M.corDoHoje(x(3, 4)), 'vermelho');
  assert.equal(M.corDoHoje(x(null, 4)), 'vermelho');
  assert.equal(M.corDoHoje(x(2, 0)), 'verde');
  assert.equal(M.corDoHoje(x(0, 0)), 'verde');
  assert.equal(M.corDoHoje(x(null, 0)), 'verde');
  assert.equal(M.corDoHoje(x(5, null)), null);
  assert.equal(M.corDoHoje(x(5, 4, { temMeta: false })), null);
  assert.equal(M.corDoHoje(null), null);
});
