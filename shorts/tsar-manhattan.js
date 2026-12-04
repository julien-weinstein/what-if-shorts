// What if the Tsar Bomba exploded over Manhattan?
//
// STRUCTURE (no formula): "T+" clock + "SHOCKWAVE AT x km" HUD. Street-level flash cold open, aerial fireball over
// the skyline, burning borough street, top-down map with real place positions and expanding damage rings, towers
// falling as the front passes, a bridge, NJ suburbs, the cloud from Long Island with Everest/airliner scale, ISS-style
// orbital flash, toll stamped over the ruins, the pressure wave circling the globe, final aerial of the harbour.
// Effects only. No weapon design information.
//
// NUMBERS (hedged with "~"):
//  - Yield 50 Mt (1961 test; design 100 Mt). Hiroshima ~15 kt -> 50,000 / 15 ~ 3,300 Hiroshimas.
//  - 1961 test: detonated ~4 km up; fireball ~8 km across; cloud ~60 km high (Britannica: >60 km), cap ~95 km wide;
//    flash seen ~1,000 km away; windows broken ~900 km away; pressure wave circled the Earth 3 times.
//  - Scaled blast (cube-root scaling from OTA 1979 1-Mt airburst figures, x 50^(1/3) = 3.7): ~12 psi (reinforced
//    concrete destroyed) ~16 km... we show conservatively "~10 km: even steel towers fall"; 5 psi (most houses
//    collapse) ~21-25 km (simulators: 21.5-23 km) -> "~20 km".
//  - Third-degree burns: thermal radius scales ~Y^0.41 -> ~60 km on a clear day (sources quote 45 mi ~ 70 km).
//  - Shock arrival: ~20 s at 10 km, ~55 s at 20 km (near-sonic at long range; hedged).
//  - Casualties: NUKEMAP 50 Mt over New York ~7.6 million dead, ~4.2 million injured (Union of Concerned Scientists).
//  - Everest 8.8 km -> 60 / 8.8 ~ 7x. Airliner cruise ~11 km.
//  - Distances from Midtown: Newark ~15 km, Yonkers ~20 km, Staten Island ~20 km.

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['flash', 3.0, [[0.3, 'impact'], [0.32, 'boom']]],
  ['fireball', 4.0, [[0.1, 'roar:3.6'], [0.2, 'rumble:3.6']]],
  ['heat', 3.5, [[0.2, 'roar:3'], [0.4, 'rumble:3']]],
  ['map', 4.0, [[0.2, 'rumble:3.6'], [1.4, 'boom']]],
  ['towers', 4.0, [[0.6, 'boom'], [0.62, 'impact'], [0.8, 'roar:3']]],
  ['bridge', 3.5, [[0.5, 'impact'], [0.6, 'boom']]],
  ['suburbs', 4.0, [[0.8, 'boom'], [1.0, 'roar:2.6']]],
  ['cloud', 4.0, [[0.2, 'rumble:3.8']]],
  ['orbit', 4.0, [[0.2, 'swell:3.6']]],
  ['toll', 4.0, [[0.4, 'impact'], [0.5, 'heart:3.4']]],
  ['globe', 4.0, [[0.2, 'swell:3.6'], [0.4, 'rumble:3']]],
  ['final', 4.5, [[0.2, 'swell:4.2']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if the Tsar Bomba exploded over Manhattan?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 90, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleT, flash: vFlashT, fireball: vFireballT, heat: vHeatT, map: vMapT, towers: vTowersT, bridge: vBridgeT, suburbs: vSuburbsT,
              cloud: vCloudT, orbit: vOrbitT, toll: vTollT, globe: vGlobeT, final: vFinalT, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
// [T from s, T to s, shock km from, to]  (null km = hide)
const TT = { flash: [0, 0.3, null, null], fireball: [0.3, 3, null, null], heat: [3, 6, 2, 3], map: [6, 55, 3, 20], towers: [18, 24, 9, 11], bridge: [14, 17, 7, 8],
  suburbs: [50, 58, 19, 21], cloud: [60, 600, null, null], orbit: [600, 700, null, null], toll: [3600, 3600, null, null], globe: [36 * 3600, 108 * 3600, null, null] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  tHud(ctx, t);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.36, contrast: 1.08, saturate: 1.15, vignette: 0.36 });
}
function fmtT(s) { if (s < 10) return s.toFixed(1) + ' s'; if (s < 90) return Math.floor(s) + ' s'; if (s < 3600) return Math.floor(s / 60) + ' min'; if (s < 48 * 3600) return Math.floor(s / 3600) + ' h'; return (s / 86400).toFixed(1) + ' days'; }
function tHud(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const m = TT[n]; if (!m) return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], a = R2(prog(u, 0, 0.25)) * R2(1 - prog(u, dur - 0.1, dur + 0.1)), k = prog(u, 0, dur), s = lerp(m[0], m[1], k);
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = 'rgba(20,16,50,0.82)'; roundRect(ctx, 40, 50, W - 80, 120, 16); ctx.fill(); ctx.fillStyle = '#ffb04a'; ctx.fillRect(40, 50, 14, 120);
  ctx.textAlign = 'left'; ctx.font = `800 22px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.fillText('AFTER DETONATION', 80, 88); ctx.font = `900 58px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.fillText('T+' + fmtT(s), 80, 150);
  if (m[2] !== null) { ctx.textAlign = 'right'; ctx.font = `800 22px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.fillText('SHOCKWAVE AT', W - 70, 88); ctx.font = `900 46px ${FONT}`; ctx.fillStyle = '#ffd25a'; ctx.fillText(`~${Math.round(lerp(m[2], m[3], k))} km`, W - 70, 148); }
  else { ctx.textAlign = 'right'; ctx.font = `900 40px ${FONT}`; ctx.fillStyle = '#ffd25a'; ctx.fillText('50 MEGATONS', W - 70, 140); }
  ctx.restore();
}

// ---------------------------------------------------------------- props
const MID = [-73.984, 40.754];
const NYC_LAND = [
  [[-74.019, 40.700], [-73.972, 40.709], [-73.971, 40.744], [-73.929, 40.795], [-73.907, 40.875], [-73.928, 40.879], [-74.012, 40.757]],   // Manhattan
  [[-74.6, 40.45], [-74.26, 40.47], [-74.15, 40.64], [-74.07, 40.65], [-74.03, 40.70], [-74.01, 40.76], [-73.96, 40.85], [-73.91, 40.97], [-73.9, 41.3], [-74.6, 41.3]],   // New Jersey
  [[-74.25, 40.50], [-74.06, 40.60], [-74.07, 40.645], [-74.20, 40.64], [-74.25, 40.55]],   // Staten Island
  [[-74.04, 40.57], [-74.03, 40.61], [-74.01, 40.66], [-73.97, 40.71], [-73.96, 40.745], [-73.92, 40.78], [-73.87, 40.78], [-73.78, 40.80], [-73.60, 40.90], [-73.2, 40.95], [-73.2, 40.55], [-73.75, 40.58], [-73.94, 40.57]],   // Brooklyn/Queens/LI
  [[-73.93, 40.80], [-73.912, 40.875], [-73.90, 41.3], [-73.4, 41.3], [-73.6, 41.0], [-73.79, 40.81], [-73.87, 40.80]],   // Bronx/Westchester
];
const NYC_PLACES = [['Brooklyn', -73.95, 40.65], ['Queens', -73.82, 40.73], ['The Bronx', -73.87, 40.85], ['Jersey City', -74.07, 40.72], ['Newark', -74.17, 40.735], ['Staten Island', -74.15, 40.58], ['Yonkers', -73.90, 40.93]];
function kmXY(lon, lat, cx, cy, kmPx) { return [cx + (lon - MID[0]) * Math.cos(MID[1] * Math.PI / 180) * 111.3 * kmPx, cy - (lat - MID[1]) * 111.3 * kmPx]; }
function nycMap(ctx, cx, cy, kmPx, land = '#8ab86a', water = '#2a6ab0') {
  ctx.fillStyle = water; ctx.fillRect(0, 0, W, H); ctx.fillStyle = land; ctx.strokeStyle = mixHex(land, '#ffffff', 0.35); ctx.lineWidth = 3;
  for (const [pi, poly] of NYC_LAND.entries()) { ctx.fillStyle = pi === 0 ? mixHex(land, '#ffffff', 0.25) : land; ctx.beginPath(); poly.forEach(([lo, la], i) => { const [x, y] = kmXY(lo, la, cx, cy, kmPx); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  const r = rng(3); ctx.fillStyle = 'rgba(120,120,140,0.25)'; for (let i = 0; i < 500; i++) { const x = r() * W, y = r() * H; ctx.fillRect(x, y, 5, 5); }
}
function fireballT(ctx, x, y, r, k = 1) { if (r <= 0) return; glow(ctx, x, y, r * 2.4, '255,220,140', 0.8 * k); const g = ctx.createRadialGradient(x, y - r * 0.2, r * 0.1, x, y, r);
  g.addColorStop(0, '#ffffff'); g.addColorStop(0.45, '#fff0a0'); g.addColorStop(0.8, '#ffb04a'); g.addColorStop(1, '#ff7a3a'); ctx.globalAlpha = k; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); ctx.globalAlpha = 1; }
function mushroom(ctx, x, base, h, w, u) {   // stem + cap of puffs
  const capY = base - h, r = rng(41);
  for (let i = 0; i < 30; i++) { const f = i / 30, sx = x + Math.sin(i * 1.7 + u) * w * 0.06, sy = base - f * h * 0.85; puff(ctx, sx, sy, w * (0.1 + f * 0.06), mixHex('#b88a6a', '#d8c0a8', f), 0.95); }
  for (let i = 0; i < 40; i++) { const a = r() * 6.283, rr = Math.sqrt(r()), px = x + Math.cos(a) * w * 0.5 * rr, py = capY + Math.sin(a) * w * 0.17 * rr; puff(ctx, px, py, w * (0.09 + r() * 0.08), mixHex('#e8d0b0', '#ffb070', r() * 0.4), 0.95); }
  glow(ctx, x, capY + w * 0.05, w * 0.4, '255,170,90', 0.5); }
function house(ctx, x, base, s, dt, seed) { const r = rng(seed); if (dt <= 0) { ctx.fillStyle = ['#f0d8a8', '#c8e0f0', '#f0c8c8', '#d8f0c8'][seed % 4]; ctx.fillRect(x - 60 * s, base - 80 * s, 120 * s, 80 * s);
    ctx.fillStyle = '#8a4a3a'; ctx.beginPath(); ctx.moveTo(x - 75 * s, base - 80 * s); ctx.lineTo(x, base - 140 * s); ctx.lineTo(x + 75 * s, base - 80 * s); ctx.fill(); ctx.fillStyle = '#5a8ac8'; ctx.fillRect(x - 35 * s, base - 60 * s, 25 * s, 25 * s); return; }
  ctx.save(); ctx.translate(x + dt * 500 * s, base - 140 * s - dt * 200 * s + dt * dt * 300 * s); ctx.rotate(dt * 3 + r()); ctx.fillStyle = '#8a4a3a'; ctx.beginPath(); ctx.moveTo(-75 * s, 60 * s); ctx.lineTo(0, 0); ctx.lineTo(75 * s, 60 * s); ctx.fill(); ctx.restore();
  ctx.fillStyle = '#9a8a7a'; ctx.fillRect(x - 60 * s, base - 30 * s, 120 * s, 30 * s); }
function starsT(ctx, n, seed, a = 0.7, yMax = H) { const r = rng(seed); ctx.fillStyle = `rgba(255,255,255,${a})`; for (let i = 0; i < n; i++) ctx.fillRect(r() * W, r() * yMax, 2 + r() * 2, 2 + r() * 2); }

// ================================================================ 1. title
function vTitleT(ctx, u) {
  bgSky(ctx, ['#3a6ac8', '#8ab8e8', '#e8f0ff']); zoomB(ctx, 1 + u * 0.04, 540, 1400);
  cityLayer(ctx, u, { base: 1650, seed: 51, hMin: 250, hMax: 900, wMin: 70, wMax: 150, gap: 6, col: '#6a7ab8', win: 'rgba(255,255,255,0.35)', winP: 0.5, ws: 7 });
  ctx.fillStyle = '#2a6ab0'; ctx.fillRect(0, 1650, W, H); ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1760, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 640, 0.65);
  say(ctx, u, ['What if the Tsar Bomba', 'exploded over', 'MANHATTAN?'], 270, 0.1, { size: 88, out: OUT('title'), mark: { line: 2, from: 0, to: 9, color: '#ffd25a' } });
}

// ================================================================ 2. street-level flash (single flash, no strobe)
function vFlashT(ctx, u) {
  bgSky(ctx, ['#4a7ad8', '#9ac0f0', '#e8f0ff']);
  for (const sd of [-1, 1]) for (let i = 0; i < 5; i++) { const z = 1 + i * 0.7, w = 260 / z, x = 540 + sd * (140 + 380 / z), top = 200 + i * 120; ctx.fillStyle = mixHex('#5a6ab0', '#8a9ad0', i / 5); ctx.fillRect(sd < 0 ? x - w : x, top, w, 1400 - top); }
  ctx.fillStyle = '#4a4a5a'; ctx.beginPath(); ctx.moveTo(380, 1400); ctx.lineTo(700, 1400); ctx.lineTo(1080, H); ctx.lineTo(0, H); ctx.fill();
  for (let i = 0; i < 5; i++) person2(ctx, 180 + i * 180, 1800, 220, { seed: i + 2 });
  const f = R2(prog(u, 0.25, 0.4)) * (1 - 0.55 * R2(prog(u, 1.0, 2.6))); ctx.fillStyle = `rgba(255,250,230,${f})`; ctx.fillRect(0, 0, W, H);
  stampB(ctx, u, 0.6, OUT('flash'), ['50 MEGATONS', '~3,300 Hiroshimas at once'], 470, '#ff9a3a', 130);
}

// ================================================================ 3. aerial from New Jersey: the fireball dwarfs Manhattan
function vFireballT(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.2, 3.5, 10); bgSky(ctx, ['#ffd8a0', '#ffb070', '#ff9a5a']); ctx.translate(sx, sy); zoomB(ctx, 1.12 - u * 0.04, 540, 1300);
  const r = lerp(200, 520, easeOut(prog(u, 0, 2.5))); fireballT(ctx, 540, 1000 - prog(u, 0, 4) * 120, r);
  cityLayer(ctx, u, { base: 1500, seed: 51, hMin: 60, hMax: 220, wMin: 30, wMax: 60, gap: 4, col: '#4a3a5a', win: 'rgba(255,240,200,0.4)', winP: 0.3, ws: 4 });
  ctx.fillStyle = '#3a4a7a'; ctx.fillRect(-100, 1500, W + 200, H); ctx.fillStyle = 'rgba(255,200,120,0.35)'; ctx.fillRect(-100, 1500, W + 200, 60);
  ctx.fillStyle = '#2a2a3a'; ctx.fillRect(-100, 1720, W + 200, H);
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('Manhattan skyline', 540, 1600);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['A fireball ~8 km', 'wide: wider than', 'Manhattan itself'], 330, 0.1, { size: 88, out: OUT('fireball') });
}

// ================================================================ 4. a Brooklyn street ignites
function vHeatT(ctx, u) {
  bgSky(ctx, ['#ffe0a0', '#ffc070', '#ffa860']); ctx.fillStyle = '#8a7a6a'; ctx.fillRect(0, 1450, W, H);
  for (let i = 0; i < 4; i++) { const x = 40 + i * 270; ctx.fillStyle = '#9a6a5a'; ctx.fillRect(x, 820, 220, 630); ctx.fillStyle = '#6a4a4a'; for (let j = 0; j < 5; j++) ctx.fillRect(x + 30, 870 + j * 110, 160, 60); }
  for (let i = 0; i < 3; i++) { const x = 180 + i * 360; ctx.fillStyle = '#5a3a2a'; ctx.fillRect(x - 10, 1300, 20, 160); ctx.fillStyle = mixHex('#4a8a4a', '#ff9a3a', R2(prog(u, 0.2 + i * 0.2, 1.4 + i * 0.2))); ctx.beginPath(); ctx.arc(x, 1280, 90, 0, 6.283); ctx.fill(); }
  for (let i = 0; i < 6; i++) { const k = R2(prog(u, 0.4 + i * 0.25, 1.2 + i * 0.25)), x = 80 + i * 190, y = 1300 - (i % 2) * 300; if (k > 0) { glow(ctx, x, y, 140 * k, '255,150,60', 0.7); for (let j = 0; j < 4; j++) puff(ctx, x + Math.sin(u * 3 + j) * 20, y - 60 - j * 50 - (u * 40) % 50, 40 + j * 12, '#5a4a4a', 0.5 * k); } }
  carSide(ctx, 300, 1640, 1.2, '#4a8ac8'); carSide(ctx, 780, 1700, 1.2, '#e8c84a');
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['The heat sets fires', 'everywhere. Burns', 'possible ~60 km away'], 330, 0.1, { size: 84, out: OUT('heat') });
}

// ================================================================ 5. top-down map: the rings
function vMapT(ctx, u) {
  const kmPx = 21, cx = 560, cy = 1180; zoomB(ctx, 1.25 - 0.25 * easeInOut(prog(u, 0, 3.5)), cx, cy); nycMap(ctx, cx, cy, kmPx);
  const k = prog(u, 0, 3.8), km = lerp(3, 21, k);
  ctx.fillStyle = 'rgba(255,120,60,0.30)'; ctx.beginPath(); ctx.arc(cx, cy, Math.min(km, 10) * kmPx, 0, 6.283); ctx.fill();
  if (km > 10) { ctx.fillStyle = 'rgba(255,200,90,0.25)'; ctx.beginPath(); ctx.arc(cx, cy, km * kmPx, 0, 6.283); ctx.arc(cx, cy, 10 * kmPx, 0, 6.283, true); ctx.fill('evenodd'); }
  ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(cx, cy, km * kmPx, 0, 6.283); ctx.stroke();
  fireballT(ctx, cx, cy, 4 * kmPx, R2(1 - prog(u, 0.5, 2)));
  for (const [nm, lo, la] of NYC_PLACES) { const [x, y] = kmXY(lo, la, cx, cy, kmPx), hit = Math.hypot(x - cx, y - cy) < km * kmPx;
    ctx.fillStyle = hit ? '#ffd25a' : '#ffffff'; ctx.beginPath(); ctx.arc(x, y, 10, 0, 6.283); ctx.fill(); ctx.font = `800 26px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff'; ctx.strokeStyle = 'rgba(20,20,60,0.7)'; ctx.lineWidth = 6; ctx.strokeText(nm, x + 14, y + 9); ctx.fillText(nm, x + 14, y + 9); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `800 26px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = '#ffb07a'; ctx.fillText('■ ~10 km: almost everything flattened', 60, 1720); ctx.fillStyle = '#ffd88a'; ctx.fillText('■ ~20 km: most homes collapse', 60, 1760);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['From above: the', 'shockwave swallows', 'all five boroughs'], 330, 0.1, { size: 86, out: OUT('map') });
}

// ================================================================ 6. towers fall as the front passes
function vTowersT(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.6, 2.5, 14); bgSky(ctx, ['#ffc890', '#e8a070', '#b87a6a']); ctx.translate(sx, sy);
  const front = lerp(-300, W + 400, easeIn2(prog(u, 0.4, 2.4)));
  cityLayer(ctx, u, { base: 1600, seed: 61, hMin: 400, hMax: 1100, wMin: 110, wMax: 200, gap: 10, col: '#6a6a9a', win: 'rgba(255,230,180,0.5)', winP: 0.5, ws: 8, hit: x => 0.4 + (x + 300) / (W + 700) * 2.0, dir: 1 });
  ctx.fillStyle = '#5a5a6a'; ctx.fillRect(0, 1600, W, H);
  dustBlast(ctx, front, 1600, u - 0.4, 7, { n: 30, spread: 500, up: 600, col: '#c8a890', life: 4 });
  ctx.fillStyle = 'rgba(255,240,220,0.25)'; ctx.fillRect(front - 60, 0, 120, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.7, OUT('towers'), ['~10 km', 'even steel skyscrapers fall'], 470, '#ffd25a', 140);
}

// ================================================================ 7. a bridge gives way
function vBridgeT(ctx, u) {
  bgSky(ctx, ['#ffb880', '#e8906a', '#a87a8a']); sea(ctx, u, 1300, ['#3a4a7a', '#2a3a6a'], null, 4);
  const k = R2(prog(u, 0.5, 2.5)), tx = [250, 830];
  for (const x of tx) { ctx.fillStyle = '#8a7a8a'; ctx.fillRect(x - 40, 700, 80, 620); ctx.fillRect(x - 60, 760, 120, 30); }
  ctx.strokeStyle = '#6a6a8a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-50, 1150); ctx.quadraticCurveTo(tx[0] - 100, 900, tx[0], 720); ctx.quadraticCurveTo(540, 1100 + k * 300, tx[1], 720); ctx.quadraticCurveTo(tx[1] + 100, 900, W + 50, 1150); ctx.stroke();
  ctx.fillStyle = '#5a5a7a'; ctx.fillRect(-50, 1150, tx[0] + 50, 30); ctx.fillRect(tx[1], 1150, W - tx[1] + 50, 30);
  for (const sd of [-1, 1]) { ctx.save(); ctx.translate(sd < 0 ? tx[0] : tx[1], 1150); ctx.rotate(sd * -k * 0.9); ctx.fillRect(sd < 0 ? 0 : -290, 0, 290, 30); ctx.restore(); }
  if (k > 0) for (let i = 0; i < 6; i++) puff(ctx, 400 + i * 50, 1300 - k * 40, 30 + k * 40, '#e8f0ff', 0.6 * k);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Bridges snap.', 'Tunnels flood.', 'Every way out: gone'], 330, 0.1, { size: 90, out: OUT('bridge') });
}

// ================================================================ 8. New Jersey suburbs, ~55 s later
function vSuburbsT(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.8, 2.4, 10); bgSky(ctx, ['#e8b080', '#f0c8a0', '#f8e0c8']);
  ctx.fillStyle = 'rgba(180,140,120,0.6)'; ctx.beginPath(); ctx.ellipse(900, 700, 500, 300, 0, 0, 6.283); ctx.fill(); ctx.translate(sx, sy);
  ctx.fillStyle = '#7aa85a'; ctx.fillRect(0, 1300, W, H);
  for (let row = 0; row < 3; row++) for (let i = 0; i < 5; i++) { const s = 0.7 + row * 0.35, x = 120 + i * 220 + (row % 2) * 80, base = 1350 + row * 200; house(ctx, x, base, s, u - 0.8 - (W - x) / W * 0.6, row * 10 + i); }
  dustBlast(ctx, W + 100 - (u - 0.8) * 500, 1500, u - 0.8, 9, { n: 25, spread: 600, up: 400, col: '#d8b8a0', life: 4 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['~20 km out in Newark', 'and Yonkers, most', 'homes collapse'], 330, 0.1, { size: 86, out: OUT('suburbs') });
}

// ================================================================ 9. the cloud from Long Island, with scale
function vCloudT(ctx, u) {
  bgSky(ctx, ['#2a3a8a', '#6a7ac8', '#e8c0a0']); const base = 1500, kmPx = 18, h = lerp(20, 60, easeOut(prog(u, 0, 3.6))) * kmPx;
  mushroom(ctx, 600, base, h, 52 * kmPx * 0.95, u);
  ctx.fillStyle = '#6a6a8a'; ctx.beginPath(); ctx.moveTo(60, base); ctx.lineTo(180, base - 8.8 * kmPx); ctx.lineTo(300, base); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.moveTo(150, base - 7 * kmPx); ctx.lineTo(180, base - 8.8 * kmPx); ctx.lineTo(210, base - 7 * kmPx); ctx.fill();
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('Everest', 180, base + 36);
  ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.setLineDash([10, 10]); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, base - 11 * kmPx); ctx.lineTo(W, base - 11 * kmPx); ctx.stroke(); ctx.setLineDash([]);
  ctx.textAlign = 'left'; ctx.fillText('airliners fly here', 40, base - 11 * kmPx - 12);
  ctx.fillStyle = '#3a4a3a'; ctx.fillRect(0, base, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.5, OUT('cloud'), ['~60 km TALL', '7x higher than Everest'], 470, '#ffd25a', 124);
}

// ================================================================ 10. orbit: the flash over the East Coast
function vOrbitT(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1500, R = 1100, lon0 = -76, lat0 = 33; globe(ctx, cx, cy, R, { lon0, lat0, t: 0, ink: false, clouds: 0.4 });
  const v = gView(lon0, lat0), P = gProj(v, cx, cy, R), [px, py] = P(MID);
  ringOnGlobe(ctx, v, cx, cy, R, MID, 1000 / 6371, 'rgba(255,230,160,0.7)', 5);
  glow(ctx, px, py, 220, '255,230,170', 0.9); puff(ctx, px, py - 20, 60, '#f0d8b8', 0.95);
  ctx.font = `800 28px ${FONT}`; ctx.fillStyle = '#ffe8a0'; ctx.textAlign = 'center'; ctx.fillText('~1,000 km', px + 300, py - 380);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['From space: the flash', 'could be seen ~1,000 km', 'away, Canada to Carolina'], 330, 0.1, { size: 80, out: OUT('orbit') });
}

// ================================================================ 11. the toll, stamped over the ruins
function vTollT(ctx, u) {
  bgSky(ctx, ['#4a3a5a', '#7a5a6a', '#b88a7a']); zoomB(ctx, 1.1 - u * 0.03, 540, 1400);
  const r = rng(71); for (let i = 0; i < 18; i++) { const x = i * 64 + r() * 20, h = 40 + r() * 180; ctx.fillStyle = '#3a3040'; ctx.beginPath(); ctx.moveTo(x, 1500); ctx.lineTo(x + 10, 1500 - h); ctx.lineTo(x + 30, 1500 - h * 0.7); ctx.lineTo(x + 55, 1500 - h * 0.9); ctx.lineTo(x + 64, 1500); ctx.fill(); }
  for (let i = 0; i < 8; i++) { const x = 70 + i * 135; glow(ctx, x, 1440, 70, '255,150,70', 0.6); for (let j = 0; j < 3; j++) puff(ctx, x + Math.sin(u + j + i) * 20, 1350 - j * 90 - (u * 30) % 60, 50 + j * 20, '#5a5060', 0.55); }
  ctx.fillStyle = '#2a2430'; ctx.fillRect(0, 1500, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.4, OUT('toll'), ['~7.6 MILLION DEAD', '+ ~4.2 million injured'], 520, '#ffd25a', 104);
}

// ================================================================ 12. the pressure wave laps the planet
function vGlobeT(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1200, R = 430, lon0 = -40 + u * 25, lat0 = 25; globe(ctx, cx, cy, R, { lon0, lat0, t: 0, ink: false });
  const v = gView(lon0, lat0), lap = prog(u, 0.2, 3.8) * 3, d = (lap % 1) * Math.PI; ringOnGlobe(ctx, v, cx, cy, R, MID, Math.max(0.01, d), 'rgba(255,230,160,0.9)', 6);
  ctx.font = `900 40px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText(`LAP ${Math.min(3, Math.floor(lap) + 1)} OF 3`, 540, 1760);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Its pressure wave', 'circles the whole', 'Earth 3 times'], 330, 0.1, { size: 90, out: OUT('globe') });
}

// ================================================================ 13. final: the harbour from above
function vFinalT(ctx, u) {
  const kmPx = 34, cx = 560, cy = 1150; ctx.fillStyle = '#2a4a7a'; ctx.fillRect(0, 0, W, H); zoomB(ctx, 1.2 - u * 0.03, cx, cy); nycMap(ctx, cx, cy, kmPx, '#6a5a5a', '#2a4a7a');
  ctx.fillStyle = 'rgba(40,30,40,0.55)'; ctx.beginPath(); ctx.arc(cx, cy, 10 * kmPx, 0, 6.283); ctx.fill();
  const r = rng(5); for (let i = 0; i < 40; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 12 * kmPx; glow(ctx, cx + Math.cos(a) * d, cy + Math.sin(a) * d, 30, '255,150,70', 0.5 + 0.2 * Math.sin(u * 2 + i)); }
  for (let i = 0; i < 10; i++) puff(ctx, cx + Math.sin(i * 2) * 120, cy - 100 - i * 40 - u * 20, 120 + i * 10, '#7a6a7a', 0.35);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 720, 0.65);
  say(ctx, u, ['One bomb. And the real', 'test ran at only half', 'its full design power'], 330, 0.4, { size: 88, out: OUT('final') });
}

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
