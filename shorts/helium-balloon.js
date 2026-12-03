// What if we put all the helium in the atmosphere into one balloon... and tied it to a skyscraper?
//
// STRUCTURE (no formula): a LIFT METER HUD (payload vs. lift, altitude) runs through the short. Street POV as the balloon
// fills the sky, side-on altitude profile, helicopter POV hooking a tower, slow-motion rip from the street, window POV ride,
// orbital shadow, a whole-city rip, a drift map, final image. Hypothetical: unbreakable envelope + cables (one note).
//
// NUMBERS (he.py in python; US standard atmosphere):
//  - Atmosphere 5.15e18 kg, 5.24 ppmv helium -> 9.3e14 mol -> ~3.7 billion tonnes of helium.
//  - At sea level (15 C, 1 atm): ~22,000 km3 -> a sphere ~35 km across (r ~17.4 km); top ~35-37 km (stratosphere),
//    ~4x Everest (8.85 km). Shadow cross-section ~950 km2 (NYC land area ~780 km2).
//  - Fixed-volume (super-pressure) envelope, 20 g/m2 film -> ~76,000 t, negligible.
//  - Displaced air integrated over the sphere's height (most of it sits in thin air): ~5.1 Gt at the ground
//    -> NET LIFT ~1.4 billion tonnes (not ~23 Gt as a sea-level estimate would suggest).
//  - Empire State Building ~330,000 t -> ~0.02% of the lift (~4,000 of them). Initial acceleration ~2 m/s2;
//    a simple drag model (Cd 0.5, added mass) gives a peak climb ~70 m/s (~250 km/h) and a float with the balloon's
//    bottom ~2-3 km up (bobbing).
//  - All of New York City's buildings: gross floor area ~5.6e8 m2 (~6 billion sq ft) x ~1-1.5 t/m2 -> ~0.6-0.85 Gt
//    ("~1 billion tonnes", within the lift). With ~0.8 Gt the balloon's bottom floats only ~0.9 km up -> the city
//    hangs just above the ground.
//  - Drift: a free balloon moves with the wind; mean westerlies over its height ~tens of km/h -> east over Long Island and
//    the Atlantic; ~5,500 km to Europe at ~35-45 km/h -> about a week (hedged "could").

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['gather', 4.0, [[0.2, 'swell:3.6'], [2.0, 'air']]],
  ['inflate', 4.0, [[0.2, 'rumble:3.6'], [0.4, 'swell:3.4']]],
  ['scale', 4.0, [[0.2, 'swell:3.6']]],
  ['lift', 3.5, [[0.3, 'impact'], [0.4, 'rumble:3']]],
  ['hook', 4.0, [[0.2, 'air'], [2.2, 'impact']]],
  ['rip', 4.0, [[0.2, 'rumble:1'], [1.0, 'boom'], [1.02, 'impact'], [1.1, 'roar:2.8']]],
  ['ride', 4.0, [[0.1, 'roar:3.8'], [0.2, 'air']]],
  ['shadow', 4.0, [[0.2, 'swell:3.6']]],
  ['more', 4.0, [[0.2, 'rumble:3.6'], [2.4, 'impact']]],
  ['city', 4.5, [[0.2, 'rumble:1'], [1.0, 'boom'], [1.02, 'impact'], [1.2, 'roar:3.2'], [2.4, 'boom']]],
  ['pits', 4.0, [[0.2, 'rumble:3.6'], [0.5, 'drawback:2.5']]],
  ['drift', 4.0, [[0.2, 'roar:3.6'], [1.4, 'boom']]],
  ['final', 5.0, [[0.2, 'swell:4.6']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if all the helium in the air went into one balloon?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 110, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleH, gather: vGatherH, inflate: vInflateH, scale: vScaleH, lift: vLiftH, hook: vHookH, rip: vRipH, ride: vRideH,
              shadow: vShadowH, more: vMoreH, city: vCityH, pits: vPitsH, drift: vDriftH, final: vFinalH, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const NYC = [-73.97, 40.75];
// HUD per scene: [load% from, to, payload label, alt from (km), alt to]
const HUDH = { hook: [0, 0, 'SKYSCRAPER', 0, 0], rip: [0, 0.02, 'SKYSCRAPER', 0, 0.05], ride: [0.02, 0.02, 'SKYSCRAPER', 0.1, 2.5], shadow: [0.02, 0.02, 'SKYSCRAPER', 2.5, 2.5],
  more: [0.02, 0.02, 'SKYSCRAPER', 2.5, 2.5], city: [0.02, 60, 'ALL OF NYC', 0, 0.3], pits: [60, 60, 'ALL OF NYC', 0.3, 0.4], drift: [60, 60, 'ALL OF NYC', 0.4, 0.4] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  liftHud(ctx, t);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.2, vignette: 0.36 });
}
function liftHud(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const m = HUDH[n]; if (!m) return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], k = n === 'rip' || n === 'city' ? easeOut(prog(u, 1, 1.6)) : prog(u, 0.2, dur - 0.4);
  const pct = lerp(m[0], m[1], k), alt = lerp(m[3], m[4], n === 'ride' ? easeOut(prog(u, 0, 3.6)) : k);
  const a = R2(prog(u, 0, 0.25)) * R2(1 - prog(u, dur - 0.1, dur + 0.1));
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = 'rgba(20,16,50,0.8)'; roundRect(ctx, 40, 50, W - 80, 130, 16); ctx.fill(); ctx.fillStyle = '#4cc9f0'; ctx.fillRect(40, 50, 14, 130);
  ctx.textAlign = 'left'; ctx.font = `800 24px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillText('LIFT USED', 80, 92); ctx.fillStyle = '#ffd25a'; ctx.fillText(m[2], 230, 92);
  ctx.font = `900 46px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.fillText(pct < 1 ? `${pct.toFixed(2)}%` : `~${Math.round(pct)}%`, 80, 150);
  const x0 = 290, x1 = 690; ctx.fillStyle = 'rgba(255,255,255,0.15)'; roundRect(ctx, x0, 118, x1 - x0, 26, 13); ctx.fill(); ctx.fillStyle = pct > 50 ? '#ffb347' : '#6ae8a0'; roundRect(ctx, x0, 118, Math.max(26, (x1 - x0) * pct / 100), 26, 13); ctx.fill();
  ctx.textAlign = 'right'; ctx.font = `800 24px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillText('ALTITUDE', W - 70, 92); ctx.font = `900 46px ${FONT}`; ctx.fillStyle = '#4cc9f0'; ctx.fillText(`${alt.toFixed(1)} km`, W - 70, 150);
  ctx.restore();
}

// ---------------------------------------------------------------- props
function balloonH(ctx, x, y, r, u = 0) {   // the giant helium ball, centre x,y
  if (r <= 0) return;
  const g = ctx.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.05, x, y, r); g.addColorStop(0, '#fff4fb'); g.addColorStop(0.45, '#ffb8e0'); g.addColorStop(1, '#c86ab8');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.clip(); ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = Math.max(1, r * 0.01);
  for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.ellipse(x, y, Math.abs(i) * r / 3.2 + 1, r, 0, 0, 6.283); ctx.stroke(); } ctx.restore();
  ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.beginPath(); ctx.ellipse(x - r * 0.38, y - r * 0.45, r * 0.16, r * 0.08, -0.6, 0, 6.283); ctx.fill();
}
function towerH(ctx, x, base, s, col = '#c8ccdc') {   // generic stepped art-deco skyscraper with spire, base = bottom y
  const tiers = [[120, 300], [96, 520], [76, 680], [54, 760], [34, 800]];
  ctx.fillStyle = col; for (const [w, h] of tiers) ctx.fillRect(x - w * s, base - h * s, 2 * w * s, h * s);
  ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(x + 20 * s, base - 680 * s, 56 * s, 680 * s);
  ctx.strokeStyle = col; ctx.lineWidth = 8 * s; ctx.beginPath(); ctx.moveTo(x, base - 800 * s); ctx.lineTo(x, base - 920 * s); ctx.stroke();
  ctx.fillStyle = 'rgba(255,230,160,0.7)'; for (let yy = base - 660 * s; yy < base - 20 * s; yy += 26 * s) for (let xx = -84; xx <= 72; xx += 26) if (Math.abs(xx) * s < (yy > base - 300 * s ? 110 : yy > base - 520 * s ? 86 : 66) * s) ctx.fillRect(x + xx * s, yy, 10 * s, 12 * s);
}
function cables(ctx, pts, top, col = 'rgba(240,240,255,0.85)', lw = 4) { ctx.strokeStyle = col; ctx.lineWidth = lw; for (const p of pts) { ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(top[0], top[1]); ctx.stroke(); } }
function starsH(ctx, n, seed, a = 0.8) { const r = rng(seed); ctx.fillStyle = `rgba(255,255,255,${a})`; for (let i = 0; i < n; i++) ctx.fillRect(r() * W, r() * H, 2 + r() * 2, 2 + r() * 2); }
function mapRegion(ctx, cx, cy, kmPx, lon0, lat0) {
  const v = gView(lon0, lat0), R = 6371 * kmPx, P = gProj(v, cx, cy, R);
  ctx.fillStyle = '#2f7fd8'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#7cc46a'; landGlobe(ctx, P, v); ctx.fill('nonzero'); ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 3; ctx.stroke();
  return { v, R, P: (lo, la) => { const [x, y] = v(lo, la); return [cx + x * R, cy + y * R]; } };
}
function cityDot(ctx, p, name, col = '#ffffff', size = 34, dx = 18) { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(p[0], p[1], 9, 0, 6.283); ctx.fill(); ctx.font = `900 ${size}px ${FONT}`; ctx.textAlign = dx < 0 ? 'right' : 'left'; ctx.lineWidth = 6; ctx.strokeStyle = 'rgba(20,16,50,0.7)'; ctx.strokeText(name, p[0] + dx, p[1] + 10); ctx.fillText(name, p[0] + dx, p[1] + 10); }

// ---------------------------------------------------------------- action helpers (from bolt-mile v3)
function stampB(ctx, u, at, out, lines, y, col = '#ffd25a', size = 96) {
  if (u < at || u > out + 0.25) return; const p = prog(u, at, at + 0.18), s = lerp(2.2, 1, easeOut(p)), e = 1 - prog(u, out, out + 0.25);
  ctx.save(); ctx.globalAlpha = R2(p * 3) * e; ctx.translate(W / 2, y); ctx.rotate(-0.06); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.lineJoin = 'round';
  lines.forEach((l, i) => { const sz = i ? size * 0.55 : size; ctx.font = `italic 900 ${sz}px ${FONT}`; ctx.lineWidth = sz * 0.2; ctx.strokeStyle = 'rgba(20,10,40,0.95)'; ctx.strokeText(l, 0, i * size * 0.85); ctx.fillStyle = i ? '#ffffff' : col; ctx.fillText(l, 0, i * size * 0.85); });
  ctx.restore();
}
// anime SFX lettering (onomatopoeia) slammed at an angle
function sfxText(ctx, u, at, out, txt, x, y, rot, size, col) { if (u < at || u > out) return; const p = prog(u, at, at + 0.15), s = lerp(2.4, 1, easeOut(p)); ctx.save(); ctx.globalAlpha = R2(p * 3) * (1 - prog(u, out - 0.2, out)); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.font = `italic 900 ${size}px ${FONT}`; ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#1a1030'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = col; ctx.fillText(txt, 0, 0); ctx.restore(); }
const zoomB = (ctx, k, cx = W / 2, cy = H / 2) => { ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy); };
// radial anime speed lines converging on (cx, cy); slow drift, low flicker (no strobe)
function animeLines(ctx, u, cx, cy, n, seed, a = 0.7, col = '255,255,255', inner = 260) { const r = rng(seed); ctx.save(); for (let i = 0; i < n; i++) { const ang = r() * 6.283, w = 0.004 + r() * 0.012, r0 = inner + r() * 300 + ((u * 600 + r() * 400) % 200), r1 = 1600;
  ctx.fillStyle = `rgba(${col},${a * (0.4 + r() * 0.6)})`; ctx.beginPath(); ctx.moveTo(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0); ctx.lineTo(cx + Math.cos(ang - w) * r1, cy + Math.sin(ang - w) * r1); ctx.lineTo(cx + Math.cos(ang + w) * r1, cy + Math.sin(ang + w) * r1); ctx.fill(); } ctx.restore(); }
// horizontal speed streaks (side tracking shots)
function streaks(ctx, u, n, seed, a = 0.6, sp = 2400) { const r = rng(seed); for (let i = 0; i < n; i++) { const y = r() * H, len = 120 + r() * 400, x = ((r() * 1600 - u * sp * (0.6 + r())) % 1600 + 1600) % 1600 - 300; ctx.fillStyle = `rgba(255,255,255,${a * (0.3 + r() * 0.7)})`; ctx.fillRect(x, y, len, 3 + r() * 6); } }
// power aura: layered flame tongues around a figure (slow shape motion)
function aura(ctx, u, x, y, s, k = 1, col = '255,210,90') { k *= 0.55; if (k <= 0) return; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); glow(ctx, 0, -120, 200, col, 0.5 * k);
  for (let j = 0; j < 3; j++) { ctx.fillStyle = `rgba(${col},${(0.35 - j * 0.08) * k})`; ctx.beginPath(); const R = 110 + j * 26; for (let i = 0; i <= 24; i++) { const a = Math.PI + i / 24 * Math.PI, wob = Math.sin(u * 5 + i * 1.7 + j) * 16 + (i % 2 ? 26 : 0); const px = Math.cos(a) * (R * 0.7 + wob * 0.3), py = -120 + Math.sin(a) * (R * 1.3 + wob); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.lineTo(R * 0.7, 0); ctx.lineTo(-R * 0.7, 0); ctx.fill(); } ctx.restore(); }
// connected runner, side view: origin at foot level, hip at (0,-100); whole upper body leans forward from the hips
function runner(ctx, x, y, s, u, o = {}) {
  const { col = '#ffd25a', shorts = '#3aa86a', spd = 1, lean = 0.22, skin = '#8d5a3b', alpha = 1 } = o, L = 52, HIP = [0, -100];
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.scale(s, s); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const footAt = f => { f = ((f % 1) + 1) % 1; if (f < 0.4) return [lerp(46, -54, f / 0.4), 0]; const q = (f - 0.4) / 0.6; return [lerp(-54, 46, easeInOut(q)) - Math.sin(Math.PI * q) * 20, -Math.sin(Math.PI * Math.min(1, q * 1.4)) * 78]; };
  const leg = f => { const F = footAt(f), dx = F[0] - HIP[0], dy = F[1] - HIP[1], d = Math.min(2 * L - 1, Math.hypot(dx, dy)), th = Math.atan2(dy, dx), al = Math.acos(d / (2 * L)), kx = HIP[0] + Math.cos(th - al) * L, ky = HIP[1] + Math.sin(th - al) * L;
    ctx.strokeStyle = skin; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(HIP[0], HIP[1]); ctx.lineTo(kx, ky); ctx.lineTo(F[0], F[1]); ctx.stroke(); ctx.fillStyle = '#f4f4f8'; roundRect(ctx, F[0] - 8, F[1] - 9, 30, 12, 5); ctx.fill(); };
  const ph = u * 2.3 * spd;
  leg(ph + 0.5);
  ctx.fillStyle = shorts; roundRect(ctx, -24, -116, 48, 34, 12); ctx.fill();
  ctx.save(); ctx.translate(0, -104); ctx.rotate(lean);
  const arm = f => { const b = Math.sin(2 * Math.PI * f) * 0.95, ex = -Math.sin(b) * 38, ey = -84 + Math.cos(b) * 38, hx = ex + Math.sin(-b + 1.5) * 32, hy = ey - 26 + Math.cos(-b + 1.5) * 10; ctx.strokeStyle = skin; ctx.lineWidth = 13; ctx.beginPath(); ctx.moveTo(0, -84); ctx.lineTo(ex, ey); ctx.lineTo(hx, hy); ctx.stroke(); };
  arm(ph); ctx.fillStyle = col; roundRect(ctx, -22, -96, 44, 96, 18); ctx.fill(); ctx.fillStyle = 'rgba(0,0,0,0.12)'; roundRect(ctx, 6, -96, 16, 96, 10); ctx.fill();
  ctx.fillStyle = skin; ctx.fillRect(-7, -108, 14, 16); ctx.beginPath(); ctx.arc(2, -126, 22, 0, 6.283); ctx.fill(); arm(ph + 0.5); ctx.restore();
  leg(ph); ctx.restore();
}
function afterimages(ctx, u, x, y, s, dx, n, o = {}) { for (let i = n; i >= 1; i--) runner(ctx, x - dx * i, y, s, u - i * 0.03, { ...o, alpha: 0.12 + 0.08 * (n - i) / n }); runner(ctx, x, y, s, u, o); }
const stadiumBg = (ctx, u, seed, arms = 0.3) => { bgSky(ctx, ['#141a44', '#22285a', '#3a3a7a']); for (let i = 0; i < 4; i++) glow(ctx, 150 + i * 260, 260, 120, '255,250,230', 0.6); ctx.fillStyle = '#2e3266'; ctx.fillRect(0, 600, W, 700); massCrowd(ctx, u, { n: 1300, yFar: 620, yNear: 1280, sFar: 8, sNear: 46, seed, col: '#1a1e44', phones: 0.5, arms }); };
const trackFloor = (ctx, y0 = 1300) => { ctx.fillStyle = '#d86a4a'; ctx.fillRect(-100, y0, W + 200, H); ctx.fillStyle = 'rgba(255,255,255,0.6)'; for (let i = 0; i < 4; i++) ctx.fillRect(-100, y0 + 80 + i * 120, W + 200, 5); };



// ================================================================ 1. title
function vTitleH(ctx, u) {
  bgSky(ctx, ['#4a8ae0', '#9ac8f0', '#e8f4ff']); zoomB(ctx, 1 + u * 0.04, 540, 1400);
  balloonH(ctx, 540, 1000 - u * 40, 330 + u * 20, u);
  cityLayer(ctx, u, { base: 1500, seed: 5, hMin: 200, hMax: 520, wMin: 70, wMax: 140, gap: 8, col: '#5a6aa8', win: 'rgba(255,240,200,0.5)', winP: 0.4, ws: 7 });
  ctx.fillStyle = '#6a6a7a'; ctx.fillRect(0, 1500, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1720, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['What if ALL the helium', 'in the air went into', 'ONE balloon?'], 270, 0.1, { size: 84, out: OUT('title'), mark: { line: 0, from: 8, to: 11, color: '#ffd25a' } });
}

// ================================================================ 2. gather: helium streams out of the whole sky
function vGatherH(ctx, u) {
  space(ctx, u);
  const lon0 = NYC[0] + (1 - easeInOut(prog(u, 0, 3.6))) * 60, lat0 = 25 + easeInOut(prog(u, 0, 3.6)) * 15, cx = W / 2, cy = 1180, R = 500 + u * 30;
  globe(ctx, cx, cy, R, { lon0, lat0, t: u, ink: false });
  const v = gView(lon0, lat0), [kx, ky, kz] = v(...NYC), K = [cx + kx * R, cy + ky * R];
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const r = rng(4);
  for (let i = 0; i < 260; i++) { const a = r() * 6.283, d0 = R * (0.3 + r() * 1.0), f = R2(((u * 0.35 + r()) % 1)), d = d0 * (1 - easeIn2(f)), x = K[0] + Math.cos(a + f * 2) * d, y = K[1] + Math.sin(a + f * 2) * d * 0.8;
    ctx.fillStyle = 'rgba(255,190,240,0.85)'; ctx.beginPath(); ctx.arc(x, y, 4 + 3 * (1 - f), 0, 6.283); ctx.fill(); }
  if (kz > 0) glow(ctx, K[0], K[1], 50 + 60 * prog(u, 0.5, 3.6), '255,190,240', 0.9);
  ctx.restore();
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Air is ~0.0005% helium.', 'Worldwide, that’s ~3.7', 'billion tonnes'], 330, 0.1, { size: 82, out: OUT('gather') });
}

// ================================================================ 3. street POV: the balloon swells to fill the sky
function vInflateH(ctx, u) {
  const k = easeInOut(prog(u, 0, 3.6)); bgSky(ctx, [mixHex('#4a8ae0', '#3a4a8a', k * 0.5), mixHex('#9ac8f0', '#7a7ab8', k * 0.5), '#e8f4ff']);
  balloonH(ctx, 540, lerp(700, 300, k), lerp(120, 1500, k * k), u);
  ctx.fillStyle = `rgba(20,20,60,${0.35 * k})`; ctx.fillRect(0, 0, W, H);
  // street canyon in perspective
  ctx.fillStyle = mixHex('#5a6aa8', '#2a2e5a', k * 0.5); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(330, 700); ctx.lineTo(330, 1500); ctx.lineTo(0, 1920); ctx.fill(); ctx.beginPath(); ctx.moveTo(W, 0); ctx.lineTo(750, 700); ctx.lineTo(750, 1500); ctx.lineTo(W, 1920); ctx.fill();
  ctx.fillStyle = 'rgba(255,230,160,0.5)'; for (let i = 0; i < 12; i++) for (let j = 0; j < 4; j++) { const f = i / 12; ctx.fillRect(lerp(10, 300, f) + j * lerp(60, 6, f), lerp(200, 760, f) + j * 4, lerp(30, 4, f), lerp(40, 6, f)); ctx.fillRect(W - lerp(40, 306, f) - j * lerp(60, 6, f), lerp(200, 760, f) + j * 4, lerp(30, 4, f), lerp(40, 6, f)); }
  ctx.fillStyle = '#5a5a6a'; ctx.beginPath(); ctx.moveTo(330, 1500); ctx.lineTo(750, 1500); ctx.lineTo(W, 1920); ctx.lineTo(0, 1920); ctx.fill();
  for (let i = 0; i < 5; i++) person2(ctx, 260 + i * 140, 1800 + (i % 2) * 40, 200, { seed: i + 1 });
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Squeezed into one', 'balloon, it’s ~35 km', 'wide'], 330, 0.1, { size: 84, out: OUT('inflate') });
}

// ================================================================ 4. side-on altitude profile
function vScaleH(ctx, u) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0e1240'); g.addColorStop(0.45, '#2a3a9a'); g.addColorStop(1, '#9ac8f0'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  starsH(ctx, 60, 3, 0.5);
  const gy = 1700, kmPx = 1250 / 38, k = easeOut(prog(u, 0, 2.5));
  ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 2; ctx.font = `800 24px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left';
  for (let km = 0; km <= 35; km += 5) { const y = gy - km * kmPx; ctx.beginPath(); ctx.moveTo(60, y); ctx.lineTo(W, y); ctx.stroke(); ctx.fillText(`${km} km`, 64, y - 6); }
  ctx.fillStyle = '#ffd25a'; ctx.fillText('STRATOSPHERE', 64, gy - 20 * kmPx + 34);
  balloonH(ctx, 640, gy - 17.4 * kmPx * k - 1, 17.4 * kmPx * k, u);
  ctx.fillStyle = '#7a8ab8'; ctx.beginPath(); ctx.moveTo(60, gy); ctx.lineTo(200, gy - 8.85 * kmPx); ctx.lineTo(340, gy); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.moveTo(176, gy - 7.2 * kmPx); ctx.lineTo(200, gy - 8.85 * kmPx); ctx.lineTo(224, gy - 7.2 * kmPx); ctx.fill();
  ctx.font = `900 28px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('Everest', 200, gy + 40);
  const px = lerp(120, 420, prog(u, 0, 4)), py = gy - 11 * kmPx; ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(px, py, 36, 8, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(px - 6, py); ctx.lineTo(px - 18, py + 22); ctx.lineTo(px + 6, py); ctx.fill();
  ctx.font = `800 24px ${FONT}`; ctx.fillText('airliner', px, py - 18);
  ctx.fillStyle = '#4a7a5a'; ctx.fillRect(0, gy, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['~4x taller than Everest.', 'Its top pokes into', 'the stratosphere'], 300, 0.1, { size: 82, out: OUT('scale') });
}

// ================================================================ 5. the lift
function vLiftH(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.3, 1.0, 8); bgSky(ctx, ['#3a5ab0', '#8ab0e8', '#e8f4ff']); ctx.translate(sx, sy);
  balloonH(ctx, 540, -900, 1900, u);
  ctx.fillStyle = '#5a6a7a'; ctx.fillRect(0, 1650, W, H);
  const pts = []; for (let i = 0; i < 9; i++) pts.push([60 + i * 120, 1650]); cables(ctx, pts, [540, 960], 'rgba(255,255,255,0.9)', 8);
  for (const p of pts) { ctx.fillStyle = '#8a90a8'; ctx.fillRect(p[0] - 30, 1640, 60, 30); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.3, OUT('lift'), ['NET LIFT ~1.4 BILLION t', 'most of the balloon sits in thin air'], 520, '#ffd25a', 92);
}

// ================================================================ 6. helicopter POV: hook a skyscraper
function vHookH(ctx, u) {
  bgSky(ctx, ['#4a8ae0', '#9ac8f0', '#e8f4ff']); const bob = Math.sin(u * 1.6) * 8; ctx.translate(0, bob); zoomB(ctx, 1 + u * 0.05, 540, 1100);
  cityLayer(ctx, u, { base: 1750, seed: 21, hMin: 200, hMax: 600, wMin: 70, wMax: 150, gap: 6, col: '#6a7ab8', win: 'rgba(255,240,200,0.5)', winP: 0.4, ws: 7 });
  towerH(ctx, 540, 1750, 1.1);
  const drop = easeOut(prog(u, 0.4, 2.2)); const top = [540, lerp(-200, 200, drop)];
  cables(ctx, [[430, 1750 - 300 * 1.1 * drop], [650, 1750 - 300 * 1.1 * drop], [480, 1750 - 680 * 1.1 * drop], [600, 1750 - 680 * 1.1 * drop]], top, 'rgba(255,255,255,0.9)', 6);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.strokeStyle = 'rgba(30,30,60,0.5)'; ctx.lineWidth = 30; ctx.beginPath(); ctx.moveTo(0, 1920); ctx.lineTo(220, 1640); ctx.lineTo(860, 1640); ctx.lineTo(W, 1920); ctx.stroke();
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Now tie it to the', 'Empire State Building', '(~330,000 t)'], 330, 0.1, { size: 84, out: OUT('hook') });
}

// ================================================================ 7. the rip (slow motion from the street)
function vRipH(ctx, u) {
  const ut = tm(u, 1.0, 2.8, 0.35), d = Math.max(0, ut - 1), [sx, sy] = shakeOffset(u, 1.0, 2.0, 26);
  bgSky(ctx, ['#4a8ae0', '#9ac8f0', '#e8f4ff']); ctx.translate(sx, sy); zoomB(ctx, 1.05, 540, 1500);
  cityLayer(ctx, u, { base: 1600, seed: 31, hMin: 200, hMax: 500, wMin: 70, wMax: 140, gap: 6, col: '#7a8ab8', win: 'rgba(255,240,200,0.5)', winP: 0.4, ws: 7, x0: -80, x1: 330 });
  cityLayer(ctx, u, { base: 1600, seed: 32, hMin: 200, hMax: 500, wMin: 70, wMax: 140, gap: 6, col: '#7a8ab8', win: 'rgba(255,240,200,0.5)', winP: 0.4, ws: 7, x0: 760, x1: 1160 });
  const lift = d * d * 260 + d * 60;
  ctx.fillStyle = '#6a5a5a'; ctx.fillRect(330, 1600 - lift, 430, 220);   // torn-out foundation block
  towerH(ctx, 545, 1600 - lift, 0.9);
  cables(ctx, [[460, 1600 - lift - 270], [630, 1600 - lift - 270]], [545, -400], 'rgba(255,255,255,0.9)', 6);
  ctx.fillStyle = '#5a5a6a'; ctx.fillRect(-60, 1600, 390, H); ctx.fillRect(760, 1600, 400, H);
  if (d > 0) { ctx.fillStyle = '#2a2040'; ctx.fillRect(330, 1600, 430, 400); dustBlast(ctx, 545, 1620, d, 7, { col: '#c8b8a8' }); debrisAtCam(ctx, 545, 1600, d, 8, 40, '#6a5a5a'); }
  if (u > 1 && u < 1.1) { ctx.fillStyle = 'rgba(255,248,232,0.8)'; ctx.fillRect(-60, -60, W + 120, H + 120); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 1.2, OUT('rip'), ['RIPPED OUT', 'using ~0.02% of the lift'], 470, '#ffd25a', 120);
}

// ================================================================ 8. POV from inside the tower: the city falls away
function vRideH(ctx, u) {
  const k = easeOut(prog(u, 0, 3.6)); bgSky(ctx, ['#4a7ad8', '#8ab8f0', '#d8ecff']);
  const s = lerp(1.0, 0.12, k), gy = lerp(1500, 1180, k);
  ctx.save(); ctx.translate(540, gy); ctx.scale(s, s); ctx.translate(-540, -1500);
  ctx.fillStyle = '#5a8a6a'; ctx.fillRect(-6000, 1500, 13000, 6000); ctx.fillStyle = '#3a7ab8'; ctx.fillRect(-6000, 1500, 4800, 6000); ctx.fillRect(2800, 1500, 4000, 6000);
  cityLayer(ctx, u, { base: 1500, seed: 41, hMin: 120, hMax: 500, wMin: 60, wMax: 130, gap: 6, col: '#7a8ab8', win: 'rgba(255,240,200,0.5)', winP: 0.4, ws: 7, x0: -1200, x1: 2800 });
  ctx.restore();
  for (let i = 0; i < 6; i++) { const y = ((i * 380 + u * 1400) % 2300) - 200; puff(ctx, (i * 397) % W, y, 120, '#ffffff', 0.5); }
  // window frame
  ctx.fillStyle = '#c8ccdc'; ctx.fillRect(0, 0, W, 220); ctx.fillRect(0, 1700, W, 220); ctx.fillRect(0, 0, 90, H); ctx.fillRect(W - 90, 0, 90, H); ctx.fillRect(520, 0, 40, H);
  ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.beginPath(); ctx.moveTo(90, 220); ctx.lineTo(400, 220); ctx.lineTo(90, 900); ctx.fill();
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Up at ~250 km/h, until', 'it floats a few km', 'above the city'], 330, 0.1, { size: 82, out: OUT('ride') });
}

// ================================================================ 9. from orbit: the shadow
function vShadowH(ctx, u) {
  const M = mapRegion(ctx, W / 2, 1150, lerp(7, 5.5, easeInOut(prog(u, 0, 4))), NYC[0], NYC[1] - 0.15);
  const c = M.P(...NYC), r = 17.4 * M.R / 6371;
  ctx.fillStyle = 'rgba(20,16,60,0.5)'; ctx.beginPath(); ctx.arc(c[0] + r * 0.25, c[1] + r * 0.2, r, 0, 6.283); ctx.fill();
  ctx.globalAlpha = 0.85; balloonH(ctx, c[0], c[1], r, u); ctx.globalAlpha = 1;
  cityDot(ctx, M.P(-74.17, 40.73), 'Newark', '#ffffff', 30, -20); cityDot(ctx, M.P(-73.45, 40.8), 'Long Island', '#ffffff', 30, -20);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Seen from above, its', 'shadow covers ~950 km²,', 'more than all of NYC'], 330, 0.1, { size: 82, out: OUT('shadow') });
}

// ================================================================ 10. more: cables to every building
function vMoreH(ctx, u) {
  bgSky(ctx, ['#3a5ab0', '#8ab0e8', '#e8f4ff']); zoomB(ctx, 1.08 - u * 0.02, 540, 1200);
  balloonH(ctx, 540, -1100, 1800, u);
  cityLayer(ctx, u, { base: 1500, seed: 51, hMin: 250, hMax: 800, wMin: 60, wMax: 130, gap: 4, col: '#6a7ab8', win: 'rgba(255,240,200,0.55)', winP: 0.45, ws: 7 });
  const n = Math.floor(easeOut(prog(u, 0.3, 2.6)) * 30), r = rng(52), pts = []; for (let i = 0; i < n; i++) pts.push([r() * W, 1500 - 250 - r() * 500]);
  cables(ctx, pts, [540, 700], 'rgba(255,255,255,0.75)', 3);
  ctx.fillStyle = '#5a5a6a'; ctx.fillRect(0, 1500, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['It could lift ~4,000 of', 'those. So hook up every', 'building in New York'], 330, 0.1, { size: 82, out: OUT('more') });
}

// ================================================================ 11. the whole city tears loose
function vCityH(ctx, u) {
  const ut = tm(u, 1.0, 3.0, 0.4), d = Math.max(0, ut - 1), [sx, sy] = shakeOffset(u, 1.0, 3.2, 34);
  bgSky(ctx, ['#3a4ab0', '#8a9ae0', '#ffd8c8']); ctx.translate(sx, sy); zoomB(ctx, 1.02 + u * 0.03, 540, 1300);
  balloonH(ctx, 540, -1200 - d * 60, 1800, u);
  const lift = d * d * 120 + d * 40;
  ctx.fillStyle = '#6a5a5a'; ctx.fillRect(-100, 1500 - lift, W + 200, 160);
  cityLayer(ctx, u, { base: 1500 - lift, seed: 51, hMin: 250, hMax: 800, wMin: 60, wMax: 130, gap: 4, col: '#6a7ab8', win: 'rgba(255,240,200,0.55)', winP: 0.45, ws: 7 });
  const r = rng(53); const pts = []; for (let i = 0; i < 30; i++) pts.push([r() * W, 1500 - lift - 250 - r() * 500]); cables(ctx, pts, [540, 600 - d * 60], 'rgba(255,255,255,0.75)', 3);
  ctx.fillStyle = '#2a2040'; ctx.fillRect(-100, 1500 + 160 - lift, W + 200, lift + 10);
  if (d > 0) { for (let i = 0; i < 6; i++) { const x = 90 + i * 180, h = Math.min(500, d * 700) * (0.6 + 0.4 * Math.sin(i * 2)); ctx.fillStyle = 'rgba(140,210,255,0.8)'; ctx.fillRect(x - 10, 1660 - h, 20, h); puff(ctx, x, 1660 - h, 40, '#d8f0ff', 0.8); }
    dustBlast(ctx, 300, 1680, d, 9, { col: '#c8b8a8' }); dustBlast(ctx, 800, 1680, d, 10, { col: '#c8b8a8' }); }
  ctx.fillStyle = '#4a4a5a'; ctx.fillRect(-100, 1700, W + 200, H);
  if (u > 1 && u < 1.1) { ctx.fillStyle = 'rgba(255,248,232,0.8)'; ctx.fillRect(-60, -60, W + 120, H + 120); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (u < 1) { scrim(ctx, 640, 0.55); say(ctx, u, ['Pull...'], 330, 0.1, { size: 96, out: 0.95 }); }
  stampB(ctx, u, 1.2, OUT('city'), ['~1 BILLION t OF CITY', 'torn from the bedrock'], 470, '#ffd25a', 104);
}

// ================================================================ 12. aerial: what's left behind
function vPitsH(ctx, u) {
  ctx.fillStyle = '#3a7ab8'; ctx.fillRect(0, 0, W, H); zoomB(ctx, 1.05 + u * 0.04, 540, 1100);
  ctx.fillStyle = '#7a6a5a'; ctx.beginPath(); ctx.moveTo(380, 0); ctx.lineTo(720, 0); ctx.lineTo(760, 1900); ctx.lineTo(500, 1900); ctx.fill();   // island outline
  ctx.fillStyle = '#6a8a5a'; ctx.fillRect(0, 0, 260, H); ctx.fillRect(860, 0, 220, H);
  const r = rng(61); for (let i = 0; i < 70; i++) { const y = r() * 1900, x = lerp(400, 730, r()) + y * 0.02; ctx.fillStyle = '#2a2040'; ctx.fillRect(x - 18, y - 18, 36 + r() * 20, 36 + r() * 20); }
  for (let side = 0; side < 2; side++) for (let i = 0; i < 5; i++) { const y = 200 + i * 360, x0 = side ? 860 : 260, x1 = side ? 740 : 410, f = R2(prog(u, 0.3 + i * 0.2, 2.5 + i * 0.2));
    ctx.strokeStyle = 'rgba(140,210,255,0.85)'; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(lerp(x0, x1, f), y + 20 * f); ctx.stroke(); if (f > 0.9) puff(ctx, x1, y + 20, 50, '#e8f6ff', 0.8); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Left behind: torn pipes,', 'open subway tunnels,', 'rivers pouring in'], 330, 0.1, { size: 82, out: OUT('pits') });
}

// ================================================================ 13. the wind takes it: drift map
function vDriftH(ctx, u) {
  const M = mapRegion(ctx, W / 2, 1150, lerp(0.15, 0.125, easeInOut(prog(u, 0, 4))), -38, 46);
  const path = []; for (let f = 0; f <= 1.0001; f += 0.02) path.push([lerp(NYC[0], -5, f), NYC[1] + Math.sin(f * Math.PI) * 6 + f * 8]);
  const k = easeInOut(prog(u, 0.3, 3.6)), n = Math.max(1, Math.floor(k * (path.length - 1)));
  ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 8; ctx.setLineDash([22, 14]); ctx.beginPath(); for (let i = 0; i <= n; i++) { const p = M.P(...path[i]); i ? ctx.lineTo(...p) : ctx.moveTo(...p); } ctx.stroke(); ctx.setLineDash([]);
  const p = M.P(...path[n]); balloonH(ctx, p[0], p[1], 24, u);
  cityDot(ctx, M.P(...NYC), 'New York', '#ffffff', 30, 18); cityDot(ctx, M.P(-0.13, 51.51), 'London', '#ffffff', 30, 18);
  ctx.font = `900 44px ${FONT}`; ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff'; ctx.lineWidth = 8; ctx.strokeStyle = 'rgba(20,16,50,0.7)'; const tt = `DAY ${Math.max(0, k * 7).toFixed(0)}`; ctx.strokeText(tt, 540, 1640); ctx.fillText(tt, 540, 1640);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['It drifts east, dragging', 'towers over Long Island.', 'Europe in ~a week'], 330, 0.1, { size: 80, out: OUT('drift') });
}

// ================================================================ 14. final: a city hanging over the ocean at sunset
function vFinalH(ctx, u) {
  bgSky(ctx, ['#3a3a8a', '#c87ab8', '#ffc890']); zoomB(ctx, 1.08 - u * 0.03, 540, 1100);
  glow(ctx, 540, 1450, 400, '255,210,150', 0.6);
  balloonH(ctx, 540, -300, 1250, u);
  sea(ctx, u, 1450, ['#5a6ab8', '#3a4a9a']);
  const y0 = 1260 + Math.sin(u * 0.8) * 10; ctx.fillStyle = '#6a5a5a'; ctx.fillRect(140, y0, 800, 60);
  cityLayer(ctx, u, { base: y0, seed: 71, hMin: 120, hMax: 420, wMin: 40, wMax: 90, gap: 3, col: '#4a4a8a', win: 'rgba(255,220,150,0.6)', winP: 0.5, ws: 6, x0: 150, x1: 920 });
  const r = rng(72), pts = []; for (let i = 0; i < 26; i++) pts.push([170 + r() * 740, y0 - 100 - r() * 300]); cables(ctx, pts, [540, 950], 'rgba(255,255,255,0.7)', 3);
  ctx.fillStyle = 'rgba(40,30,80,0.25)'; ctx.beginPath(); ctx.ellipse(540, 1560, 420, 30, 0, 0, 6.283); ctx.fill();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 720, 0.6);
  say(ctx, u, ['All the helium in the', 'sky, and it could steal', 'a whole city'], 330, 0.5, { size: 82, out: OUT('final') });
  ctx.font = `700 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'center'; ctx.fillText('Hypothetical: unbreakable balloon and cables', 540, 1790);
}

// ================================================================ tsunami toolkit
let _OC = null;
function ocx() { if (!_OC) { _OC = document.createElement('canvas'); _OC.width = W; _OC.height = H; } const g = _OC.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.filter = 'none'; g.clearRect(0, 0, W, H); return g; }
function gProj(v, cx, cy, R) { return ([lo, la]) => { let [x, y, z] = v(lo, la); if (z < 0) { const m = Math.hypot(x, y) || 1; x /= m; y /= m; } return [cx + x * R, cy + y * R]; }; }
function discsGlobe(g, P, srcs, d) { g.beginPath(); for (const s of srcs) { for (let b = 0; b <= 6.3; b += 0.06) { const p = P(dest(s[0], s[1], b, d)); b ? g.lineTo(...p) : g.moveTo(...p); } g.closePath(); } }
function landGlobe(g, P, v) { g.beginPath(); for (const poly of LAND) { let hid = 0; for (const [lo, la] of poly) if (v(lo, la)[2] < 0) hid++; if (hid > poly.length * 0.3 || poly.some(([lo, la]) => la < -60)) continue;
  poly.forEach((p, i) => i ? g.lineTo(...P(p)) : g.moveTo(...P(p))); g.closePath(); } }
// whole-ocean tsunami from orbit: passed water tinted, a bright front band, land masked out
function tsunamiGlobe(ctx, v, cx, cy, R, srcs, dRad, band = 0.035) {
  if (dRad <= 0) return; const P = gProj(v, cx, cy, R);
  let g = ocx(); g.fillStyle = '#bfe8ff'; discsGlobe(g, P, srcs, dRad); g.fill('nonzero');
  g.globalCompositeOperation = 'destination-out'; landGlobe(g, P, v); g.fill('nonzero'); g.beginPath(); g.rect(0, 0, W, H); g.arc(cx, cy, R, 2 * Math.PI, 0, true); g.fill();
  ctx.save(); ctx.globalAlpha = 0.22; ctx.drawImage(_OC, 0, 0); ctx.restore();
  g = ocx(); g.fillStyle = '#ffffff'; discsGlobe(g, P, srcs, dRad); g.fill('nonzero');
  g.globalCompositeOperation = 'destination-out'; discsGlobe(g, P, srcs, Math.max(0, dRad - band)); g.fill('nonzero'); landGlobe(g, P, v); g.fill('nonzero'); g.beginPath(); g.rect(0, 0, W, H); g.arc(cx, cy, R, 2 * Math.PI, 0, true); g.fill();
  ctx.save(); ctx.filter = 'blur(14px)'; ctx.globalAlpha = 0.9; ctx.drawImage(_OC, 0, 0); ctx.filter = 'none'; ctx.globalAlpha = 1; ctx.drawImage(_OC, 0, 0); ctx.restore();
}

// ================================================================ action kit
const tm = (u, a, b, f) => (u < a ? u : u < b ? a + (u - a) * f : a + (b - a) * f + (u - b));   // slow-motion time remap
function puff(ctx, x, y, r, col, a = 1) { if (r <= 0) return; const g = ctx.createRadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.addColorStop(0, mixHex(col, '#ffffff', 0.25)); g.addColorStop(1, col);
  ctx.globalAlpha = a; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); ctx.globalAlpha = 1; }
function dustBlast(ctx, x, y, dt, seed, o = {}) {   // a rolling dust cloud that grows toward the camera
  const { n = 40, spread = 700, col = '#b8a090', up = 300, life = 3 } = o; if (dt <= 0) return; const r = rng(seed);
  for (let i = 0; i < n; i++) { const a = -Math.PI * r(), sp = 0.3 + r() * 0.7, k = 1 - Math.exp(-dt * 2.2), px = x + Math.cos(a) * spread * sp * k * 1.3, py = y + Math.sin(a) * up * sp * k;
    puff(ctx, px, py, (40 + r() * 70) * (0.5 + k * 1.6), mixHex(col, '#6a5a50', r() * 0.5), 0.9 * R2(1 - dt / life)); } }
function debrisAtCam(ctx, x, y, dt, seed, n = 40, col = '#3a3030') {   // chunks that fly outward and swell as if toward the lens
  if (dt <= 0) return; const r = rng(seed); ctx.fillStyle = col;
  for (let i = 0; i < n; i++) { const a = r() * 6.283, sp = 300 + r() * 900, d = sp * dt, sc = 1 + dt * (1 + r() * 3), px = x + Math.cos(a) * d, py = y + Math.sin(a) * d * 0.7 + 400 * dt * dt, s = (6 + r() * 12) * sc;
    if (px < -100 || px > W + 100 || py > H + 100) continue; ctx.save(); ctx.translate(px, py); ctx.rotate(dt * (4 + r() * 8) + i); ctx.fillRect(-s / 2, -s / 3, s, s * 0.66); ctx.restore(); } }
function carSide(ctx, x, y, s, col, rot = 0, dir = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * dir, s);
  ctx.fillStyle = col; roundRect(ctx, -80, -46, 160, 34, 12); ctx.fill(); roundRect(ctx, -46, -74, 86, 34, 14); ctx.fill();
  ctx.fillStyle = '#bfe8ff'; roundRect(ctx, -38, -68, 34, 24, 6); ctx.fill(); roundRect(ctx, 2, -68, 30, 24, 6); ctx.fill();
  ctx.fillStyle = '#16161e'; ctx.beginPath(); ctx.arc(-46, -10, 15, 0, 6.283); ctx.arc(48, -10, 15, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#ffe9a0'; ctx.fillRect(74, -40, 8, 8); ctx.fillStyle = '#ff3a3a'; ctx.fillRect(-82, -40, 6, 8); ctx.restore(); }
function carRear(ctx, x, y, s, col, toward = false) { const w = 150 * s, h = 80 * s; ctx.fillStyle = col; roundRect(ctx, x - w / 2, y - h, w, h, 14 * s); ctx.fill();
  ctx.fillStyle = 'rgba(20,24,40,0.6)'; roundRect(ctx, x - w * 0.36, y - h * 0.95, w * 0.72, h * 0.4, 8 * s); ctx.fill();
  ctx.fillStyle = toward ? '#fff6d0' : '#ff2a2a'; ctx.fillRect(x - w * 0.46, y - h * 0.45, w * 0.16, h * 0.14); ctx.fillRect(x + w * 0.3, y - h * 0.45, w * 0.16, h * 0.14);
  if (s > 0.12) glow(ctx, x, y - h * 0.4, w * 0.8, toward ? '255,240,200' : '255,60,40', 0.25); }
function palm(ctx, x, base, h, sway = 0) { ctx.strokeStyle = '#2a1a24'; ctx.lineWidth = h * 0.035; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, base); ctx.quadraticCurveTo(x + h * 0.08, base - h * 0.5, x + sway, base - h); ctx.stroke();
  ctx.lineWidth = h * 0.025; for (let i = 0; i < 7; i++) { const a = -Math.PI + i * Math.PI / 6 + sway * 0.002; ctx.beginPath(); ctx.moveTo(x + sway, base - h); ctx.quadraticCurveTo(x + sway + Math.cos(a) * h * 0.2, base - h - h * 0.12, x + sway + Math.cos(a) * h * 0.32, base - h + Math.abs(Math.sin(a)) * h * 0.05 + h * 0.08); ctx.stroke(); } }
const CARCOL = ['#e63946', '#3a86ff', '#ffbe0b', '#f1f1f1', '#2ec4b6', '#8338ec', '#fb5607', '#16161e'];

// ================================================================ 1. hook: LA at golden hour
function vWave(ctx, u) {
  const vy = 860, [sx, sy] = shakeOffset(u, 0.4, 4, 18);
  bgSky(ctx, ['#3a4a8a', '#d07a6a', '#ffb07a']); ctx.translate(sx, sy);
  cityLayer(ctx, u, { base: vy + 6, seed: 5, hMin: 60, hMax: 300, wMin: 30, wMax: 80, gap: 5, col: '#6a3a5a', win: 'rgba(255,220,160,0.5)', winP: 0.3, ws: 4 });
  const zc = lerp(16, -3, easeIn2(prog(u, 0.2, 3.6))), disp = z => { const d = (z - zc) / 2.6; return Math.exp(-d * d) * Math.cos((z - zc) * 1.3) * 300; };
  const Zs = []; for (let z = 1; z < 45; z *= 1.04) Zs.push(z);
  const edge = (z, side) => { const s = 1 / z; return [W / 2 + side * 560 * s, vy + 900 * s - disp(z) * Math.min(1, s * 4)]; };
  ctx.fillStyle = '#4a3a4a'; ctx.beginPath(); Zs.forEach((z, i) => { const [x, y] = edge(z, -1); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); [...Zs].reverse().forEach(z => ctx.lineTo(...edge(z, 1))); ctx.fill();
  ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 6; ctx.beginPath(); Zs.forEach((z, i) => { const s = 1 / z, y = vy + 900 * s - disp(z) * Math.min(1, s * 4); i ? ctx.lineTo(W / 2, y) : ctx.moveTo(W / 2, y); }); ctx.stroke();
  const cars = []; for (let lane = -2; lane <= 2; lane++) { if (lane === 0) continue; for (let z = 1.25; z < 18; z *= 1.32) cars.push([lane, z * (1 + ((lane * 13 + Math.floor(z * 9)) % 5) * 0.04)]); }
  cars.sort((a, b) => b[1] - a[1]);
  for (const [lane, z] of cars) { const s = 1 / z, x = W / 2 + (lane - Math.sign(lane) * 0.5) * 230 * s, y = vy + 900 * s - disp(z) * Math.min(1, s * 4) - Math.abs(disp(z)) * s * 0.4;
    carRear(ctx, x, y, s * 1.6, CARCOL[(lane + 3 + Math.floor(z * 3)) % 8], lane < 0); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  bigNum(ctx, u, 'M10', 330, 0.2, { size: 190, color: '#ffd25a', out: 1.9 });
  say(ctx, u, ['The ground rolls', 'like an ocean wave'], 230, 2.0, { size: 88, out: OUT('wave') });
}

function vOverpass(ctx, u) {
  const brk = 1.2, vt = tm(u, brk, 4.6, 0.35), fdt = Math.max(0, vt - brk), drop = Math.min(700, 0.5 * 2400 * fdt * fdt), landed = drop >= 700;
  const landAt = brk + Math.sqrt(700 * 2 / 2400) / 0.35, ldt = u - landAt;
  const [sx, sy] = shakeOffset(u, 0, 5.4, 10 + (ldt > 0 ? 30 * Math.exp(-ldt * 2) : 0));
  bgSky(ctx, ['#1e3a5a', '#2a7a8a', '#ffa06a']); ctx.translate(sx, sy);
  glow(ctx, 820, 900, 380, '255,190,120', 0.6);
  cityLayer(ctx, u, { base: 1300, seed: 7, hMin: 120, hMax: 520, wMin: 50, wMax: 120, gap: 8, col: '#1e3048', win: 'rgba(255,220,160,0.5)', winP: 0.35, ws: 6 });
  ctx.fillStyle = '#3a3440'; ctx.fillRect(0, 1700, W, H);
  // columns
  ctx.fillStyle = '#8a8690'; for (const x of [60, 300, 760, 1000]) ctx.fillRect(x - 28, 1060, 56, 640);
  const deck = (x0, x1, y, rot = 0, px = x0) => { ctx.save(); ctx.translate(px, y); ctx.rotate(rot); ctx.translate(-px, -y); ctx.fillStyle = '#b0acb6'; ctx.fillRect(x0, y, x1 - x0, 70); ctx.fillStyle = '#7a7680'; ctx.fillRect(x0, y + 54, x1 - x0, 16);
    ctx.fillStyle = '#d0ccd6'; ctx.fillRect(x0, y - 18, x1 - x0, 18); ctx.restore(); };
  deck(-60, 300, 1000); deck(760, 1140, 1000);
  const rot = landed ? 0.12 : fdt * 0.08;
  ctx.save(); ctx.translate(530, 1000 + drop); ctx.rotate(rot); ctx.translate(-530, -1000); deck(300, 760, 1000);
  [[380, '#e63946'], [560, '#3a86ff'], [700, '#ffbe0b']].forEach(([x, c], i) => { const slide = landed ? Math.min(80, (u - landAt) * 120) * (i % 2 ? 1 : -1) : 0, flip = !landed ? fdt * (i - 1) * 0.6 : (i - 1) * 0.5;
    carSide(ctx, x + slide, 982 - (landed ? 0 : fdt * 60 * (i % 2)), 0.9, c, flip); });
  ctx.restore();
  // cars that stop at the brink
  carSide(ctx, lerp(-100, 210, easeOut(R2(u / 1.4))), 982, 0.9, '#2ec4b6', u > brk ? Math.sin(u * 8) * 0.05 + 0.08 : 0);
  carSide(ctx, lerp(W + 100, 870, easeOut(R2(u / 1.4))), 982, 0.9, '#f1f1f1', 0, -1);
  if (u > brk && !landed) { const r = rng(2); ctx.fillStyle = '#9a96a0'; for (let i = 0; i < 16; i++) { const x = 300 + r() * 460, y = 1070 + drop * (0.6 + r() * 0.6); ctx.fillRect(x, y, 20 + r() * 30, 14 + r() * 20); } }
  if (ldt > 0) { dustBlast(ctx, 530, 1700, ldt * 0.6, 5, { n: 46, spread: 900, up: 700, col: '#c8b0a0', life: 3 }); debrisAtCam(ctx, 530, 1600, ldt * 0.6, 9, 50, '#5a5058'); }
  flash(ctx, u, landAt, 0.3);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['Every freeway', 'bridge is tested.', 'Many fall'], 230, 0.15, { size: 84, out: OUT('overpass') });
}

function vCrack(ctx, u) {
  const vy = 980, p = easeIn2(prog(u, 0.3, 1.5)), shear = easeOut(R2((u - 1.5) / 0.25)) * 240, [sx, sy] = shakeOffset(u, 0.3, 4, 16 + (u > 1.5 ? 20 : 0));
  bgSky(ctx, ['#3a5a9a', '#e8a06a', '#ffd6a0']); ctx.translate(sx, sy);
  mountainsS(ctx, vy, 3, '#8a6a7a', 160);
  const crackX = y => W / 2 + 40 + (y - vy) * 0.18 + Math.sin(y * 0.03) * 14;
  const world = () => { ctx.fillStyle = '#d0a070'; ctx.fillRect(-300, vy, W + 600, H); ctx.fillStyle = '#4a4048'; ctx.beginPath(); ctx.moveTo(W / 2 - 30, vy); ctx.lineTo(W / 2 + 30, vy); ctx.lineTo(W + 500, H); ctx.lineTo(-500, H); ctx.fill();
    ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 10; ctx.setLineDash([60, 50]); ctx.beginPath(); ctx.moveTo(W / 2, vy); ctx.lineTo(W / 2, H); ctx.stroke(); ctx.setLineDash([]);
    const r = rng(4); for (let i = 0; i < 14; i++) { const y = vy + 30 + r() * 900, x = r() < 0.5 ? r() * 200 : W - r() * 200; ctx.fillStyle = '#7a8a4a'; ctx.beginPath(); ctx.arc(x, y, 14 + (y - vy) * 0.05, 0, 6.283); ctx.fill(); } };
  const half = (right, off) => { ctx.save(); ctx.beginPath(); ctx.moveTo(crackX(vy), vy); for (let y = vy; y <= H; y += 30) ctx.lineTo(crackX(y), y);
    ctx.lineTo(right ? W + 600 : -600, H); ctx.lineTo(right ? W + 600 : -600, vy); ctx.closePath(); ctx.clip(); ctx.translate(off, 0); world(); ctx.restore(); };
  half(false, 0); half(true, shear);
  const yEnd = lerp(vy, H, p); ctx.strokeStyle = '#1a1014'; ctx.lineWidth = 14 + (u > 1.5 ? 30 : 0); ctx.beginPath(); ctx.moveTo(crackX(vy), vy); for (let y = vy; y <= yEnd; y += 30) ctx.lineTo(crackX(y) + shear * 0.5, y); ctx.stroke();
  if (u > 0.3 && u < 1.6) { const tip = [crackX(yEnd), yEnd]; dustBlast(ctx, tip[0], tip[1], 0.4, Math.floor(u * 10), { n: 10, spread: 200, up: 160, col: '#c8a080', life: 1 }); }
  if (u > 1.5) { for (let k = 0; k < 6; k++) { const y = vy + 100 + k * 150; dustBlast(ctx, crackX(y) + shear * 0.5, y, (u - 1.5) * 0.7, k + 20, { n: 8, spread: 300, up: 260, col: '#c8a080', life: 2.5 }); } debrisAtCam(ctx, crackX(1700), 1700, (u - 1.5) * 0.6, 4, 30, '#5a4038'); }
  // a car skids to a stop at the edge
  const k = easeOut(R2((u - 0.6) / 1.6)), cy = lerp(1050, 1560, k), cs = lerp(0.3, 1.5, k);
  ctx.save(); ctx.translate(W / 2 - 140 * cs * 0.6, cy); ctx.rotate(k > 0.7 ? (k - 0.7) * 1.2 : 0); carRear(ctx, 0, 0, cs, '#e63946', true); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['The ground rips open', 'and lurches sideways'], 230, 0.15, { size: 84, out: OUT('crack') });
}

function mountainsS(ctx, base, seed, col, amp) { const r = rng(seed); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-50, base); let x = -50; while (x < W + 50) { const w = 140 + r() * 160; ctx.lineTo(x + w / 2, base - amp * (0.4 + r() * 0.6)); x += w; ctx.lineTo(x, base - r() * amp * 0.2); } ctx.lineTo(W + 50, base); ctx.fill(); }

function crane(ctx, x, base, s, rot, col) { ctx.save(); ctx.translate(x, base); ctx.rotate(rot); ctx.scale(s, s); ctx.strokeStyle = col; ctx.lineWidth = 22; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-90, 0); ctx.lineTo(-70, -520); ctx.moveTo(90, 0); ctx.lineTo(70, -520); ctx.moveTo(-80, -260); ctx.lineTo(80, -260); ctx.moveTo(-90, 0); ctx.lineTo(70, -520); ctx.stroke();
  ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(-420, -520); ctx.lineTo(260, -520); ctx.stroke(); ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(0, -700); ctx.lineTo(-420, -520); ctx.moveTo(0, -700); ctx.lineTo(260, -520); ctx.moveTo(0, -700); ctx.lineTo(0, -520); ctx.stroke(); ctx.restore(); }

function sea(ctx, u, hy, cols, swell = null, seed = 1) {
  const g = ctx.createLinearGradient(0, hy, 0, H); g.addColorStop(0, cols[0]); g.addColorStop(1, cols[1]); ctx.fillStyle = g; ctx.fillRect(0, hy, W, H - hy);
  const r = rng(seed);
  for (let j = 0; j < 40; j++) { const q = (j + 1) / 40, y0 = hy + (H - hy) * q * q, n = 6 + Math.floor(q * 8);
    for (let i = 0; i < n; i++) { const x = ((r() * W + u * 30 * (0.5 + q)) % (W + 100)) - 50, lift = swell ? swell(x / W, q) : 0, w = 20 + q * 120;
      ctx.strokeStyle = `rgba(255,255,255,${0.12 + q * 0.25})`; ctx.lineWidth = 1 + q * 4; ctx.beginPath(); ctx.moveTo(x - w, y0 - lift); ctx.quadraticCurveTo(x, y0 - lift - 3 - q * 8, x + w, y0 - lift); ctx.stroke(); } }
}
// a breaking wave wall seen side-on; front edge at x moving left, height h, base y

function waveWall(ctx, u, x, base, h, seed = 3, col = '#1f7fb0') {
  if (h <= 0) return;
  const g = ctx.createLinearGradient(0, base - h, 0, base); g.addColorStop(0, '#7fd4f0'); g.addColorStop(0.35, col); g.addColorStop(1, '#0f4f7a');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x + h * 0.9, base); ctx.lineTo(x, base);
  ctx.quadraticCurveTo(x - h * 0.05, base - h * 0.6, x + h * 0.05, base - h * 0.95); ctx.quadraticCurveTo(x - h * 0.25, base - h * 1.05, x - h * 0.32, base - h * 0.82);
  ctx.quadraticCurveTo(x - h * 0.05, base - h * 1.25, x + h * 0.6, base - h * 1.05); ctx.lineTo(W + 600, base - h * 0.95); ctx.lineTo(W + 600, base); ctx.fill();
  const r = rng(seed); for (let i = 0; i < 26; i++) { const a = r() * 3.1, rr = h * (0.08 + r() * 0.12);
    puff(ctx, x - h * 0.2 + Math.cos(a) * h * 0.35 + Math.sin(u * 3 + i) * 8, base - h * 0.95 - Math.sin(a) * h * 0.2, rr, '#e8f6fc', 0.85); }
  for (let i = 0; i < 40; i++) { const px = x - r() * h * 0.6, py = base - h * (1 + r() * 0.4) - ((u * 200 * (0.5 + r())) % (h * 0.5)); puff(ctx, px, py, 4 + r() * 10, '#ffffff', 0.6); }
}

function dest(lon, lat, brg, d) { const D = Math.PI / 180, p1 = lat * D, l1 = lon * D;
  const p2 = Math.asin(Math.sin(p1) * Math.cos(d) + Math.cos(p1) * Math.sin(d) * Math.cos(brg));
  const l2 = l1 + Math.atan2(Math.sin(brg) * Math.sin(d) * Math.cos(p1), Math.cos(d) - Math.sin(p1) * Math.sin(p2)); return [l2 / D, p2 / D]; }

function ringOnGlobe(ctx, v, cx, cy, R, ctr, dRad, col, lw) {
  ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath(); let pen = false;
  for (let b = 0; b <= 6.3; b += 0.02) { const [lo, la] = dest(ctr[0], ctr[1], b, dRad), [x, y, z] = v(lo, la);
    if (z > 0) { pen ? ctx.lineTo(cx + x * R, cy + y * R) : ctx.moveTo(cx + x * R, cy + y * R); pen = true; } else pen = false; }
  ctx.stroke(); }

function vPort2(ctx, u) {
  const k = easeInOut(prog(u, 0.3, 3.4)), lvl = lerp(1360, 1020, k), [sx, sy] = shakeOffset(u, 1.2, 2.5, 16);
  bgSky(ctx, ['#4a8ad8', '#9ac8f0', '#ffe0b8']); ctx.translate(sx, sy);
  cityLayer(ctx, u, { base: 1000, seed: 50, hMin: 80, hMax: 340, wMin: 40, wMax: 90, gap: 6, col: '#7a8ab0', win: 'rgba(255,240,200,0.4)', winP: 0.3, ws: 4 });
  ctx.fillStyle = '#9a96a0'; ctx.fillRect(0, 1260, W, H);
  [[260, 0], [700, 0.25]].forEach(([x, d]) => crane(ctx, x, 1260, 0.9, easeIn2(R2((u - 1.3 - d) / 1.6)) * 1.2, d ? '#e6c84a' : '#ff8a3a'));
  const CC = ['#3a86ff', '#ffbe0b', '#2ec4b6', '#8338ec', '#fb5607', '#e8e8f0'], r = rng(51);
  for (let i = 0; i < 24; i++) { const c = i % 8, rw = Math.floor(i / 8), bx = 40 + c * 130, by = 1250 - rw * 60, fl = R2((u - 1.0 - r() * 0.6) / 2);
    ctx.save(); ctx.translate(bx + fl * (200 + r() * 300), Math.min(by, lvl - 30 - rw * 20 * fl) - fl * r() * 100); ctx.rotate(fl * (r() - 0.5) * 1.6); ctx.fillStyle = CC[(i * 5) % 6]; ctx.fillRect(-60, -28, 120, 56); ctx.fillStyle = 'rgba(0,0,0,0.15)'; for (let q = 0; q < 6; q++) ctx.fillRect(-52 + q * 20, -22, 6, 44); ctx.restore(); }
  // ship shoved onto the dock
  ctx.save(); ctx.translate(lerp(-300, 380, k), lvl - 20); ctx.rotate(-0.12 * k); ctx.fillStyle = '#263a6a'; ctx.beginPath(); ctx.moveTo(-380, -50); ctx.lineTo(380, -50); ctx.lineTo(330, 40); ctx.lineTo(-330, 40); ctx.fill(); ctx.fillStyle = '#e8e8f0'; ctx.fillRect(-340, -150, 90, 100); ctx.restore();
  const g = ctx.createLinearGradient(0, lvl, 0, H); g.addColorStop(0, 'rgba(60,160,210,0.9)'); g.addColorStop(1, 'rgba(20,80,130,0.95)'); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, H); for (let x = 0; x <= W; x += 20) ctx.lineTo(x, lvl + Math.sin(x * 0.015 + u * 4) * 24); ctx.lineTo(W, H); ctx.fill();
  for (let x = 0; x <= W; x += 60) puff(ctx, x, lvl + Math.sin(x * 0.015 + u * 4) * 24, 28, '#f0fbff', 0.7);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['LA & Long Beach ports:', '~1/3 of US imports.', 'Wrecked.'], 230, 0.15, { size: 76, out: OUT('port') });
}

function vFires(ctx, u) {
  bgSky(ctx, ['#2a2a6a', '#4a3a8a', '#6a4a9a']);
  ctx.save(); ctx.translate(540, 1100); ctx.scale(1 + u * 0.02, 1 + u * 0.02); ctx.translate(-540, -1100);
  ctx.fillStyle = '#5a5a8a'; ctx.fillRect(-100, 500, W + 200, H);
  const r = rng(14); for (let j = 0; j < 30; j++) for (let i = 0; i < 20; i++) { const x = i * 58 - 20 + (j % 2) * 20, y = 520 + j * 50; ctx.fillStyle = ['#8a7aa8', '#9a8aa0', '#7a6a98'][(i + j) % 3]; ctx.fillRect(x, y, 48, 36); ctx.fillStyle = 'rgba(40,30,70,0.35)'; ctx.fillRect(x, y + 30, 48, 6); }
  ctx.strokeStyle = '#9a9ac0'; ctx.lineWidth = 14; for (const y of [760, 1260, 1660]) { ctx.beginPath(); ctx.moveTo(-100, y); ctx.lineTo(W + 100, y); ctx.stroke(); }
  const F = []; for (let i = 0; i < 12; i++) F.push([80 + r() * 920, 600 + r() * 1200, r() * 1.5, 80 + r() * 160]);
  for (const [x, y, t0, sz] of F) { const g = R2((u - t0) / 2.5), s = sz * (0.4 + g); if (u < t0) continue;
    glow(ctx, x, y, s * 1.6, '255,150,60', 0.75); for (let k = 0; k < 6; k++) puff(ctx, x + k * 30 + u * 40, y - 60 - k * 70, 40 + k * 22, '#6a5a80', 0.55);
    ctx.fillStyle = '#ffb04a'; for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283 + u; ctx.beginPath(); ctx.arc(x + Math.cos(a) * s * 0.4, y + Math.sin(a) * s * 0.25, s * 0.18, 0, 6.283); ctx.fill(); }
    ctx.fillStyle = '#ffe08a'; ctx.beginPath(); ctx.arc(x, y, s * 0.2, 0, 6.283); ctx.fill(); }
  ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.6);
  say(ctx, u, ['Gas lines burst.', 'Thousands of fires'], 230, 0.15, { size: 76, out: 1.9 });
  say(ctx, u, ['and no water', 'to fight them'], 230, 2.0, { size: 80, out: OUT('fires') });
}

function vEnd(ctx, u) {
  space(ctx, u);
  globe(ctx, W / 2, 1420, 260, { lon0: -118 + u * 4, lat0: 30, t: u, ink: false });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['WHAT IF,'], 720, 0.2, { size: 150, x: W / 2, align: 'center' });
  say(ctx, u, ['THOUGH?'], 880, 0.4, { size: 150, x: W / 2, align: 'center', color: C.yellow });
  say(ctx, u, ['Follow for more'], 1000, 0.9, { size: 50, weight: 800, x: W / 2, align: 'center' });
}

// ================================================================ shared kit
function scrim(ctx, h = 640, a = 0.6) { const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, `rgba(22,18,60,${a})`); g.addColorStop(0.65, `rgba(22,18,60,${a * 0.55})`); g.addColorStop(1, 'rgba(22,18,60,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, h); }
function scrimB(ctx, y0 = 1480, a = 0.6) { const g = ctx.createLinearGradient(0, y0, 0, H); g.addColorStop(0, 'rgba(22,18,60,0)'); g.addColorStop(0.4, `rgba(22,18,60,${a * 0.6})`); g.addColorStop(1, `rgba(22,18,60,${a})`); ctx.fillStyle = g; ctx.fillRect(0, y0, W, H - y0); }
function mixHex(a, b, p) {
  const pa = [1, 3, 5].map(i => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map(i => parseInt(b.slice(i, i + 2), 16));
  return '#' + pa.map((v, i) => Math.round(lerp(v, pb[i], R2(p))).toString(16).padStart(2, '0')).join('');
}

const COLS = ['#ff7a59', '#3a86ff', '#ffbe0b', '#ff5d8f', '#2ec4b6', '#8338ec', '#fb5607', '#06d6a0', '#4cc9f0'];
const SKN = ['#ffd2b0', '#e9b18a', '#c68a5e', '#8d5a3b', '#f3c9a0'];
// Faceless figure. sick 0..1 tints green; fall 0..1 topples; grey 0..1 drains colour (dead).
function person2(ctx, x, y, s, o = {}) {
  const { seed = 0, sick = 0, fall = 0, grey = 0, t = 0, dir = 1, shadow = true } = o;
  let body = mixHex(COLS[seed % COLS.length], '#7fcf4a', sick * 0.75), head = mixHex(SKN[seed % SKN.length], '#c8f08a', sick * 0.6);
  body = mixHex(body, '#8a8a98', grey); head = mixHex(head, '#b4b4be', grey);
  ctx.save(); ctx.translate(x, y);
  if (shadow) { ctx.fillStyle = 'rgba(20,20,60,0.18)'; ctx.beginPath(); ctx.ellipse(dir * fall * s * 0.45, 0, s * (0.3 + fall * 0.5), s * 0.06, 0, 0, 6.283); ctx.fill(); }
  ctx.rotate(dir * easeIn2(R2(fall)) * Math.PI / 2 * 0.97 + (sick > 0.5 && grey < 0.5 ? Math.sin(t * 9 + seed) * 0.04 : 0));
  ctx.fillStyle = body; roundRect(ctx, -s * 0.21, -s * 0.68, s * 0.42, s * 0.68, s * 0.18); ctx.fill();
  ctx.fillStyle = 'rgba(0,0,0,0.12)'; roundRect(ctx, s * 0.06, -s * 0.68, s * 0.15, s * 0.68, s * 0.12); ctx.fill();
  ctx.fillStyle = head; ctx.beginPath(); ctx.arc(0, -s * 0.86, s * 0.17, 0, 6.283); ctx.fill();
  if (sick > 0.6 && grey < 0.3) { ctx.fillStyle = 'rgba(120,210,255,0.9)'; for (const k of [0, 1]) { const ph = (t * 1.5 + k * 0.5 + seed * 0.3) % 1;
    ctx.beginPath(); ctx.ellipse(s * (0.2 - k * 0.4), -s * (0.95 - ph * 0.2), s * 0.025, s * 0.04, 0, 0, 6.283); ctx.fill(); } }
  ctx.restore();
}
const R2 = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// ================================================================ crowds of thousands
// People scattered over a perspective ground band (far = small). flow: px/s drift (wraps). front/frontV: blast sweep.
function massCrowd(ctx, t, o) {
  const { n = 2500, yFar = 1250, yNear = 1950, sFar = 7, sNear = 70, x0 = -60, x1 = W + 60, seed = 1, col = '#120a16', rim = null,
          phones = 0, arms = 0, flow = 0, panic = 0, front = null, frontV = 800 } = o;
  const key = 'crowd' + seed + n + yFar + yNear;
  if (!massCrowd[key]) { const r = rng(seed), P = [];
    const Z = sNear / sFar, hor = (yFar * Z - yNear) / (Z - 1);
    for (let i = 0; i < n; i++) { const z = lerp(1, Z, r()); P.push([lerp(x0, x1, r()), hor + (yNear - hor) / z, sNear / z, r(), r()]); }
    P.sort((a, b) => a[1] - b[1]); massCrowd[key] = P; }
  const span = x1 - x0, body = [], flung = [];
  for (const [bx, y, s, a, b] of massCrowd[key]) {
    let x = bx;
    if (flow) x = x0 + ((((bx - x0) + flow * (s / sNear) * (0.7 + 0.6 * a) * t) % span) + span) % span;
    const bob = panic ? Math.sin(t * 11 + a * 60) * s * 0.06 * panic : 0;
    if (front !== null && x < front) { const fd = (front - x) / frontV; if (fd > 2.2) continue;
      flung.push([x + fd * 900 * (s / sNear) * (0.6 + a), y - (fd * 1300 - 700 * fd * fd) * (s / sNear) * (0.5 + b), s * 0.8, a]); continue; }
    body.push([x, y + bob, s, a, b]);
  }
  const fig = (c, x, y, s, a, b) => {
    c.moveTo(x + s * 0.14, y - s * 0.88); c.arc(x, y - s * 0.88, s * 0.14, 0, 6.283);
    c.moveTo(x + s * 0.21, y - s * 0.6); c.ellipse(x, y - s * 0.6, s * 0.21, s * 0.13, 0, 0, Math.PI, true); c.rect(x - s * 0.21, y - s * 0.6, s * 0.42, s * 0.6);
    if (b < arms) { c.rect(x - s * 0.24, y - s * 1.15, s * 0.08, s * 0.5); c.rect(x + s * 0.16, y - s * 1.15, s * 0.08, s * 0.5); }
  };
  for (let i0 = 0; i0 < body.length; i0 += 90) {
    const band = body.slice(i0, i0 + 90);
    ctx.fillStyle = col; ctx.beginPath(); for (const q of band) fig(ctx, ...q); ctx.fill();
    if (rim) { ctx.fillStyle = rim; ctx.beginPath();
      for (const [x, y, s] of band) { if (s < 14) continue; ctx.rect(x - s * 0.21, y - s * 0.68, s * 0.05, s * 0.5); }
      ctx.fill(); }
  }
  ctx.fillStyle = col; ctx.beginPath();
  for (const [x, y, s, a] of flung) { ctx.save(); ctx.translate(x, y); ctx.rotate(a * 20 + t * 6); ctx.rect(-s * 0.15, -s * 0.4, s * 0.3, s * 0.8); ctx.restore(); }
  ctx.fill();
  if (phones) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(200,235,255,0.95)'; ctx.beginPath();
    for (const [x, y, s, a] of body) if (a < phones) ctx.rect(x + s * 0.1, y - s * 1.12, s * 0.1, s * 0.14);
    ctx.fill();
    for (const [x, y, s, a] of body) if (a < phones * 0.35 && s > 50) glow(ctx, x + s * 0.15, y - s * 1.05, s * 0.5, '190,225,255', 0.35);
    ctx.restore(); }
}

// ================================================================ city skylines (destructible)
function bldBody(ctx, x, base, w, h, o, sB) {
  ctx.fillStyle = o.col; ctx.fillRect(x, base - h, w, h);
  ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.fillRect(x + w * 0.76, base - h, w * 0.24, h);
  if (o.top) { ctx.fillStyle = o.top; ctx.fillRect(x, base - h, w, 3); }
  if (o.win) { const r = rng(sB), ws = o.ws || 7; ctx.fillStyle = o.win; ctx.beginPath();
    for (let wy = base - h + ws * 1.6; wy < base - ws * 1.5; wy += ws * 2.2) for (let wx = x + ws * 0.8; wx < x + w * 0.74 - ws; wx += ws * 1.8) if (r() < (o.winP || 0.4)) ctx.rect(wx, wy, ws, ws * 1.2);
    ctx.fill(); }
}
function cityLayer(ctx, t, o) {
  const { base, seed = 1, wMin = 50, wMax = 130, hMin = 150, hMax = 500, gap = 10, x0 = -80, x1 = W + 80, hit = null, dir = 1, fires = 0 } = o;
  const r = rng(seed); let x = x0;
  while (x < x1) {
    const w = lerp(wMin, wMax, r()), h = lerp(hMin, hMax, Math.pow(r(), 1.4)), sB = Math.floor(r() * 9999), rr = r(), hx = hit ? hit(x + w / 2) : 1e9, dt = t - hx;
    if (dt <= 0) bldBody(ctx, x, base, w, h, o, sB);
    else {
      const stump = h * (0.12 + 0.18 * rr), seg = (h - stump) / 3;
      ctx.save(); ctx.beginPath(); ctx.rect(x - 2, base - stump, w + 4, stump + 2); ctx.clip(); bldBody(ctx, x, base, w, h, o, sB); ctx.restore();
      for (let c = 0; c < 3; c++) { const y0 = base - stump - (c + 1) * seg, mid = y0 + seg / 2;
        const dx = dir * dt * (220 + c * 160) * (0.7 + rr), dy = -dt * (90 + c * 70) + 420 * dt * dt, rot = dir * dt * (0.4 + c * 0.35) * (0.6 + rr);
        if (dy > 1400) continue;
        ctx.save(); ctx.translate(x + w / 2 + dx, mid + dy); ctx.rotate(rot); ctx.translate(-(x + w / 2), -mid);
        ctx.beginPath(); ctx.rect(x - 1, y0, w + 2, seg + 1); ctx.clip(); bldBody(ctx, x, base, w, h, o, sB); ctx.restore(); }
    }
    if (fires && rr < fires && dt <= 0) { const fy = base - h * (0.3 + 0.6 * ((sB % 7) / 7)); glow(ctx, x + w * 0.4, fy, w * 1.4, '255,120,40', 0.75 + 0.2 * Math.sin(t * 9 + sB));
      ctx.fillStyle = 'rgba(255,190,90,0.9)'; ctx.fillRect(x + w * 0.15, fy - 6, w * 0.5, 12); }
    x += w + gap * r();
  }
}


function gView(lon0, lat0) {
  const D = Math.PI / 180, l0 = lon0 * D, p0 = lat0 * D, sp0 = Math.sin(p0), cp0 = Math.cos(p0);
  return (lon, lat) => { const l = lon * D - l0, p = lat * D, cp = Math.cos(p);
    return [cp * Math.sin(l), -(cp0 * Math.sin(p) - sp0 * cp * Math.cos(l)), sp0 * Math.sin(p) + cp0 * cp * Math.cos(l)]; };
}
const wvec = (lon, lat) => { const D = Math.PI / 180, cp = Math.cos(lat * D); return [cp * Math.sin(lon * D), Math.sin(lat * D), cp * Math.cos(lon * D)]; };
let _MAG = null;
function magTex() {
  if (_MAG) return _MAG; const w = 720, h = 360, m = new Float32Array(w * h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const lon = (i / w) * 6.283, lat = (0.5 - j / h) * Math.PI, c = Math.cos(lat);
    const x = c * Math.sin(lon) * 2.2, y = Math.sin(lat) * 2.2, z = c * Math.cos(lon) * 2.2;
    const n = fbm(x, y, z, 5), rdg = 1 - Math.abs(fbm(x * 2.1 + 7, y * 2.1, z * 2.1, 3)) * 2.2;
    m[j * w + i] = R2(0.5 + n * 0.9) * 0.5 + R2(rdg) * 0.5; }
  _MAG = { w, h, m }; return _MAG;
}

const CITIES = [['Tokyo', 139.7, 35.7, 37], ['Delhi', 77.2, 28.6, 33], ['Shanghai', 121.5, 31.2, 29], ['Dhaka', 90.4, 23.8, 23], ['São Paulo', -46.6, -23.5, 22],
  ['Cairo', 31.2, 30.0, 22], ['Mexico City', -99.1, 19.4, 22], ['Beijing', 116.4, 39.9, 22], ['Mumbai', 72.9, 19.1, 21], ['Osaka', 135.5, 34.7, 19],
  ['Karachi', 67.0, 24.9, 18], ['New York', -74.0, 40.7, 19], ['Kinshasa', 15.3, -4.3, 17], ['Lagos', 3.4, 6.5, 16], ['Istanbul', 29.0, 41.0, 16],
  ['Kolkata', 88.4, 22.6, 15], ['Manila', 121.0, 14.6, 15], ['Buenos Aires', -58.4, -34.6, 15], ['Lahore', 74.3, 31.5, 14], ['Moscow', 37.6, 55.8, 13],
  ['Los Angeles', -118.2, 34.0, 12], ['Paris', 2.35, 48.9, 11], ['Jakarta', 106.8, -6.2, 11], ['Bangkok', 100.5, 13.8, 11], ['Seoul', 127.0, 37.5, 10],
  ['London', -0.13, 51.5, 9.6], ['Tehran', 51.4, 35.7, 9.5], ['Luanda', 13.2, -8.8, 9.3], ['Riyadh', 46.7, 24.7, 7.9], ['Baghdad', 44.4, 33.3, 7.7],
  ['Madrid', -3.7, 40.4, 6.8], ['Khartoum', 32.5, 15.5, 6.3], ['Johannesburg', 28.0, -26.2, 6.2], ['Addis Ababa', 38.7, 9.0, 5.5], ['Nairobi', 36.8, -1.3, 5.3],
  ['Rome', 12.5, 41.9, 4.3], ['Berlin', 13.4, 52.5, 3.6], ['Dubai', 55.3, 25.2, 3.5], ['Athens', 23.7, 38.0, 3.2], ['Algiers', 3.1, 36.8, 3.0],
  ['Kano', 8.5, 12.0, 4.6], ['Abidjan', -4.0, 5.3, 5.9], ['Dakar', -17.4, 14.7, 3.5], ['Casablanca', -7.6, 33.6, 3.8], ['Tripoli', 13.2, 32.9, 1.2]];

function bigNum(ctx, t, text, y, at, o = {}) {
  const { size = 140, color = C.yellow, out = 1e9 } = o;
  if (t < at || t > out + 0.3) return;
  const p = prog(t, at, at + 0.3), s2 = lerp(1.25, 1, easeOut(p)), e = 1 - prog(t, out, out + 0.3);
  ctx.save(); ctx.globalAlpha = e * R2(p * 2); ctx.translate(W / 2, y); ctx.scale(s2, s2);
  ctx.font = `900 ${size}px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 30; ctx.fillStyle = color; ctx.fillText(text, 0, 0);
  ctx.restore();
}


function bgSky(ctx, stops) { ctx.fillStyle = grad(ctx, stops); ctx.fillRect(0, 0, W, H); }
