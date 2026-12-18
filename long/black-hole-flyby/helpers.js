// ================================================================ long-form helpers (16:9). W = 1920, H = 1080.
const CX = W / 2, CY = H / 2;
const BODY = { Sun: ['#ffd25a', 22], BH: ['#111', 10], Mercury: ['#b8a89a', 4], Venus: ['#f0d090', 6], Earth: ['#4aa0ff', 7], Mars: ['#e8784a', 5],
  Jupiter: ['#e8c090', 12], Saturn: ['#f0dca0', 10], Uranus: ['#9ae0f0', 8], Neptune: ['#5a7aff', 8], Moon: ['#d8d8d8', 3] };
const BI = n => TRAJ.names.indexOf(n);
// position of body n at sim time ty (years from the Sun pass), linear interpolation
function tpos(n, ty) { const T = TRAJ.t, i = BI(n); let lo = 0, hi = T.length - 1; if (ty <= T[0]) return TRAJ.p[0][i]; if (ty >= T[hi]) return TRAJ.p[hi][i];
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (T[m] <= ty) lo = m; else hi = m; } const f = (ty - T[lo]) / (T[hi] - T[lo]), a = TRAJ.p[lo][i], b = TRAJ.p[hi][i]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
// true 3-D distance (exported separately: the black hole's path is tilted ~17° to the planets' plane)
const _DK = { 'Earth|BH': 'EB', 'BH|Earth': 'EB', 'Earth|Sun': 'ES', 'Sun|Earth': 'ES', 'BH|Sun': 'SB', 'Sun|BH': 'SB' };
function tdist(a, b, ty) { const key = _DK[a + '|' + b]; if (!key) { const p = tpos(a, ty), q = tpos(b, ty); return Math.hypot(p[0] - q[0], p[1] - q[1]); }
  const T = TRAJ.t, D = TRAJ.d[key]; let lo = 0, hi = T.length - 1; if (ty <= T[0]) return D[0]; if (ty >= T[hi]) return D[hi];
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (T[m] <= ty) lo = m; else hi = m; } const f = (ty - T[lo]) / (T[hi] - T[lo]); return D[lo] + (D[hi] - D[lo]) * f; }
function lerpN(a, b, k) { return a + (b - a) * k; }
function starsL(ctx, a = 1, n = 420, seed = 5, par = 0) { const r = rng(seed); for (let i = 0; i < n; i++) { const s = r() < 0.08 ? 3.2 : 1.4 + r() * 1.4; ctx.fillStyle = `rgba(235,240,255,${(0.35 + 0.6 * r()) * a})`; ctx.fillRect(((r() * W - par * (0.3 + r())) % W + W) % W, r() * H, s, s); } }
function spaceL(ctx, a = 1, par = 0) { bgSky(ctx, ['#050822', '#0b1240', '#121a50']); const g = ctx.createRadialGradient(W * 0.7, H * 0.3, 0, W * 0.7, H * 0.3, W * 0.7); g.addColorStop(0, 'rgba(120,80,200,0.16)'); g.addColorStop(1, 'rgba(120,80,200,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); starsL(ctx, a, 420, 5, par); }
// stars seen through a point-mass lens at (lx,ly) with Einstein radius RE (px): each star gets its two images (θ± = (β ± √(β²+4θE²))/2)
function lensStars(ctx, lx, ly, RE, n = 900, seed = 7, par = 0, a = 1) { const r = rng(seed); ctx.save();
  if (RE > 2) { const g = ctx.createRadialGradient(lx, ly, RE * 0.7, lx, ly, RE * 1.35); g.addColorStop(0, 'rgba(200,190,255,0)'); g.addColorStop(0.45, `rgba(210,200,255,${0.22 * a})`); g.addColorStop(1, 'rgba(200,190,255,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(lx, ly, RE * 1.35, 0, 6.283); ctx.fill(); }
  for (let i = 0; i < n; i++) { const sx = ((r() * (W + 400) - par * (0.4 + r())) % (W + 400) + W + 400) % (W + 400) - 200, sy = r() * H, s = r() < 0.06 ? 3.4 : 1.3 + r() * 1.5, al = (0.35 + 0.6 * r()) * a;
    const dx = sx - lx, dy = sy - ly, b = Math.hypot(dx, dy) + 0.01, ux = dx / b, uy = dy / b, q = Math.sqrt(b * b + 4 * RE * RE), tp = (b + q) / 2, tm = (b - q) / 2;
    const mag = u => { const uu = u / RE; return (uu * uu + 2) / (uu * Math.sqrt(uu * uu + 4)); }, m = mag(b);
    const big = Math.min(4, Math.sqrt(m)); ctx.fillStyle = `rgba(235,240,255,${Math.min(1, al * big)})`;
    // point lens: each image is stretched tangentially by (image radius / source radius) and squeezed radially
    const drawArc = (rad, sz, L) => { L = Math.min(22, Math.max(1, L)); ctx.save(); ctx.translate(lx + ux * rad, ly + uy * rad); ctx.rotate(Math.atan2(uy, ux) + Math.PI / 2); ctx.fillRect(-sz * L / 2, -sz / 2, sz * L, sz); ctx.restore(); };
    drawArc(tp, s * Math.min(2, big), tp / b); if (b < RE * 4) { ctx.globalAlpha = Math.min(1, 0.8 * (1 - b / (RE * 4))); drawArc(tm, s, -tm / b); ctx.globalAlpha = 1; } }
  ctx.restore(); }
// the hole itself on screen: black shadow + thin photon ring + faint Einstein ring glow
function bhShape(ctx, x, y, r, a = 1) { ctx.save(); const g = ctx.createRadialGradient(x, y, r * 0.9, x, y, r * 2.6); g.addColorStop(0, `rgba(170,150,255,${0.55 * a})`); g.addColorStop(0.25, `rgba(120,100,230,${0.22 * a})`); g.addColorStop(1, 'rgba(80,60,200,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * 2.6, 0, 6.283); ctx.fill(); ctx.strokeStyle = `rgba(235,225,255,${0.85 * a})`; ctx.lineWidth = Math.max(1.5, r * 0.07); ctx.beginPath(); ctx.arc(x, y, r * 1.04, 0, 6.283); ctx.stroke();
  ctx.fillStyle = '#000'; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); ctx.restore(); }
function sunDisc(ctx, x, y, r, a = 1) { glow(ctx, x, y, r * 6, '255,210,120', 0.55 * a); glow(ctx, x, y, r * 2.2, '255,236,170', 0.8 * a); ctx.fillStyle = `rgba(255,246,210,${a})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); }
// ---------------------------------------------------------------- top-down map driven by the simulation
// o: { ty, center: 'Sun'|'BH'|'Earth'|[x,y], scale (px per AU), cx, cy, trail (years), show (names), labels, orbits (draw reference circles around the Sun), dim }
function orbitMap(ctx, o) {
  const { ty, center = 'Sun', scale = 200, cx = CX, cy = CY, trail = 0.5, show = TRAJ.names, labels = true, orbits = [], rings = true, glowBH = true, bigBH = 1, step = null } = o;
  const c0 = Array.isArray(center) ? center : tpos(center, ty), P = (x, y) => [cx + (x - c0[0]) * scale, cy - (y - c0[1]) * scale];
  const sp = tpos('Sun', ty);
  ctx.save(); ctx.setLineDash([6, 10]); ctx.lineWidth = 1.5; ctx.strokeStyle = 'rgba(160,180,255,0.25)';
  for (const a of orbits) { const [x, y] = P(sp[0], sp[1]); ctx.beginPath(); ctx.arc(x, y, a * scale, 0, 6.283); ctx.stroke(); }
  ctx.setLineDash([]);
  for (const n of show) { if (n === 'Moon' && scale < 400) continue; const [col, sz] = BODY[n] || ['#fff', 4], k = trail > 0 ? 70 : 0, dt = step || trail / 70;
    if (k) { ctx.lineWidth = n === 'BH' ? 3 : 2.5; for (let j = 0; j < k; j++) { const t0 = ty - trail + j * dt, a = tpos(n, t0), b = tpos(n, t0 + dt), [x0, y0] = P(a[0], a[1]), [x1, y1] = P(b[0], b[1]);
      ctx.strokeStyle = n === 'BH' ? `rgba(190,170,255,${0.7 * j / k})` : hexA(col, 0.75 * j / k); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); } }
    const p = tpos(n, ty), [x, y] = P(p[0], p[1]);
    if (n === 'Sun') sunDisc(ctx, x, y, sz); else if (n === 'BH') { if (glowBH) bhShape(ctx, x, y, sz * bigBH); } else { glow(ctx, x, y, sz * 3, hexRGB(col), 0.5); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, sz, 0, 6.283); ctx.fill(); }
    if (labels && (labels === true || labels.includes(n)) && x > -50 && x < W + 50 && y > -50 && y < H + 50) { ctx.font = `800 22px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = n === 'BH' ? '#d8ccff' : 'rgba(255,255,255,0.85)'; ctx.fillText(n === 'BH' ? 'BLACK HOLE' : n.toUpperCase(), x + sz + 10, y - sz - 6); } }
  ctx.restore(); return P; }
function hexRGB(h) { const n = parseInt(h.slice(1), 16); return `${n >> 16},${(n >> 8) & 255},${n & 255}`; }
function hexA(h, a) { return `rgba(${hexRGB(h)},${a})`; }
// ---------------------------------------------------------------- text
function outlined(ctx, txt, x, y, size, col = '#fff', align = 'center', weight = 900, ink = 'rgba(14,12,40,0.9)') { ctx.save(); ctx.font = `${weight} ${size}px ${FONT}`; ctx.textAlign = align; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.16; ctx.strokeStyle = ink; ctx.strokeText(txt, x, y); ctx.fillStyle = col; ctx.fillText(txt, x, y); ctx.restore(); }
// number stamped over the action (pops in, holds, fades)
function stampL(ctx, u, at, out, lines, x, y, col = '#ffd25a', size = 110) {
  if (u < at || u > out + 0.3) return; const p = prog(u, at, at + 0.18), s = lerp(1.5, 1, easeOut(p)), e = 1 - prog(u, out, out + 0.3);
  ctx.save(); ctx.globalAlpha = Math.min(1, p * 3) * e; ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(-0.03);
  lines.forEach((l, i) => outlined(ctx, l, 0, i ? size * 0.78 : 0, i ? size * 0.36 : size, i ? '#fff' : col)); ctx.restore(); }
function label(ctx, txt, x, y, size = 28, col = '#fff', align = 'left') { outlined(ctx, txt, x, y, size, col, align, 800); }
const zoomB = (ctx, k, cx = W / 2, cy = H / 2) => { ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy); };
// crossfade sequencer for long-form (gentler than the shorts' whip-pan): scenes = [[start, fn(ctx, t)], ...]
const _xb = []; function xbuf(i) { if (!_xb[i]) { _xb[i] = document.createElement('canvas'); _xb[i].width = W; _xb[i].height = H; } return _xb[i]; }
function xfade(ctx, t, scenes, f = 0.6) { let i = 0; while (i + 1 < scenes.length && t >= scenes[i + 1][0]) i++;
  const into = i > 0 && t - scenes[i][0] < f; if (!into) { ctx.save(); scenes[i][1](ctx, t); ctx.restore(); return; }
  const p = easeInOut((t - scenes[i][0]) / f), A = xbuf(0), a = A.getContext('2d'); a.setTransform(1, 0, 0, 1, 0, 0); a.globalAlpha = 1; a.clearRect(0, 0, W, H); a.save(); scenes[i - 1][1](a, t); a.restore();
  ctx.save(); scenes[i][1](ctx, t); ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1 - p; ctx.drawImage(A, 0, 0); ctx.globalAlpha = 1; }
