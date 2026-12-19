// ================================================================ long-form helpers (16:9). W = 1920, H = 1080.
const CX = W / 2, CY = H / 2;
function lerpN(a, b, k) { return a + (b - a) * k; }
function starsL(ctx, a = 1, n = 420, seed = 5, par = 0) { const r = rng(seed); for (let i = 0; i < n; i++) { const s = r() < 0.08 ? 3.2 : 1.4 + r() * 1.4; ctx.fillStyle = `rgba(235,240,255,${(0.35 + 0.6 * r()) * a})`; ctx.fillRect(((r() * W - par * (0.3 + r())) % W + W) % W, r() * H, s, s); } }
function spaceL(ctx, a = 1, par = 0) { bgSky(ctx, ['#050822', '#0b1240', '#121a50']); const g = ctx.createRadialGradient(W * 0.7, H * 0.3, 0, W * 0.7, H * 0.3, W * 0.7); g.addColorStop(0, 'rgba(120,80,200,0.16)'); g.addColorStop(1, 'rgba(120,80,200,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); starsL(ctx, a, 420, 5, par); }
function sunDisc(ctx, x, y, r, a = 1) { glow(ctx, x, y, r * 6, '255,210,120', 0.55 * a); glow(ctx, x, y, r * 2.2, '255,236,170', 0.8 * a); ctx.fillStyle = `rgba(255,246,210,${a})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); }
// ---------------------------------------------------------------- top-down map driven by the simulation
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
// ================================================================ the non-spinning Earth, painted from real topography (spinstop.js)
// k = 0: today's oceans; k = 1: settled oceans of a stopped Earth (sea surface = 6842 − 11000·cos²φ m). In between: a visual blend.
const SEA_C = 6842, SEA_K = 11000;
const seaAt = (lat, k) => k * (SEA_C - SEA_K * Math.cos(lat * Math.PI / 180) ** 2);
const _cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// colour of one grid cell: [r,g,b]. hl = highlight mode (newly flooded land = teal, newly exposed seabed = sand-orange)
function spinCol(c, lat, k, hl) {
  const z = SPIN.z()[c] * 100, S = seaAt(lat, k);
  if (z < S) { const dep = S - z, q = _cl(dep / 6000); if (hl && z >= 0) return [60 + 40 * (1 - q), 190 - 60 * q, 210 - 20 * q];
    return [70 - 52 * q, 160 - 106 * q, 230 - 110 * q]; }
  const h = z - S, icy = (lat < -62 || (lat > 59 && z > 0 && c % SPIN.w > 480 && c % SPIN.w < 680)) && k < 0.5;
  if (icy) return [236, 244, 255];
  if (z < 0) { const q = _cl(h / 5000); return hl ? [236 - 40 * q, 176 - 30 * q, 96 - 10 * q] : [214 - 30 * q, 184 - 40 * q, 132 - 30 * q]; }  // old seabed
  if (lat < -62 && k >= 0.5) return [200, 214, 232];
  const q = _cl(h / 5000); if (q < 0.25) return [96 + 120 * q, 176 - 40 * q, 82 + 20 * q];
  if (q < 0.7) { const p = (q - 0.25) / 0.45; return [126 + 60 * p, 166 - 40 * p, 87 + 20 * p]; }
  const p = (q - 0.7) / 0.3; return [186 + 60 * p, 126 + 110 * p, 107 + 140 * p]; }
let _SG = null;
// globe of the (non-)spinning Earth. o: { k, hl, sun:[x,y,z] view-space light (null = flat lit), night = darkness of the unlit side, step }
function spinGlobe(ctx, cx, cy, R, lon0, lat0, o = {}) {
  const { k = 0, hl = false, sun = null, night = 0.72, step = 2, halo = true } = o, S = step, N = Math.ceil(2 * R / S);
  if (halo) { const g = ctx.createRadialGradient(cx, cy, R * 0.96, cx, cy, R * 1.2); g.addColorStop(0, 'rgba(120,180,255,0.5)'); g.addColorStop(0.4, 'rgba(120,180,255,0.15)'); g.addColorStop(1, 'rgba(120,180,255,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R * 1.2, 0, 6.283); ctx.fill(); }
  if (!_SG || _SG.width !== N) { _SG = document.createElement('canvas'); _SG.width = _SG.height = N; }
  const g = _SG.getContext('2d'), img = g.createImageData(N, N), d = img.data, w = SPIN.w, h = SPIN.h;
  const l0 = lon0 * Math.PI / 180, p0 = lat0 * Math.PI / 180, sp0 = Math.sin(p0), cp0 = Math.cos(p0);
  const sl = sun ? Math.hypot(...sun) : 1, L = sun ? sun.map(v => v / sl) : null;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i + 0.5) / N * 2 - 1, y = (j + 0.5) / N * 2 - 1, rr = x * x + y * y, q = (j * N + i) * 4; if (rr > 1) { d[q + 3] = 0; continue; }
    const z = Math.sqrt(1 - rr), wy = -y * cp0 + z * sp0, wz = y * sp0 + z * cp0, lat = Math.asin(_cl(wy, -1, 1)) * 57.2958; let lon = (Math.atan2(x, wz) + l0) * 57.2958;
    lon = ((lon + 180) % 360 + 360) % 360 - 180; const c = Math.min(h - 1, Math.floor((90 - lat) / 180 * h)) * w + Math.min(w - 1, Math.floor((lon + 180) / 360 * w));
    const col = spinCol(c, lat, k, hl); let sh = 0.78 + 0.22 * z;
    if (L) { const dd = x * L[0] + y * L[1] + z * L[2]; sh *= 1 - night * (1 - _cl(dd * 4 + 0.5)); }
    d[q] = col[0] * sh; d[q + 1] = col[1] * sh; d[q + 2] = col[2] * sh; d[q + 3] = 255; }
  g.putImageData(img, 0, 0); ctx.save(); ctx.imageSmoothingEnabled = true; ctx.drawImage(_SG, cx - R, cy - R, 2 * R, 2 * R); ctx.restore(); }
// project lon/lat onto that globe: [x, y, z(depth, >0 visible)]
function gp(cx, cy, R, lon0, lat0, lon, lat) { const v = gView(lon0, lat0)(lon, lat); return [cx + v[0] * R, cy + v[1] * R, v[2]]; }
// flat equirectangular map (cached per k/hl)
const _SF = {}; function spinFlat(ctx, x, y, w, h, k = 1, hl = false) { const key = k.toFixed(3) + hl; if (!_SF[key]) { if (Object.keys(_SF).length > 6) for (const q in _SF) delete _SF[q];
    const c = document.createElement('canvas'); c.width = 720; c.height = 360; const g = c.getContext('2d'), img = g.createImageData(720, 360), d = img.data;
    for (let j = 0; j < 360; j++) for (let i = 0; i < 720; i++) { const lat = 90 - (j + 0.5) / 2, col = spinCol((j * 2) * SPIN.w + i * 2, lat, k, hl), q = (j * 720 + i) * 4; d[q] = col[0]; d[q + 1] = col[1]; d[q + 2] = col[2]; d[q + 3] = 255; }
    g.putImageData(img, 0, 0); _SF[key] = c; }
  ctx.drawImage(_SF[key], x, y, w, h); }
// ---------------------------------------------------------------- small props
function treeT(ctx, x, base, h, bend = 0, col = '#3f9a52') { // a tree that bends (bend 0..1) to the east, flattening at 1
  const a = bend * 1.45; ctx.save(); ctx.translate(x, base); ctx.rotate(a); ctx.fillStyle = '#6a4a3a'; ctx.fillRect(-h * 0.04, -h * 0.55, h * 0.08, h * 0.55);
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -h * 0.68, h * 0.24 * (1 - bend * 0.3), h * 0.3, 0, 0, 6.283); ctx.fill(); ctx.restore(); }
function windLines(ctx, u, n, seed, sp = 3200, a = 0.5, y0 = 0, y1 = H, col = '235,240,255') { const r = rng(seed); for (let i = 0; i < n; i++) { const y = y0 + r() * (y1 - y0), len = 120 + r() * 520, v = sp * (0.6 + r() * 0.8), x = ((r() * 2800 + u * v) % 2800) - 400;
  ctx.fillStyle = `rgba(${col},${a * (0.3 + 0.7 * r())})`; ctx.fillRect(x, y, len, 2 + r() * 3); } }
function rock(ctx, x, y, s, rot, col = '#8a7a6a') { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-s, 0); ctx.lineTo(-s * 0.6, -s * 0.8); ctx.lineTo(s * 0.5, -s * 0.9); ctx.lineTo(s, -s * 0.1); ctx.lineTo(s * 0.4, s * 0.5); ctx.closePath(); ctx.fill(); ctx.restore(); }
function cloudPuff(ctx, x, y, s, a = 1, col = '255,255,255') { ctx.fillStyle = `rgba(${col},${a})`; for (const [dx, dy, r] of [[0, 0, 1], [-0.9, 0.2, 0.7], [0.9, 0.15, 0.75], [0.4, -0.4, 0.7], [-0.4, -0.35, 0.6]]) { ctx.beginPath(); ctx.arc(x + dx * s, y + dy * s, r * s, 0, 6.283); ctx.fill(); } }
function plane(ctx, x, y, s, rot = 0, col = '#f4f6fb') { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.fillStyle = col;
  roundRect(ctx, -120, -14, 240, 28, 14); ctx.fill(); ctx.beginPath(); ctx.moveTo(-10, 0); ctx.lineTo(-50, 90); ctx.lineTo(-20, 90); ctx.lineTo(40, 0); ctx.fill(); ctx.beginPath(); ctx.moveTo(-90, -8); ctx.lineTo(-120, -60); ctx.lineTo(-100, -60); ctx.lineTo(-60, -8); ctx.fill();
  ctx.fillStyle = '#3a86ff'; ctx.fillRect(-80, -4, 170, 5); ctx.fillStyle = '#8ad8ff'; for (let i = 0; i < 9; i++) ctx.fillRect(-70 + i * 18, -9, 8, 6); ctx.restore(); }
