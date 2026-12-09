// RS-21 Flash Cuts — suspense title cards: hard cuts between black, white and red, one short line per card slammed in
// with a typewriter or a stamp, a single strobe before the last one. For dark-file hooks and twists: "They banned it.
// People kept drinking. Someone had to supply it." (Learned from Lemo-Opuscar's text-flash-cuts style, MIT.)
// Props: lines ["They banned it.", "People kept drinking.", "Someone had to supply it."] (2-5), key (index, default last)
const L = {
  dur: 5,
  setup(A) { A.lines = (A.P.lines || ['They banned it.', 'People kept drinking.', 'Someone had to supply it.']).slice(0, 5);
    A.key = A.P.key ?? A.lines.length - 1; A.ts = []; let t = .15;
    A.lines.forEach((l, i) => { A.ts.push(t); t += i === A.key ? 1.6 : Math.max(.75, .28 + l.length * .035); }); L.dur = t + .2; },
  draw(t, A) {
    const { ctx, W, H, S, kit: K } = A; let i = A.ts.findIndex((s, j) => t >= s && (j === A.ts.length - 1 || t < A.ts[j + 1]));
    if (i < 0) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); return; }
    const u = t - A.ts[i], isK = i === A.key, pal = isK ? ['#b3121b', '#fff'] : (i % 2 ? ['#f2efe8', '#0d0d0d'] : ['#0d0d0d', '#f2efe8']);
    const strobe = isK && u < .12 && Math.floor(u * 50) % 2 === 0;
    ctx.fillStyle = strobe ? '#fff' : pal[0]; ctx.fillRect(0, 0, W, H);
    const line = A.lines[i], n = isK ? line.length : Math.min(line.length, Math.floor(u * 38) + 1);   // typewriter, the key line slams whole
    ctx.fillStyle = pal[1]; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    const fam = isK ? 'anton' : 'type', maxPx = isK ? 190 : 104;
    ctx.font = K.font(fam, maxPx * S); const lines = K.wrap(ctx, line.slice(0, n), W * .82);
    const lh = maxPx * S * 1.08, y0 = H * .5 - (lines.length - 1) * lh / 2;
    const sc = isK ? 1 + .35 * (1 - K.out3(K.seg(u, .12, .3))) : 1;
    ctx.save(); ctx.translate(W * .09, 0); ctx.scale(sc, sc);
    lines.forEach((l, j) => ctx.fillText(isK ? l.toUpperCase() : l, 0, y0 + j * lh)); ctx.restore();
    if (!isK && n < line.length && Math.floor(t * 6) % 2) { ctx.fillRect(W * .09 + ctx.measureText(lines[lines.length - 1]).width + 6 * S, y0 + (lines.length - 1) * lh - maxPx * S * .7, 10 * S, maxPx * S * .8); }
    K.grain(ctx, W, H, .05, Math.floor(t * 24));
  },
  texts(t, A) { const i = A.ts.findIndex((s, j) => t >= s && (j === A.ts.length - 1 || t < A.ts[j + 1])); return i < 0 ? [] : [A.kit.box('l' + i, A.lines[i], A.W * .08, A.H * .38, A.W * .84, A.H * .24)]; },
  cues(A) { return A.ts.map((s, i) => i === A.key ? { t: s + .12, sfx: 'hit', gain: .9 } : { t: s, sfx: 'type', gain: .5 }); },
};
export default L;
