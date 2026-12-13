// Модульные тесты аналитического ядра (src/analytics.js).
// Запуск: cd server && node --test test/analytics.test.js
// Ни SQL Server, ни сеть не нужны: проверяются только формулы.
'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');

const A = require('../src/analytics');
const L = require('../src/logic');
const i18n = require('../src/i18n.json');

// ---------------------------------------------------------------- доходность
test('доходность за период: (последнее − первое) / первое', () => {
  assert.equal(A.periodReturn([100, 105, 110]), 0.1);
  assert.equal(A.periodReturn([200, 150]), -0.25);
  assert.equal(A.periodReturn([100]), 0);          // одной точки мало
  assert.equal(A.periodReturn([]), 0);
  assert.equal(A.periodReturn([0, 50]), 0);        // делить на ноль нельзя
});

test('дневные доходности: r_t = p_t / p_{t−1} − 1', () => {
  const r = A.dailyReturns([100, 110, 99]);
  assert.equal(r.length, 2);
  assert.ok(Math.abs(r[0] - 0.1) < 1e-12);
  assert.ok(Math.abs(r[1] - (-0.1)) < 1e-12);
  assert.deepEqual(A.dailyReturns([100]), []);
});

test('среднее и стандартное отклонение по выборке (n−1)', () => {
  assert.equal(A.mean([1, 2, 3, 4]), 2.5);
  assert.equal(A.mean([]), 0);
  // для [2,4,4,4,5,5,7,9]: σ по выборке = 2.1381
  assert.ok(Math.abs(A.stdev([2, 4, 4, 4, 5, 5, 7, 9]) - 2.13809) < 1e-4);
  assert.equal(A.stdev([5]), 0);
});

test('годовая волатильность: дневное σ × √252', () => {
  assert.ok(Math.abs(A.annualize(0.01) - 0.158745) < 1e-5);
  assert.equal(A.annualize(0), 0);
});

test('коэффициент Шарпа: (доходность − безрисковая ставка) / риск', () => {
  // (12 % − 5 %) / 10 % = 0.7
  assert.ok(Math.abs(A.sharpe(0.12, 0.10) - 0.7) < 1e-12);
  assert.equal(A.sharpe(0.12, 0), 0);              // без риска коэффициент не определён
  assert.ok(A.sharpe(0.03, 0.10) < 0);             // доходность ниже безрисковой — минус
});

test('максимальная просадка: худшее падение от пика', () => {
  assert.ok(Math.abs(A.maxDrawdown([100, 120, 90, 110]) - (-0.25)) < 1e-12);
  assert.equal(A.maxDrawdown([100, 110, 120]), 0);  // только рост
});

// ---------------------------------------------------------------- концентрация
test('индекс Херфиндаля: 1 — одна бумага, меньше — диверсификация', () => {
  assert.equal(A.herfindahl([100]), 1);
  assert.ok(Math.abs(A.herfindahl([50, 50]) - 0.5) < 1e-12);
  assert.ok(Math.abs(A.herfindahl([25, 25, 25, 25]) - 0.25) < 1e-12);
  assert.equal(A.herfindahl([]), 0);
});

test('эффективное число позиций: 1 / HHI', () => {
  assert.equal(A.effectivePositions([25, 25, 25, 25]), 4);
  // портфель 40/30/20/10: HHI = 0.30, эффективных позиций ≈ 3.33
  assert.equal(A.effectivePositions([40, 30, 20, 10]), 3.33);
});

// ---------------------------------------------------------------- ABC
test('ABC-анализ: A до 80 %, B до 95 %, C — остальное', () => {
  const rows = A.abc([
    { label: 'one', value: 50 }, { label: 'two', value: 30 },
    { label: 'three', value: 15 }, { label: 'four', value: 5 },
  ]);
  assert.deepEqual(rows.map(r => r.label), ['one', 'two', 'three', 'four']);  // по убыванию
  assert.deepEqual(rows.map(r => r.group), ['A', 'A', 'B', 'C']);
  assert.equal(rows[0].share, 50);
  assert.equal(rows[0].cumulative, 50);
  assert.equal(rows[3].cumulative, 100);
});

test('ABC-анализ: нулевые и пустые значения не попадают в отчёт', () => {
  const rows = A.abc([{ label: 'a', value: 0 }, { label: 'b', value: -5 }]);
  assert.equal(rows.length, 0);
});

// ---------------------------------------------------------------- прогноз
test('прогноз: линейный тренд продолжает ряд', () => {
  const f = A.forecast([100, 110, 120], 2);
  assert.equal(f.slope, 10);
  assert.deepEqual(f.next, [130, 140]);            // ряд ровно растёт на 10
});

test('прогноз: не уходит в минус и переживает короткий ряд', () => {
  const f = A.forecast([100, 60, 20], 3);
  assert.deepEqual(f.next, [0, 0, 0]);             // тренд уводит ниже нуля — обрезаем
  assert.deepEqual(A.forecast([], 2).next, []);
  assert.deepEqual(A.forecast([42], 2).next, [42, 42]);
});

// ---------------------------------------------------------------- сценарий
test('стресс-тест: защитные бумаги падают вчетверо слабее', () => {
  const r = A.stressTest([
    { label: 'BYN-GB1', value: 60000, segment: 'Gov Bonds' },
    { label: 'PAG-S', value: 40000, segment: 'Акции' },
  ], -10);
  assert.equal(r.before, 100000);
  // гос. облигации: 60000 × (1 − 0.10/4) = 58500; акции: 40000 × 0.9 = 36000
  assert.equal(r.after, 94500);
  assert.equal(r.loss, -5500);
  assert.equal(r.lossPct, -5.5);
  assert.equal(r.detail[0].defensive, true);
  assert.equal(r.detail[1].defensive, false);
});

// ---------------------------------------------------------------- портфель
test('риск и доходность по бумагам: веса, доходность, Шарп, просадка', () => {
  const rows = [
    { symbol: 'AAA', name: 'Бумага А', value: 600, weight: 60 },
    { symbol: 'BBB', name: 'Бумага Б', value: 400, weight: 40 },
  ];
  const series = { AAA: [100, 101, 102, 103], BBB: [100, 99, 101, 100] };
  const a = A.assetsRisk(rows, series);
  assert.equal(a.length, 2);
  assert.equal(a[0].symbol, 'AAA');
  assert.equal(a[0].annualReturn, 3);              // 100 → 103
  assert.equal(a[1].annualReturn, 0);              // 100 → 100
  assert.ok(a[0].volatility > 0);
  assert.ok(a[0].sharpe < 0);                      // доходность ниже безрисковой ставки
  assert.equal(a[1].maxDrawdown, -1);              // пик 101 → 100: просадка 0,99 %
});

test('риск портфеля: доходность и риск взвешиваются по стоимости', () => {
  const assets = [
    { value: 500, annualReturn: 10, volatility: 8 },
    { value: 500, annualReturn: 20, volatility: 12 },
  ];
  const r = A.portfolioRisk(assets, 1000);
  assert.equal(r.annualReturn, 15);                // (10 + 20) / 2
  assert.equal(r.volatility, 10);                  // (8 + 12) / 2
  assert.deepEqual(A.portfolioRisk([], 0), { annualReturn: 0, volatility: 0, sharpe: 0 });
});

// ---------------------------------------------------------------- демо-набор
test('демо-набор аналитики согласован с seed.sql (портфель 119 540,00 BYN)', () => {
  const d = L.demoAnalytics();
  assert.equal(d.total, 119540);
  assert.equal(d.rows.length, 4);
  assert.equal(d.rows.reduce((s, r) => s + r.value, 0), 119540);
  // доли 40/30/20/10 % — как в тест-кейсе 4 курсовой работы
  assert.deepEqual(d.rows.map(r => r.targetPct), [40, 30, 20, 10]);
  assert.equal(d.assets.length, 4);
  assert.equal(d.history.length, 365);
  assert.equal(d.history[d.history.length - 1].value, 119540);
  // комиссия банка — 0,5 % от оборота
  assert.equal(d.totals.commissionRate, 0.5);
  assert.equal(d.funnel.total, d.funnel.active + d.funnel.sold + d.funnel.cancelled);
  assert.equal(d.forecast.next.length, 3);
  assert.equal(d.demo, true);
});

test('демо-набор: ABC-группы клиентов и бумаг заполнены целиком', () => {
  const d = L.demoAnalytics();
  assert.equal(d.clientsAbc.length, 8);
  assert.ok(d.clientsAbc.every(c => ['A', 'B', 'C'].includes(c.group)));
  assert.equal(d.clientsAbc[0].group, 'A');
  assert.equal(d.clientsAbc[d.clientsAbc.length - 1].group, 'C');
  assert.ok(d.topSecurities.every(s => s.name));   // у каждой бумаги есть название
});

// ---------------------------------------------------------------- переводы
test('ключи аналитики переведены на три языка', () => {
  const keys = Object.keys(i18n).filter(k => k.startsWith('an.') || k === 'm.Analytics' || k === 'm.MyAnalytics' || k === 't.Analytics' || k === 't.MyAnalytics');
  assert.ok(keys.length >= 60, 'ожидалось не меньше 60 ключей аналитики, найдено ' + keys.length);
  for (const k of keys) {
    const v = i18n[k];
    assert.ok(Array.isArray(v) && v.length === 3, `${k}: нужны ru / en / be`);
    assert.ok(v.every(x => typeof x === 'string' && x.trim()), `${k}: пустой перевод`);
  }
});

test('каждый ключ, который использует экран аналитики, есть в словаре', () => {
  const fs = require('node:fs');
  const path = require('node:path');
  const app = fs.readFileSync(path.join(__dirname, '..', 'web', 'app.js'), 'utf8');
  const start = app.indexOf('// ═══════════════════════════════════════════════ Аналитика');
  const end = app.indexOf('// ═══════════════════════════════════════════════ Отчёты');
  assert.ok(start > 0 && end > start, 'не найден блок аналитики в app.js');
  const block = app.slice(start, end);
  const used = new Set();
  for (const m of block.matchAll(/T\('([^']+)'\)/g)) used.add(m[1]);
  for (const m of block.matchAll(/T\(key\)/g)) used.add('an.f*'); // ключи из массива воронки
  const missing = [...used].filter(k => !k.includes('*') && !i18n[k]);
  assert.deepEqual(missing, [], 'нет перевода: ' + missing.join(', '));
  // ключи воронки проверяем отдельно — они лежат в массиве
  for (const k of ['an.fActive', 'an.fSold', 'an.fCancelled']) assert.ok(i18n[k], k);
});
