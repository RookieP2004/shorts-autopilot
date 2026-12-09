// RS-23 Microgame — the beat as a five-second game show level: STAGE number, a one-line goal, a countdown that ticks,
// a big button and a result that bursts (OK! / FAIL!). For "if life were a game", challenges, odds, "could you survive...".
// (Learned from Lemo-Opuscar's microgame style, MIT; drawing code is ours.)
// Props: stage (3), goal ("Find a drink in 1923"), seconds (5), result ("FAIL!" | "OK!"), sub ("Speakeasy closed")
const L = {
  dur: 5,
  setup(A) { A.sec = A.P.seconds ?? 5; A.tStart = .7; A.tEnd = A.tStart + Math.min(3.2, A.sec * .6); L.dur = A.tEnd + 1.5; },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, port = H > W, ok = /ok|win|yes/i.test(P.result || 'FAIL!');
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#5b2bb5'); g.addColorStop(1, '#2a0f63'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 18; i++) { ctx.fillStyle = `rgba(255,255,255,${.05 + .04 * Math.sin(t * 3 + i)})`; ctx.beginPath();          // stage rays
      const a0 = i / 18 * K.TAU + t * .2; ctx.moveTo(W / 2, H * .55); ctx.arc(W / 2, H * .55, H, a0, a0 + .08); ctx.fill(); }
    // stage badge + goal
    const b = K.out3(K.seg(t, 0, .35)); ctx.save(); ctx.translate(W * .5, H * (port ? .12 : .12)); ctx.scale(b, b);
    ctx.fillStyle = '#ffd400'; K.rrect(ctx, -170 * S, -60 * S, 340 * S, 120 * S, 30 * S); ctx.fill();
    ctx.fillStyle = '#2a0f63'; ctx.font = K.font('anton', 80 * S); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('STAGE ' + (P.stage ?? 3), 0, 4 * S); ctx.restore();
    const gy = H * (port ? .24 : .27); ctx.globalAlpha = K.seg(t, .3, .55); ctx.fillStyle = '#fff'; ctx.font = K.font('body', 74 * S); ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
    K.wrap(ctx, (P.goal || 'Find a drink in 1923').toUpperCase(), W * .86).forEach((l, i) => ctx.fillText(l, W / 2, gy + i * 84 * S)); ctx.globalAlpha = 1;
    // the screen with countdown
    const sx = W * .14, sy = H * (port ? .36 : .4), sw = W * .72, sh = H * (port ? .3 : .38);
    ctx.fillStyle = '#ffcf3f'; K.rrect(ctx, sx - 18 * S, sy - 18 * S, sw + 36 * S, sh + 36 * S, 40 * S); ctx.fill();
    ctx.fillStyle = '#fbf6ee'; K.rrect(ctx, sx, sy, sw, sh, 28 * S); ctx.fill();
    const left = Math.max(0, Math.ceil(A.sec * (1 - K.seg(t, A.tStart, A.tEnd))));
    ctx.fillStyle = left <= 1 && t < A.tEnd ? '#e0322b' : '#2a0f63'; ctx.font = K.font('anton', sh * .7); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(t < A.tEnd ? String(left) : (ok ? ':)' : ':('), W / 2, sy + sh / 2 + 10 * S);
    // timer bar
    ctx.fillStyle = 'rgba(255,255,255,.2)'; ctx.fillRect(sx, sy + sh + 50 * S, sw, 26 * S);
    ctx.fillStyle = '#35e08a'; ctx.fillRect(sx, sy + sh + 50 * S, sw * (1 - K.seg(t, A.tStart, A.tEnd)), 26 * S);
    // button
    const by = H * (port ? .8 : .86), press = K.seg(t, A.tEnd - .15, A.tEnd) * (1 - K.seg(t, A.tEnd, A.tEnd + .15));
    ctx.fillStyle = '#7a0d12'; ctx.beginPath(); ctx.ellipse(W / 2, by + 26 * S, 150 * S, 52 * S, 0, 0, K.TAU); ctx.fill();
    ctx.fillStyle = '#e0322b'; ctx.beginPath(); ctx.ellipse(W / 2, by + press * 20 * S, 150 * S, 52 * S, 0, 0, K.TAU); ctx.fill();
    // result burst
    const r = K.seg(t, A.tEnd, A.tEnd + .25);
    if (r > 0) { ctx.save(); ctx.translate(W / 2, sy + sh * .2); ctx.rotate(-.1); ctx.scale(K.overshoot(r), K.overshoot(r));
      ctx.fillStyle = ok ? '#35e08a' : '#e0322b'; ctx.beginPath(); for (let k = 0; k < 24; k++) { const a = k / 24 * K.TAU, rr = (k % 2 ? 190 : 260) * S; ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr * .62); } ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.font = K.font('anton', 140 * S); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(P.result || 'FAIL!', 0, 6 * S); ctx.restore();
      if (P.sub) { ctx.globalAlpha = K.seg(t, A.tEnd + .3, A.tEnd + .6); ctx.fillStyle = '#fff'; ctx.font = K.font('semi', 56 * S); ctx.textAlign = 'center'; ctx.fillText(P.sub, W / 2, sy + sh + 140 * S); ctx.globalAlpha = 1; } }
  },
  texts(t, A) { const o = [A.kit.box('goal', A.P.goal || 'Find a drink in 1923', A.W * .07, A.H * .2, A.W * .86, A.H * .1)];
    if (t > A.tEnd + .25) o.push(A.kit.box('res', A.P.result || 'FAIL!', A.W * .25, A.H * .3, A.W * .5, A.H * .1)); return o; },
  cues(A) { const c = [{ t: 0, sfx: 'pop', gain: .6 }]; for (let k = 0; k < A.sec; k++) c.push({ t: A.tStart + (A.tEnd - A.tStart) * k / A.sec, sfx: 'tick', gain: .45 });
    c.push({ t: A.tEnd, sfx: /ok|win|yes/i.test(A.P.result || '') ? 'success' : 'error', gain: .8 }); return c; },
};
export default L;
