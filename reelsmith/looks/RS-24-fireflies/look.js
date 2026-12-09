// RS-24 Fireflies — thousands of glowing points drift in the night, then gather into one shape (a person, a heart, a
// number), and a few stay apart. For "many becoming one", huge counts, "8 billion of us", stars, crowds, a quiet wonder
// beat. (Learned from Lemo-Opuscar's firefly-pointillism style, MIT; drawing code is ours.)
// Props: shape ("person" | "heart" | "circle" | "text"), text ("8B" when shape is text), count (600..2400), caption, color ("#ffd76a")
const L = {
  dur: 6,
  setup(A) {
    const { P, W, H } = A, n = Math.min(2400, Math.max(300, P.count || 1400));
    const c = document.createElement('canvas'); c.width = 200; c.height = 260; const g = c.getContext('2d'); g.fillStyle = '#000';
    const sh = P.shape || 'person';
    if (sh === 'heart') { g.beginPath(); g.moveTo(100, 230); g.bezierCurveTo(-60, 120, 30, -20, 100, 70); g.bezierCurveTo(170, -20, 260, 120, 100, 230); g.fill(); }
    else if (sh === 'circle') { g.beginPath(); g.arc(100, 130, 95, 0, 7); g.fill(); }
    else if (sh === 'text') { g.font = '900 150px anton'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(P.text || '8B', 100, 130, 196); }
    else { g.beginPath(); g.arc(100, 50, 36, 0, 7); g.fill(); g.beginPath(); g.moveTo(40, 255); g.quadraticCurveTo(40, 100, 100, 100); g.quadraticCurveTo(160, 100, 160, 255); g.fill(); }
    const d = g.getImageData(0, 0, 200, 260).data, inside = [];
    for (let y = 0; y < 260; y += 3) for (let x = 0; x < 200; x += 3) if (d[(y * 200 + x) * 4 + 3] > 128) inside.push([x, y]);
    const K = A.kit, sc = Math.min(W * .7 / 200, H * .45 / 260), ox = W / 2 - 100 * sc, oy = H * .45 - 130 * sc;
    A.pts = Array.from({ length: n }, (_, i) => { const p = inside[Math.floor(K.hash(i * 1.7) * inside.length)] || [100, 130], stray = K.hash(i + 5) < .06;
      return { x0: K.hash(i) * W, y0: K.hash(i + 31) * H, x1: ox + (p[0] + (K.hash(i + 9) - .5) * 3) * sc, y1: oy + (p[1] + (K.hash(i + 13) - .5) * 3) * sc, ph: K.hash(i + 77) * 6.3, stray, b: .4 + .6 * K.hash(i + 3) }; });
    A.tGather = [1.2, 3.4]; L.dur = 5.6;
  },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, col = P.color || '#ffd76a', k = K.inOut(K.seg(t, ...A.tGather));
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#050816'); g.addColorStop(1, '#0d1a2b'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#08130f'; ctx.beginPath(); ctx.moveTo(0, H * .88); ctx.quadraticCurveTo(W * .5, H * .82, W, H * .9); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();   // a dark hill
    ctx.globalCompositeOperation = 'lighter';
    A.pts.forEach(p => { const kk = p.stray ? k * .15 : k, wob = (1 - kk) * 30 * S;
      const x = p.x0 + (p.x1 - p.x0) * kk + Math.sin(t * 1.3 + p.ph) * wob, y = p.y0 + (p.y1 - p.y0) * kk + Math.cos(t * 1.1 + p.ph) * wob;
      const a = p.b * (.55 + .45 * Math.sin(t * 3 + p.ph)), r = (2.2 + 2.5 * p.b) * S;
      ctx.fillStyle = col; ctx.globalAlpha = a * .25; ctx.beginPath(); ctx.arc(x, y, r * 3, 0, K.TAU); ctx.fill();
      ctx.globalAlpha = a; ctx.beginPath(); ctx.arc(x, y, r, 0, K.TAU); ctx.fill(); });
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
    if (P.caption) { const a = K.seg(t, A.tGather[1], A.tGather[1] + .5); ctx.globalAlpha = a; ctx.fillStyle = '#f3ede0'; ctx.font = K.font('display', 80 * S); ctx.textAlign = 'center';
      K.wrap(ctx, P.caption, W * .84).forEach((l, i) => ctx.fillText(l, W / 2, H * .78 + i * 90 * S)); ctx.globalAlpha = 1; }
  },
  texts(t, A) { return A.P.caption && t > A.tGather[1] + .5 ? [A.kit.box('cap', A.P.caption, A.W * .08, A.H * .72, A.W * .84, A.H * .1)] : []; },
  cues(A) { return [{ t: A.tGather[0], sfx: 'riser', gain: .45 }, { t: A.tGather[1], sfx: 'chime', gain: .6 }]; },
};
export default L;
