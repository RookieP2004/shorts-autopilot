// RS-20 Scale Zoom — powers of ten in a dark-blue sky: each thing is shown, then the camera pulls back until it is a dot
// inside the next, bigger one, with its size read out. "You -> Earth -> Sun -> Milky Way". (Learned from Lemo-Opuscar's
// scale-zoom explainer, MIT; drawing code is ours.)
// Props: steps [["You", "1.7 m", "#f2b04a"], ["Earth", "12,742 km", "#4aa3ff"], ["Sun", "1.39 million km", "#ffcc33"],
//        ["Milky Way", "100,000 light-years", "#c9b8ff"]] (2-5), title
const L = {
  dur: 7,
  setup(A) { A.st = (A.P.steps || [['You', '1.7 m', '#f2b04a'], ['Earth', '12,742 km', '#4aa3ff'], ['Sun', '1.39 million km', '#ffcc33'], ['Milky Way', '100,000 light-years', '#c9b8ff']]).slice(0, 5);
    A.seg = 1.45; L.dur = .4 + A.st.length * A.seg + 1.0; A.stars = Array.from({ length: 260 }, (_, i) => [A.kit.hash(i), A.kit.hash(i + 99), A.kit.hash(i + 7)]); },
  draw(t, A) {
    const { ctx, W, H, S, P, kit: K } = A, n = A.st.length, R = Math.min(W, H) * .3;
    ctx.fillStyle = '#0b1230'; ctx.fillRect(0, 0, W, H);
    const z = K.clamp((t - .4) / A.seg, 0, n - 1 + .999), i = Math.floor(z), f = K.inOut(z - i);
    A.stars.forEach(([x, y, b]) => { ctx.fillStyle = `rgba(255,255,255,${.25 + .6 * b})`; const s = (1 + b * 2) * S; ctx.fillRect(((x * W + t * 6 * b) % W), y * H, s, s); });
    // the current thing shrinks to a dot while the next one grows into place
    for (let k = Math.min(n - 1, i + 1); k >= Math.max(0, i - 1); k--) {               // biggest first, smaller on top
      const rel = k - (i + f), r = R * Math.pow(9, rel); if (r < 2 * S || r > R * 12) continue;
      ctx.globalAlpha = K.clamp((5 * R - r) / (3 * R), 0, 1);                       // a giant that is still arriving fades in
      const [name, size, c] = A.st[k], cx = W / 2, cy = H * .48;
      const g = ctx.createRadialGradient(cx - r * .3, cy - r * .3, r * .1, cx, cy, r); g.addColorStop(0, '#ffffff'); g.addColorStop(.25, c || '#4aa3ff'); g.addColorStop(1, 'rgba(10,18,48,1)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, r, 0, K.TAU); ctx.fill();
      ctx.strokeStyle = (c || '#4aa3ff') + '88'; ctx.lineWidth = 3 * S; ctx.beginPath(); ctx.arc(cx, cy, r * 1.06, 0, K.TAU); ctx.stroke();
      ctx.globalAlpha = 1;
    }
    // label for the thing in focus
    const cur = Math.min(n - 1, Math.round(i + f)), a = 1 - Math.abs((i + f) - cur) * 2.2;
    if (a > 0) { const [name, size, c] = A.st[cur]; ctx.globalAlpha = a; ctx.textAlign = 'center';
      ctx.fillStyle = '#fff'; ctx.font = K.font('anton', 150 * S); ctx.textBaseline = 'alphabetic'; ctx.fillText(name.toUpperCase(), W / 2, H * .8);
      ctx.fillStyle = c || '#f2b04a'; ctx.font = K.font('semi', 66 * S); ctx.fillText(size, W / 2, H * .8 + 90 * S); ctx.globalAlpha = 1; }
    // zoom ruler
    ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.font = K.font('mono', 32 * S); ctx.textAlign = 'left'; ctx.fillText('x' + Math.round(Math.pow(9, i + f)).toLocaleString('en-US') + ' zoomed out', W * .07, H * .08);
    if (P.title) { ctx.fillStyle = '#fff'; ctx.font = K.font('display', 70 * S); ctx.textAlign = 'center'; ctx.fillText(P.title, W / 2, H * .16); }
  },
  texts(t, A) { const z = Math.round(A.kit.clamp((t - .4) / A.seg, 0, A.st.length - 1)); return [A.kit.box('name' + z, A.st[z][0] + ' ' + A.st[z][1], A.W * .1, A.H * .7, A.W * .8, A.H * .14)]; },
  cues(A) { return A.st.map((_, k) => ({ t: .4 + k * A.seg + A.seg * .5, sfx: k ? 'whoosh' : 'riser', gain: .5 })); },
};
export default L;
