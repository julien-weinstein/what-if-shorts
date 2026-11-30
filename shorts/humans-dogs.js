// What if all humans suddenly became dogs?
//
// PREMISE (hypothetical): every person instantly becomes an ordinary medium-sized dog, with a dog's mind. Nobody is left to run anything.
// STRUCTURE (no formula): title -> transformation on a busy street -> a CENSUS panel (HUMANS / DOGS) -> fast cuts of everything
// humans were steering failing at once (cars, ~10,000 planes, grids, fires), then the dogs' own crisis, then nature.
//
// FACTS (hedged):
//  - ~8.1 billion people; ~900 million dogs today (estimates ~700 million-1 billion) -> ~9 billion dogs.
//  - ~10,000 aircraft airborne at a typical moment; autopilots hold cruise but don't land the plane -> they fly until the fuel runs out.
//  - Grids need operators; plants trip offline within hours to days -> cities go dark. Reactors shut themselves down automatically.
//  - No firefighters: fires from stoves, gas leaks, crashes and lightning burn unchecked (hedged).
//  - Dogs can't open tins or fridges; household food runs out fast -> billions could starve within weeks (hedged).
//  - ~1.5 billion cattle and ~25+ billion chickens (FAO) sit in farms with no one feeding them; packs hunt them.
//  - Dogs' sense of smell is ~10,000-100,000x more sensitive than ours (commonly cited range).
//  - ~10 people in orbit (ISS + Tiangong) -> dogs in orbit; nobody can fly them home.
//  - Long term: abandoned cities green over; surviving dogs live in packs (hedged).

const SCENES = [
  ['title', 3.0, [[0.1, 'swell:2.8']]],
  ['poof', 3.5, [[0.8, 'boom'], [0.85, 'impact']]],
  ['highway', 3.5, [[0.5, 'boom'], [0.55, 'impact'], [1.5, 'boom'], [2.4, 'boom']]],
  ['cockpit', 3.5, [[0.2, 'roar:3.2']]],
  ['planecrash', 4.5, [[0.2, 'roar:2.0'], [2.1, 'boom'], [2.12, 'impact'], [2.2, 'roar:2.2']]],
  ['orbit', 3.0, [[0.2, 'swell:2.8']]],
  ['grid', 3.5, [[0.2, 'rumble:3.2'], [1.4, 'boom']]],
  ['fire', 4.5, [[0.3, 'roar:4.0'], [1.0, 'boom'], [2.6, 'boom']]],
  ['pantry', 3.5, [[0.2, 'heart:3.2']]],
  ['farm', 4.0, [[0.2, 'rumble:3.6'], [1.6, 'impact']]],
  ['starve', 3.5, [[0.2, 'heart:3.2']]],
  ['nature', 4.0, [[0.2, 'swell:3.6']]],
  ['final', 5.5, [[0.2, 'swell:5.1']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if all humans suddenly became dogs?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 108, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleH, poof: vPoofH, highway: vHighwayH, cockpit: vCockpitH, planecrash: vPlaneH, orbit: vOrbitH, grid: vGridH, fire: vFireH,
              pantry: vPantryH, farm: vFarmH, starve: vStarveH, nature: vNatureH, final: vFinalH, end: vEndH };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const WHEN = { poof: 'SECOND 1', highway: 'MINUTE 1', cockpit: 'HOUR 1', planecrash: 'HOUR 6', orbit: 'DAY 1', grid: 'DAY 1', fire: 'DAY 3', pantry: 'WEEK 1', farm: 'WEEK 2', starve: 'MONTH 1', nature: 'YEAR 20', final: 'YEAR 100' };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.2);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  census(ctx, t);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.3, contrast: 1.06, saturate: 1.16, vignette: 0.34 });
}
function census(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; if (!WHEN[n]) return;
  const flip = n === 'poof' ? easeInOut(prog(t - START.poof, 0.8, 1.6)) : 1;
  const humans = Math.round(8.1e9 * (1 - flip)), dogs = n === 'starve' || n === 'nature' || n === 'final' ? null : 0.9e9 + 8.1e9 * flip;
  const rows = [[WHEN[n], '#ffd25a', 30], [`HUMANS  ${humans.toLocaleString('en-US')}`, humans ? '#ffffff' : '#ff9a7a', 24], [dogs === null ? 'DOGS  FALLING FAST' : `DOGS  ${(dogs / 1e9).toFixed(1)} BILLION`, '#8ad8ff', 24]];
  ctx.save(); ctx.fillStyle = 'rgba(20,16,50,0.6)'; roundRect(ctx, W - 470, 60, 430, 150, 16); ctx.fill(); ctx.strokeStyle = '#8ad8ff'; ctx.lineWidth = 3; roundRect(ctx, W - 470, 60, 430, 150, 16); ctx.stroke();
  ctx.font = `900 20px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'right'; ctx.fillText('WORLD CENSUS', W - 60, 92);
  ctx.textAlign = 'left'; rows.forEach(([s, c, z], i) => { ctx.font = `900 ${z}px ${FONT}`; ctx.fillStyle = c; ctx.fillText(s, W - 450, 96 + i * 40); }); ctx.restore();
}
function stampH(ctx, u, at, out, lines, y, col = '#ffd25a', size = 96) {
  if (u < at || u > out + 0.25) return; const p = prog(u, at, at + 0.22), s = lerp(1.8, 1, easeOut(p)), e = 1 - prog(u, out, out + 0.25);
  ctx.save(); ctx.globalAlpha = R2(p * 3) * e; ctx.translate(W / 2, y); ctx.rotate(-0.04); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.lineJoin = 'round';
  lines.forEach((l, i) => { const sz = i ? size * 0.55 : size; ctx.font = `900 ${sz}px ${FONT}`; ctx.lineWidth = sz * 0.16; ctx.strokeStyle = 'rgba(30,20,60,0.85)'; ctx.strokeText(l, 0, i * size * 0.85); ctx.fillStyle = i ? '#ffffff' : col; ctx.fillText(l, 0, i * size * 0.85); });
  ctx.restore();
}
const zoomH = (ctx, k, cx = W / 2, cy = H / 2) => { ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy); };
const DOGC = ['#c8925a', '#f0e0c0', '#7a5a4a', '#e8c890', '#b8b8c8', '#a06a3a', '#f4f0ea'];
// cartoon dog, side view, facing dir; run 0..1 animates legs; howl tilts the head up
function dog(ctx, x, y, s, o = {}) {
  const { seed = 0, t = 0, dir = 1, run = 0, howl = 0, sit = 0, col = DOGC[seed % DOGC.length] } = o, ph = t * (6 + run * 8) + seed;
  ctx.save(); ctx.translate(x, y); ctx.scale(s * dir, s);
  ctx.fillStyle = 'rgba(20,20,60,0.18)'; ctx.beginPath(); ctx.ellipse(0, 2, 70, 10, 0, 0, 6.283); ctx.fill();
  const dark = mixHex(col, '#3a2a2a', 0.35);
  ctx.strokeStyle = col; ctx.lineWidth = 12; ctx.lineCap = 'round';
  for (const [lx, k] of [[-40, 0], [-24, 1], [30, 1], [46, 0]]) { const sw = run * Math.sin(ph + k * Math.PI) * 14; ctx.beginPath(); ctx.moveTo(lx, -40 + sit * 10); ctx.lineTo(lx + sw, 0); ctx.stroke(); }
  ctx.fillStyle = col; ctx.save(); ctx.rotate(-sit * 0.4); ctx.beginPath(); ctx.ellipse(0, -50, 62, 26, 0, 0, 6.283); ctx.fill();
  ctx.strokeStyle = col; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(-58, -58); ctx.quadraticCurveTo(-86, -86 + Math.sin(t * 9 + seed) * 10, -78, -100 + Math.sin(t * 9 + seed) * 12); ctx.stroke();
  ctx.save(); ctx.translate(56, -66); ctx.rotate(-howl * 0.9);
  ctx.fillStyle = col; ctx.beginPath(); ctx.arc(0, -16, 26, 0, 6.283); ctx.fill(); roundRect(ctx, 10, -24, 36, 20, 8); ctx.fill();
  ctx.fillStyle = '#2a2030'; ctx.beginPath(); ctx.arc(46, -16, 5, 0, 6.283); ctx.fill();
  ctx.fillStyle = dark; ctx.beginPath(); ctx.ellipse(-12, -28, 9, 22, 0.5, 0, 6.283); ctx.fill(); ctx.restore(); ctx.restore();
  ctx.restore();
}
function boomH(ctx, x, y, d, s = 1, seed = 1) {
  if (d <= 0) return; const r = rng(seed), grow = 1 - Math.exp(-d * 2.5), rise = d * 160 * s;
  glow(ctx, x, y - rise * 0.5, 420 * s * grow, '255,200,120', 0.8 * R2(1.6 - d * 0.5));
  for (let i = 0; i < 22; i++) { const a = r() * 6.283, rr = (40 + r() * 140) * s * grow, px = x + Math.cos(a) * rr, py = y - rise * (0.3 + r() * 0.9) + Math.sin(a) * rr * 0.6, k = R2(d * 0.6 + r() * 0.3);
    puff(ctx, px, py, (50 + r() * 70) * s * (0.6 + grow), mixHex(mixHex('#fff4c8', '#ff9a3a', R2(d * 1.4)), '#8a7a8a', k), 0.9); }
  if (d < 0.5) { ctx.fillStyle = `rgba(255,252,235,${0.9 * (1 - d * 2)})`; ctx.beginPath(); ctx.arc(x, y, 120 * s * grow, 0, 6.283); ctx.fill(); }
}
function carTopH(ctx, x, y, rot, col) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = col; roundRect(ctx, -32, -56, 64, 112, 18); ctx.fill(); ctx.fillStyle = 'rgba(30,40,80,0.7)'; roundRect(ctx, -24, -30, 48, 26, 8); ctx.fill(); ctx.fillStyle = '#c8925a'; ctx.beginPath(); ctx.arc(0, 8, 12, 0, 6.283); ctx.fill(); ctx.restore(); }

// ================================================================ 1. title
function vTitleH(ctx, u) {
  bgSky(ctx, ['#3a7ad8', '#8ac0f0', '#e8f4ff']); zoomH(ctx, 1 + u * 0.04, 540, 1400);
  cityLayer(ctx, u, { base: 1500, seed: 3, hMin: 200, hMax: 560, wMin: 70, wMax: 140, gap: 8, col: '#8a9ac8', win: 'rgba(255,240,200,0.45)', winP: 0.4, ws: 6 });
  ctx.fillStyle = '#a8a8b8'; ctx.fillRect(0, 1500, W, H);
  dog(ctx, 300, 1800, 2.2, { seed: 0, t: u, howl: 0.2 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 860, 1720, u > 1.4 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['What if all humans', 'suddenly became', 'DOGS?'], 270, 0.1, { size: 96, out: OUT('title'), mark: { line: 2, from: 0, to: 4, color: '#ffd25a' } });
}

// ================================================================ 2. busy street: poof, every person is a dog in a pile of clothes
function vPoofH(ctx, u) {
  bgSky(ctx, ['#4a8ae0', '#9ac8f0', '#e8f4ff']); zoomH(ctx, 1.06 - u * 0.02, 540, 1400);
  cityLayer(ctx, u, { base: 1400, seed: 11, hMin: 300, hMax: 800, wMin: 80, wMax: 150, gap: 8, col: '#8a9ac8', win: 'rgba(255,240,200,0.45)', winP: 0.4, ws: 7 });
  ctx.fillStyle = '#b0b0c0'; ctx.fillRect(0, 1400, W, H);
  const k = prog(u, 0.8, 1.2), r = rng(12);
  for (let i = 0; i < 7; i++) { const x = 90 + i * 150 + r() * 20, y = 1650 + (i % 3) * 90, s = 190 + (i % 3) * 20;
    if (k < 1) { ctx.save(); ctx.globalAlpha = 1 - k; person2(ctx, x, y, s, { seed: i, t: u }); ctx.restore(); }
    if (k > 0) { ctx.fillStyle = COLS[i % COLS.length]; ctx.beginPath(); ctx.ellipse(x, y - 4, 60, 16, 0, 0, 6.283); ctx.fill(); dog(ctx, x + (u - 1.2) * 60 * (i % 2 ? 1 : -1), y + 6, 0.9, { seed: i, t: u, dir: i % 2 ? 1 : -1, run: u > 1.6 ? 1 : 0 }); }
    if (k > 0 && k < 1) { for (let j = 0; j < 5; j++) puff(ctx, x + Math.cos(j * 1.3) * 50 * k, y - 80 + Math.sin(j * 1.3) * 40 * k, 40 * (1 - k * 0.5), '#ffffff', 0.8 * (1 - k)); } }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Poof. 8.1 billion', 'new dogs'], 270, 1.0, { size: 96, out: OUT('poof') });
}

// ================================================================ 3. drone over a highway: nobody is driving
function vHighwayH(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.5, 2.8, 16), spd = 800;
  ctx.fillStyle = '#7ab060'; ctx.fillRect(0, 0, W, H); ctx.translate(sx, sy);
  ctx.fillStyle = '#8a8a9a'; ctx.fillRect(170, 0, 740, H); ctx.fillStyle = '#f0f0f0'; for (let l = 1; l < 4; l++) for (let y = -200; y < H + 200; y += 160) ctx.fillRect(170 + l * 185 - 4, ((y + u * spd) % (H + 320)) - 160, 8, 70);
  const r = rng(22), crashes = [];
  for (let i = 0; i < 18; i++) { const lane = i % 4, x0 = 262 + lane * 185, y0 = 160 + Math.floor(i / 4) * 380 + r() * 100, tc = 0.4 + r() * 2.4, col = CARCOL[i % CARCOL.length], spin = (r() - 0.5) * 6, dx = (r() - 0.5) * 260;
    let x = x0 + Math.sin(u * 2 + i) * 30 * prog(u, 0, tc), y = y0, rot = 0.15 * Math.sin(u * 1.5 + i);
    if (u > tc) { const d = u - tc, e = 1 - Math.exp(-d * 2.5); y += d * spd * 0.85; x += dx * e; rot += spin * e; crashes.push([x, y, d, i]); }
    carTopH(ctx, x, y, rot, col); }
  for (const [x, y, d, i] of crashes) if (i % 3 === 0) { glow(ctx, x, y, 200 + d * 100, '255,190,90', 0.8 * R2(1 - d / 2)); for (let k = 0; k < 6; k++) puff(ctx, x + Math.sin(k * 2 + i) * 50 * d, y - 40 * k * d - 30, 40 + 25 * k * Math.min(1, d), mixHex('#b8a8c8', '#7a6a8a', k / 6), 0.55 * R2(1.6 - d * 0.3)); debrisAtCam(ctx, x, y, d * 0.6, 30 + i, 14, '#5a5a7a'); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['Every car on Earth', 'loses its driver'], 270, 0.1, { size: 90, out: OUT('highway') });
}

// ================================================================ 4. cockpit: a dog in the captain's seat, autopilot on
function vCockpitH(ctx, u) {
  bgSky(ctx, ['#2a5ac0', '#6a9ae0', '#c8dcf0']); zoomH(ctx, 1 + u * 0.04, 540, 1000);
  ctx.fillStyle = '#f0f4fa'; for (let i = 0; i < 6; i++) puff(ctx, 120 + i * 180, 900 + (i % 2) * 40, 90, '#ffffff', 0.9);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#3a4468'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, 520); ctx.lineTo(560, 580); ctx.lineTo(520, 580); ctx.lineTo(0, 520); ctx.fill(); ctx.fillRect(510, 560, 60, 760); ctx.fillRect(0, 1250, W, H);
  for (let i = 0; i < 6; i++) { const x = 110 + i * 172; ctx.fillStyle = '#1e2648'; ctx.beginPath(); ctx.arc(x, 1380, 60, 0, 6.283); ctx.fill(); ctx.fillStyle = COLS[i]; ctx.beginPath(); ctx.arc(x, 1380, 46, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = '#6ae8a0'; roundRect(ctx, 400, 1290, 280, 50, 10); ctx.fill(); ctx.font = `900 28px ${FONT}`; ctx.fillStyle = '#1e2648'; ctx.textAlign = 'center'; ctx.fillText('AUTOPILOT ON', 540, 1325);
  dog(ctx, 260, 1820, 2.4, { seed: 3, t: u, sit: 0.6 }); dog(ctx, 820, 1820, 2.4, { seed: 1, t: u, dir: -1, sit: 0.6 });
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['~10,000 planes fly on', 'autopilot... until the', 'fuel runs out'], 270, 0.1, { size: 80, out: OUT('cockpit') });
}

// ================================================================ 5. an airliner glides into the outskirts
function vPlaneH(ctx, u) {
  const d = Math.max(0, u - 2.1), [sx, sy] = shakeOffset(u, 2.1, 2.2, 34);
  bgSky(ctx, ['#e8a070', '#ffc890', '#fff0d0']); ctx.translate(sx, sy);
  cityLayer(ctx, u, { base: 1450, seed: 31, hMin: 150, hMax: 450, wMin: 60, wMax: 130, gap: 8, col: '#8a7aa8', win: 'rgba(255,230,170,0.5)', winP: 0.4, ws: 6, hit: x => 2.1 + Math.abs(x - 620) / 1200, dir: 1 });
  ctx.fillStyle = '#7a6a88'; ctx.fillRect(-60, 1450, W + 120, H);
  if (u < 2.15) { const k = u / 2.1, x = lerp(-300, 620, k), y = lerp(500, 1400, k * k); ctx.save(); ctx.translate(x, y); ctx.rotate(0.45); ctx.fillStyle = '#f0f0f8'; ctx.beginPath(); ctx.ellipse(0, 0, 220, 36, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(-40, 0); ctx.lineTo(40, 120); ctx.lineTo(80, 0); ctx.fill(); ctx.beginPath(); ctx.moveTo(-170, 0); ctx.lineTo(-210, -80); ctx.lineTo(-150, -10); ctx.fill(); ctx.restore(); }
  boomH(ctx, 620, 1420, d * 0.9, 2.2, 32); dustBlast(ctx, 620, 1450, d, 33, { n: 40, spread: 1200, col: '#e0c0a0', up: 500 }); debrisAtCam(ctx, 620, 1350, d * 0.7, 34, 60, '#5a4a6a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Then they fall', 'out of the sky'], 270, 0.1, { size: 96, out: OUT('planecrash') });
}

// ================================================================ 6. the space station: dogs in orbit
function vOrbitH(ctx, u) {
  space(ctx, u); globe(ctx, 540, 2200, 1100, { lon0: u * 4, lat0: 15, t: u, ink: false, clouds: 0.5, lights: false });
  ctx.save(); ctx.translate(540, 900); ctx.rotate(-0.1); ctx.fillStyle = '#c8ccd8'; ctx.fillRect(-300, -30, 600, 60); ctx.fillStyle = '#4a6ab8'; for (const x of [-420, -360, 300, 360]) ctx.fillRect(x, -120, 50, 240); ctx.fillStyle = '#e8e8f0'; roundRect(ctx, -90, -70, 180, 140, 30); ctx.fill(); ctx.fillStyle = '#0e1440'; ctx.beginPath(); ctx.arc(0, 0, 50, 0, 6.283); ctx.fill(); ctx.restore();
  ctx.save(); ctx.translate(540, 900); ctx.rotate(u * 0.6); dog(ctx, 0, 30, 0.45, { seed: 4, t: u }); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  say(ctx, u, ['Even the ~10 people', 'in orbit. Nobody’s', 'flying them home'], 270, 0.1, { size: 82, out: OUT('orbit') });
}

// ================================================================ 7. night aerial: the grid goes down
function vGridH(ctx, u) {
  bgSky(ctx, ['#0e1236', '#161a44', '#1e2252']); zoomH(ctx, 1 + u * 0.05, 540, 1100);
  const r = rng(41), k = easeInOut(prog(u, 0.3, 3.2));
  for (let i = 0; i < 3000; i++) { const x = r() * W, y = 400 + r() * (H - 400), n = 0.5 + 0.5 * Math.sin(x * 0.005 + 0.8) * Math.cos(y * 0.004 - 0.5) + (r() - 0.5) * 0.15; if (n < k * 1.05) continue; ctx.fillStyle = i % 3 ? 'rgba(255,224,150,0.9)' : 'rgba(180,220,255,0.85)'; ctx.fillRect(x, y, 7, 7); }
  const d = u - 1.4; if (d > 0) { glow(ctx, 640, 1200, 60 + d * 200, '170,220,255', 0.9 * R2(1.5 - d)); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['No one runs the', 'power plants. The', 'lights go out'], 270, 0.1, { size: 86, out: OUT('grid') });
}

// ================================================================ 8. a city burns with no firefighters
function vFireH(ctx, u) {
  const [sx, sy] = shakeOffset(u, 1.0, 3, 20); bgSky(ctx, ['#4a2a4a', '#a0503a', '#ffa060']); ctx.translate(sx, sy); zoomH(ctx, 1 + u * 0.04, 540, 1300);
  cityLayer(ctx, u, { base: 1450, seed: 51, hMin: 300, hMax: 850, wMin: 80, wMax: 160, gap: 8, col: '#5a3a5a', win: 'rgba(255,170,90,0.5)', winP: 0.4, ws: 7, fires: 0.45, hit: x => (Math.abs(x - 700) < 140 ? 2.6 : 1e9), dir: 1 });
  ctx.fillStyle = '#4a2a3a'; ctx.fillRect(-60, 1450, W + 120, H);
  for (let i = 0; i < 12; i++) puff(ctx, 80 + i * 90, 700 - (i % 3) * 120 - (u * 40) % 80, 110, '#7a6a7a', 0.6);
  boomH(ctx, 300, 1300, u - 1.0, 1.3, 52); boomH(ctx, 700, 1250, u - 2.6, 1.6, 53);
  for (let i = 0; i < 4; i++) dog(ctx, lerp(-100, 1200, prog(u, 0.2 + i * 0.2, 4.4)) , 1720 + i * 40, 0.9, { seed: i + 2, t: u, run: 1 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Fires burn with no', 'one to put them out'], 270, 0.1, { size: 88, out: OUT('fire') });
}

// ================================================================ 9. kitchen: dogs vs. the food they can't open
function vPantryH(ctx, u) {
  bgSky(ctx, ['#f8eed8', '#f0e0c0', '#e8d4b0']); zoomH(ctx, 1 + u * 0.05, 540, 1300);
  ctx.fillStyle = '#c8a87a'; ctx.fillRect(0, 1400, W, H);
  ctx.fillStyle = '#e8e8f0'; roundRect(ctx, 650, 600, 300, 800, 20); ctx.fill(); ctx.strokeStyle = '#b8b8c8'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(650, 900); ctx.lineTo(950, 900); ctx.stroke(); ctx.fillStyle = '#9a9aa8'; ctx.fillRect(680, 700, 16, 120); ctx.fillRect(680, 950, 16, 160);
  ctx.fillStyle = '#b89a7a'; ctx.fillRect(80, 900, 460, 30); const r = rng(61); for (let i = 0; i < 6; i++) { ctx.fillStyle = COLS[i]; roundRect(ctx, 100 + i * 72, 800, 56, 100, 10); ctx.fill(); }
  for (let i = 0; i < 6; i++) { const x = 150 + r() * 700, y = 1500 + r() * 300; ctx.fillStyle = COLS[(i + 3) % COLS.length]; ctx.save(); ctx.translate(x, y); ctx.rotate(r() * 3); roundRect(ctx, -30, -46, 60, 92, 10); ctx.fill(); ctx.restore(); }
  dog(ctx, 360, 1760, 1.6, { seed: 2, t: u, sit: 0.5 }); dog(ctx, 780, 1820, 1.4, { seed: 5, t: u, dir: -1 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Dogs can’t open tins', 'or fridges. Food runs', 'out within days'], 270, 0.1, { size: 82, out: OUT('pantry') });
}

// ================================================================ 10. farm at dusk: packs on the hunt
function vFarmH(ctx, u) {
  bgSky(ctx, ['#4a5ab0', '#c890a0', '#ffc890']); zoomH(ctx, 1.05 - u * 0.02, 540, 1400);
  ctx.fillStyle = '#8aa860'; ctx.fillRect(0, 1250, W, H);
  ctx.fillStyle = '#c85a4a'; ctx.fillRect(700, 950, 300, 300); ctx.fillStyle = '#e8e0d8'; ctx.beginPath(); ctx.moveTo(680, 960); ctx.lineTo(850, 820); ctx.lineTo(1020, 960); ctx.fill();
  for (let i = 0; i < 5; i++) { const x = lerp(200 + i * 60, 1300, easeIn2(prog(u, 0.4 + i * 0.1, 4))), y = 1420 + i * 50; ctx.save(); ctx.translate(x, y); ctx.fillStyle = '#f4f0ea'; roundRect(ctx, -70, -80, 140, 64, 22); ctx.fill(); ctx.fillStyle = '#3a3a5a'; ctx.beginPath(); ctx.ellipse(-20, -56, 18, 12, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = '#f4f0ea'; for (const lx of [-50, -26, 26, 50]) ctx.fillRect(lx - 6, -20, 12, 30); ctx.fillRect(66, -100, 40, 36); ctx.restore(); }
  for (let i = 0; i < 7; i++) dog(ctx, lerp(-200 - i * 70, 1100, easeIn2(prog(u, 0.2, 4))), 1560 + (i % 3) * 90, 1.0, { seed: i, t: u, run: 1 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampH(ctx, u, 1.6, OUT('farm'), ['~1.5 BILLION CATTLE', 'and no one guarding them'], 560, '#ffd25a', 84);
  scrim(ctx, 400, 0.5);
  say(ctx, u, ['Packs form, and hunt'], 270, 0.1, { size: 92, out: OUT('farm') });
}

// ================================================================ 11. aerial: packs roaming empty streets
function vStarveH(ctx, u) {
  ctx.fillStyle = '#9a9aa8'; ctx.fillRect(0, 0, W, H); zoomH(ctx, 1.12 - u * 0.04, 540, 1000);
  for (let y = 0; y < H; y += 300) for (let x = 0; x < W; x += 300) { ctx.fillStyle = '#b8bcc8'; ctx.fillRect(x + 60, y + 60, 180, 180); ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(x + 200, y + 60, 40, 180); }
  const r = rng(71); for (let i = 0; i < 40; i++) { const px = r() * W + Math.sin(u + i) * 40, py = r() * H + Math.cos(u * 0.8 + i) * 40; ctx.fillStyle = DOGC[i % DOGC.length]; ctx.beginPath(); ctx.ellipse(px, py, 16, 9, r() * 3, 0, 6.283); ctx.fill(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['9 billion dogs, little', 'food. Billions could', 'starve within weeks'], 270, 0.1, { size: 82, out: OUT('starve') });
}

// ================================================================ 12. twenty years on: a green, empty city
function vNatureH(ctx, u) {
  bgSky(ctx, ['#4a8ae0', '#9ac8f0', '#e8f4ff']); zoomH(ctx, 1.08 - u * 0.03, 540, 1300);
  cityLayer(ctx, u, { base: 1400, seed: 81, hMin: 300, hMax: 850, wMin: 80, wMax: 160, gap: 8, col: '#8a94a8', win: 'rgba(60,70,90,0.4)', winP: 0.5, ws: 7 });
  const r = rng(82); for (let i = 0; i < 60; i++) { puff(ctx, r() * W, 1000 + r() * 450, 40 + r() * 60, mixHex('#5a9a4a', '#8ac060', r()), 0.9); }
  ctx.fillStyle = '#6aa858'; ctx.fillRect(0, 1400, W, H);
  ctx.save(); ctx.translate(720, 1600); ctx.fillStyle = '#c89a6a'; roundRect(ctx, -60, -90, 120, 60, 24); ctx.fill(); ctx.fillRect(-46, -36, 10, 50); ctx.fillRect(36, -36, 10, 50); ctx.fillRect(54, -140, 24, 60); ctx.strokeStyle = '#8a6a4a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(66, -140); ctx.lineTo(50, -180); ctx.moveTo(66, -140); ctx.lineTo(86, -180); ctx.stroke(); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Twenty years on, the', 'cities turn green'], 270, 0.1, { size: 88, out: OUT('nature') });
}

// ================================================================ 13. final: a pack howls on a ruined rooftop under the Moon
function vFinalH(ctx, u) {
  bgSky(ctx, ['#141a50', '#2a3070', '#4a4a8a']); stars(ctx, u, 0.7); zoomH(ctx, 1.1 - u * 0.03, 540, 1200);
  glow(ctx, 760, 520, 260, '230,230,255', 0.6); ctx.fillStyle = '#f0f0f8'; ctx.beginPath(); ctx.arc(760, 520, 110, 0, 6.283); ctx.fill();
  cityLayer(ctx, u, { base: 1600, seed: 91, hMin: 300, hMax: 900, wMin: 80, wMax: 160, gap: 8, col: '#24285a', win: null, x0: -80, x1: W + 80 });
  ctx.fillStyle = '#2a2e60'; ctx.fillRect(160, 1240, 760, 700); const r = rng(92); for (let i = 0; i < 20; i++) puff(ctx, 160 + r() * 760, 1240 + r() * 30, 30 + r() * 30, '#3a6a4a', 0.9);
  for (let i = 0; i < 4; i++) dog(ctx, 280 + i * 160, 1240, 1.1 - i * 0.05, { seed: i + 1, t: u, howl: i % 2 ? 0.9 : 0.6, sit: 0.4, col: ['#8a8ac8', '#7a7ab8', '#9a9ad0', '#7a7ab8'][i] });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Planet of the dogs'], 300, 0.1, { size: 104, out: OUT('final') });
}
function vEndH(ctx, u) {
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
