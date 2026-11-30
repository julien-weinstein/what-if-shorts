// What if the Sun's gravity suddenly dropped by half?
//
// STRUCTURE (no formula): title -> the solar system unwinds (top-down) -> a running GAUGE (day / distance / sunlight) as Earth
// coasts away and freezes, cutting between orbit, sky, fields, city, sea ice, bunkers and deep-sea vents.
//
// PHYSICS (worked in python; hedged):
//  - Circular speed v = √(GM/r). With GM halved, escape speed at the same r is √(2·(GM/2)/r) = √(GM/r): exactly the old circular
//    speed. Earth: 29.8 km/s = the new escape speed -> a parabola: it leaves and never comes back. (Earth's orbit is slightly
//    eccentric; near perihelion (Nov-Feb) it's a little faster than circular -> it escapes. Other planets escape or swing out on
//    huge elongated orbits depending on where they are -> "the solar system flies apart".)
//  - Parabolic coast from 1 AU (Barker's equation, μ = GM/2): Mars's orbit (1.5 AU) ~3 months, 2 AU ~5 months, Jupiter's orbit
//    (5.2 AU) ~1.6 yr, Neptune's (30 AU) ~18 yr, 100 AU ~110 yr. Sunlight ∝ 1/r²: 44% at 1.5 AU, 25% at 2 AU, 3.7% at 5.2 AU.
//  - Equilibrium surface temperature ∝ r^-1/2 (lagged by ocean heat): ~-40 °C at 1.5 AU, ~-70 °C at 2 AU, ~-150 °C at 5 AU.
//  - The Moon is bound to Earth (Earth's gravity unchanged) -> it comes along.
//  - Under thickening ice, geothermal heat could keep the deep ocean liquid for a long time; life at hydrothermal vents could
//    hang on (hedged). People could survive only underground with nuclear/geothermal power (hedged "could").
//  - (The Sun's own structure would also readjust to weaker gravity; left off screen as too uncertain.)

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['unwind', 5.0, [[0.3, 'rumble:4.0'], [2.0, 'boom']]],
  ['speed', 3.5, [[0.3, 'impact'], [1.6, 'impact']]],
  ['moon', 3.5, [[0.2, 'swell:3.2']]],
  ['sky', 4.0, [[0.2, 'air'], [0.4, 'swell:3.4']]],
  ['frost', 3.5, [[0.2, 'heart:3.2']]],
  ['blizzard', 4.0, [[0.2, 'roar:3.6'], [1.4, 'boom']]],
  ['seaice', 4.0, [[0.3, 'rumble:3.6'], [2.0, 'boom']]],
  ['jupiter', 5.0, [[0.2, 'swell:4.2']]],
  ['bunker', 4.0, [[0.2, 'heart:3.6']]],
  ['vents', 3.5, [[0.2, 'rumble:3.2']]],
  ['final', 5.5, [[0.2, 'swell:5.1']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: "What if the Sun's gravity dropped by half?",
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 96, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleG, unwind: vUnwindG, speed: vSpeedG, moon: vMoonG, sky: vSkyG, frost: vFrostG, blizzard: vBlizzardG, seaice: vSeaIceG,
              jupiter: vJupiterG, bunker: vBunkerG, vents: vVentsG, final: vFinalG, end: vEndG };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
// gauge: days since the change at each scene start/end; distance from the parabola (Barker), sunlight = 1/r²
const DAYS = { unwind: [0, 1], speed: [1, 3], moon: [3, 10], sky: [10, 60], frost: [60, 96], blizzard: [96, 155], seaice: [155, 274], jupiter: [274, 572], bunker: [572, 1300], vents: [1300, 6679], final: [6679, 39335] };
function rOfDays(d) { const mu = 6.635e19, q = 1.496e11, t = d * 86400, A = 3 * t / Math.sqrt(2 * q ** 3 / mu), B = Math.cbrt(A / 2 + Math.sqrt(A * A / 4 + 1)), D = B - 1 / B; return 1 + D * D; }
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.2);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  gauge(ctx, t);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.32, contrast: 1.06, saturate: 1.15, vignette: 0.36 });
}
function gauge(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const r0 = DAYS[n]; if (!r0) return;
  const dur = SCENES.find(s => s[0] === n)[1], d = r0[0] * Math.pow(Math.max(1, r0[1]) / Math.max(1, r0[0]), prog(t - START[n], 0, dur - 0.2)) * (r0[0] ? 1 : 0) + (r0[0] ? 0 : lerp(r0[0], r0[1], prog(t - START[n], 0, dur - 0.2)));
  const r = rOfDays(d), sun = 100 / (r * r), dl = d < 365 ? `DAY ${Math.max(1, Math.round(d))}` : `YEAR ${(d / 365.25).toFixed(d < 3650 ? 1 : 0)}`;
  const rows = [[dl, '#ffd25a'], [`${r.toFixed(r < 10 ? 2 : 0)} AU FROM THE SUN`, '#ffffff'], [`SUNLIGHT ${sun < 1 ? sun.toFixed(2) : Math.round(sun)}%`, '#8ad8ff']];
  ctx.save(); ctx.fillStyle = 'rgba(20,16,50,0.6)'; roundRect(ctx, W - 420, 60, 380, 160, 16); ctx.fill(); ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 3; roundRect(ctx, W - 420, 60, 380, 160, 16); ctx.stroke();
  ctx.fillStyle = 'rgba(255,210,90,0.25)'; ctx.fillRect(W - 400, 196, 340, 10); ctx.fillStyle = '#ffd25a'; ctx.fillRect(W - 400, 196, 340 * Math.min(1, sun / 100), 10);
  ctx.textAlign = 'left'; rows.forEach(([s, c], i) => { ctx.font = `900 ${i ? 26 : 34}px ${FONT}`; ctx.fillStyle = c; ctx.fillText(s, W - 400, 100 + i * 38); }); ctx.restore();
}
function stampG(ctx, u, at, out, lines, y, col = '#ffd25a', size = 96) {
  if (u < at || u > out + 0.25) return; const p = prog(u, at, at + 0.22), s = lerp(1.8, 1, easeOut(p)), e = 1 - prog(u, out, out + 0.25);
  ctx.save(); ctx.globalAlpha = R2(p * 3) * e; ctx.translate(W / 2, y); ctx.rotate(-0.04); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.lineJoin = 'round';
  lines.forEach((l, i) => { const sz = i ? size * 0.55 : size; ctx.font = `900 ${sz}px ${FONT}`; ctx.lineWidth = sz * 0.16; ctx.strokeStyle = 'rgba(30,20,60,0.85)'; ctx.strokeText(l, 0, i * size * 0.85); ctx.fillStyle = i ? '#ffffff' : col; ctx.fillText(l, 0, i * size * 0.85); });
  ctx.restore();
}
const zoomG = (ctx, k, cx = W / 2, cy = H / 2) => { ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy); };
function sunG(ctx, x, y, r, a = 1) { glow(ctx, x, y, r * 4, '255,220,150', 0.7 * a); ctx.globalAlpha = a; ctx.fillStyle = '#fff0c0'; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); ctx.globalAlpha = 1; }
function moonG(ctx, x, y, r) { const g = ctx.createRadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.addColorStop(0, '#f0f0f4'); g.addColorStop(1, '#9a9aa8'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); }
function snowG(ctx, u, n, sp, a = 0.8, seed = 1) { const r = rng(seed); ctx.fillStyle = `rgba(255,255,255,${a})`; for (let i = 0; i < n; i++) { const x = (r() * 1300 + u * sp * 0.6 * (0.5 + r())) % 1300 - 100, y = (r() * 2100 + u * sp * (0.6 + r())) % 2100 - 100; ctx.beginPath(); ctx.arc(x, y, 3 + r() * 5, 0, 6.283); ctx.fill(); } }

// ================================================================ 1. title
function vTitleG(ctx, u) {
  space(ctx, u); zoomG(ctx, 1 + u * 0.04, 540, 1100);
  sunG(ctx, 540, 1150, 260 - u * 20);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1720, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  say(ctx, u, ['What if the Sun’s', 'GRAVITY dropped', 'by half?'], 260, 0.1, { size: 96, out: OUT('title'), mark: { line: 1, from: 0, to: 7, color: '#ffd25a' } });
}

// ================================================================ 2. top-down: every orbit unwinds into an escape path
function vUnwindG(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1150, k = easeIn2(prog(u, 0.4, 4.4)), [sx, sy] = shakeOffset(u, 2, 1.6, 8); ctx.translate(sx, sy); zoomG(ctx, 1.1 - 0.35 * k, cx, cy);
  sunG(ctx, cx, cy, 36);
  const pl = [[110, '#c8c0b0', 8, 2.2], [180, '#e8c890', 12, 0.8], [250, '#4a9ae0', 14, 0.0], [380, '#ff8a5a', 10, -1.2], [560, '#e8c8a0', 26, 2.8], [720, '#f0dca0', 22, 4.0]];
  for (const [rr, c, s, a0] of pl) {
    ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(cx, cy, rr, 0, 6.283); ctx.stroke();
    // parabola from perihelion at angle a0: r = 2q/(1+cos ν)
    const nu = lerp(0, 2.6, k) * (rr < 300 ? 1 : 0.5); ctx.strokeStyle = c; ctx.globalAlpha = 0.6; ctx.lineWidth = 4; ctx.setLineDash([10, 10]); ctx.beginPath();
    for (let f = 0; f <= nu + 1e-6; f += 0.05) { const r = 2 * rr / (1 + Math.cos(f)), x = cx + Math.cos(a0 + f) * r, y = cy + Math.sin(a0 + f) * r; f ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1;
    const r = 2 * rr / (1 + Math.cos(nu)); ctx.fillStyle = c; ctx.beginPath(); ctx.arc(cx + Math.cos(a0 + nu) * r, cy + Math.sin(a0 + nu) * r, s, 0, 6.283); ctx.fill(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Every planet is now', 'moving at escape speed.', 'The orbits unwind'], 270, 0.1, { size: 80, out: OUT('unwind') });
}

// ================================================================ 3. Earth speeding off: the coincidence, stamped
function vSpeedG(ctx, u) {
  space(ctx, u); zoomG(ctx, 1 + u * 0.06, 540, 1100);
  const r = rng(3); for (let i = 0; i < 40; i++) { const y = r() * H, x = ((r() * 1400 - u * 600 * (0.5 + r())) % 1400 + 1400) % 1400 - 200; ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillRect(x, y, 80, 3); }
  globe(ctx, 540, 1250, 380, { lon0: u * 20, lat0: 15, t: u, ink: false, clouds: 0.4, lights: false, sun: [-0.9, 0, 0.4] });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampG(ctx, u, 0.3, OUT('speed'), ['EARTH: 29.8 km/s'], 380, '#8ad8ff', 100);
  stampG(ctx, u, 1.6, OUT('speed'), ['ESCAPE: 29.8 km/s', 'exactly the same'], 540, '#ffd25a', 100);
}

// ================================================================ 4. the Moon comes along
function vMoonG(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1150;
  ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.setLineDash([12, 12]); ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(cx, cy, 380, 120, -0.2, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
  const a = u * 1.4, mx = cx + Math.cos(a) * 380 * Math.cos(-0.2) - Math.sin(a) * 120 * Math.sin(-0.2), my = cy + Math.cos(a) * 380 * Math.sin(-0.2) + Math.sin(a) * 120 * Math.cos(-0.2), front = Math.sin(a) > 0;
  if (!front) moonG(ctx, mx, my, 50);
  globe(ctx, cx, cy, 240, { lon0: u * 20, lat0: 15, t: u, ink: false, clouds: 0.4, lights: false, sun: [-0.9, 0, 0.4] });
  if (front) moonG(ctx, mx, my, 50);
  sunG(ctx, -80, 400, 30, 0.8);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Earth’s gravity is', 'unchanged. The Moon', 'comes with us'], 270, 0.1, { size: 84, out: OUT('moon') });
}

// ================================================================ 5. beach time-lapse: the Sun shrinks in the sky
function vSkyG(ctx, u) {
  const k = easeInOut(prog(u, 0, 4)); bgSky(ctx, [mixHex('#3a7ad8', '#2a3a7a', k), mixHex('#8ac0f0', '#6a7ab0', k), mixHex('#f0f0e0', '#c8c0c8', k)]);
  sunG(ctx, 540, 640, lerp(90, 58, k), 1 - 0.3 * k);
  ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.setLineDash([10, 10]); ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(540, 640, 90, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
  sea(ctx, u, 1250, [mixHex('#3a8ad0', '#3a5a8a', k), mixHex('#1a5aa0', '#2a3a6a', k)], null, 5);
  ctx.fillStyle = mixHex('#f0dca8', '#c8c4c8', k); ctx.beginPath(); ctx.moveTo(-50, 1550); ctx.quadraticCurveTo(540, 1480, W + 50, 1560); ctx.lineTo(W + 50, H); ctx.lineTo(-50, H); ctx.fill();
  for (let i = 0; i < 3; i++) person2(ctx, 260 + i * 260, 1800, 210, { seed: i + 2, t: u });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `700 28px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.textAlign = 'center'; ctx.fillText('dashed circle = the Sun on day 1', 540, 820);
  scrim(ctx, 600, 0.5);
  say(ctx, u, ['Every day the Sun', 'looks a little smaller'], 290, 0.1, { size: 84, out: OUT('sky') });
}

// ================================================================ 6. farmland: frost on the crops
function vFrostG(ctx, u) {
  const k = easeInOut(prog(u, 0, 3.2)); bgSky(ctx, ['#4a5a8a', '#8a94b8', '#d8d8e0']); sunG(ctx, 800, 600, 50, 0.7);
  ctx.fillStyle = mixHex('#6aa858', '#c8d0d8', k); ctx.fillRect(0, 1100, W, H);
  const r = rng(61); for (let i = 0; i < 240; i++) { const x = r() * W, y = 1120 + r() * 800, s = 0.4 + (y - 1120) / 800 * 1.4; ctx.strokeStyle = mixHex('#5a9a4a', '#e8f0f8', R2(k * 1.3 - r() * 0.3)); ctx.lineWidth = 3 * s; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 6 * s, y - 70 * s, x + 4 * s, y - 130 * s * (1 - 0.4 * k)); ctx.stroke(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampG(ctx, u, 1.0, OUT('frost'), ['HALF THE SUNLIGHT', 'crops freeze worldwide'], 1500, '#8ad8ff', 92);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Three months in, we', 'pass Mars’s orbit'], 290, 0.1, { size: 84, out: OUT('frost') });
}

// ================================================================ 7. city in a blizzard
function vBlizzardG(ctx, u) {
  const [sx, sy] = shakeOffset(u, 1.4, 1.2, 10); bgSky(ctx, ['#5a6a9a', '#9aa4c4', '#d8dce8']); ctx.translate(sx, sy); zoomG(ctx, 1 + u * 0.04, 540, 1300);
  cityLayer(ctx, u, { base: 1450, seed: 71, hMin: 300, hMax: 850, wMin: 80, wMax: 160, gap: 8, col: '#7a84a8', win: 'rgba(255,230,170,0.5)', winP: 0.4, ws: 7, top: '#ffffff' });
  ctx.fillStyle = '#e8eef8'; ctx.fillRect(-60, 1450, W + 120, H);
  for (let i = 0; i < 4; i++) { const x = 120 + i * 260; ctx.fillStyle = '#f4f8ff'; ctx.beginPath(); ctx.ellipse(x, 1560, 130, 50, 0, 0, 6.283); ctx.fill(); carSide(ctx, x, 1560, 0.9, CARCOL[i], 0, 1); ctx.fillStyle = '#f4f8ff'; ctx.fillRect(x - 80, 1488, 160, 18); }
  snowG(ctx, u, 260, 900, 0.85, 72);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampG(ctx, u, 1.4, OUT('blizzard'), ['HEADING FOR ~-70 °C', 'as the oceans’ stored heat runs out'], 1150, '#8ad8ff', 90);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Five months: a', 'winter with no end'], 290, 0.1, { size: 88, out: OUT('blizzard') });
}

// ================================================================ 8. bird's-eye: the sea freezes over, ships locked in
function vSeaIceG(ctx, u) {
  const k = easeInOut(prog(u, 0, 3.6)); ctx.fillStyle = '#2a5a90'; ctx.fillRect(0, 0, W, H); zoomG(ctx, 1.12 - u * 0.03, 540, 1000);
  const r = rng(81); for (let i = 0; i < 220; i++) { const x = r() * W, y = r() * H, t0 = r(); if (t0 > k) continue; ctx.fillStyle = mixHex('#c8dcf0', '#f4f8ff', r()); ctx.beginPath(); ctx.moveTo(x, y); for (let j = 0; j < 6; j++) { const a = j / 6 * 6.283, rr = 60 + r() * 90; ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } ctx.fill(); }
  for (let i = 0; i < 3; i++) { const x = 220 + i * 320, y = 700 + i * 380; ctx.save(); ctx.translate(x, y); ctx.rotate(0.3); ctx.fillStyle = '#e8e0f0'; ctx.beginPath(); ctx.moveTo(-180, -36); ctx.lineTo(160, -36); ctx.lineTo(200, 0); ctx.lineTo(160, 36); ctx.lineTo(-180, 36); ctx.fill(); for (let c = 0; c < 6; c++) { ctx.fillStyle = COLS[(c + i) % COLS.length]; ctx.fillRect(-160 + c * 52, -26, 46, 52); } ctx.restore(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['The oceans start', 'freezing over'], 290, 0.1, { size: 88, out: OUT('seaice') });
}

// ================================================================ 9. orbit: a white Earth sails past Jupiter's orbit
function vJupiterG(ctx, u) {
  space(ctx, u); const k = easeInOut(prog(u, 0, 4.5));
  sunG(ctx, 120, 300, 8, 0.9);
  const jx = lerp(1200, 820, k), jy = 700; const g = ctx.createRadialGradient(jx - 60, jy - 60, 20, jx, jy, 260); g.addColorStop(0, '#f8e8c8'); g.addColorStop(1, '#b8885a'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(jx, jy, 260, 0, 6.283); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.arc(jx, jy, 260, 0, 6.283); ctx.clip(); for (let i = 0; i < 8; i++) { ctx.fillStyle = i % 2 ? 'rgba(200,140,90,0.45)' : 'rgba(255,240,210,0.3)'; ctx.fillRect(jx - 260, jy - 230 + i * 60, 520, 30); } ctx.restore();
  ctx.font = `800 28px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.textAlign = 'center'; ctx.fillText('Jupiter, drifting off too', jx, jy + 310);
  const ex = lerp(-100, 420, k); globe(ctx, ex, 1350, 220, { lon0: u * 10, lat0: 15, t: u, ink: false, clouds: 0.9, lights: false, ice: true, sun: [-0.9, -0.4, 0.3] });
  ctx.save(); ctx.beginPath(); ctx.arc(ex, 1350, 220, 0, 6.283); ctx.clip(); ctx.fillStyle = 'rgba(240,246,255,0.75)'; ctx.fillRect(ex - 220, 1130, 440, 440); ctx.restore(); moonG(ctx, ex + 300, 1200, 40);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['A year and a half in,', 'a frozen Earth sails', 'past Jupiter’s orbit'], 270, 0.1, { size: 80, out: OUT('jupiter') });
}

// ================================================================ 10. cross-section: survivors underground
function vBunkerG(ctx, u) {
  bgSky(ctx, ['#0e1236', '#1a1e48', '#22265a']); stars(ctx, u, 0.5);
  ctx.fillStyle = '#e8eef8'; ctx.fillRect(0, 600, W, 80); ctx.fillStyle = '#7a6a7a'; ctx.fillRect(0, 680, W, H); ctx.fillStyle = '#6a5a6a'; for (let y = 760; y < H; y += 150) ctx.fillRect(0, y, W, 24);
  ctx.fillStyle = '#e8e0d0'; roundRect(ctx, 120, 1150, 840, 420, 30); ctx.fill(); ctx.fillStyle = '#d0c8b8'; ctx.fillRect(500, 680, 80, 470);
  glow(ctx, 540, 1720, 260, '255,150,80', 0.6); ctx.fillStyle = '#ff9a5a'; ctx.beginPath(); ctx.ellipse(540, 1760, 220, 40, 0, 0, 6.283); ctx.fill();
  for (let i = 0; i < 6; i++) person2(ctx, 220 + i * 130, 1540, 150, { seed: i, t: u });
  ctx.fillStyle = '#ffe9a0'; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.arc(220 + i * 220, 1190, 14, 0, 6.283); ctx.fill(); glow(ctx, 220 + i * 220, 1190, 60, '255,240,180', 0.5); }
  ctx.font = `800 28px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('geothermal heat', 540, 1830);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['A few could survive', 'deep underground on', 'nuclear or volcanic heat'], 270, 0.1, { size: 78, out: OUT('bunker') });
}

// ================================================================ 11. deep-sea vents under the ice
function vVentsG(ctx, u) {
  bgSky(ctx, ['#1a3a6a', '#12284e', '#0a1a3a']); ctx.fillStyle = '#e8f0fa'; ctx.fillRect(0, 0, W, 160); ctx.fillStyle = 'rgba(200,220,240,0.4)'; ctx.fillRect(0, 160, W, 30);
  ctx.fillStyle = '#3a3048'; ctx.beginPath(); ctx.moveTo(-50, H); ctx.lineTo(-50, 1600); ctx.lineTo(300, 1500); ctx.lineTo(400, 1300); ctx.lineTo(480, 1500); ctx.lineTo(760, 1560); ctx.lineTo(W + 50, 1450); ctx.lineTo(W + 50, H); ctx.fill();
  for (let i = 0; i < 10; i++) { const ph = (u * 0.5 + i / 10) % 1; puff(ctx, 400 + Math.sin(i) * 20, 1300 - ph * 700, 30 + ph * 70, '#6a6a8a', 0.6 * (1 - ph)); }
  glow(ctx, 400, 1310, 120, '255,170,100', 0.6);
  const r = rng(91); for (let i = 0; i < 30; i++) { const x = 260 + r() * 300, y = 1380 + r() * 160; ctx.strokeStyle = '#ff8a8a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.sin(u + i) * 6, y - 50); ctx.stroke(); ctx.fillStyle = '#f0f0f8'; ctx.fillRect(x - 5, y - 4, 10, 20); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Under kilometres of ice,', 'life could hang on at', 'deep-sea vents'], 270, 0.1, { size: 80, out: OUT('vents') });
}

// ================================================================ 12. final: a rogue planet; the Sun is just a star
function vFinalG(ctx, u) {
  space(ctx, u, 0.4); const k = easeInOut(prog(u, 0, 5)); zoomG(ctx, 1.15 - 0.1 * k, 540, 1200);
  const r = rng(95); for (let i = 0; i < 50; i++) { ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.arc(r() * W, r() * 900, 1 + r() * 2, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = '#fff6d8'; ctx.beginPath(); ctx.arc(900, 700, 6, 0, 6.283); ctx.fill(); glow(ctx, 900, 700, 30, '255,240,200', 0.8);
  ctx.strokeStyle = 'rgba(255,240,200,0.6)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(880, 720); ctx.lineTo(800, 800); ctx.stroke(); ctx.font = `800 28px ${FONT}`; ctx.fillStyle = 'rgba(255,240,200,0.9)'; ctx.textAlign = 'right'; ctx.fillText('the Sun', 790, 825);
  const cx = 480, cy = 1350, R = 460; const g = ctx.createRadialGradient(cx + R * 0.35, cy - R * 0.35, R * 0.1, cx, cy, R); g.addColorStop(0, '#e8eef8'); g.addColorStop(0.7, '#9aa4c0'); g.addColorStop(1, '#3a4068'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); ctx.strokeStyle = 'rgba(120,140,180,0.4)'; ctx.lineWidth = 6; const q = rng(96); for (let i = 0; i < 14; i++) { ctx.beginPath(); let x = cx + (q() - 0.5) * R * 1.6, y = cy + (q() - 0.5) * R * 1.6; ctx.moveTo(x, y); for (let j = 0; j < 4; j++) { x += (q() - 0.5) * 160; y += (q() - 0.5) * 100; ctx.lineTo(x, y); } ctx.stroke(); } ctx.restore();
  moonG(ctx, cx + 560, cy - 300, 50);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Earth becomes a rogue', 'planet. The Sun: just', 'another star'], 270, 0.1, { size: 84, out: OUT('final') });
}
function vEndG(ctx, u) {
  space(ctx, u);
  globe(ctx, W / 2, 1420, 260, { lon0: u * 4, lat0: 15, t: u, ink: false });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['WHAT IF,'], 720, 0.1, { size: 150, x: W / 2, align: 'center' });
  say(ctx, u, ['THOUGH?'], 880, 0.25, { size: 150, x: W / 2, align: 'center', color: C.yellow });
  say(ctx, u, ['Follow for more'], 1000, 0.6, { size: 50, weight: 800, x: W / 2, align: 'center' });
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
