// What if all the water on Earth became liquid LSD?
//
// PREMISE (hypothetical): every drop of water OUTSIDE living bodies (oceans, ice-melt, rivers, lakes, groundwater, tap, bottled)
// becomes a street-strength LSD solution. Body water stays water (otherwise every animal simply dies instantly).
// No dosing info, no glamour: the short is about the chaos. Colour shifts drift slowly (~0.08 Hz), never strobe.
//
// NUMBERS (worked in python; hedged):
//  - Street liquid: ~100 µg per 0.05 mL drop -> 2 mg/mL = 2 kg per m³.
//  - Earth's water ~1.385e9 km³ -> ~2.8e18 kg ≈ 2.8 quadrillion tonnes of LSD ≈ 2.8e25 doses ≈ 3.4e15 (~3 quadrillion) per person.
//  - A 250 mL glass = 500 mg ≈ 5,000 doses. Largest overdoses on record that people survived are tens of mg
//    (a 55 mg case, Haden & Woods 2020) -> a glass is ~10x that. Nobody knows what such doses do: we don't claim lethality.
//  - Onset 20-60 min after drinking. Tap chlorine (~1-2 mg/L) is ~1,000x too weak to destroy 2,000 mg/L of LSD.
//  - Air traffic: ~10,000 aircraft airborne at a typical moment (flight trackers). Road deaths normally ~3,300/day (WHO 1.19M/yr);
//    with near-universal impairment, crashes, falls, fires and drownings plausibly reach the millions -> "likely millions" (hedged).
//  - Nuclear reactors SCRAM automatically on faults; grids and refineries need operators -> blackouts and fires.
//  - Marine bony fish drink seawater constantly (osmoregulation) -> the whole ocean is dosed.
//  - LSD is a non-volatile salt: evaporation leaves it behind, so rain (and distilled water) is clean.
//    Average river water turns over in ~2-3 weeks; ocean water residence ~3,000 years; LSD photodegrades only near the
//    sunlit surface -> "the oceans could stay laced for thousands of years" (hedged).
//  - Toll: likely millions (accidents, not the drug).

const SCENES = [
  ['hook', 3.5, [[0, 'swell:2.6']]],
  ['premise', 4.5, [[0.2, 'swell:4.2']]],
  ['glass', 5.0, [[0.6, 'impact'], [1.9, 'boom'], [3.2, 'impact']]],
  ['numbers', 4.5, [[0.3, 'impact'], [1.6, 'boom']]],
  ['morning', 4.5, [[0.2, 'swell:4.2'], [0.4, 'heart:3.8']]],
  ['freeway', 5.0, [[0.9, 'boom'], [0.95, 'impact'], [1.8, 'boom'], [2.6, 'boom'], [2.65, 'impact'], [3.3, 'roar:1.6']]],
  ['cockpit', 4.5, [[0.2, 'roar:4.2'], [2.5, 'boom']]],
  ['blackout', 4.5, [[0.2, 'rumble:4.2'], [2.2, 'boom']]],
  ['safari', 4.5, [[0.2, 'rumble:4.0']]],
  ['reef', 4.5, [[0.2, 'swell:4.2']]],
  ['toll', 4.5, [[0.2, 'heart:4.2'], [1.2, 'impact']]],
  ['rain', 4.5, [[0.2, 'swell:4.2']]],
  ['final', 5.0, [[0.2, 'swell:4.6']]],
  ['end', 3.0, [[0.2, 'swell:2.5']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if all the water on Earth became liquid LSD?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 84, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { hook: vHookL, premise: vPremiseL, glass: vGlassL, numbers: vNumbersL, morning: vMorningL, freeway: vFreewayL, cockpit: vCockpitL,
              blackout: vBlackoutL, safari: vSafariL, reef: vReefL, toll: vTollL, rain: vRainL, final: vFinalL, end: vEndL };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.3;
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.24);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.3, contrast: 1.05, saturate: 1.15, vignette: 0.34 });
}

// ---------------------------------------------------------------- slow "laced" colour drift (~0.08 Hz, low contrast; never a strobe)
const hueAt = (u, off = 0) => 290 + 32 * Math.sin(u * 0.5 + off);
function hsl2hex(h, s, l) { h = ((h % 360) + 360) % 360; s /= 100; l /= 100; const k = n => (n + h / 30) % 12, a = s * Math.min(l, 1 - l);
  const f = n => l - a * Math.max(-1, Math.min(k(n) - 3, 9 - k(n), 1)); return '#' + [0, 8, 4].map(n => Math.round(f(n) * 255).toString(16).padStart(2, '0')).join(''); }
const lsdCol = (u, off = 0, l = 62) => hsl2hex(hueAt(u, off), 72, l);
function lsdSky(ctx, u, k = 1, base = ['#3a7ad8', '#8ac0f0', '#e8f4ff']) {
  bgSky(ctx, [mixHex(base[0], lsdCol(u, 0, 45), k), mixHex(base[1], lsdCol(u, 1.5, 65), k), mixHex(base[2], lsdCol(u, 3, 85), k)]); }

// per-pixel laced ocean on the globe (real coastlines from ELEV). src/dRad: spreads out from a point; dRad >= 3.2 = everywhere.
let _LMK = null;
function lsdOcean(ctx, u, cx, cy, R, lon0, lat0, a = 0.75, src = null, dRad = 9) {
  const S = 3, N = Math.ceil(2 * R / S); if (!_LMK || _LMK.width !== N) { _LMK = document.createElement('canvas'); _LMK.width = _LMK.height = N; }
  const g = _LMK.getContext('2d'), img = g.createImageData(N, N), d = img.data, ar = ELEV.arr(), w = ELEV.w, h = ELEV.h;
  const D = Math.PI / 180, l0 = lon0 * D, p0 = lat0 * D, sp0 = Math.sin(p0), cp0 = Math.cos(p0);
  const sLa = src ? src[1] * D : 0, sLo = src ? src[0] * D : 0, cd = Math.cos(Math.min(Math.PI, dRad)), cdB = Math.cos(Math.min(Math.PI, dRad + 0.06));
  const h0 = hueAt(u), h1 = hueAt(u, 2.1) + 50;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i + 0.5) / N * 2 - 1, y = (j + 0.5) / N * 2 - 1, rr = x * x + y * y, k = (j * N + i) * 4; d[k + 3] = 0; if (rr > 1) continue;
    const z = Math.sqrt(1 - rr), wy = -y * cp0 + z * sp0, wz = y * sp0 + z * cp0, la = Math.asin(Math.max(-1, Math.min(1, wy))); let lo = Math.atan2(x, wz) + l0;
    const lon = (((lo / D) + 180) % 360 + 360) % 360 - 180, lat = la / D;
    const c = Math.max(0, Math.min(h - 1, Math.floor((90 - lat) / 180 * h))) * w + Math.floor((lon + 180) / 360 * w) % w;
    if (ar[c] !== 0) continue;
    let edge = 0;
    if (src && dRad < 3.2) { const cosd = Math.sin(la) * Math.sin(sLa) + Math.cos(la) * Math.cos(sLa) * Math.cos(lo - sLo); if (cosd < cdB) continue; if (cosd < cd) edge = 1; }
    const m = 0.5 + 0.5 * Math.sin(lat * 0.09 + lon * 0.05 + u * 0.35), hh = h0 + (h1 - h0) * m, sh = 0.7 + 0.3 * z;
    const [r, gg, b] = [1, 3, 5].map(q => parseInt(hsl2hex(hh, 70, edge ? 88 : 60).slice(q, q + 2), 16));
    d[k] = r * sh; d[k + 1] = gg * sh; d[k + 2] = b * sh; d[k + 3] = edge ? 255 : 230; }
  g.putImageData(img, 0, 0); ctx.save(); ctx.globalAlpha = a; ctx.drawImage(_LMK, cx - R, cy - R, 2 * R, 2 * R); ctx.restore();
}
function glassShape(ctx, x, y, w, h) { ctx.beginPath(); ctx.moveTo(x - w / 2, y - h); ctx.lineTo(x + w / 2, y - h); ctx.lineTo(x + w * 0.4, y); ctx.lineTo(x - w * 0.4, y); ctx.closePath(); }
function drawGlass(ctx, u, x, y, w, h, fill, col) {
  ctx.save(); glassShape(ctx, x, y, w, h); ctx.clip(); ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(x - w, y - h, w * 2, h);
  const top = y - h * fill; const g = ctx.createLinearGradient(0, top, 0, y); g.addColorStop(0, mixHex(col, '#ffffff', 0.3)); g.addColorStop(1, col); ctx.fillStyle = g; ctx.fillRect(x - w, top, w * 2, y - top);
  ctx.fillStyle = 'rgba(255,255,255,0.45)'; ctx.beginPath(); ctx.ellipse(x, top, w * 0.45, 8, 0, 0, 6.283); ctx.fill(); ctx.restore();
  glassShape(ctx, x, y, w, h); ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 6; ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillRect(x - w * 0.36, y - h * 0.9, 10, h * 0.7);
}

// ================================================================ 1. hook: a glass of tap water, slowly changing colour
function vHookL(ctx, u) {
  const k = easeInOut(prog(u, 1.0, 3.0));
  bgSky(ctx, ['#ffe6c8', '#ffd8b8', '#f4c8a8']); ctx.fillStyle = '#8ac0d8'; ctx.fillRect(0, 1300, W, H); ctx.fillStyle = '#a8d4e8'; ctx.fillRect(0, 1300, W, 26);
  ctx.fillStyle = '#c8d0d8'; roundRect(ctx, 400, 520, 60, 260, 20); ctx.fill(); roundRect(ctx, 400, 520, 260, 60, 24); ctx.fill(); ctx.fillRect(600, 560, 40, 70);
  if (u < 1.4) { ctx.fillStyle = '#9ad4ff'; ctx.fillRect(608, 630, 24, 1300 - 630 - 290 * Math.min(1, u)); }
  drawGlass(ctx, u, 620, 1300, 260, 380, Math.min(0.85, u * 0.7), mixHex('#8ad0ff', lsdCol(u, 0, 60), k));
  if (k > 0) glow(ctx, 620, 1120, 300, '230,160,255', 0.3 * k);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (u < 3.4) { ctx.save(); ctx.globalAlpha = 1 - easeInOut(prog(u, 3.0, 3.4)); shadowed(ctx, () => blip(ctx, u, 230, 1720, u > 1.6 ? 'shock' : 'happy', 0.8, 0.3), 30, 14, 'rgba(0,0,0,0.35)'); ctx.restore(); }
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['What if all the', 'WATER on Earth', 'became liquid LSD?'], 230, 0.15, { size: 96, out: OUT('hook'), mark: { line: 1, from: 0, to: 5, color: '#e0a8ff' } });
}

// ================================================================ 2. orbit: the change spreads across every ocean
function vPremiseL(ctx, u) {
  space(ctx, u);
  const R = 640, cx = 540, cy = 1230, lon0 = -35 + u * 4, lat0 = 22;
  globe(ctx, cx, cy, R, { lon0, lat0, t: u, ink: false, clouds: 0.25, lights: false });
  lsdOcean(ctx, u, cx, cy, R, lon0, lat0, 0.8, [-40, 25], 3.3 * easeInOut(prog(u, 0.3, 3.6)));
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `700 30px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.textAlign = 'center'; ctx.fillText('Hypothetical: water inside living bodies stays water', 540, 1800);
  say(ctx, u, ['Every ocean, river,', 'lake, raindrop and tap,', 'all at once'], 230, 0.15, { size: 80, out: OUT('premise') });
}

// ================================================================ 3. strength: one drop vs one glass
function vGlassL(ctx, u) {
  bgSky(ctx, ['#2a2a6a', '#4a3a8a', '#6a4aa0']);
  const dk = prog(u, 0.2, 0.6); ctx.fillStyle = '#e8e0f0'; roundRect(ctx, 210, 520, 60, 200, 26); ctx.fill(); ctx.fillStyle = '#ff8ac8'; roundRect(ctx, 200, 480, 80, 70, 30); ctx.fill();
  const dy = 740 + 380 * easeIn2(prog(u, 0.25, 0.6)); ctx.fillStyle = lsdCol(u, 0, 65); ctx.beginPath(); ctx.arc(240, dy, 18 * (dk > 0 ? 1 : 0), 0, 6.283); ctx.fill();
  if (u > 0.6) glow(ctx, 240, 1130, 120, '230,170,255', 0.5);
  ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.beginPath(); ctx.ellipse(240, 1140, 90, 18, 0, 0, 6.283); ctx.fill();
  drawGlass(ctx, u, 760, 1180, 300, 440, 0.85, lsdCol(u, 1, 58));
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  bigNum(ctx, u, '1 drop', 1250, 0.6, { size: 64, color: '#ffffff', out: OUT('glass') });
  bigNum(ctx, u, '≈ 1 dose', 1320, 0.8, { size: 50, color: '#e0a8ff', out: OUT('glass') });
  bigNum(ctx, u, 'One glass ≈ 5,000 doses', 1440, 1.9, { size: 76, color: '#ffd25a', out: OUT('glass') });
  bigNum(ctx, u, '~10× the biggest overdose', 1580, 3.2, { size: 56, color: '#ffffff', out: OUT('glass') });
  bigNum(ctx, u, 'anyone is known to survive', 1650, 3.4, { size: 56, color: '#ffffff', out: OUT('glass') });
  say(ctx, u, ['It’s street strength.', 'Every single sip'], 230, 0.15, { size: 86, out: OUT('glass') });
}

// ================================================================ 4. the planet-scale numbers
function vNumbersL(ctx, u) {
  space(ctx, u);
  const lon0 = 60 + u * 5; globe(ctx, 540, 1700, 520, { lon0, lat0: 10, t: u, ink: false, clouds: 0.25, lights: false }); lsdOcean(ctx, u, 540, 1700, 520, lon0, 10, 0.8);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Earth now holds'], 260, 0.15, { size: 84, out: OUT('numbers') });
  bigNum(ctx, u, '~2.8 quadrillion', 520, 0.3, { size: 100, color: '#ffd25a', out: OUT('numbers') });
  bigNum(ctx, u, 'tonnes of LSD', 630, 0.5, { size: 76, color: '#ffffff', out: OUT('numbers') });
  bigNum(ctx, u, '~3 quadrillion doses', 820, 1.6, { size: 80, color: '#e0a8ff', out: OUT('numbers') });
  bigNum(ctx, u, 'for every person alive', 910, 1.8, { size: 60, color: '#ffffff', out: OUT('numbers') });
}

// ================================================================ 5. ground: the morning drink, the city starts to warp (slow)
function vMorningL(ctx, u) {
  const k = easeInOut(prog(u, 0.6, 3.6));
  lsdSky(ctx, u, k);
  ctx.save(); ctx.translate(540, 1400); ctx.transform(1, 0, 0.12 * k * Math.sin(u * 0.7), 1, 0, 0); ctx.translate(-540, -1400);
  cityLayer(ctx, u, { base: 1400, seed: 11, hMin: 260, hMax: 800, wMin: 70, wMax: 150, gap: 10, col: mixHex('#7a8ab8', lsdCol(u, 2, 55), 0.5 * k), win: 'rgba(255,240,200,0.5)', winP: 0.45, ws: 7 });
  ctx.restore();
  ctx.fillStyle = mixHex('#a8a8b8', lsdCol(u, 4, 70), 0.35 * k); ctx.fillRect(0, 1400, W, H);
  massCrowd(ctx, u, { n: 600, yFar: 1420, yNear: 1920, sFar: 14, sNear: 110, seed: 5, col: '#2a2a5a', rim: lsdCol(u, 1, 70), panic: k * 0.6, flow: 8 });
  for (let i = 0; i < 4; i++) { const x = 190 + i * 230, y = 1880; person2(ctx, x, y, 200, { seed: i + 2, t: u, fall: 0.12 * k * Math.sin(u * 0.8 + i) }); ctx.fillStyle = '#ffffff'; roundRect(ctx, x + 30, y - 160, 34, 46, 6); ctx.fill(); ctx.fillStyle = lsdCol(u, i, 60); ctx.fillRect(x + 34, y - 154, 26, 10); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.5);
  say(ctx, u, ['8 billion people', 'have their morning drink'], 230, 0.15, { size: 84, out: 2.2 });
  say(ctx, u, ['Within an hour,', 'nearly everyone is tripping'], 230, 2.3, { size: 80, out: OUT('morning') });
}

// ================================================================ 6. bird's-eye: a freeway pileup
function carTop(ctx, x, y, rot, col, s = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(20,20,60,0.25)'; roundRect(ctx, -30, -52, 66, 112, 18); ctx.fill();
  ctx.fillStyle = col; roundRect(ctx, -32, -56, 64, 112, 18); ctx.fill(); ctx.fillStyle = 'rgba(30,40,80,0.7)'; roundRect(ctx, -24, -30, 48, 26, 8); ctx.fill(); roundRect(ctx, -24, 22, 48, 18, 6); ctx.fill();
  ctx.fillStyle = '#ffe9a0'; ctx.fillRect(-26, -58, 12, 6); ctx.fillRect(14, -58, 12, 6); ctx.restore(); }
function vFreewayL(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.9, 3.5, 18), spd = 900;
  ctx.fillStyle = '#7ab060'; ctx.fillRect(0, 0, W, H); ctx.translate(sx, sy);
  ctx.fillStyle = '#8a8a9a'; ctx.fillRect(170, 0, 740, H); ctx.fillStyle = '#e8e8f0'; ctx.fillRect(176, 0, 10, H); ctx.fillRect(894, 0, 10, H);
  ctx.fillStyle = '#f0f0f0'; for (let l = 1; l < 4; l++) for (let y = -200; y < H + 200; y += 160) ctx.fillRect(170 + l * 185 - 4, ((y + u * spd) % (H + 320)) - 160, 8, 70);
  const r0 = rng(21); for (let i = 0; i < 16; i++) { const y = ((r0() * (H + 400) + u * spd) % (H + 400)) - 200; puff(ctx, i % 2 ? 80 : 1000, y, 70, '#4a9a50', 1); }
  const r = rng(22), crashes = [];
  for (let i = 0; i < 20; i++) {
    const lane = i % 4, x0 = 262 + lane * 185, y0 = 150 + Math.floor(i / 4) * 360 + r() * 100, tc = 0.6 + r() * 2.6, col = CARCOL[i % CARCOL.length], spin = (r() - 0.5) * 6, dx = (r() - 0.5) * 260;
    let x = x0 + Math.sin(u * 0.9 + i) * 18 * prog(u, 0, tc), y = y0, rot = 0.06 * Math.sin(u * 1.1 + i);
    if (u > tc) { const d = u - tc, e = 1 - Math.exp(-d * 2.5); y += d * spd * 0.85; x += dx * e; rot += spin * e; crashes.push([x, y, d, i]); }
    carTop(ctx, x, y, rot, col, 1.05);
  }
  for (const [x, y, d, i] of crashes) { if (i % 3) continue; const f = R2(1 - d / 2.2); glow(ctx, x, y, 200 + d * 120, '255,190,90', 0.8 * f); puff(ctx, x, y, 60 + d * 70, '#ffd27a', 0.8 * f);
    for (let k = 0; k < 6; k++) puff(ctx, x + Math.sin(k * 2 + i) * 60 * d, y - 40 * k * d - 30, 40 + 25 * k * Math.min(1, d), mixHex('#b8a8c8', '#7a6a8a', k / 6), 0.55 * R2(1.6 - d * 0.3));
    debrisAtCam(ctx, x, y, d * 0.6, 30 + i, 16, '#5a5a7a'); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['Millions of drivers', 'lose it at once'], 230, 0.15, { size: 92, out: OUT('freeway') });
}

// ================================================================ 7. cockpit POV: the plane banks over a city
function vCockpitL(ctx, u) {
  const bank = 0.32 * Math.sin(u * 0.6) + 0.1, k = easeInOut(prog(u, 0.2, 3)), pitch = 120 * Math.sin(u * 0.45);
  ctx.save(); ctx.translate(540, 900); ctx.rotate(bank); ctx.translate(-540, -900 + pitch);
  ctx.fillStyle = grad(ctx, [mixHex('#3a7ad8', lsdCol(u, 0, 50), 0.5 * k), mixHex('#a8d4f8', lsdCol(u, 2, 78), 0.5 * k)]); ctx.fillRect(-800, -1400, W + 1600, 2300);
  ctx.fillStyle = mixHex('#6a9a6a', lsdCol(u, 3, 55), 0.3 * k); ctx.fillRect(-800, 900, W + 1600, 2000);
  const r = rng(31); for (let i = 0; i < 220; i++) { const zz = r(), x = -600 + r() * (W + 1200), y = 905 + zz * zz * 900; ctx.fillStyle = mixHex('#c8c8d8', '#8a9ab8', r()); ctx.fillRect(x, y, 6 + zz * 60, 3 + zz * 30); }
  const e = Math.max(0, u - 2.5); if (e > 0) { glow(ctx, 860, 905, 120 + e * 160, '255,200,110', 0.9 * R2(1.6 - e * 0.5)); for (let i = 0; i < 6; i++) puff(ctx, 860 + i * 8, 890 - i * 40 * Math.min(1, e), 24 + i * 12 * Math.min(1, e), '#9a8aa8', 0.7); }
  ctx.restore();
  ctx.fillStyle = '#3a4468'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, 520); ctx.lineTo(560, 580); ctx.lineTo(520, 580); ctx.lineTo(0, 520); ctx.fill();
  ctx.fillRect(510, 560, 60, 760); ctx.beginPath(); ctx.moveTo(0, 1300); ctx.lineTo(W, 1300); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
  ctx.fillStyle = '#2e3658'; ctx.fillRect(0, 1300, W, 40);
  for (let i = 0; i < 6; i++) { const x = 110 + i * 172, y = 1520; ctx.fillStyle = '#1e2648'; ctx.beginPath(); ctx.arc(x, y, 64, 0, 6.283); ctx.fill(); ctx.fillStyle = lsdCol(u, i, 55); ctx.beginPath(); ctx.arc(x, y, 50, 0, 6.283); ctx.fill();
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(x, y); const a = u * (0.4 + i * 0.15) + i; ctx.lineTo(x + Math.cos(a) * 42, y + Math.sin(a) * 42); ctx.stroke(); }
  ctx.save(); ctx.translate(540, 1700); ctx.rotate(-bank); ctx.fillStyle = '#5a6488'; roundRect(ctx, -200, -30, 400, 60, 30); ctx.fill(); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.4);
  say(ctx, u, ['~10,000 planes are', 'in the air. Pilots', 'drink water too'], 160, 0.15, { size: 78, out: OUT('cockpit') });
}

// ================================================================ 8. aerial night: the grid fails, a refinery burns
function vBlackoutL(ctx, u) {
  bgSky(ctx, ['#141a44', '#1e2458', '#2a2a66']);
  const k = easeInOut(prog(u, 0.4, 3.6)), r = rng(41);
  ctx.fillStyle = 'rgba(255,220,150,0.08)'; for (let x = 0; x < W; x += 90) ctx.fillRect(x, 0, 3, H); for (let y = 0; y < H; y += 90) ctx.fillRect(0, y, W, 3);
  for (let i = 0; i < 3200; i++) { const x = r() * W, y = 300 + r() * (H - 300), n = 0.5 + 0.5 * Math.sin(x * 0.006 + 1.3) * Math.cos(y * 0.005 - 0.7) + (r() - 0.5) * 0.15;
    if (n < k * 1.05) continue; ctx.fillStyle = i % 3 ? 'rgba(255,224,150,0.9)' : 'rgba(180,220,255,0.85)'; ctx.fillRect(x, y, 8, 8); }
  glow(ctx, 540, 1100, 900, '255,210,140', 0.35 * (1 - k));
  const fx = 760, fy = 1450, f = easeOut(prog(u, 2.2, 3.0));
  for (let i = 0; i < 5; i++) { ctx.fillStyle = '#5a6488'; ctx.beginPath(); ctx.arc(640 + i * 70, 1500 + (i % 2) * 60, 30, 0, 6.283); ctx.fill(); }
  if (f > 0) { glow(ctx, fx, fy, 420 * f, '255,170,70', 0.85); const d = u - 2.2;
    for (let i = 0; i < 12; i++) puff(ctx, fx + Math.sin(i * 1.7) * 70 + d * 40 * (i / 12), fy - i * 60 * Math.min(1.2, d), 50 + i * 14, mixHex('#ffcf7a', '#6a5a7a', i / 8), 0.75); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `700 30px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.textAlign = 'center'; ctx.fillText('Nuclear reactors shut themselves down automatically', 540, 1800);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Nobody can run the grid.', 'Cities go dark,', 'refineries burn'], 230, 0.15, { size: 80, out: OUT('blackout') });
}

// ================================================================ 9. savanna: every animal that drinks
function elephant(ctx, x, y, s, rot, col) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.fillStyle = col;
  ctx.beginPath(); ctx.ellipse(0, -90, 110, 70, 0, 0, 6.283); ctx.fill(); for (const lx of [-70, -30, 30, 70]) ctx.fillRect(lx - 14, -50, 28, 70);
  ctx.beginPath(); ctx.arc(110, -120, 50, 0, 6.283); ctx.fill(); ctx.lineWidth = 22; ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(140, -110); ctx.quadraticCurveTo(175, -40, 150, 10); ctx.stroke();
  ctx.fillStyle = mixHex(col, '#ffffff', 0.15); ctx.beginPath(); ctx.ellipse(85, -125, 30, 42, 0.2, 0, 6.283); ctx.fill(); ctx.restore(); }
function vSafariL(ctx, u) {
  const k = easeInOut(prog(u, 0.4, 3.2));
  lsdSky(ctx, u, 0.6 * k, ['#ff9a5a', '#ffc87a', '#ffe8b0']);
  glow(ctx, 760, 900, 300, '255,230,160', 0.7); ctx.fillStyle = '#fff0c0'; ctx.beginPath(); ctx.arc(760, 900, 90, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#c89a5a'; ctx.fillRect(0, 1150, W, H);
  ctx.fillStyle = lsdCol(u, 0, 62); ctx.beginPath(); ctx.ellipse(540, 1450, 460, 110, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,0.3)'; ctx.beginPath(); ctx.ellipse(500, 1430, 300, 30, 0, 0, 6.283); ctx.fill();
  for (let i = 0; i < 3; i++) { const sw = Math.sin(u * 0.8 + i * 2) * 0.12 * k; elephant(ctx, 180 + i * 330 + Math.sin(u * 0.6 + i) * 40 * k, 1330 - i * 30, 0.8 + (i % 2) * 0.25, sw, '#8a8aa8'); }
  const r = rng(51); for (let i = 0; i < 9; i++) { const x = r() * W, y = 1680 + r() * 200, ph = u * (0.8 + r()) + i; ctx.save(); ctx.translate(x + Math.sin(ph) * 50 * k, y); ctx.rotate(Math.sin(ph * 0.7) * 0.3 * k); ctx.fillStyle = '#e0c8a0'; ctx.fillRect(-50, -60, 100, 40); ctx.fillRect(-45, -20, 10, 40); ctx.fillRect(35, -20, 10, 40); ctx.fillRect(40, -90, 16, 40); ctx.restore(); }
  for (let i = 0; i < 18; i++) { const a = u * (0.6 + (i % 5) * 0.12) + i * 1.3, x = 540 + Math.cos(a) * (250 + i * 12) + Math.sin(a * 2.3) * 80, y = 700 + Math.sin(a * 1.4) * 160; ctx.strokeStyle = '#3a3a6a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(x - 16, y - 6); ctx.lineTo(x, y); ctx.lineTo(x + 16, y - 6); ctx.stroke(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Every animal that', 'drinks gets dosed too'], 230, 0.15, { size: 86, out: OUT('safari') });
}

// ================================================================ 10. underwater: the whole ocean is dosed
function vReefL(ctx, u) {
  bgSky(ctx, [lsdCol(u, 0, 62), lsdCol(u, 2, 42), mixHex(lsdCol(u, 3, 30), '#1a2a6a', 0.5)]);
  for (let i = 0; i < 6; i++) { ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.beginPath(); const x = 100 + i * 180 + Math.sin(u * 0.4 + i) * 40; ctx.moveTo(x, 0); ctx.lineTo(x + 70, 0); ctx.lineTo(x + 220, H); ctx.lineTo(x + 60, H); ctx.fill(); }
  const wx = lerp(1300, -500, prog(u, 0, 4.5)); ctx.fillStyle = 'rgba(50,60,120,0.75)'; ctx.beginPath(); ctx.ellipse(wx, 1000, 380, 110, -0.05, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(wx + 360, 1000); ctx.lineTo(wx + 520, 920); ctx.lineTo(wx + 520, 1080); ctx.fill();
  const r = rng(61); for (let i = 0; i < 90; i++) { const cx = r() * W, cy = 500 + r() * 1300, ph = u * (0.5 + r() * 0.6) + r() * 6, x = cx + Math.cos(ph) * 120 + Math.sin(ph * 2.1) * 40, y = cy + Math.sin(ph * 1.3) * 90, dir = -Math.sin(ph) >= 0 ? 1 : -1;
    ctx.save(); ctx.translate(x, y); ctx.scale(dir, 1); ctx.rotate(Math.sin(ph * 1.7) * 0.6); ctx.fillStyle = COLS[i % COLS.length]; ctx.beginPath(); ctx.ellipse(0, 0, 26, 12, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(-22, 0); ctx.lineTo(-40, -12); ctx.lineTo(-40, 12); ctx.fill(); ctx.restore(); }
  for (let i = 0; i < 9; i++) { const x = 60 + i * 120; ctx.fillStyle = COLS[(i + 3) % COLS.length]; ctx.beginPath(); ctx.ellipse(x, 1880, 60, 120 + (i % 3) * 40, Math.sin(u * 0.5 + i) * 0.15, 0, 6.283); ctx.fill(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Sea fish drink seawater', 'nonstop. All marine', 'life is soaking in it'], 230, 0.15, { size: 80, out: OUT('reef') });
}

// ================================================================ 11. toll: fires and crash glows across the night side
function vTollL(ctx, u) {
  space(ctx, u);
  const R = 700, cx = 540, cy = 1250, lon0 = 20 + u * 3, lat0 = 25, v = gView(lon0, lat0);
  globe(ctx, cx, cy, R, { lon0, lat0, t: u, ink: false, clouds: 0.15, lights: true, sun: [0.9, -0.2, -0.4] });
  lsdOcean(ctx, u, cx, cy, R, lon0, lat0, 0.35);
  const k = easeOut(prog(u, 0.4, 2.4));
  for (const [, lo, la, pop] of CITIES) { const [x, y, z] = v(lo, la); if (z < 0.1) continue; glow(ctx, cx + x * R, cy + y * R, (30 + pop * 4) * k, '255,170,80', 0.7 * z); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Deaths come from', 'crashes, falls and fires,', 'not the drug itself'], 230, 0.15, { size: 76, out: OUT('toll') });
  bigNum(ctx, u, 'Likely millions dead', 560, 1.2, { size: 84, color: '#ffd25a', out: OUT('toll') });
}

// ================================================================ 12. cross-section: rain falls clean
function vRainL(ctx, u) {
  bgSky(ctx, ['#4a8ae0', '#8ac0f0', '#d8ecff']);
  glow(ctx, 160, 520, 220, '255,240,180', 0.8); ctx.fillStyle = '#fff4c8'; ctx.beginPath(); ctx.arc(160, 520, 70, 0, 6.283); ctx.fill();
  ctx.fillStyle = lsdCol(u, 0, 58); ctx.fillRect(0, 1500, 620, H); ctx.fillStyle = 'rgba(255,255,255,0.3)'; for (let x = 0; x < 620; x += 90) ctx.fillRect(x + ((u * 30) % 90), 1520, 50, 6);
  ctx.fillStyle = '#7ab060'; ctx.beginPath(); ctx.moveTo(620, 1500); ctx.quadraticCurveTo(800, 1380, W, 1360); ctx.lineTo(W, H); ctx.lineTo(600, H); ctx.fill();
  const r = rng(71); for (let i = 0; i < 40; i++) { const x = 40 + r() * 540, y = 1480 - ((u * 220 + r() * 700) % 700); ctx.fillStyle = `rgba(255,255,255,${0.35 * (1 - (1480 - y) / 700)})`; ctx.beginPath(); ctx.arc(x, y, 8, 0, 6.283); ctx.fill(); }
  const ck = easeOut(prog(u, 0.3, 1.6)); for (let i = 0; i < 6; i++) puff(ctx, 640 + i * 70, 760 + (i % 2) * 40, 90 * ck, '#f0f4ff', 0.95);
  if (u > 1.4) for (let i = 0; i < 60; i++) { const x = 620 + r() * 420, y = 820 + ((u * 700 + r() * 600) % 560); ctx.fillStyle = '#4ab0ff'; ctx.beginPath(); ctx.ellipse(x, y, 5, 12, 0, 0, 6.283); ctx.fill(); }
  person2(ctx, 900, 1480, 190, { seed: 4, t: u }); ctx.fillStyle = '#c8d8f0'; roundRect(ctx, 800, 1400, 80, 80, 10); ctx.fill(); ctx.fillStyle = '#4ab0ff'; ctx.fillRect(806, 1440, 68, 34);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.45);
  say(ctx, u, ['LSD doesn’t evaporate.', 'Rain falls clean: the', 'only safe water left'], 230, 0.15, { size: 80, out: OUT('rain') });
}

// ================================================================ 13. final: the laced oceans from orbit
function vFinalL(ctx, u) {
  space(ctx, u);
  const R = 780, cx = 540, cy = 1150, lon0 = -150 + u * 4, lat0 = 5;
  globe(ctx, cx, cy, R, { lon0, lat0, t: u, ink: false, clouds: 0.45, lights: false });
  lsdOcean(ctx, u, cx, cy, R, lon0, lat0, 0.7);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['Rivers flush clean in weeks.', 'The oceans could stay', 'laced for thousands of years'], 230, 0.15, { size: 74, out: OUT('final') });
}
function vEndL(ctx, u) {
  space(ctx, u);
  globe(ctx, W / 2, 1420, 260, { lon0: u * 4, lat0: 15, t: u, ink: false }); lsdOcean(ctx, u, W / 2, 1420, 260, u * 4, 15, 0.6);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['WHAT IF,'], 720, 0.2, { size: 150, x: W / 2, align: 'center' });
  say(ctx, u, ['THOUGH?'], 880, 0.4, { size: 150, x: W / 2, align: 'center', color: C.yellow });
  say(ctx, u, ['Follow for more'], 1000, 0.9, { size: 50, weight: 800, x: W / 2, align: 'center' });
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
