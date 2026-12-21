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
