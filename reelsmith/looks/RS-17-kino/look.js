// RS-17 Kino — a constructivist timeline poster: huge slanted years slam in one by one on red and black diagonals, each
// with a short line, on newsprint. For history beats: "1920 ban, 1929 crash, 1933 repeal". (Learned from Lemo-Opuscar's
// kino-montage style, MIT; drawing code is ours.)
// Props: title, events [["1920", "Alcohol banned"], ["1929", "The crash"], ["1933", "Ban ends"]] (2-4), key (index)
const L = {
  dur: 6,
  setup(A) {
    A.ev = (A.P.events || [['1920', 'Alcohol banned'], ['1929', 'The crash'], ['1933', 'Ban ends']]).slice(0, 4);
    A.tEv = A.ev.map((_, i) => .55 + i * 1.15); L.dur = A.tEv[A.tEv.length - 1] + 1.8;
  },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, port = H > W, n = A.ev.length, key = P.key ?? n - 1;
    ctx.fillStyle = '#efe6d2'; ctx.fillRect(0, 0, W, H);
    K.grain(ctx, W, H, .05, 3);
    // diagonals sweep in
    const d = K.out3(K.seg(t, 0, .5));
    ctx.save(); ctx.translate(W * .5, H * .5); ctx.rotate(-.42);
    ctx.fillStyle = '#c8261e'; ctx.fillRect(-W * 1.2 + (1 - d) * -W, -H * .06, W * 2.4, H * .11);
    ctx.fillStyle = '#16120f'; ctx.fillRect(-W * 1.2 + (1 - d) * W, H * .1, W * 2.4, H * .03); ctx.restore();
    if (P.title) { ctx.fillStyle = '#16120f'; ctx.font = K.font('bebas', 110 * S); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
      ctx.globalAlpha = K.seg(t, .2, .5); ctx.fillText(String(P.title).toUpperCase(), W * .07, H * .1); ctx.globalAlpha = 1; }
    A.ev.forEach(([yr, txt], i) => {
      const u = t - A.tEv[i]; if (u < 0) return;
      const sc = 1 + .5 * (1 - K.out3(K.seg(u, 0, .18))), x = port ? W * .08 : W * (.06 + i * .9 / n), y = port ? H * (.2 + i * .7 / n) : H * .55;
      const isK = i === key;
      ctx.save(); ctx.translate(x, y); ctx.rotate(-.06); ctx.scale(sc, sc);
      const px = (port ? (isK ? 300 : 230) : (isK ? 260 : 200)) * S;
      ctx.font = K.font('anton', px); ctx.textBaseline = 'top'; ctx.textAlign = 'left';
      if (isK) { const tw = ctx.measureText(yr).width; ctx.fillStyle = '#16120f'; ctx.fillRect(-18 * S, -6 * S, tw + 36 * S, px * 1.0); }
      ctx.fillStyle = isK ? '#efe6d2' : '#16120f'; ctx.fillText(yr, 0, 0);
      ctx.font = K.font('cond', (port ? 60 : 50) * S); ctx.fillStyle = '#16120f';
      const yy = px * 1.02; ctx.fillRect(0, yy, Math.min(W * .8, ctx.measureText(txt.toUpperCase()).width + 30 * S) * K.out3(K.seg(u, .1, .4)), 8 * S);
      ctx.globalAlpha = K.seg(u, .15, .35); ctx.fillText(txt.toUpperCase(), 0, yy + 20 * S); ctx.restore(); ctx.globalAlpha = 1;
    });
  },
  texts(t, A) { const port = A.H > A.W, n = A.ev.length;
    return A.ev.filter((_, i) => t > A.tEv[i] + .4).map(([y, s], i) => A.kit.box('ev' + i, y + ' ' + s, port ? A.W * .08 : A.W * (.06 + i * .9 / n), port ? A.H * (.2 + i * .7 / n) : A.H * .55, port ? A.W * .84 : A.W * .8 / n, A.H * .12)); },
  cues(A) { return A.tEv.map((s, i) => ({ t: s, sfx: i === (A.P.key ?? A.ev.length - 1) ? 'stomp' : 'stamp', gain: .7 })); },
};
export default L;
