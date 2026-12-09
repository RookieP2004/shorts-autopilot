// RS-16 Transit — a chain drawn as a subway map: thick coloured lines with 45-degree bends, white station rings, a train
// dot riding the line and each station's name lighting up as it passes. For supply chains, how a thing spread, a journey,
// "from A to your plate". Never a real country outline: the map is abstract. (Technique learned from Lemo-Opuscar's
// transit-map style, MIT; drawing code is ours.)
// Props: title, stops ["Farm", "Port", "Factory", "Store", "You"] (3-7), line ("#e0322b"), key (index that gets a halo),
//        branch {"from": 1, "stops": ["Black market"], "color": "#1f8a4c"} (optional)
const L = {
  dur: 6,
  setup(A) {
    const { P, W, H } = A, port = H > W;
    A.stops = (P.stops || ['Farm', 'Port', 'Factory', 'Store', 'You']).slice(0, 7);
    const n = A.stops.length;
    // a zig-zag route with 45-degree bends, laid out for the frame
    A.pts = A.stops.map((_, i) => {
      const k = i / Math.max(1, n - 1);
      return port ? [W * (i % 2 ? .66 : .3), H * (.22 + .58 * k)] : [W * (.1 + .8 * k), H * (i % 2 ? .62 : .4)];
    });
    A.path = [];                                  // route with 45-degree elbows between stations
    A.pts.forEach((p, i) => { if (!i) { A.path.push(p); return; } const q = A.pts[i - 1];
      const dx = p[0] - q[0], dy = p[1] - q[1], d = Math.min(Math.abs(dx), Math.abs(dy));
      const mid = port ? [q[0] + Math.sign(dx) * d, q[1] + Math.sign(dy) * d] : [q[0] + Math.sign(dx) * d, q[1] + Math.sign(dy) * d];
      A.path.push(mid, p); });
    A.len = [0]; for (let i = 1; i < A.path.length; i++) A.len.push(A.len[i - 1] + Math.hypot(A.path[i][0] - A.path[i - 1][0], A.path[i][1] - A.path[i - 1][1]));
    A.tDraw = [.5, .5 + .9 * n * .28]; A.tRide = [A.tDraw[1] + .1, A.tDraw[1] + .1 + n * .45];
    A.stopT = A.pts.map((p, i) => A.tRide[0] + (A.tRide[1] - A.tRide[0]) * (A.len[i * 2] / A.len[A.len.length - 1]));
    L.dur = A.tRide[1] + 1.4 + (P.branch ? 1 : 0);
  },
  at(A, d) { const P = A.path, Ls = A.len; for (let i = 1; i < P.length; i++) if (d <= Ls[i]) {
      const k = (d - Ls[i - 1]) / Math.max(1e-6, Ls[i] - Ls[i - 1]); return [P[i - 1][0] + (P[i][0] - P[i - 1][0]) * k, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k]; }
    return P[P.length - 1]; },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, col = P.line || '#e0322b', tot = A.len[A.len.length - 1];
    ctx.fillStyle = '#f4f1ea'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(30,40,60,.06)'; ctx.lineWidth = 2 * S;                  // faint map grid
    for (let x = 0; x < W; x += 90 * S) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = 0; y < H; y += 90 * S) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    if (P.title) { const a = K.out3(K.seg(t, .1, .5)); ctx.globalAlpha = a; ctx.fillStyle = '#1b2330';
      ctx.font = K.font('cond', 92 * S); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
      ctx.fillText(String(P.title).toUpperCase(), W * .08, H * (H > W ? .12 : .16)); ctx.fillStyle = col; ctx.fillRect(W * .08, H * (H > W ? .135 : .19), 160 * S, 14 * S); ctx.globalAlpha = 1; }
    const drawn = tot * K.inOut(K.seg(t, A.tDraw[0], A.tDraw[1]));
    // the line (casing + colour), drawn progressively
    const stroke = (w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath();
      ctx.moveTo(...A.path[0]); for (let i = 1; i < A.path.length; i++) { if (A.len[i] > drawn) { ctx.lineTo(...L.at(A, drawn)); break; } ctx.lineTo(...A.path[i]); } ctx.stroke(); };
    stroke(46 * S, '#ffffff'); stroke(30 * S, col);
    if (P.branch) {                                                               // a side branch peeling off
      const b = P.branch, p0 = A.pts[b.from ?? 1], kb = K.inOut(K.seg(t, A.tRide[1] + .2, A.tRide[1] + 1)), bx = p0[0] + (H > W ? -1 : 1) * W * .22, by = p0[1] + H * .08;
      ctx.strokeStyle = b.color || '#1f8a4c'; ctx.lineWidth = 26 * S; ctx.beginPath(); ctx.moveTo(...p0); ctx.lineTo(p0[0] + (bx - p0[0]) * kb, p0[1] + (by - p0[1]) * kb); ctx.stroke();
      if (kb > .95) { ctx.fillStyle = '#fff'; ctx.strokeStyle = '#1b2330'; ctx.lineWidth = 8 * S; ctx.beginPath(); ctx.arc(bx, by, 22 * S, 0, K.TAU); ctx.fill(); ctx.stroke();
        ctx.fillStyle = b.color || '#1f8a4c'; ctx.font = K.font('semi', 46 * S); ctx.textAlign = 'center'; ctx.fillText((b.stops || ['Branch'])[0], bx, by + 80 * S); }
    }
    // stations
    A.pts.forEach((p, i) => {
      const lit = K.seg(t, A.stopT[i] - .05, A.stopT[i] + .15), show = A.len[i * 2] <= drawn + 1;
      if (!show) return;
      const r = (i === (P.key ?? A.pts.length - 1) ? 30 : 24) * S * (1 + .25 * Math.sin(Math.PI * lit) );
      if (i === (P.key ?? A.pts.length - 1) && t > A.stopT[i]) { ctx.fillStyle = col + '33'; ctx.beginPath(); ctx.arc(p[0], p[1], r * (2.2 + .3 * Math.sin(t * 4)), 0, K.TAU); ctx.fill(); }
      ctx.fillStyle = '#fff'; ctx.strokeStyle = '#1b2330'; ctx.lineWidth = 9 * S; ctx.beginPath(); ctx.arc(p[0], p[1], r, 0, K.TAU); ctx.fill(); ctx.stroke();
      const right = H > W ? p[0] > W / 2 : true;                                   // labels always point away from the line
      ctx.font = K.font('semi', 52 * S); ctx.textBaseline = 'middle'; ctx.textAlign = H > W ? (right ? 'left' : 'right') : 'center';
      const lx = H > W ? p[0] + (right ? 58 : -58) * S : p[0], ly = H > W ? p[1] : p[1] + (i % 2 ? 80 : -80) * S;
      ctx.fillStyle = lit > .5 ? '#1b2330' : '#8a8f98'; ctx.fillText(A.stops[i], lx, ly);
    });
    // the train
    if (t > A.tRide[0]) { const d = tot * K.inOut(K.seg(t, A.tRide[0], A.tRide[1])), q = L.at(A, d);
      ctx.fillStyle = '#1b2330'; ctx.beginPath(); ctx.arc(q[0], q[1], 17 * S, 0, K.TAU); ctx.fill(); ctx.fillStyle = '#ffd34d'; ctx.beginPath(); ctx.arc(q[0], q[1], 8 * S, 0, K.TAU); ctx.fill(); }
  },
  texts(t, A) { return A.pts.filter((_, i) => t > A.stopT[i] + .3).map((p, i) => A.kit.box('stop' + i, A.stops[i], p[0] - A.W * .3, p[1] - 40 * A.S, A.W * .6, 80 * A.S, true)); },
  cues(A) { return [{ t: A.tDraw[0], sfx: 'marker', gain: .5 }, ...A.stopT.map((s, i) => ({ t: s, sfx: i === A.stopT.length - 1 ? 'ding' : 'tick', gain: .55 }))]; },
};
export default L;
