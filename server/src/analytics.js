// Аналитический модуль BankInvest.
//
// Здесь живут два набора показателей, которых нет в исходных таблицах:
//   * портфельная аналитика клиента — доходность, риск, коэффициент Шарпа,
//     диверсификация, структура по эмитентам и сегментам, отклонение от
//     целевых долей, сценарий «просадка рынка на -10 %»;
//   * KPI банка для руководителя — доход по месяцам, воронка предложений
//     (выставлено → исполнено / отозвано), ABC-анализ клиентов, топ бумаг,
//     средний чек, прогноз дохода на 3 месяца.
//
// Расчётная часть (annualize, volatility, sharpe, drawdown, herfindahl, abc,
// forecast) не знает о базе данных и покрыта модульными тестами: это те самые
// «расчётные функции», ошибку в которых не видно при ручной проверке экрана.
'use strict';

// ---------------------------------------------------------------- константы
const TRADING_DAYS = 252;      // рабочих дней в году
const RISK_FREE_RATE = 0.05;   // безрисковая ставка, годовых (5 %)
const DEPOSIT_RATE = 0.08;     // ставка по депозитному сертификату банка

const r2 = v => Math.round(Number(v ?? 0) * 100) / 100;
const r4 = v => Math.round(Number(v ?? 0) * 10000) / 10000;

// ---------------------------------------------------------------- статистика
/** Простая доходность ряда: (последнее − первое) / первое. */
function periodReturn(values) {
  const v = (values || []).map(Number).filter(Number.isFinite);
  if (v.length < 2 || !v[0]) return 0;
  return (v[v.length - 1] - v[0]) / v[0];
}

/** Цепочка дневных доходностей: r_t = p_t / p_{t-1} − 1. */
function dailyReturns(values) {
  const v = (values || []).map(Number);
  const out = [];
  for (let i = 1; i < v.length; i++) {
    if (v[i - 1] > 0) out.push(v[i] / v[i - 1] - 1);
  }
  return out;
}

/** Среднее арифметическое (0 для пустого ряда). */
function mean(xs) {
  const a = (xs || []).map(Number);
  if (!a.length) return 0;
  return a.reduce((s, x) => s + x, 0) / a.length;
}

/** Стандартное отклонение по выборке (n−1); 0, если значений меньше двух. */
function stdev(xs) {
  const a = (xs || []).map(Number);
  if (a.length < 2) return 0;
  const m = mean(a);
  return Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / (a.length - 1));
}

/** Годовая волатильность из дневных доходностей. */
function annualize(dailyStd, periodsPerYear = TRADING_DAYS) {
  return Number(dailyStd || 0) * Math.sqrt(periodsPerYear);
}

/** Коэффициент Шарпа: (доходность − безрисковая ставка) / риск. */
function sharpe(annualReturn, annualVol, rf = RISK_FREE_RATE) {
  const vol = Number(annualVol || 0);
  if (vol <= 0) return 0;
  return (Number(annualReturn || 0) - rf) / vol;
}

/** Максимальная просадка ряда, доля (отрицательное число или 0). */
function maxDrawdown(values) {
  const v = (values || []).map(Number);
  let peak = -Infinity, worst = 0;
  for (const p of v) {
    if (p > peak) peak = p;
    if (peak > 0) worst = Math.min(worst, p / peak - 1);
  }
  return worst;
}

/** Индекс концентрации Херфиндаля — 0 (идеальная диверсификация) … 1 (одна бумага). */
function herfindahl(weights) {
  const w = (weights || []).map(Number);
  const sum = w.reduce((s, x) => s + x, 0);
  if (sum <= 0) return 0;
  return w.reduce((s, x) => s + (x / sum) ** 2, 0);
}

/** Эффективное число позиций: 1 / HHI. */
function effectivePositions(weights) {
  const h = herfindahl(weights);
  return h > 0 ? r2(1 / h) : 0;
}

/**
 * ABC-анализ: сортирует по убыванию значения и делит на три группы.
 * A — первые 80 % накопленного итога, B — до 95 %, C — остальное.
 */
function abc(items, valueKey = 'value', labelKey = 'label') {
  const rows = (items || [])
    .map(x => ({ label: x[labelKey], value: Number(x[valueKey]) || 0 }))
    .filter(x => x.value > 0)
    .sort((a, b) => b.value - a.value);
  const total = rows.reduce((s, x) => s + x.value, 0);
  let cum = 0;
  return rows.map(x => {
    cum += x.value;
    const share = total ? x.value / total * 100 : 0;
    const acc = total ? cum / total * 100 : 0;
    const group = acc <= 80.0001 ? 'A' : acc <= 95.0001 ? 'B' : 'C';
    return { label: x.label, value: r2(x.value), share: r2(share), cumulative: r2(acc), group };
  });
}

/**
 * Линейный тренд по точкам (x — номер месяца, y — значение) и прогноз.
 * Возвращает наклон, срез и значения на `horizon` шагов вперёд (не ниже нуля).
 */
function forecast(points, horizon = 3) {
  const pts = (points || []).map((p, i) => ({ x: i, y: Number(p) || 0 }));
  const n = pts.length;
  if (n === 0) return { slope: 0, intercept: 0, next: [] };
  if (n === 1) return { slope: 0, intercept: pts[0].y, next: Array(horizon).fill(r2(pts[0].y)) };
  const mx = mean(pts.map(p => p.x));
  const my = mean(pts.map(p => p.y));
  let num = 0, den = 0;
  for (const p of pts) { num += (p.x - mx) * (p.y - my); den += (p.x - mx) ** 2; }
  const slope = den ? num / den : 0;
  const intercept = my - slope * mx;
  const next = [];
  for (let k = 1; k <= horizon; k++) next.push(r2(Math.max(0, intercept + slope * (n - 1 + k))));
  return { slope: r4(slope), intercept: r2(intercept), next };
}

/**
 * Сценарий «рынок падает на shock %»: новая стоимость портфеля.
 * Бумаги делятся на защитные (гос. облигации, депозитные сертификаты) —
 * они реагируют на shock/4 — и остальные, которые падают полностью.
 */
function stressTest(rows, shock = -10) {
  const s = Number(shock) / 100;
  let before = 0, after = 0;
  const detail = (rows || []).map(r => {
    const value = Number(r.value) || 0;
    const defensive = /gov|гос|депозит|deposit|cert/i.test(String(r.segment || '') + ' ' + String(r.kind || ''));
    const k = defensive ? 1 + s / 4 : 1 + s;
    before += value;
    after += value * k;
    return { label: r.label, defensive, before: r2(value), after: r2(value * k) };
  });
  return {
    shock: Number(shock),
    before: r2(before),
    after: r2(after),
    loss: r2(after - before),
    lossPct: before ? r2((after - before) / before * 100) : 0,
    detail,
  };
}

/**
 * Оценка «риск — доходность» по каждой бумаге портфеля:
 * годовая доходность из истории цен, риск, Шарп, вес в портфеле.
 * series — { SYMBOL: [цены по возрастанию даты] }, rows — позиции портфеля.
 */
function assetsRisk(rows, series, rf = RISK_FREE_RATE) {
  return (rows || []).map(r => {
    const prices = (series && series[r.symbol]) || [];
    const rets = dailyReturns(prices);
    const annualReturn = prices.length > 1 ? periodReturn(prices) : 0;
    const vol = annualize(stdev(rets));
    return {
      symbol: r.symbol,
      name: r.name,
      value: r2(r.value),
      weight: r2(r.weight),
      annualReturn: r2(annualReturn * 100),
      volatility: r2(vol * 100),
      sharpe: r2(sharpe(annualReturn, vol, rf)),
      maxDrawdown: r2(maxDrawdown(prices) * 100),
    };
  }).sort((a, b) => b.weight - a.weight);
}

/** Взвешенные по портфелю доходность и риск + Шарп портфеля. */
function portfolioRisk(assets, total, rf = RISK_FREE_RATE) {
  if (!assets || !assets.length) return { annualReturn: 0, volatility: 0, sharpe: 0 };
  const t = Number(total) || assets.reduce((s, a) => s + Number(a.value || 0), 0);
  const w = a => (t ? Number(a.value || 0) / t : 0);
  const ret = assets.reduce((s, a) => s + w(a) * (a.annualReturn / 100), 0);
  // риск портфеля — взвешенная сумма рисков (верхняя оценка без корреляций)
  const vol = assets.reduce((s, a) => s + w(a) * (a.volatility / 100), 0);
  return {
    annualReturn: r2(ret * 100),
    volatility: r2(vol * 100),
    sharpe: r2(sharpe(ret, vol, rf)),
  };
}

module.exports = {
  TRADING_DAYS, RISK_FREE_RATE, DEPOSIT_RATE, round2: r2,
  periodReturn, dailyReturns, mean, stdev, annualize, sharpe, maxDrawdown,
  herfindahl, effectivePositions, abc, forecast, stressTest, assetsRisk,
  portfolioRisk,
};
