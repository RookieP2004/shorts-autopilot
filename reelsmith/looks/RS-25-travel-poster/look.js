// RS-25 Travel Poster — a silkscreen destination poster in four flat inks: a big sun, layered hills or sea or skyline,
// the place name in tall letters and a distance counter rolling up. For places, journeys, "the town where...", "how far
// is...". (Learned from Lemo-Opuscar's silkscreen-poster style, MIT; drawing code is ours.)
// Props: place ("CHICAGO"), line ("1923 · the windy city"), km ("1,145 km"), motif ("city" | "mountain" | "sea" | "desert"),
//        inks ["#10284f", "#f4a259", "#f9e0b5", "#c8261e"]
const L = {
  dur: 5,
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, [ink, sun, paper, acc] = P.inks || ['#10284f', '#f4a259', '#f9e0b5', '#c8261e'];
    const m = P.motif || 'city', rise = K.out3(K.seg(t, .1, 1.2));
    ctx.fillStyle = ink; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = sun; ctx.beginPath(); ctx.arc(W * .5, H * (.56 - .07 * rise), W * .3, 0, K.TAU); ctx.fill();          // the sun rises
    for (let k = 0; k < 6; k++) { ctx.fillStyle = ink; ctx.fillRect(0, H * (.44 + k * .028), W, 8 * S * (1 + k * .4)); }  // sun stripes
    const base = H * .62, layer = (col, f) => { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, H); f(); ctx.lineTo(W, H); ctx.closePath(); ctx.fill(); };
    const up = k => (1 - K.out3(K.seg(t, .2 + k * .15, .9 + k * .15))) * H * .2;
    if (m === 'city') { for (let k = 0; k < 2; k++) layer(k ? paper : acc, () => { let x = 0; ctx.lineTo(0, base + k * 90 * S + up(k));
        while (x < W) { const w = (60 + 90 * K.hash(x + k * 7)) * S, h = (120 + 380 * K.hash(x * 3 + k)) * S * (k ? .6 : 1); ctx.lineTo(x, base + k * 90 * S - h + up(k)); ctx.lineTo(x + w, base + k * 90 * S - h + up(k)); x += w; } ctx.lineTo(W, base + k * 90 * S + up(k)); }); }
    else if (m === 'sea') { for (let k = 0; k < 3; k++) layer([acc, paper, ink][k], () => { for (let x = 0; x <= W; x += 20 * S) ctx.lineTo(x, base + k * 70 * S + Math.sin(x / (90 * S) + t * 2 + k) * 18 * S + up(k)); }); }
    else { for (let k = 0; k < 2; k++) layer(k ? paper : acc, () => { ctx.lineTo(0, base + up(k)); ctx.lineTo(W * (.25 + k * .3), base - (m === 'desert' ? 120 : 420) * S * (1 - k * .4) + up(k)); ctx.lineTo(W * (.55 + k * .2), base - (m === 'desert' ? 60 : 200) * S + up(k)); ctx.lineTo(W * (.8 - k * .1), base - (m === 'desert' ? 160 : 380) * S + up(k)); ctx.lineTo(W, base + k * 60 * S + up(k)); }); }
    // title block
    const a = K.seg(t, .6, 1.0); ctx.globalAlpha = a; ctx.fillStyle = paper; const name = (P.place || 'CHICAGO').toUpperCase();
    ctx.font = K.font('bebas', K.fitText(ctx, name, 'bebas', W * .86, 300 * S)); ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillText(name, W * .07, H * .2);
    ctx.fillStyle = sun; ctx.font = K.font('semi', 48 * S); ctx.fillText(P.line || '1923 · the windy city', W * .07, H * .2 + 70 * S); ctx.globalAlpha = 1;
    // distance counter
    if (P.km) { const num = parseFloat(String(P.km).replace(/[^0-9.]/g, '')) || 0, unit = String(P.km).replace(/[0-9.,\s]/g, '') || 'km';
      const v = num * K.out3(K.seg(t, 1.2, 2.8)), b = K.seg(t, 1.1, 1.3);
      ctx.globalAlpha = b; ctx.fillStyle = ink; K.rrect(ctx, W * .07, H * .86, W * .5, 130 * S, 20 * S); ctx.fill();
      ctx.fillStyle = paper; ctx.font = K.font('anton', 96 * S); ctx.fillText(Math.round(v).toLocaleString('en-US') + ' ' + unit, W * .1, H * .86 + 102 * S); ctx.globalAlpha = 1; }
    K.grain(ctx, W, H, .06, 9);
  },
  texts(t, A) { const o = [A.kit.box('place', A.P.place || 'CHICAGO', A.W * .07, A.H * .1, A.W * .86, A.H * .12)];
    if (A.P.km && t > 2.8) o.push(A.kit.box('km', String(A.P.km), A.W * .07, A.H * .86, A.W * .5, 130 * A.S)); return o; },
  cues(A) { return [{ t: .1, sfx: 'slide', gain: .5 }, { t: .6, sfx: 'paper', gain: .5 }, ...(A.P.km ? [{ t: 1.2, sfx: 'ratchet', gain: .45 }] : [])]; },
};
export default L;
