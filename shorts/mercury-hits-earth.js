// What if Mercury crashed into Earth?   (v2: disaster-movie cut; v1 archived in archive/mercury-hits-earth-v1.js)
//
// Owner feedback on v1: "same exact formula... where's the action? I want my Michael Bay." -> cold open, live countdown HUD,
// 16 fast cuts (2.5-4 s), POV shots (ISS, fighter jet, street), numbers stamped over the action instead of stat cards.
//
// NUMBERS (worked in python; hedged):
//  - Mercury: 3.30e23 kg ≈ 330 quintillion tonnes (~4.5 Moons), radius 2,440 km (~1.4x the Moon). Iron core ~85% of its radius.
//  - Approach orbit (0.31-1 AU) meets Earth at ~9.4 km/s; + mutual escape speed ~9.8 km/s -> impact ~13.5 km/s.
//  - ~2 h out (~100,000 km): ~5x the Moon's width. At 50,000 km: tidal pull ~2,000x the Moon's.
//  - Fluid Roche limit ≈ 15,600 km > contact at 8,800 km -> crust torn off just before contact (hedged); fragments arrive first.
//  - Energy ½·μ·v² ≈ 2.9e31 J ≈ ~70 million Chicxulubs ≈ ~13% of Earth's binding energy. Oceans need ~0.01% to boil
//    (timescale: a rock-vapor atmosphere boils them off within weeks; hedged "within weeks").
//  - Giant impacts throw debris into orbit -> a ring that could clump into a new moon (hedged "could").
//  - Toll: every living thing on Earth.

const SCENES = [
  ['cold', 5.0, [[0.1, 'roar:4.6'], [2.6, 'boom']]],
  ['iss', 3.5, [[0.1, 'swell:3.2']]],
  ['screens', 3.0, [[0.1, 'heart:2.8']]],
  ['harbour', 4.0, [[0.1, 'drawback:1.2'], [1.3, 'roar:2.6'], [2.6, 'boom']]],
  ['jet', 3.5, [[0.1, 'roar:3.3'], [2.2, 'boom']]],
  ['crust', 3.5, [[0.1, 'rumble:3.3'], [1.6, 'boom']]],
  ['meteors', 3.5, [[0.3, 'boom'], [0.35, 'impact'], [1.2, 'boom'], [2.0, 'boom'], [2.05, 'impact'], [2.8, 'boom']]],
  ['fill', 3.0, [[0.1, 'drawback:2.8']]],
  ['impact', 4.5, [[0.8, 'boom'], [0.82, 'impact'], [0.9, 'roar:3.5'], [2.4, 'boom']]],
  ['wall', 4.0, [[0.2, 'roar:3.8'], [1.6, 'boom'], [1.62, 'impact']]],
  ['shock', 3.5, [[0.1, 'roar:3.3'], [0.6, 'boom'], [1.8, 'impact']]],
  ['boil', 3.5, [[0.1, 'roar:3.3']]],
  ['lava', 3.5, [[0.2, 'boom'], [1.4, 'boom'], [2.4, 'impact']]],
  ['pullback', 4.5, [[0.2, 'swell:4.2']]],
  ['final', 5.0, [[0.2, 'swell:4.6']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;
const T_IMPACT = START.impact + 0.8;

const SHORT = {
  title: 'What if Mercury crashed into Earth?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 112, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { cold: vColdM, iss: vIssM, screens: vScreensM, harbour: vHarbourM, jet: vJetM, crust: vCrustM, meteors: vMeteorsM, fill: vFillM,
              impact: vImpactM, wall: vWallM, shock: vShockM, boil: vBoilM, lava: vLavaM, pullback: vPullbackM, final: vFinalM, end: vEndM };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
// countdown shown in each pre-impact scene: seconds-to-impact at that scene's start (time compresses between cuts)
const CLOCK = { iss: 7200, screens: 4200, harbour: 2400, jet: 720, crust: 300, meteors: 120, fill: 30 };
const AFTER = { wall: 20, shock: 90, boil: 3 * 86400, lava: 9 * 86400 };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.2);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  mhud(ctx, t);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.36, contrast: 1.08, saturate: 1.18, vignette: 0.38 });
}
const pad = n => String(Math.floor(n)).padStart(2, '0');
function mhud(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; if (!n || n === 'end' || n === 'pullback' || n === 'final') return;
  const u = t - START[n]; let txt, col = '#ffd25a';
  if (n === 'cold') { if (u < 2.2) return; txt = 'IMPACT +00:00:20'; col = '#ffb07a'; }
  else if (CLOCK[n] !== undefined) { const s = Math.max(0, CLOCK[n] - u); txt = `IMPACT IN ${pad(s / 3600)}:${pad((s % 3600) / 60)}:${pad(s % 60)}`; }
  else if (n === 'impact') { const s = t - T_IMPACT; txt = s < 0 ? `IMPACT IN 00:00:0${Math.ceil(-s)}` : `IMPACT +00:00:0${Math.floor(s)}`; col = s < 0 ? '#ffd25a' : '#ffb07a'; }
  else { const s = AFTER[n] + u; txt = s < 86400 ? `IMPACT +${pad(s / 3600)}:${pad((s % 3600) / 60)}:${pad(s % 60)}` : `IMPACT +${Math.floor(s / 86400)} DAYS`; col = '#ffb07a'; }
  ctx.save(); ctx.font = `900 34px ${FONT}`; ctx.textAlign = 'right'; const w = ctx.measureText(txt).width + 40;
  ctx.fillStyle = 'rgba(20,16,50,0.55)'; roundRect(ctx, W - 40 - w, 70, w, 58, 14); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 3; roundRect(ctx, W - 40 - w, 70, w, 58, 14); ctx.stroke();
  ctx.fillStyle = col; ctx.fillText(txt, W - 60, 111); ctx.restore();
}
// stamp: a number that slams onto the action (scale-in, slight tilt)
function stamp(ctx, u, at, out, lines, y, col = '#ffd25a', size = 96) {
  if (u < at || u > out + 0.25) return; const p = prog(u, at, at + 0.22), s = lerp(1.8, 1, easeOut(p)), e = 1 - prog(u, out, out + 0.25);
  ctx.save(); ctx.globalAlpha = R2(p * 3) * e; ctx.translate(W / 2, y); ctx.rotate(-0.04); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.lineJoin = 'round';
  lines.forEach((l, i) => { const sz = i ? size * 0.55 : size; ctx.font = `900 ${sz}px ${FONT}`; ctx.lineWidth = sz * 0.16; ctx.strokeStyle = 'rgba(30,20,60,0.85)'; ctx.strokeText(l, 0, i * size * 0.85); ctx.fillStyle = i ? '#ffffff' : col; ctx.fillText(l, 0, i * size * 0.85); });
  ctx.restore();
}

// ---------------------------------------------------------------- art kit for this short
function mercury(ctx, x, y, r, o = {}) {
  if (r <= 0) return; const { sun = [-0.55, -0.35], hot = 0, cracks = 0 } = o;
  glow(ctx, x, y, r * 1.15, hot ? '255,190,120' : '220,220,230', 0.2 + 0.4 * hot);
  const g = ctx.createRadialGradient(x + sun[0] * r * 0.6, y + sun[1] * r * 0.6, r * 0.05, x, y, r); g.addColorStop(0, mixHex('#d8d4d0', '#fff0d0', hot)); g.addColorStop(0.6, mixHex('#9a9298', '#e89a5a', hot)); g.addColorStop(1, mixHex('#4a4650', '#a0503a', hot));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.clip(); const q = rng(11);
  for (let i = 0; i < 40; i++) { const cx = x + (q() - 0.5) * 2 * r, cy = y + (q() - 0.5) * 2 * r, cr = r * (0.03 + q() * q() * 0.16); ctx.fillStyle = 'rgba(60,56,70,0.28)'; ctx.beginPath(); ctx.arc(cx, cy, cr, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.arc(cx - cr * 0.2, cy - cr * 0.2, cr * 0.7, 0, 6.283); ctx.fill(); }
  if (cracks > 0) { ctx.strokeStyle = `rgba(255,190,100,${cracks})`; ctx.lineWidth = Math.max(2, r * 0.02); for (let i = 0; i < 9; i++) { ctx.beginPath(); let px = x + (q() - 0.5) * r, py = y + (q() - 0.5) * r; ctx.moveTo(px, py); for (let k = 0; k < 6; k++) { px += (q() - 0.5) * r * 0.35; py += (q() - 0.5) * r * 0.35; ctx.lineTo(px, py); } ctx.stroke(); } }
  ctx.restore();
}
function moonD(ctx, x, y, r) { const g = ctx.createRadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r); g.addColorStop(0, '#f0f0f4'); g.addColorStop(1, '#9a9aa8'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); }
// a big Hollywood fireball: white core -> orange -> rolling grey smoke column, rising over time d
function fbl(ctx, x, y, d, s = 1, seed = 1) {
  if (d <= 0) return; const r = rng(seed), grow = 1 - Math.exp(-d * 2.5), rise = d * 160 * s;
  glow(ctx, x, y - rise * 0.5, 420 * s * grow, '255,200,120', 0.8 * R2(1.6 - d * 0.5));
  for (let i = 0; i < 22; i++) { const a = r() * 6.283, rr = (40 + r() * 140) * s * grow, px = x + Math.cos(a) * rr, py = y - rise * (0.3 + r() * 0.9) + Math.sin(a) * rr * 0.6, k = R2(d * 0.7 + r() * 0.3);
    puff(ctx, px, py, (50 + r() * 70) * s * (0.6 + grow), mixHex(mixHex('#fff4c8', '#ff9a3a', R2(d * 1.4)), '#7a6a7a', k), 0.9); }
  if (d < 0.5) { ctx.fillStyle = `rgba(255,252,235,${0.9 * (1 - d * 2)})`; ctx.beginPath(); ctx.arc(x, y, 120 * s * grow, 0, 6.283); ctx.fill(); }
}
function streak(ctx, x, y, ang, len, w, a = 1) { ctx.save(); ctx.translate(x, y); ctx.rotate(ang); const g = ctx.createLinearGradient(0, 0, -len, 0); g.addColorStop(0, `rgba(255,250,220,${a})`); g.addColorStop(0.2, `rgba(255,190,100,${0.8 * a})`); g.addColorStop(1, 'rgba(255,120,60,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, -w / 2); ctx.lineTo(-len, 0); ctx.lineTo(0, w / 2); ctx.fill(); glow(ctx, 0, 0, w * 2.5, '255,230,170', 0.9 * a); ctx.restore(); }
const zoom = (ctx, k, cx = W / 2, cy = H / 2) => { ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy); };

// ================================================================ 1. COLD OPEN: a curtain of fire marches over a skyline (flash-forward)
function vColdM(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.4, 2.6, 30); bgSky(ctx, ['#ff9a5a', '#ffc87a', '#fff0c8']); ctx.translate(sx, sy); zoom(ctx, 1 + u * 0.05);
  const fx = lerp(-200, 520, easeIn2(prog(u, 0, 4.8)));
  const g = ctx.createLinearGradient(0, 0, 0, 1500); g.addColorStop(0, 'rgba(255,250,230,0.95)'); g.addColorStop(1, 'rgba(255,150,70,0.95)'); ctx.fillStyle = g; ctx.fillRect(-200, -200, fx + 200, 1700);
  for (let i = 0; i < 14; i++) puff(ctx, fx + Math.sin(i * 1.7 + u) * 40, 1500 - i * 110, 120 + i * 6, mixHex('#fff0c8', '#ff9a4a', i / 14), 0.9);
  cityLayer(ctx, u, { base: 1500, seed: 3, hMin: 250, hMax: 800, wMin: 70, wMax: 150, gap: 8, col: '#5a4a7a', win: 'rgba(255,220,160,0.6)', winP: 0.4, ws: 7, hit: x => (x < fx + 120 ? 0 : 1e9), dir: 1 });
  ctx.fillStyle = '#4a3a5a'; ctx.fillRect(-100, 1500, W + 200, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (u < 2.3) { ctx.save(); ctx.globalAlpha = 1 - easeInOut(prog(u, 1.9, 2.3)); shadowed(ctx, () => blip(ctx, u, 880, 1720, 'shock', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)'); ctx.restore(); }
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['What if MERCURY', 'crashed into Earth?'], 230, 0.1, { size: 96, out: 2.1, mark: { line: 0, from: 8, to: 15, color: '#ff8a5a' } });
  say(ctx, u, ['This is Earth,', '20 seconds after', 'Mercury hits'], 230, 2.3, { size: 90, out: 3.8 });
  stamp(ctx, u, 3.9, OUT('cold'), ['2 HOURS EARLIER'], 900, '#ffffff', 90);
}

// ================================================================ 2. ISS cupola POV: it blows past the Moon
function vIssM(ctx, u) {
  space(ctx, u); zoom(ctx, 1 + u * 0.06, 540, 900);
  globe(ctx, 540, 2300, 1200, { lon0: -60 + u * 2, lat0: 20, t: u, ink: false, clouds: 0.5, lights: false });
  const mx = lerp(820, 620, u / 3.5), my = lerp(560, 640, u / 3.5), mr = 70 + u * 10;
  moonD(ctx, 300, 650, 40); mercury(ctx, mx, my, mr);
  ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 3; const b = mr + 30; ctx.strokeRect(mx - b, my - b, 2 * b, 2 * b);
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = '#ffd25a'; ctx.textAlign = 'left'; ctx.fillText('MERCURY · 13.5 km/s', mx - b, my - b - 12);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.strokeStyle = '#c8ccd8'; ctx.lineWidth = 1500; ctx.beginPath(); ctx.arc(540, 950, 470 + 750, 0, 6.283); ctx.stroke();
  ctx.strokeStyle = '#8a90a8'; ctx.lineWidth = 30; ctx.beginPath(); ctx.arc(540, 950, 485, 0, 6.283); ctx.stroke();
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; ctx.fillStyle = '#9aa0b8'; ctx.beginPath(); ctx.arc(540 + Math.cos(a) * 485, 950 + Math.sin(a) * 485, 18, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = '#6a7088'; ctx.font = `900 30px ${FONT}`; ctx.textAlign = 'left'; ctx.fillText('ISS · CUPOLA WINDOW', 70, 1520);
  say(ctx, u, ['Mercury just blew', 'past the Moon'], 230, 0.1, { size: 84, out: OUT('iss'), color: '#3a3a5a', shadow: false });
}

// ================================================================ 3. city square: every screen, every phone
function vScreensM(ctx, u) {
  bgSky(ctx, ['#0e1440', '#1e2a68', '#3a3a7a']); stars(ctx, u, 0.5); zoom(ctx, 1.08 - u * 0.03);
  mercury(ctx, 540, 380, 150 + u * 12);
  cityLayer(ctx, u, { base: 1450, seed: 31, hMin: 400, hMax: 900, wMin: 120, wMax: 200, gap: 10, col: '#2a2a5a', win: 'rgba(255,230,150,0.55)', winP: 0.4, ws: 8 });
  for (const [x, y, w, h] of [[60, 900, 300, 220], [720, 820, 300, 260]]) { ctx.fillStyle = '#1a1a3a'; ctx.fillRect(x - 8, y - 8, w + 16, h + 16); ctx.fillStyle = '#3a3a7a'; ctx.fillRect(x, y, w, h); mercury(ctx, x + w / 2, y + h / 2, h * 0.38); ctx.fillStyle = '#ff5d8f'; ctx.fillRect(x, y + h - 40, w, 40); ctx.font = `900 24px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('LIVE · IMPACT ALERT', x + w / 2, y + h - 12); }
  ctx.fillStyle = '#2a2a50'; ctx.fillRect(0, 1450, W, H);
  massCrowd(ctx, u, { n: 1600, yFar: 1460, yNear: 1950, sFar: 10, sNear: 110, seed: 6, col: '#141838', phones: 0.7, arms: 0.2, panic: 0.4 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stamp(ctx, u, 0.3, OUT('screens'), ['5× the Moon', 'and growing'], 620, '#ffd25a', 100);
}

// ================================================================ 4. drone over the harbour: the sea climbs into the sky
function vHarbourM(ctx, u) {
  const k = easeInOut(prog(u, 0.3, 3.4)), [sx, sy] = shakeOffset(u, 1.3, 2.7, 26);
  bgSky(ctx, ['#1a2a5a', '#3a5a8a', '#8ab0c8']); mercury(ctx, 820, 330, 300); ctx.translate(sx, sy); zoom(ctx, 1 + u * 0.05, 540, 1300);
  const hump = x => 1350 - k * 820 * Math.exp(-(((x - 330) / 420) ** 2));
  ctx.fillStyle = '#2a7ab0'; ctx.beginPath(); ctx.moveTo(-100, 1350); for (let x = -100; x <= W + 100; x += 30) ctx.lineTo(x, hump(x)); ctx.lineTo(W + 100, H); ctx.lineTo(-100, H); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.4)'; for (let i = 0; i < 40; i++) { const x = (i * 37 + u * 90) % (W + 200) - 100; ctx.fillRect(x, hump(x) + 8 + (i % 4) * 30, 70, 6); }
  for (let i = 0; i < 5; i++) { const bx = 80 + i * 170, by = hump(bx) - 10; ctx.save(); ctx.translate(bx, by); ctx.rotate(Math.sin(u * 1.4 + i) * 0.3 - 0.2); ctx.fillStyle = '#e8e0f0'; ctx.fillRect(-60, -26, 120, 32); ctx.fillStyle = COLS[i]; for (let c = 0; c < 4; c++) ctx.fillRect(-52 + c * 26, -52, 22, 26); ctx.restore(); }
  cityLayer(ctx, u, { base: 1520, seed: 41, hMin: 150, hMax: 460, wMin: 60, wMax: 120, gap: 8, col: '#7a8ab8', win: 'rgba(255,240,200,0.45)', winP: 0.4, ws: 6, hit: x => 2.6 + (x - 500) / 1600, dir: 1, x0: 520, x1: W + 80 });
  ctx.fillStyle = '#6a6a8a'; ctx.fillRect(500, 1520, W, H);
  if (u > 2.6) dustBlast(ctx, 640, 1520, u - 2.6, 42, { n: 26, spread: 600, col: '#b8c8e0', up: 400 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Its gravity hauls', 'the ocean into the sky'], 1600, 0.1, { size: 82, out: OUT('harbour') });
}

// ================================================================ 5. fighter cockpit: scrambled, useless, beneath a wall of grey
function vJetM(ctx, u) {
  const bank = 0.25 * Math.sin(u * 0.9) + 0.1;
  ctx.save(); ctx.translate(540, 900); ctx.rotate(bank); ctx.translate(-540, -900);
  ctx.fillStyle = grad(ctx, ['#2a4aa0', '#9ab8e8']); ctx.fillRect(-600, -800, W + 1200, 1800);
  mercury(ctx, 560, 120, 620 + u * 40);
  ctx.fillStyle = '#5a7a6a'; ctx.fillRect(-600, 1000, W + 1200, 1400); const r = rng(51); for (let i = 0; i < 160; i++) { const z = r(), x = -500 + r() * (W + 1000), y = 1005 + z * z * 800; ctx.fillStyle = mixHex('#c8c8d8', '#8a9ab8', r()); ctx.fillRect(x, y, 6 + z * 50, 3 + z * 24); }
  const e = Math.max(0, u - 2.2); if (e > 0) { glow(ctx, 300, 1000, 160 + e * 200, '255,200,110', 0.9 * R2(1.6 - e)); for (let i = 0; i < 6; i++) puff(ctx, 300 + i * 6, 985 - i * 40 * Math.min(1, e), 24 + i * 14 * Math.min(1, e), '#9a8aa8', 0.8); }
  ctx.restore();
  ctx.fillStyle = '#3a4468'; ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(0, 1250); ctx.quadraticCurveTo(540, 1080, W, 1250); ctx.lineTo(W, H); ctx.fill();
  ctx.strokeStyle = '#3a4468'; ctx.lineWidth = 40; ctx.beginPath(); ctx.moveTo(-40, 1200); ctx.quadraticCurveTo(540, -300, W + 40, 1200); ctx.stroke();
  ctx.strokeStyle = 'rgba(140,255,170,0.85)'; ctx.lineWidth = 4; ctx.strokeRect(390, 760, 300, 220); ctx.beginPath(); ctx.moveTo(540, 830); ctx.lineTo(540, 910); ctx.moveTo(500, 870); ctx.lineTo(580, 870); ctx.stroke();
  ctx.font = `900 26px ${FONT}`; ctx.fillStyle = 'rgba(140,255,170,0.95)'; ctx.textAlign = 'center'; ctx.fillText('TARGET TOO LARGE', 540, 1010);
  for (let i = 0; i < 4; i++) { ctx.fillStyle = '#1e2648'; ctx.beginPath(); ctx.arc(200 + i * 230, 1500, 70, 0, 6.283); ctx.fill(); ctx.fillStyle = COLS[i + 1]; ctx.beginPath(); ctx.arc(200 + i * 230, 1500, 52, 0, 6.283); ctx.fill(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stamp(ctx, u, 0.2, OUT('jet'), ['330 QUINTILLION', 'tonnes. Nothing stops it'], 330, '#ffd25a', 84);
}

// ================================================================ 6. orbit: Earth's gravity strips its crust; chunks race ahead
function vCrustM(ctx, u) {
  space(ctx, u); zoom(ctx, 1 + u * 0.08, 700, 700);
  const k = easeIn2(prog(u, 0, 3.5));
  globe(ctx, 300, 1450, 620, { lon0: -100, lat0: 20, t: u, ink: false, clouds: 0.4, lights: false });
  mercury(ctx, 850, 520, 300, { cracks: R2(0.3 + k) });
  const r = rng(61); for (let i = 0; i < 46; i++) { const p = R2(k * 1.3 - r() * 0.5), sx = 850 + (r() - 0.5) * 300, sy = 520 + (r() - 0.2) * 260, x = lerp(sx, 380 + r() * 300, p), y = lerp(sy, 900 + r() * 200, p), w = r() * 20;
    if (p <= 0) continue; ctx.fillStyle = mixHex('#a09aa0', '#ffb07a', p); ctx.save(); ctx.translate(x, y); ctx.rotate(p * 4 + i); ctx.fillRect(-14, -10, 28 + w, 20); ctx.restore(); if (p > 0.6) streak(ctx, x, y, Math.atan2(y - sy, x - sx), 120, 16, (p - 0.6) * 2); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Earth’s gravity rips', 'its crust off'], 230, 0.1, { size: 88, out: OUT('crust') });
}

// ================================================================ 7. street: the crust arrives first, city blocks explode
function vMeteorsM(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.3, 3.2, 36);
  bgSky(ctx, ['#4a3a7a', '#a05a7a', '#ffb07a']); ctx.translate(sx, sy);
  mercury(ctx, 540, 120, 560);
  const hits = [[0.3, 260, 1320, 1.0], [1.2, 820, 1280, 0.8], [2.0, 470, 1360, 1.3], [2.8, 960, 1340, 0.9]];
  cityLayer(ctx, u, { base: 1500, seed: 71, hMin: 300, hMax: 850, wMin: 80, wMax: 160, gap: 8, col: '#6a5a8a', win: 'rgba(255,220,160,0.55)', winP: 0.4, ws: 7, hit: x => { let best = 1e9; for (const [t0, hx] of hits) if (Math.abs(x - hx) < 220) best = Math.min(best, t0 + Math.abs(x - hx) / 900); return best; }, dir: 1 });
  ctx.fillStyle = '#4a3a5a'; ctx.fillRect(-100, 1500, W + 200, H);
  for (const [t0, x, y, s] of hits) { const pre = t0 - u; if (pre > 0 && pre < 0.35) streak(ctx, x + pre * 900, y - pre * 2600, Math.atan2(2600, -900), 380, 40, 1); fbl(ctx, x, y, u - t0, s, 70 + x); if (u > t0) debrisAtCam(ctx, x, y, (u - t0) * 0.6, 72 + x, 30, '#4a3a5a'); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['The crust hits first'], 230, 0.1, { size: 92, out: OUT('meteors') });
}

// ================================================================ 8. looking straight up: it fills the sky (the calm before)
function vFillM(ctx, u) {
  const k = easeIn2(prog(u, 0, 3)); ctx.fillStyle = '#ffb07a'; ctx.fillRect(0, 0, W, H);
  mercury(ctx, 540, 700, 1100 + k * 900, { hot: 0.35 + 0.3 * k });
  ctx.fillStyle = 'rgba(255,200,140,0.3)'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#3a2a4a'; for (const [x, w, h] of [[0, 220, 900], [860, 220, 1000], [180, 120, 600], [780, 110, 640]]) { ctx.beginPath(); ctx.moveTo(x, H); ctx.lineTo(x + w * 0.5 + (x < 540 ? 120 : -120), H - h); ctx.lineTo(x + w + (x < 540 ? 120 : -120) * 0.3, H - h + 40); ctx.lineTo(x + w, H); ctx.fill(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Thirty seconds.', 'The sky is Mercury'], 1300, 0.1, { size: 88, out: OUT('fill') });
}

// ================================================================ 9. orbit, slow motion: contact
function vImpactM(ctx, u) {
  space(ctx, u); const ut = tm(u, 0.7, 2.2, 0.35), d = Math.max(0, ut - 0.8), [sx, sy] = shakeOffset(u, 0.8, 3.5, 26); ctx.translate(sx, sy); zoom(ctx, 1.1 + u * 0.03, 640, 800);
  const R = 620, cx = 400, cy = 1350; globe(ctx, cx, cy, R, { lon0: -100, lat0: 20, t: u, ink: false, clouds: 0.4, lights: false });
  const hx = cx + R * 0.7, hy = cy - R * 0.68;
  if (ut < 1.1) { const p = easeIn2(prog(ut, 0, 0.8)); mercury(ctx, lerp(1000, hx + 150 - d * 300, p), lerp(380, hy - 110 + d * 200, p), 250, { cracks: 1, hot: 0.3 }); }
  if (d > 0) { const e = 1 - Math.exp(-d * 1.2);
    ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R + 4, 0, 6.283); ctx.clip(); const g = ctx.createRadialGradient(hx, hy, 0, hx, hy, 200 + 1100 * e); g.addColorStop(0, 'rgba(255,252,230,1)'); g.addColorStop(0.45, 'rgba(255,170,80,0.9)'); g.addColorStop(1, 'rgba(255,120,60,0)'); ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400); ctx.restore();
    glow(ctx, hx, hy, 400 + 900 * e, '255,220,160', 0.95 * R2(1.6 - d * 0.3));
    const r = rng(81); for (let i = 0; i < 220; i++) { const a = -0.8 + (r() - 0.5) * 2.6, sp = 100 + r() * 700, dd = sp * d, px = hx + Math.cos(a) * dd, py = hy + Math.sin(a) * dd, kind = r(), sz = r(), cg = r(), cb = r();
      if (kind < 0.3) streak(ctx, px, py, a, 40 + sp * 0.12, 10, 0.9); else { ctx.fillStyle = `rgba(255,${160 + cg * 80},${70 + cb * 90},0.95)`; ctx.beginPath(); ctx.arc(px, py, 4 + sz * 14, 0, 6.283); ctx.fill(); } }
    ctx.fillStyle = `rgba(255,250,235,${0.8 * R2(1 - d * 4)})`; ctx.fillRect(-200, -200, W + 400, H + 400); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stamp(ctx, u, 1.4, OUT('impact'), ['~70 MILLION', 'dinosaur-killers at once'], 400, '#ffd25a', 100);
}

// ================================================================ 10. ground, far away: a curtain of molten rock taller than the sky rolls in
function vWallM(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0, 4, 34); const k = easeIn2(prog(u, 0, 4)), top = lerp(900, -400, k), fx = lerp(W + 400, 200, k);
  bgSky(ctx, ['#a04a5a', '#ff9a5a', '#ffd89a']); ctx.translate(sx, sy);
  const g = ctx.createLinearGradient(0, top, 0, 1400); g.addColorStop(0, 'rgba(255,250,220,0.95)'); g.addColorStop(0.5, 'rgba(255,170,80,0.95)'); g.addColorStop(1, 'rgba(200,90,60,0.95)'); ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(-100, 1400); for (let x = -100; x <= W + 100; x += 40) ctx.lineTo(x, top + Math.sin(x * 0.01 + u * 2) * 60 + Math.abs(x - 540) * 0.3); ctx.lineTo(W + 100, 1400); ctx.fill();
  mountainsS(ctx, 1350, 91, '#6a3a5a', 420);
  cityLayer(ctx, u, { base: 1550, seed: 92, hMin: 200, hMax: 600, wMin: 70, wMax: 140, gap: 8, col: '#5a3a6a', win: 'rgba(255,210,150,0.6)', winP: 0.4, ws: 6, hit: x => (x > fx ? 0 : 1e9), dir: -1 });
  ctx.fillStyle = '#4a2a4a'; ctx.fillRect(-100, 1550, W + 200, H);
  const gg = ctx.createLinearGradient(fx - 250, 0, fx + 200, 0); gg.addColorStop(0, 'rgba(255,230,180,0)'); gg.addColorStop(0.6, 'rgba(255,200,140,0.9)'); gg.addColorStop(1, 'rgba(255,240,210,1)'); ctx.fillStyle = gg; ctx.fillRect(fx - 250, -200, W + 900, H + 400);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['A wall of molten rock', 'taller than the sky'], 230, 0.1, { size: 84, out: OUT('wall') });
}

// ================================================================ 11. low over the mountains: the shockwave hits the camera
function vShockM(ctx, u) {
  const d = Math.max(0, u - 0.6), [sx, sy] = shakeOffset(u, 0.6, 2.9, 50);
  bgSky(ctx, ['#7a4a7a', '#d87a6a', '#ffc890']); ctx.translate(sx, sy); zoom(ctx, 1 + d * 0.15, 540, 1200);
  mountainsS(ctx, 1250, 101, '#8a6a9a', 520); mountainsS(ctx, 1450, 102, '#6a4a7a', 380);
  ctx.fillStyle = '#5a3a5a'; ctx.fillRect(-200, 1440, W + 400, H);
  const R = 200 + d * 1400; ctx.strokeStyle = `rgba(255,240,210,${0.85 * R2(1.5 - d * 0.4)})`; ctx.lineWidth = 60; ctx.beginPath(); ctx.ellipse(540, 1300, R, R * 0.35, 0, Math.PI, 0); ctx.stroke();
  dustBlast(ctx, 540, 1440, d, 103, { n: 60, spread: 1600, col: '#e0b090', up: 900, life: 4 }); debrisAtCam(ctx, 540, 1200, d * 0.8, 104, 80, '#5a3a5a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['The shock wave', 'circles the planet'], 230, 0.1, { size: 90, out: OUT('shock') });
}

// ================================================================ 12. the sea flash-boils
function vBoilM(ctx, u) {
  const k = easeInOut(prog(u, 0, 3)); bgSky(ctx, ['#c86a4a', '#ffa060', '#ffe0b0']); zoom(ctx, 1 + u * 0.05, 540, 1200);
  sea(ctx, u, 1150, [mixHex('#3a8ad0', '#c8c0b0', k), mixHex('#1a5aa0', '#8a7a7a', k)], null, 9);
  const r = rng(111); for (let i = 0; i < 120; i++) { const x = r() * W, ph = (u * (0.6 + r() * 0.6) + r()) % 1, y = 1150 + r() * 750 - ph * 700; puff(ctx, x, y, 40 + ph * 160, '#fff8ec', 0.75 * (0.3 + k) * (1 - ph)); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['The oceans boil away', 'within weeks'], 230, 0.1, { size: 88, out: OUT('boil') });
}

// ================================================================ 13. molten rock rains on the mountains
function vLavaM(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.2, 3.2, 26); bgSky(ctx, ['#5a2a4a', '#b8503a', '#ff9a5a']); ctx.translate(sx, sy);
  const r = rng(121); for (let i = 0; i < 70; i++) { const t0 = r() * 3.5, x0 = r() * 1300 - 100, d = u - t0; if (d < 0 || d > 0.9) continue; streak(ctx, x0 - d * 300, -80 + d * 1700, Math.atan2(1700, -300), 260, 22, 1 - d); }
  mountainsS(ctx, 1350, 122, '#7a3a4a', 500);
  ctx.fillStyle = '#ff9a3a'; ctx.beginPath(); ctx.moveTo(-100, 1500); for (let x = -100; x <= W + 100; x += 40) ctx.lineTo(x, 1500 + Math.sin(x * 0.02 + u * 3) * 14); ctx.lineTo(W + 100, H); ctx.lineTo(-100, H); ctx.fill();
  ctx.fillStyle = 'rgba(255,240,180,0.5)'; for (let i = 0; i < 30; i++) ctx.fillRect((i * 83 + u * 120) % W, 1540 + (i % 6) * 60, 60, 8);
  for (const [t0, x] of [[0.2, 300], [1.4, 760], [2.4, 520]]) fbl(ctx, x, 1420, u - t0, 1.1, 123 + x);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['The crust melts.', 'Every living thing: gone'], 230, 0.1, { size: 84, out: OUT('lava') });
}

// ================================================================ 14. slow pull-back past the Moon: a glowing world inside a debris ring
function ringDots(ctx, u, R, front) { const r = rng(91); for (let i = 0; i < 600; i++) { const a = r() * 6.283 + u * 0.12 * (1 + r()), rr = R * (1.5 + r() * 1.0), cg = r(), cb = r(), sz = r(); if ((Math.sin(a) >= 0) !== front) continue;
  ctx.fillStyle = `rgba(255,${170 + cg * 70},${110 + cb * 60},${front ? 0.9 : 0.75})`; ctx.beginPath(); ctx.arc(Math.cos(a) * rr, Math.sin(a) * rr * 0.28, 2 + sz * 5, 0, 6.283); ctx.fill(); } }
function vPullbackM(ctx, u) {
  space(ctx, u); const k = easeInOut(prog(u, 0, 4.5)), s = lerp(1.6, 0.8, k);
  ctx.save(); zoom(ctx, s, 540, 1100);
  const cx = 540, cy = 1100, R = 320;
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.25); ringDots(ctx, u, R, false); ctx.restore();
  glow(ctx, cx, cy, R * 1.5, '255,170,100', 0.7); const g = ctx.createRadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R); g.addColorStop(0, '#fff0c8'); g.addColorStop(0.6, '#ffa060'); g.addColorStop(1, '#b8503a'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.fill();
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.25); ringDots(ctx, u, R, true); ctx.restore(); ctx.restore();
  moonD(ctx, lerp(1300, 880, k), lerp(1900, 1620, k), 220);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['From the Moon: a molten', 'Earth wrapped in a', 'ring of its own debris'], 230, 0.1, { size: 78, out: OUT('pullback') });
}

// ================================================================ 15. final: years on, a ringed Earth and a newborn moon at sunrise
function vFinalM(ctx, u) {
  space(ctx, u); const k = easeOut(prog(u, 0, 4)); zoom(ctx, 1.12 - 0.1 * k, 540, 1200);
  glow(ctx, 900, 820, 700 * k, '255,240,200', 0.75);
  const cx = 480, cy = 1280, R = 480;
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.2); ctx.strokeStyle = 'rgba(230,210,190,0.35)'; ctx.lineWidth = 50; ctx.beginPath(); ctx.ellipse(0, 0, R * 1.9, R * 0.42, 0, Math.PI, 2 * Math.PI); ctx.stroke(); ctx.restore();
  globe(ctx, cx, cy, R, { lon0: 60 + u * 3, lat0: 10, t: u, ink: false, clouds: 0.75, lights: false, ice: false, sun: [0.6, -0.5, 0.6] });
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); ctx.fillStyle = 'rgba(120,100,110,0.4)'; ctx.fillRect(cx - R, cy - R, 2 * R, 2 * R); ctx.restore();
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.2); ctx.strokeStyle = 'rgba(240,220,200,0.55)'; ctx.lineWidth = 50; ctx.beginPath(); ctx.ellipse(0, 0, R * 1.9, R * 0.42, 0, 0, Math.PI); ctx.stroke(); ctx.restore();
  moonD(ctx, 200, 640, 60); mercury(ctx, 930, 600, 34);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Earth gets a ring,', 'and the debris could', 'build a second moon'], 200, 0.1, { size: 84, out: OUT('final') });
}
function vEndM(ctx, u) {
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
