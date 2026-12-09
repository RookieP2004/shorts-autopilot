// RS-18 Trend — a data story on paper: one line draws itself across a quiet chart, notes pop in where they happen, and the
// last value lands big. For "how it changed over time". (Learned from Lemo-Opuscar's data-storytelling style, MIT.)
// Props: title, points [[1900, 3], [1950, 12], ...] (x, y), unit ("%"), notes [[1929, "Crash"]], source ("BLS"), color
const L = {
  dur: 6,
  setup(A) {
    const P = A.P; A.pts = P.points || [[1920, 4], [1930, 9], [1940, 14], [1950, 11], [1960, 18], [1970, 26], [1980, 31]];
    const xs = A.pts.map(p => p[0]), ys = A.pts.map(p => p[1]);
    A.x0 = Math.min(...xs); A.x1 = Math.max(...xs); A.y0 = Math.min(0, Math.min(...ys)); A.y1 = Math.max(...ys) * 1.12;
    A.tLine = [.6, 3.4]; L.dur = 5.4;
  },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, port = H > W, col = P.color || '#d9534f';
    const bx = W * .12, bw = W * .78, by = H * (port ? .3 : .22), bh = H * (port ? .4 : .55);
    const X = x => bx + bw * (x - A.x0) / (A.x1 - A.x0), Y = y => by + bh * (1 - (y - A.y0) / (A.y1 - A.y0));
    ctx.fillStyle = '#f7f2e6'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(26,20,16,.12)'; ctx.lineWidth = 2 * S;
    for (let k = 0; k <= 4; k++) { const y = by + bh * k / 4; ctx.beginPath(); ctx.moveTo(bx, y); ctx.lineTo(bx + bw, y); ctx.stroke(); }
    ctx.fillStyle = '#1a1410'; ctx.font = K.font('serif', 38 * S); ctx.textAlign = 'center'; ctx.textBaseline = 'top';
    [A.x0, A.x1].forEach(x => ctx.fillText(String(x), X(x), by + bh + 20 * S));
    if (P.title) { ctx.textAlign = 'left'; ctx.font = K.font('display', 84 * S); ctx.globalAlpha = K.seg(t, .1, .4);
      K.wrap(ctx, P.title, W * .8).forEach((l, i) => ctx.fillText(l, bx, H * (port ? .12 : .06) + i * 92 * S)); ctx.globalAlpha = 1; }
    // the line draws itself
    const k = K.inOut(K.seg(t, ...A.tLine)), xEnd = A.x0 + (A.x1 - A.x0) * k;
    ctx.strokeStyle = col; ctx.lineWidth = 10 * S; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.beginPath();
    let last = null;
    for (let i = 0; i < A.pts.length; i++) { const [x, y] = A.pts[i];
      if (x <= xEnd) { i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)); last = [x, y]; }
      else if (i) { const [px, py] = A.pts[i - 1], f = (xEnd - px) / (x - px); const yy = py + (y - py) * f; ctx.lineTo(X(xEnd), Y(yy)); last = [xEnd, yy]; break; } }
    ctx.stroke();
    if (last) { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(X(last[0]), Y(last[1]), 16 * S, 0, K.TAU); ctx.fill(); }
    // notes where they happen
    (P.notes || []).forEach(([nx, txt], i) => { if (xEnd < nx) return; const p = A.pts.reduce((a, b) => Math.abs(b[0] - nx) < Math.abs(a[0] - nx) ? b : a);
      const a = K.out3(K.seg(xEnd, nx, nx + (A.x1 - A.x0) * .06)), x = X(nx), y = Y(p[1]);
      ctx.globalAlpha = a; ctx.strokeStyle = '#1a1410'; ctx.lineWidth = 3 * S; ctx.setLineDash([8 * S, 8 * S]);
      ctx.beginPath(); ctx.moveTo(x, y - 20 * S); ctx.lineTo(x, y - 140 * S - i * 40 * S); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = '#1a1410'; ctx.font = K.font('hand', 58 * S); ctx.textAlign = 'center'; ctx.textBaseline = 'bottom'; ctx.fillText(txt, Math.min(W * .85, Math.max(W * .15, x)), y - 150 * S - i * 40 * S); ctx.globalAlpha = 1; });
    // the last value lands big
    const v = K.seg(t, A.tLine[1], A.tLine[1] + .3);
    if (v > 0) { const lv = A.pts[A.pts.length - 1][1]; ctx.globalAlpha = v; ctx.fillStyle = col; ctx.textAlign = 'right'; ctx.textBaseline = 'alphabetic';
      ctx.font = K.font('anton', 200 * S * (1 + .2 * (1 - K.out3(v)))); ctx.fillText(K.fmtNum(lv, lv % 1 ? 1 : 0) + (P.unit || ''), bx + bw, H * (port ? .86 : .96)); ctx.globalAlpha = 1; }
    if (P.source) { ctx.fillStyle = 'rgba(26,20,16,.55)'; ctx.font = K.font('mono', 30 * S); ctx.textAlign = 'left'; ctx.fillText('Source: ' + P.source, bx, H * (port ? .9 : .97)); }
  },
  texts(t, A) { const o = []; if (A.P.title && t > .4) o.push(A.kit.box('title', A.P.title, A.W * .12, A.H * .1, A.W * .8, A.H * .1));
    if (t > A.tLine[1] + .3) o.push(A.kit.box('last', String(A.pts[A.pts.length - 1][1]), A.W * .4, A.H * .76, A.W * .5, A.H * .1)); return o; },
  cues(A) { return [{ t: A.tLine[0], sfx: 'marker', gain: .5 }, ...(A.P.notes || []).map(([nx]) => ({ t: A.tLine[0] + (A.tLine[1] - A.tLine[0]) * (nx - A.x0) / (A.x1 - A.x0), sfx: 'pop', gain: .5 })), { t: A.tLine[1], sfx: 'hit', gain: .7 }]; },
};
export default L;
