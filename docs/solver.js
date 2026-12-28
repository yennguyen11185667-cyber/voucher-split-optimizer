// Browser version of src/solver.py. tests/ checks that both give the same totals.
(function (root) {
  const discount = (v, base, limit) => {
    if (base < v.min) return 0;
    const d = v.pct ? Math.floor(limit * v.value / 100) : v.value;
    return Math.min(d, limit, v.cap || Infinity);
  };
  // Price of one order, with every step kept so the page can show it like a receipt
  function price(items, vs, ship) {
    const shops = [...new Set(items.map(i => i.shop))], lines = [];
    let goods = 0, fee = 0;
    for (const s of shops) {
      const part = items.filter(i => i.shop === s).reduce((a, i) => a + i.price, 0);
      const v = vs.find(v => v.kind === "shop" && v.shop === s), d = v ? discount(v, part, part) : 0;
      if (d) lines.push([v, d]);
      goods += part - d; fee += ship[s] || 0;
    }
    const p = vs.find(v => v.kind === "platform"), f = vs.find(v => v.kind === "ship");
    const dp = p ? discount(p, goods, goods) : 0, df = f ? discount(f, goods, fee) : 0;
    if (dp) lines.push([p, dp]);
    if (df) lines.push([f, df]);
    return { cost: goods - dp + fee - df, fee, lines };
  }
  function options(items, V, ship) {
    const shops = new Set(items.map(i => i.shop)), found = new Map();
    const slots = [V.map((v, k) => v.kind === "platform" ? k : -1), V.map((v, k) => v.kind === "ship" ? k : -1)]
      .concat([...shops].map(s => V.map((v, k) => v.kind === "shop" && v.shop === s ? k : -1))).map(a => [-1, ...a.filter(k => k >= 0)]);
    (function go(i, used) {
      if (i === slots.length) { found.set(used.reduce((m, k) => m | 1 << k, 0), price(items, used.map(k => V[k]), ship).cost); return; }
      for (const k of slots[i]) go(i + 1, k < 0 ? used : [...used, k]);
    })(0, []);
    const all = [...found];
    return all.filter(([m, c]) => !all.some(([o, oc]) => o !== m && (o & m) === o && oc <= c));
  }
  function solve(items, V, ship) {
    const n = items.length, full = (1 << n) - 1, U = 1 << V.length;
    const pick = s => items.filter((_, i) => s >> i & 1), opt = [null];
    for (let s = 1; s <= full; s++) opt.push(options(pick(s), V, ship));
    const size = (full + 1) * U, cost = new Float64Array(size).fill(Infinity), from = new Int32Array(size), via = new Int32Array(size), vm = new Int32Array(size);
    cost[0] = 0;
    const EPS = 1e-4;                       // equal price: prefer fewer orders
    for (let done = 0; done < full; done++) {
      const rest = full ^ done, first = rest & -rest, others = rest ^ first;
      const live = []; for (let u = 0; u < U; u++) if (cost[done * U + u] < Infinity) live.push(u);
      for (let sub = others; ; sub = (sub - 1) & others) {
        const o = sub | first, to = (done | o) * U;
        for (const [m, c] of opt[o]) for (const u of live) {
          if (u & m) continue;
          const v = cost[done * U + u] + c + EPS, t = to + (u | m);
          if (v < cost[t]) { cost[t] = v; from[t] = done * U + u; via[t] = o; vm[t] = m; }
        }
        if (!sub) break;
      }
    }
    let t = full * U, end = t;
    for (let u = 0; u < U; u++) if (cost[end + u] < cost[t]) t = end + u;
    const orders = [];
    while (t) { const its = pick(via[t]); orders.unshift({ items: its, ...price(its, V.filter((_, k) => vm[t] >> k & 1), ship) }); t = from[t]; }
    return { total: orders.reduce((a, o) => a + o.cost, 0), orders, single: Math.min(...opt[full].map(x => x[1])) };
  }
  // "Buy a little more": would a filler item that just reaches a minimum spend lower the TOTAL?
  function topUp(items, V, ship, now) {
    const shops = [...new Set(items.map(i => i.shop))], tried = new Set();
    let best = null;
    for (const v of V) for (const s of v.kind === "shop" ? [v.shop] : shops) {
      if (!shops.includes(s)) continue;
      const base = items.filter(i => v.kind !== "shop" || i.shop === s).reduce((a, i) => a + i.price, 0);
      const gap = Math.ceil((v.min - base) / 1000) * 1000, key = gap + s;
      if (gap <= 0 || gap >= (v.pct ? v.cap || Infinity : v.value) || tried.has(key)) continue;
      tried.add(key);
      const r = solve([...items, { name: "món thêm", price: gap, shop: s }], V, ship);
      if (r.total < now && (!best || r.total < best.total)) best = { gap, shop: s, voucher: v, total: r.total };
    }
    return best;
  }
  const api = { solve, price, topUp };
  if (typeof module !== "undefined") module.exports = api; else root.Solver = api;
})(this);
