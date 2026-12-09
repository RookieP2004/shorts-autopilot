// RS-19 Pictogram — people as public-sign figures: a grid fills in, then the ones that matter turn the accent colour and
// the count lands. "1 in 5 Americans", "3 out of 10 never...". (Learned from Lemo-Opuscar's pictogram-motion style, MIT.)
// Props: total (10..100 icons), mark (how many to highlight), label ("drink coffee daily"), big ("1 in 5"), per ("1 = 1 million"),
//        color ("#e8573c"), ground ("#0f6d61")
const L = {
  dur: 5,
  setup(A) { const P = A.P; A.n = Math.max(4, Math.min(100, P.total || 20)); A.m = Math.min(A.n, P.mark ?? Math.round(A.n / 5));
    A.cols = A.n <= 12 ? 4 : A.n <= 30 ? 5 : 10; A.rows = Math.ceil(A.n / A.cols); A.tFill = [.4, 1.6]; A.tMark = 2.0; L.dur = 4.6; },
  person(ctx, x, y, s, c) {     // a public-sign figure: head, rounded body, legs
    ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y - s * .38, s * .14, 0, Math.PI * 2); ctx.fill();
    const r = s * .1; ctx.beginPath(); ctx.moveTo(x - s * .2, y + s * .1); ctx.lineTo(x - s * .2, y - s * .12); ctx.quadraticCurveTo(x - s * .2, y - s * .2, x - s * .12, y - s * .2);
    ctx.lineTo(x + s * .12, y - s * .2); ctx.quadraticCurveTo(x + s * .2, y - s * .2, x + s * .2, y - s * .12); ctx.lineTo(x + s * .2, y + s * .1); ctx.closePath(); ctx.fill();
    ctx.fillRect(x - s * .15, y + s * .08, s * .12, s * .38); ctx.fillRect(x + s * .03, y + s * .08, s * .12, s * .38); },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, port = H > W, ground = P.ground || '#0f6d61', col = P.color || '#f2b04a';
    ctx.fillStyle = ground; ctx.fillRect(0, 0, W, H);
    const gw = W * .84, cell = Math.min(gw / A.cols, H * (port ? .42 : .55) / A.rows), x0 = (W - cell * A.cols) / 2, y0 = H * (port ? .3 : .25);
    for (let i = 0; i < A.n; i++) {
      const r = Math.floor(i / A.cols), c = i % A.cols, k = K.out3(K.seg(t, A.tFill[0] + (A.tFill[1] - A.tFill[0]) * i / A.n, A.tFill[0] + (A.tFill[1] - A.tFill[0]) * i / A.n + .25));
      if (k <= 0) continue;
      const marked = i < A.m && t > A.tMark + i * .06, pop = marked ? 1 + .25 * Math.sin(Math.PI * K.seg(t, A.tMark + i * .06, A.tMark + i * .06 + .25)) : 1;
      ctx.save(); ctx.globalAlpha = k; L.person(ctx, x0 + cell * (c + .5), y0 + cell * (r + .55) + (1 - k) * 30 * S, cell * .9 * pop, marked ? col : 'rgba(255,255,255,.82)'); ctx.restore();
    }
    ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    const b = K.seg(t, A.tMark + .2, A.tMark + .5);
    if (b > 0 && P.big) { ctx.globalAlpha = b; ctx.fillStyle = col; ctx.font = K.font('anton', 220 * S * (1 + .2 * (1 - K.out3(b)))); ctx.fillText(P.big, W / 2, H * (port ? .22 : .2)); ctx.globalAlpha = 1; }
    if (P.label && b > 0) { ctx.globalAlpha = b; ctx.fillStyle = '#fff'; ctx.font = K.font('semi', 64 * S);
      K.wrap(ctx, P.label, W * .84).forEach((l, i) => ctx.fillText(l, W / 2, y0 + cell * A.rows + 110 * S + i * 76 * S)); ctx.globalAlpha = 1; }
    if (P.per) { ctx.fillStyle = 'rgba(255,255,255,.6)'; ctx.font = K.font('mono', 32 * S); ctx.fillText(P.per, W / 2, H * (port ? .84 : .95)); }
  },
  texts(t, A) { const o = []; if (A.P.big && t > A.tMark + .5) o.push(A.kit.box('big', A.P.big, A.W * .1, A.H * .12, A.W * .8, A.H * .12));
    if (A.P.label && t > A.tMark + .5) o.push(A.kit.box('label', A.P.label, A.W * .08, A.H * .74, A.W * .84, A.H * .08)); return o; },
  cues(A) { return [{ t: A.tFill[0], sfx: 'tick', gain: .4 }, { t: A.tMark, sfx: 'pop', gain: .6 }, { t: A.tMark + .3, sfx: 'hit', gain: .7 }]; },
};
export default L;
