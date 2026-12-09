// RS-22 Dossier — a halftone case card for a person, animal or thing: a dot-screened portrait disc (an icon, never a real
// face), a height-chart behind it, a file number, three facts typed in and a slanted verdict stamp. For "meet the man who..."
// beats and profiles. (Learned from Lemo-Opuscar's halftone-dossier style, MIT; drawing code is ours.)
// Props: name ("The Bootlegger"), file ("No. 1923-07"), icon ("person" | "cat" | "ship" | "car" | "box"), facts [["Income", "$100M a year"], ...] (<=4),
//        stamp ("WANTED"), color ("#e0322b")
const L = {
  dur: 5,
  setup(A) { A.facts = (A.P.facts || [['Business', 'Illegal liquor'], ['Income', '$100M a year'], ['Rivals', 'Too many']]).slice(0, 4);
    A.tF = A.facts.map((_, i) => 1.0 + i * .45); A.tStamp = A.tF[A.tF.length - 1] + .7; L.dur = A.tStamp + 1.3; },
  icon(ctx, kind, x, y, r) { ctx.beginPath();
    if (kind === 'cat') { ctx.arc(x, y + r * .15, r * .55, 0, 7); ctx.moveTo(x - r * .5, y - r * .1); ctx.lineTo(x - r * .35, y - r * .75); ctx.lineTo(x - r * .1, y - r * .3);
      ctx.moveTo(x + r * .5, y - r * .1); ctx.lineTo(x + r * .35, y - r * .75); ctx.lineTo(x + r * .1, y - r * .3); }
    else if (kind === 'box') { ctx.rect(x - r * .55, y - r * .45, r * 1.1, r * .9); }
    else if (kind === 'car') { ctx.rect(x - r * .75, y - r * .05, r * 1.5, r * .4); ctx.rect(x - r * .4, y - r * .4, r * .8, r * .4); ctx.arc(x - r * .4, y + r * .4, r * .18, 0, 7); ctx.arc(x + r * .4, y + r * .4, r * .18, 0, 7); }
    else if (kind === 'ship') { ctx.moveTo(x - r * .8, y); ctx.lineTo(x + r * .8, y); ctx.lineTo(x + r * .55, y + r * .35); ctx.lineTo(x - r * .55, y + r * .35); ctx.rect(x - r * .2, y - r * .5, r * .4, r * .5); }
    else { ctx.arc(x, y - r * .35, r * .3, 0, 7); ctx.moveTo(x - r * .6, y + r * .75); ctx.quadraticCurveTo(x - r * .6, y, x, y); ctx.quadraticCurveTo(x + r * .6, y, x + r * .6, y + r * .75); }
    ctx.fill(); },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, port = H > W, col = P.color || '#e0322b';
    ctx.fillStyle = '#efe6d4'; ctx.fillRect(0, 0, W, H);
    // height chart
    ctx.strokeStyle = 'rgba(26,20,16,.25)'; ctx.fillStyle = 'rgba(26,20,16,.45)'; ctx.font = K.font('mono', 28 * S); ctx.textAlign = 'left';
    for (let k = 0; k < 9; k++) { const y = H * (.16 + k * .05); ctx.lineWidth = (k % 2 ? 2 : 4) * S; ctx.beginPath(); ctx.moveTo(W * .06, y); ctx.lineTo(W * .94, y); ctx.stroke(); if (!(k % 2)) ctx.fillText(String(80 - k * 10), W * .06, y - 6 * S); }
    // halftone portrait disc
    const cx = W / 2, cy = H * (port ? .34 : .4), R = Math.min(W, H) * (port ? .3 : .26), a = K.out3(K.seg(t, .2, .7));
    const off = document.createElement('canvas'); off.width = off.height = Math.ceil(R * 2); const o = off.getContext('2d');
    o.fillStyle = '#000'; L.icon(o, P.icon || 'person', R, R * 1.05, R * .95);
    const img = o.getImageData(0, 0, off.width, off.height).data, cell = 11 * S;
    ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R * a, 0, K.TAU); ctx.clip();
    ctx.fillStyle = col + '30'; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
    for (let y = 0; y < off.height; y += cell) for (let x = 0; x < off.width; x += cell) {
      const ix = (Math.floor(y) * off.width + Math.floor(x)) * 4 + 3, v = img[ix] / 255, rr = cell * .5 * (v ? .95 : .22 + .12 * K.hash(x * 3 + y));
      ctx.fillStyle = v ? '#1a1410' : col; ctx.beginPath(); ctx.arc(cx - R + x, cy - R + y, rr, 0, K.TAU); ctx.fill(); }
    ctx.restore(); ctx.strokeStyle = '#1a1410'; ctx.lineWidth = 8 * S; ctx.beginPath(); ctx.arc(cx, cy, R * a, 0, K.TAU); ctx.stroke();
    // name plate
    const ny = cy + R + 50 * S, na = K.seg(t, .6, .9);
    ctx.globalAlpha = na; ctx.fillStyle = '#1a1410'; const nm = (P.name || 'The Bootlegger').toUpperCase(); ctx.font = K.font('anton', K.fitText(ctx, nm, 'anton', W * .8, 120 * S));
    const nw = ctx.measureText(nm).width; ctx.fillRect(cx - nw / 2 - 30 * S, ny, nw + 60 * S, 140 * S);
    ctx.fillStyle = '#efe6d4'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(nm, cx, ny + 72 * S);
    ctx.fillStyle = col; ctx.font = K.font('mono_b', 34 * S); ctx.fillText(P.file || 'FILE No. 1923-07', cx, ny - 30 * S); ctx.globalAlpha = 1;
    // facts typed in
    A.facts.forEach(([k, v], i) => { const u = t - A.tF[i]; if (u < 0) return; const y = ny + 210 * S + i * 86 * S, s = `${k}: ${v}`;
      ctx.font = K.font('type', 56 * S); ctx.fillStyle = '#1a1410'; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
      ctx.fillText(s.slice(0, Math.floor(u * 40) + 1), W * .1, y); });
    // verdict stamp
    const st = K.seg(t, A.tStamp, A.tStamp + .18);
    if (st > 0) { ctx.save(); ctx.translate(W * .7, cy - R * .6); ctx.rotate(-.22); ctx.scale(1 + 1.2 * (1 - st), 1 + 1.2 * (1 - st)); ctx.globalAlpha = st * .9;
      ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 10 * S; ctx.font = K.font('anton', 110 * S); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      const sw = ctx.measureText(P.stamp || 'WANTED').width; ctx.strokeRect(-sw / 2 - 30 * S, -80 * S, sw + 60 * S, 160 * S); ctx.fillText(P.stamp || 'WANTED', 0, 6 * S); ctx.restore(); }
  },
  texts(t, A) { const o = [], port = A.H > A.W, R = Math.min(A.W, A.H) * (port ? .3 : .26), ny = A.H * (port ? .34 : .4) + R + 50 * A.S;
    if (t > .9) o.push(A.kit.box('name', A.P.name || 'The Bootlegger', A.W * .1, ny, A.W * .8, 140 * A.S));
    A.facts.forEach(([k, v], i) => { if (t > A.tF[i] + .6) o.push(A.kit.box('f' + i, `${k}: ${v}`, A.W * .1, ny + 160 * A.S + i * 86 * A.S, A.W * .8, 70 * A.S)); }); return o; },
  cues(A) { return [{ t: .2, sfx: 'paper', gain: .5 }, ...A.tF.map(s => ({ t: s, sfx: 'type', gain: .45 })), { t: A.tStamp, sfx: 'stamp', gain: .8 }]; },
};
export default L;
