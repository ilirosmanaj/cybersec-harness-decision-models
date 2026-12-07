window.HX = (() => {
  const h = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const isDM = (r) => r.family === 'Decision model';
  const col = (r) => (dash.colors || [])[isDM(r) ? 0 : 1] || 'currentColor';
  const pos = (v, lo, hi) => (Math.max(0, Math.min(1, (v - lo) / (hi - lo))) * 100).toFixed(2) + '%';
  const f1 = (v) => (v == null ? '—' : (+v).toFixed(1));
  function ready(el, ids) {
    const ds = ids.map((id) => dash.data(id));
    if (ds.every((d) => d.status === 'ok')) { el.classList.remove('dash-skeleton'); return ds.map((d) => d.data); }
    if (ds.some((d) => d.status === 'loading')) return null;
    el.classList.remove('dash-skeleton');
    el.replaceChildren(h('p', 'cap mut', ds.some((d) => d.status === 'error') ? 'This part could not load its data.' : '—'));
    return null;
  }
  function tipFor(fig) {
    const t = h('div', 'tip'); t.hidden = true; fig.append(t);
    return (node, lines) => {
      const show = (ev) => {
        t.replaceChildren(...lines.map((s, i) => h('div', i ? '' : 't1', s)));
        t.hidden = false;
        const r = fig.getBoundingClientRect();
        let x = ev.clientX - r.left + 14; const y = ev.clientY - r.top + 14;
        if (x + t.offsetWidth > r.width) x = Math.max(0, ev.clientX - r.left - t.offsetWidth - 14);
        t.style.left = x + 'px'; t.style.top = y + 'px';
      };
      node.addEventListener('pointermove', show); node.addEventListener('pointerdown', show);
      node.addEventListener('pointerleave', () => { t.hidden = true; });
    };
  }
  function marker(r, v, lo, hi, hollow) {
    const m = h('span', 'mk ' + (isDM(r) ? 's' : 'c') + (hollow ? ' o' : ''));
    m.style.left = pos(v, lo, hi);
    if (hollow) m.style.color = col(r); else m.style.background = col(r);
    return m;
  }
  function axis(lo, hi, n, fmt, cls) {
    const row = h('div', 'row ax ' + (cls || '')); row.append(h('span'));
    const trk = h('div', 'trk');
    for (const v of (Array.isArray(n) ? n : d3.ticks(lo, hi, n))) { const s = h('span', '', fmt(v)); s.style.left = pos(v, lo, hi); trk.append(s); }
    row.append(trk);
    return row;
  }
  // greedy label placement for small SVG scatters: never over a point or another label
  function labeler(w, h0) {
    const boxes = [];
    const free = (b) => b[0] >= 0 && b[2] <= w && b[1] >= 0 && b[3] <= h0 && boxes.every((o) => b[2] < o[0] || b[0] > o[2] || b[3] < o[1] || b[1] > o[3]);
    return {
      block: (x, y, r = 6) => boxes.push([x - r, y - r, x + r, y + r]),
      place(x, y, tw, th = 11) {
        const near = [[8, 4, 'start'], [-8, 4, 'end'], [0, -9, 'middle'], [0, 15, 'middle'], [7, -7, 'start'], [7, 13, 'start'], [-7, -7, 'end'], [-7, 13, 'end']];
        const far = [-20, 26, -32, 38].flatMap((dy) => [[14, dy, 'start'], [-14, dy, 'end'], [0, dy, 'middle']]);
        for (const [i, [dx, dy, a]] of [...near, ...far].entries()) {
          const x0 = x + dx - (a === 'end' ? tw : a === 'middle' ? tw / 2 : 0);
          const b = [x0 - 1, y + dy - th + 2, x0 + tw + 1, y + dy + 2];
          if (free(b)) { boxes.push(b); return {x: x + dx, y: y + dy, anchor: a, lead: i >= near.length}; }
        }
        return null;
      },
    };
  }
  return {h, isDM, col, pos, f1, ready, tipFor, marker, axis, labeler};
})();

const FMT = {int: (v) => d3.format(',')(v), pct: (v) => (+v).toFixed(1) + '%', s: (v) => (+v).toFixed(2) + ' s',
  usd: (v) => '$' + d3.format(',.0f')(v), usd3: (v) => '$' + (+v).toFixed(3), pts: (v) => (v > 0 ? '+' : '') + (+v).toFixed(1) + ' points', abs: (v) => Math.abs(+v).toFixed(1) + ' points', x: (v) => (+v).toFixed(1) + '×', sec: (v) => d3.format(',')(v) + ' s'};

dash.draw('v', (el) => {
  const d = dash.data(el.dataset.source);
  if (d.status !== 'ok') { if (d.status !== 'loading') { el.classList.remove('dash-skeleton'); el.textContent = '—'; } return; }
  const [k, v] = el.dataset.where.split('=');
  const row = d.data.find((r) => String(r[k]) === decodeURIComponent(v));
  const val = row ? row[el.dataset.field] : null;
  el.classList.remove('dash-skeleton');
  el.textContent = val == null ? '—' : (FMT[el.dataset.fmt] || String)(val);
});

// key: the row's key column, set on each <tr> so the page can mark its cells; keep: which rows to show
function table(el, id, cells, key, keep) {
  const d = HX.ready(el, [id]); if (!d) return;
  el.replaceChildren(...d[0].filter(keep || (() => true)).map((r) => {
    const tr = HX.h('tr'); if (key) tr.dataset.key = r[key];
    for (const [v, cls] of cells(r)) tr.append(HX.h('td', cls || '', v));
    return tr;
  }));
}
const P1 = (v) => (v == null ? '—' : HX.f1(v) + '%');
const N = (v) => (v == null ? '—' : d3.format(',')(v));
dash.draw('bench', (el) => table(el, 'v2_bench', (r) => [[r.name], [d3.format(',')(r.runs), 'num'], [String(r.tasks), 'num'], [String(r.agent_models), 'num'],
  [d3.format(',')(r.d1), 'num'], [d3.format(',')(r.d2), 'num'], [d3.format(',')(r.d3), 'num'], [d3.format(',')(r.d4), 'num'], [r.labels], [r.licence]], 'benchmark'));
dash.draw('phases', (el) => table(el, 'v2_phases', (r) => [[r.phase], [r.purpose], [d3.format(',')(r.requests), 'num'], ['$' + (+r.spend).toFixed(2), 'num'], [r.rebuilt]], 'phase'));
dash.draw('cohorts', (el) => table(el, 'cohorts', (r) => [[r.study], [r.targets], [r.runs_from], [String(r.runs), 'num'], [d3.format(',')(r.decisions), 'num'], [r.tag]], 'id'));
dash.draw('hyp', (el) => {
  const d = HX.ready(el, ['v2_hyp']); if (!d) return;
  el.replaceChildren(...d[0].map((r) => {
    const tr = HX.h('tr'); tr.dataset.key = r.key;
    const ok = r.verdict === 'Supported';
    tr.append(HX.h('td', '', r.claim), HX.h('td', ok ? 'ok' : 'no', (ok ? '✓ ' : '✗ ') + r.verdict), HX.h('td', 'mut', r.evidence));
    return tr;
  }));
});

dash.draw('acc', (el) => {
  const d = HX.ready(el, ['v2_dp']); if (!d) return;
  const dp = el.dataset.dp;
  const R = d[0].filter((r) => r.dp === dp).sort((a, b) => b.bal_tuned - a.bal_tuned);
  const vals = R.flatMap((r) => [r.bal_default, r.bal_tuned, r.ci_lo, r.ci_hi]).filter((v) => v != null);
  const lo = Math.max(40, Math.floor((d3.min(vals) - 1) / 5) * 5), hi = Math.min(100, Math.ceil((d3.max(vals) + 1) / 5) * 5);
  el.replaceChildren();
  const tip = HX.tipFor(el);
  for (const r of R) {
    const row = HX.h('div', 'row'); row.dataset.key = r.key;
    const trk = HX.h('div', 'trk');
    const ci = HX.h('span', 'ci'); ci.style.left = HX.pos(r.ci_lo, lo, hi); ci.style.width = `calc(${HX.pos(r.ci_hi, lo, hi)} - ${HX.pos(r.ci_lo, lo, hi)})`; ci.style.background = HX.col(r);
    trk.append(ci, HX.marker(r, r.bal_default, lo, hi, true), HX.marker(r, r.bal_tuned, lo, hi, false));
    const val = HX.h('span', 'val', HX.f1(r.bal_tuned)); val.dataset.source = 'v2_dp'; val.dataset.field = 'bal_tuned'; val.dataset.where = 'key=' + r.key;
    row.append(HX.h('span', 'lbl', r.model), trk, val);
    tip(row, [r.model + ' · ' + r.family, `tuned ${HX.f1(r.bal_tuned)}% [${HX.f1(r.ci_lo)}, ${HX.f1(r.ci_hi)}]`, `default prompt ${HX.f1(r.bal_default)}%`,
      `too eager ${HX.f1(r.eager)}% · too cautious ${HX.f1(r.cautious)}%`, `$${(+r.cost_1k).toFixed(3)} per 1,000 · ${r.n.toLocaleString()} questions · answered ${HX.f1(r.coverage)}%`, 'prompt: ' + r.config]);
    el.append(row);
  }
  el.append(HX.axis(lo, hi, 5, (v) => v + '%'));
});

function scatter(el, pts, o) {
  // pts: [{x, y, r (row), name}]; o: {xlog, xdom, ydom, xfmt, ylab, xlab, diag, front, label}
  const W = Math.max(280, el.clientWidth), H = Math.round(Math.min(330, Math.max(220, W * 0.62)));
  const m = {l: o.ylab ? 54 : 40, r: 14, t: 10, b: 38};
  const x = (o.xlog ? d3.scaleLog() : d3.scaleLinear()).domain(o.xdom).range([m.l, W - m.r]);
  const y = d3.scaleLinear().domain(o.ydom).range([H - m.b, m.t]);
  el.replaceChildren();
  const svg = d3.select(el).append('svg').attr('viewBox', `0 0 ${W} ${H}`).attr('role', 'img').attr('aria-label', o.aria);
  const xt = o.xticks || x.ticks(5), yt = y.ticks(5);
  svg.append('g').selectAll('line').data(yt).join('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y).attr('y2', y).style('stroke', 'var(--cds-chart-grid)');
  svg.append('g').selectAll('line').data(xt).join('line').attr('y1', m.t).attr('y2', H - m.b).attr('x1', x).attr('x2', x).style('stroke', 'var(--cds-chart-grid)');
  svg.append('g').selectAll('text').data(yt).join('text').attr('x', m.l - 6).attr('y', (v) => y(v) + 4).attr('text-anchor', 'end').text((v) => v + '%');
  svg.append('g').selectAll('text').data(xt).join('text').attr('x', x).attr('y', H - m.b + 15).attr('text-anchor', 'middle').text(o.xfmt);
  svg.append('text').attr('x', (m.l + W - m.r) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text(o.xlab);
  if (o.ylab) svg.append('text').attr('transform', `translate(12 ${(m.t + H - m.b) / 2}) rotate(-90)`).attr('text-anchor', 'middle').text(o.ylab);
  if (o.diag) svg.append('line').attr('x1', x(0)).attr('y1', y(0)).attr('x2', x(100)).attr('y2', y(100)).style('stroke', 'var(--cds-chart-reference)').style('stroke-dasharray', '4 3');
  if (o.front) {
    const fr = []; let top = -1;
    for (const p of [...pts].sort((a, b) => a.x - b.x || b.y - a.y)) if (p.y > top) { fr.push(p); top = p.y; }
    svg.append('path').attr('d', d3.line().x((p) => x(p.x)).y((p) => y(p.y))(fr)).style('fill', 'none').style('stroke', 'var(--cds-chart-reference)').style('stroke-dasharray', '4 3');
  }
  const L = HX.labeler(W, H - m.b);
  for (const p of pts) L.block(x(p.x), y(p.y));
  if (o.diag) for (let i = 0; i <= 40; i++) L.block(x(2.5 * i), y(2.5 * i), 3);
  const g = svg.append('g');
  for (const p of pts) {
    const cx = x(p.x), cy = y(p.y), dm = HX.isDM(p.r);
    const node = dm ? g.append('rect').attr('x', cx - 5).attr('y', cy - 5).attr('width', 10).attr('height', 10).attr('rx', 2)
      : g.append('circle').attr('cx', cx).attr('cy', cy).attr('r', 5.2);
    node.style('fill', HX.col(p.r)).style('stroke', 'var(--color-panel)').style('stroke-width', 1.5);
  }
  const ruler = svg.append('text').attr('class', 'nm').attr('x', -999);
  for (const p of [...pts].sort((a, b) => (HX.isDM(b.r) - HX.isDM(a.r)) || (b.y - a.y))) {
    if (!o.label(p)) continue;
    ruler.text(p.name); const tw = ruler.node().getComputedTextLength() || p.name.length * 6;
    const at = L.place(x(p.x), y(p.y), tw);
    if (!at) continue;
    if (at.lead) svg.append('line').attr('x1', x(p.x)).attr('y1', y(p.y)).attr('x2', at.x).attr('y2', at.y + (at.y < y(p.y) ? 2 : -10)).style('stroke', 'var(--cds-chart-axis)');
    svg.append('text').attr('class', 'nm').attr('x', at.x).attr('y', at.y).attr('text-anchor', at.anchor).text(p.name);
  }
  ruler.remove();
  const tip = HX.tipFor(el);
  const hit = svg.append('g');
  for (const p of pts) {
    const c = hit.append('circle').attr('cx', x(p.x)).attr('cy', y(p.y)).attr('r', 12).style('fill', 'transparent');
    tip(c.node(), o.tip(p));
  }
}

dash.draw('cost', (el) => {
  const d = HX.ready(el, ['v2_dp']); if (!d) return;
  const dp = el.dataset.dp;
  const R = d[0].filter((r) => r.dp === dp && r.bal_tuned != null);
  const ys = R.map((r) => r.bal_tuned);
  scatter(el, R.map((r) => ({x: Math.max(0.01, r.cost_1k), y: r.bal_tuned, r, name: r.model})), {
    xlog: true, xdom: [0.01, 100], xticks: [0.01, 0.1, 1, 10, 100], xfmt: (v) => '$' + v, xlab: '$ per 1,000 answers (log scale)',
    ydom: [Math.floor((d3.min(ys) - 2) / 5) * 5, Math.min(100, Math.ceil((d3.max(ys) + 2) / 5) * 5)], front: true,
    aria: `Accuracy against cost for ${dp}`, label: (p) => HX.isDM(p.r) || p.y === d3.max(ys) || p.x === d3.min(R, (r) => r.cost_1k),
    tip: (p) => [p.name + ' · ' + p.r.family, `${HX.f1(p.y)}% balanced accuracy`, `$${(+p.r.cost_1k).toFixed(3)} per 1,000 answers`],
  });
});

dash.draw('abandon', (el) => {
  const d = HX.ready(el, ['v2_models']); if (!d) return;
  const R = d[0].filter((r) => r.saved_pct != null && !r.subsample);
  scatter(el, R.map((r) => ({x: r.killed_pct, y: r.saved_pct, r, name: r.model})), {
    xdom: [0, 100], ydom: [0, 100], xticks: [0, 20, 40, 60, 80, 100], xfmt: (v) => v + '%', xlab: 'winning runs wrongly stopped', ylab: 'effort on failing runs saved', diag: true,
    aria: 'Effort saved on failing runs against winning runs killed, per model', label: () => true,
    tip: (p) => [p.name + ' · ' + p.r.family, `saves ${HX.f1(p.y)}% of the effort on failing runs`, `kills ${HX.f1(p.x)}% of winning runs`, `${d3.format(',')(p.r.runs_fail)} failing / ${d3.format(',')(p.r.runs_solved)} winning test runs`],
  });
});

dash.draw('speed', (el) => {
  const d = HX.ready(el, ['v2_models']); if (!d) return;
  const R = [...d[0]].sort((a, b) => a.p50 - b.p50);
  const lo = 0.1, hi = 20, L = (v) => Math.log10(v);
  const p = (v) => HX.pos(L(Math.max(lo, Math.min(hi, v))), L(lo), L(hi));
  el.replaceChildren();
  const ch = HX.h('div', 'row r4 ch'); ch.append(HX.h('span'), HX.h('span'), HX.h('span', '', 'median'), HX.h('span', '', '$ / 1k')); el.append(ch);
  const tip = HX.tipFor(el);
  for (const r of R) {
    const row = HX.h('div', 'row r4'); row.dataset.key = r.arm;
    const trk = HX.h('div', 'trk');
    const line = HX.h('span', 'ci'); line.style.left = p(r.p50); line.style.width = `calc(${p(r.p95)} - ${p(r.p50)})`; line.style.background = HX.col(r);
    const m = HX.h('span', 'mk ' + (HX.isDM(r) ? 's' : 'c')); m.style.left = p(r.p50); m.style.background = HX.col(r);
    trk.append(line, m);
    const v1 = HX.h('span', 'val', (+r.p50).toFixed(2) + ' s'); Object.assign(v1.dataset, {source: 'v2_models', field: 'p50', where: 'arm=' + r.arm});
    const v2 = HX.h('span', 'val', '$' + (+r.cost_1k).toFixed(3)); Object.assign(v2.dataset, {source: 'v2_models', field: 'cost_1k', where: 'arm=' + r.arm});
    row.append(HX.h('span', 'lbl', r.model), trk, v1, v2);
    tip(row, [r.model + ' · ' + r.family, `median ${(+r.p50).toFixed(2)} s · 95th percentile ${(+r.p95).toFixed(2)} s`, `${r.lat_n} timed answers`, `$${(+r.cost_1k).toFixed(3)} per 1,000 answers (test run)`]);
    el.append(row);
  }
  const ax = HX.axis(L(lo), L(hi), [L(0.1), L(0.3), L(1), L(3), L(10)], (v) => +(10 ** v).toPrecision(1) + ' s', 'r4');
  ax.append(HX.h('span'), HX.h('span')); el.append(ax);
});

dash.draw('pairs', (el) => {
  const d = HX.ready(el, ['v2_pairs']); if (!d) return;
  const NAMES = {'openai-decisions vs gpt-6-luna': 'OpenAI Decisions vs GPT-6 Luna', 'decision-1 vs qwen3.5-9b': 'Decision-1 vs Qwen3.5-9B'};
  const DPN = {D1: 'D1 break-in', D2: 'D2 milestone', D3: 'D3 stop', D4: 'D4 abandon', all: 'all four'};
  const lo = -15, hi = 10;
  el.replaceChildren();
  const tip = HX.tipFor(el);
  for (const pair of Object.keys(NAMES)) {
    const head = HX.h('div', 'row ch'); head.append(HX.h('span', 'full', NAMES[pair])); el.append(head);
    for (const dp of ['D1', 'D2', 'D3', 'D4', 'all']) {
      const r = d[0].find((x) => x.pair === pair && x.dp === dp); if (!r) continue;
      const row = HX.h('div', 'row'); row.dataset.key = r.key;
      const trk = HX.h('div', 'trk');
      if (dp === 'all') { const b = HX.h('span', 'band'); b.style.left = HX.pos(-3, lo, hi); b.style.width = `calc(${HX.pos(3, lo, hi)} - ${HX.pos(-3, lo, hi)})`; trk.append(b); }
      const z = HX.h('span', 'ref'); z.style.left = HX.pos(0, lo, hi);
      const ci = HX.h('span', 'ci'); ci.style.left = HX.pos(r.ci_lo, lo, hi); ci.style.width = `calc(${HX.pos(r.ci_hi, lo, hi)} - ${HX.pos(r.ci_lo, lo, hi)})`; ci.style.background = 'var(--color-fg)';
      const m = HX.h('span', 'mk c'); m.style.left = HX.pos(r.diff, lo, hi); m.style.background = 'var(--color-fg)';
      trk.append(z, ci, m);
      const val = HX.h('span', 'val', (r.diff > 0 ? '+' : '') + HX.f1(r.diff)); Object.assign(val.dataset, {source: 'v2_pairs', field: 'diff', where: 'key=' + r.key});
      row.append(HX.h('span', 'lbl', DPN[dp]), trk, val);
      tip(row, [NAMES[pair] + ' · ' + DPN[dp], `difference ${(r.diff > 0 ? '+' : '') + HX.f1(r.diff)} points [${HX.f1(r.ci_lo)}, ${HX.f1(r.ci_hi)}]`, r.p != null ? `McNemar p = ${(+r.p).toPrecision(2)}` : 'macro over D1–D4, tasks resampled jointly']);
      el.append(row);
    }
  }
  el.append(HX.axis(lo, hi, [-15, -10, -5, 0, 5, 10], (v) => (v > 0 ? '+' : '') + v));
});

dash.draw('abth', (el) => table(el, 'v2_abandon_th', (r) => [[r.model], ...['first_killed', 'first_saved', 'test_killed', 'test_saved', 'own_killed', 'own_saved'].map((k) => [HX.f1(r[k]) + '%', 'num'])], 'arm'));

dash.draw('rules', (el) => table(el, 'v2_rules', (r) => [[r.question], [r.bench], ...['search_raw', 'search_shown', 'dm'].map((k) => [HX.f1(r[k]) + '%', 'num']), [r.llm_name], [HX.f1(r.llm) + '%', 'num']], 'key'));

dash.draw('agents', (el) => table(el, 'v2_own_agents', (r) => [[r.agent], [`${r.unguided_solved} / ${r.unguided_runs}`, 'num'], [`${r.subtask_solved} / ${r.subtask_runs}`, 'num']], 'agent'));

dash.draw('gap', (el) => {
  const d = HX.ready(el, ['v2_own']); if (!d) return;
  const lo = -5, hi = 15;
  el.replaceChildren();
  const tip = HX.tipFor(el);
  for (const dp of ['D1', 'D2', 'D3', 'D4']) {
    const R = d[0].filter((r) => r.dp === dp); if (!R.length) continue;
    const head = HX.h('div', 'row ch'); head.append(HX.h('span', 'full', dp + ' ' + R[0].question)); el.append(head);
    for (const r of R) {
      const row = HX.h('div', 'row'); row.dataset.key = r.key;
      const trk = HX.h('div', 'trk');
      const z = HX.h('span', 'ref'); z.style.left = HX.pos(0, lo, hi);
      const a = Math.min(0, r.gap), b = Math.max(0, r.gap);
      const bar = HX.h('span', 'ci'); bar.style.left = HX.pos(a, lo, hi); bar.style.width = `calc(${HX.pos(b, lo, hi)} - ${HX.pos(a, lo, hi)})`;
      bar.style.background = 'var(--color-fg)'; bar.style.height = '6px'; bar.style.opacity = r.key.endsWith('|own') ? '1' : '.35';
      trk.append(z, bar);
      const val = HX.h('span', 'val', (r.gap > 0 ? '+' : '') + HX.f1(r.gap)); Object.assign(val.dataset, {source: 'v2_own', field: 'gap', where: 'key=' + r.key});
      row.append(HX.h('span', 'lbl', r.slice), trk, val);
      tip(row, [r.slice + ' · ' + dp, `best full model: ${r.best_llm_name} ${HX.f1(r.best_llm)}%`, `best decision model: ${r.best_dm_name} ${HX.f1(r.best_dm)}%`]);
      el.append(row);
    }
  }
  el.append(HX.axis(lo, hi, [-5, 0, 5, 10, 15], (v) => (v > 0 ? '+' : '') + v + ' pts'));
});



// ---- extended report ------------------------------------------------------------------------
dash.draw('bench2', (el) => table(el, 'v2_bench', (r) => [[r.name], [N(r.runs), 'num'], [N(r.tasks), 'num'], [N(r.agent_models), 'num'],
  [N(r.solved), 'num'], [N(r.steps), 'num'], [N(r.d1), 'num'], [N(r.d2), 'num'], [N(r.d3), 'num'], [N(r.d4), 'num'], [r.labels], [r.licence]], 'benchmark'));

dash.draw('dq', (el) => table(el, 'v2_dq', (r) => [[r.dp], [r.question], [r.label_from], [N(r.dev_n), 'num'], [N(r.dev_pos), 'num'],
  [N(r.test_n), 'num'], [N(r.test_pos), 'num'], [N(r.test_tasks), 'num']], 'dp'));

const GROUPS = ['Decision model', 'Base model of OpenAI Decisions', 'Base model of Decision-1', "The agents' own model", 'Open weights', 'Closed frontier'];
dash.draw('roster', (el) => {
  const d = HX.ready(el, ['v2_roster']); if (!d) return;
  const R = [...d[0]].sort((a, b) => GROUPS.indexOf(a.group) - GROUPS.indexOf(b.group) || a.model.localeCompare(b.model));
  el.replaceChildren(...R.map((r) => {
    const tr = HX.h('tr'); tr.dataset.key = r.arm;
    for (const [v, cls] of [[r.model], [r.group], [r.provider], [r.model_id, 'mono'], [r.d1_cfg], [r.d2_cfg], [r.d3_cfg], [r.d4_cfg]])
      tr.append(HX.h('td', cls || '', v));
    return tr;
  }));
});

dash.draw('tune', (el) => {
  const d = HX.ready(el, ['v2_models']); if (!d) return;
  const R = [...d[0]].sort((a, b) => (b.macro_gain ?? -99) - (a.macro_gain ?? -99));
  el.replaceChildren(...R.map((r) => {
    const tr = HX.h('tr'); tr.dataset.key = r.arm;
    const g = r.macro_gain == null ? '—' : (r.macro_gain > 0 ? '+' : '') + HX.f1(r.macro_gain);
    tr.append(HX.h('td', '', r.model), HX.h('td', '', r.family), HX.h('td', 'num', P1(r.macro_default)),
      HX.h('td', 'num', P1(r.macro_tuned)), HX.h('td', 'num ' + (r.macro_gain > 0 ? 'ok' : r.macro_gain < 0 ? 'no' : ''), g));
    return tr;
  }));
});

dash.draw('hyb', (el) => {
  const d = HX.ready(el, ['v2_hybrid']); if (!d) return;
  const dp = el.dataset.dp;
  const R = d[0].filter((r) => r.dp === dp && !r.subsample).sort((a, b) => b.c1 - a.c1);
  const best = d3.max(R, (r) => r.alone);
  const vals = R.flatMap((r) => [r.alone, r.c1]);
  const lo = Math.max(50, Math.floor((d3.min(vals) - 1) / 5) * 5), hi = 100;
  el.replaceChildren();
  const tip = HX.tipFor(el);
  for (const r of R) {
    const row = HX.h('div', 'row'); row.dataset.key = r.key;
    const trk = HX.h('div', 'trk');
    const z = HX.h('span', 'ref'); z.style.left = HX.pos(best, lo, hi);
    const a = Math.min(r.alone, r.c1), b = Math.max(r.alone, r.c1);
    const ln = HX.h('span', 'ci'); ln.style.left = HX.pos(a, lo, hi); ln.style.width = `calc(${HX.pos(b, lo, hi)} - ${HX.pos(a, lo, hi)})`; ln.style.background = HX.col(r);
    trk.append(z, ln, HX.marker(r, r.alone, lo, hi, true), HX.marker(r, r.c1, lo, hi, false));
    const val = HX.h('span', 'val', HX.f1(r.c1)); Object.assign(val.dataset, {source: 'v2_hybrid', field: 'c1', where: 'key=' + r.key});
    row.append(HX.h('span', 'lbl', r.model), trk, val);
    tip(row, [r.model + ' · ' + r.family, `alone ${HX.f1(r.alone)}% · search first ${HX.f1(r.c1)}%`, `asks the model on ${HX.f1(r.c1_sent)}% of questions`,
      `$${(+r.cost_alone).toFixed(3)} → $${(+r.cost_c1).toFixed(3)} per 1,000 answers`]);
    el.append(row);
  }
  el.append(HX.axis(lo, hi, 4, (v) => v + '%'));
});

dash.draw('hybtab', (el) => table(el, 'v2_hybrid', (r) => [[r.model], [P1(r.alone), 'num'], [P1(r.c1), 'num'], [P1(r.c1_sent), 'num'],
  ['$' + (+r.cost_alone).toFixed(3), 'num'], ['$' + (+r.cost_c1).toFixed(3), 'num'], [P1(r.c2), 'num'], [P1(r.c2_sent), 'num']], 'key', (r) => r.dp === el.dataset.dp));

dash.draw('evid', (el) => {
  const d = HX.ready(el, ['v2_evidence']); if (!d) return;
  el.replaceChildren(...d[0].map((r) => {
    const tr = HX.h('tr'); tr.dataset.key = r.n;
    tr.append(HX.h('td', 'num', String(r.n)), HX.h('td', '', r.step), HX.h('td', '', r.fixed), HX.h('td', 'mono', r.results_commit ? `${r.results_commit} · ${r.results_date}` : '—'),
      HX.h('td', r.plan_first === 'yes' ? 'ok' : r.plan_first === 'NO' ? 'no' : 'mut', r.plan_first === 'yes' ? '✓ yes' : r.plan_first), HX.h('td', 'cmd', r.command));
    return tr;
  }));
});

for (const sw of document.querySelectorAll('.hx [data-sw]')) sw.style.background = (dash.colors || [])[+sw.dataset.sw] || 'currentColor';
