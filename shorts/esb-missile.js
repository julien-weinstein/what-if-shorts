// What if we turned the Empire State Building into a supersonic missile?
//
// PREMISE (hypothetical): the building is reinforced so it holds together, rocket engines are fitted under it, and it is
// launched from Midtown to ~Mach 3 (~1 km/s), then coasts on a ballistic arc. No targeting/weapon detail: pure physics.
//
// NUMBERS (worked in python; hedged):
//  - Mass ~365,000 short tons ≈ 331,000 t (3.3e8 kg). Height 443 m to the antenna tip.
//  - Kerosene/LOX (Isp ~300 s), thrust/weight 1.6, gravity losses included: ~250,000 t of propellant reaches ~1 km/s
//    after ~80 s. That's ~90 Saturn V loads of propellant (~2,700 t each). Thrust ~9e9 N ≈ ~260 Saturn V first stages (35 MN).
//  - Kinetic energy at 1 km/s: ½·3.3e8·1e6 ≈ 1.7e14 J ≈ 40 kilotons of TNT.
//  - Ballistic range at 45°, 1 km/s: v²/g ≈ 100 km; apex ≈ 25 km (drag ignored -> "~").
//  - Crater (pi-scaling, soil, building as a ~100 m, 330 kg/m³ body): transient ~300 m -> final ~350 m.
//    Seismic: ~1e-4 of the energy -> M ~3.6. Heavy blast damage ~1 km (less air coupling than a nuclear burst).
//  - Saturn V launch: ~204 dB near the pad and a multi-km keep-out zone. 260x the thrust in the middle of Midtown:
//    exhaust, heat and sound flatten blocks around it. Midtown workday density ~100,000/km² -> ~500,000 people within 1.5 km.
//    Toll if nobody evacuates: likely hundreds of thousands (hedged).

const SCENES = [
  ['hook', 3.5, [[0, 'swell:2.6']]],
  ['rig', 4.5, [[0.2, 'swell:4.2'], [2.0, 'impact']]],
  ['numbers', 4.5, [[0.3, 'impact'], [1.5, 'impact'], [2.7, 'boom']]],
  ['ignite', 5.0, [[0.5, 'boom'], [0.55, 'impact'], [0.6, 'roar:4.3'], [2.0, 'boom']]],
  ['liftoff', 5.0, [[0.1, 'roar:4.8'], [0.3, 'rumble:4.5']]],
  ['window', 4.5, [[0.2, 'roar:4.2'], [1.5, 'boom'], [1.52, 'impact']]],
  ['mach', 4.5, [[0.2, 'air'], [0.4, 'boom'], [0.6, 'roar:3.8']]],
  ['map', 5.0, [[0.2, 'swell:4.6']]],
  ['suburb', 4.5, [[0.2, 'rumble:2.0'], [1.8, 'boom'], [1.82, 'impact']]],
  ['impact', 5.0, [[0.2, 'drawback:1.0'], [1.1, 'boom'], [1.12, 'impact'], [1.3, 'roar:3.4']]],
  ['crater', 4.5, [[0.2, 'rumble:4.2']]],
  ['toll', 4.5, [[0.2, 'heart:4.2'], [1.4, 'impact']]],
  ['final', 5.0, [[0.2, 'swell:4.6']]],
  ['end', 3.0, [[0.2, 'swell:2.5']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if the Empire State Building became a supersonic missile?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 90, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { hook: vHookE, rig: vRigE, numbers: vNumbersE, ignite: vIgniteE, liftoff: vLiftoffE, window: vWindowE, mach: vMachE, map: vMapE,
              suburb: vSuburbE, impact: vImpactE, crater: vCraterE, toll: vTollE, final: vFinalE, end: vEndE };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.3;
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.24);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.32, contrast: 1.06, saturate: 1.15, vignette: 0.34 });
}

// ---------------------------------------------------------------- the building (stylised art-deco setbacks), drawn upward from (x, base)
const ESB_T = [[130, 25], [100, 90], [68, 320], [56, 345], [44, 365], [30, 381], [16, 398], [7, 415], [2.5, 443]];
function esb(ctx, x, base, s, o = {}) {
  const { col = '#cfc6b4', lit = 0.4, seed = 3 } = o; let y0 = 0;
  for (const [w, top] of ESB_T) { const ww = w * s, hh = (top - y0) * s; ctx.fillStyle = col; ctx.fillRect(x - ww / 2, base - top * s, ww, hh + 1);
    ctx.fillStyle = 'rgba(40,40,80,0.18)'; ctx.fillRect(x + ww * 0.18, base - top * s, ww * 0.32, hh + 1);
    if (w > 20 && hh > 20) { ctx.fillStyle = 'rgba(90,100,150,0.45)'; for (let wx = x - ww / 2 + ww * 0.08; wx < x + ww / 2 - 3; wx += Math.max(4, ww * 0.09)) ctx.fillRect(wx, base - top * s + 3, Math.max(1.5, ww * 0.03), hh - 6); }
    y0 = top; }
  if (lit > 0) glow(ctx, x, base - 390 * s, 40 * s, '255,240,200', lit * 0.5);
}
function nozzles(ctx, x, base, s, fire = 0, u = 0) {   // engine block under the podium
  ctx.fillStyle = '#7a84a8'; ctx.fillRect(x - 70 * s, base, 140 * s, 14 * s);
  for (let i = 0; i < 9; i++) { const nx = x - 60 * s + i * 15 * s; ctx.fillStyle = '#5a6488'; ctx.beginPath(); ctx.moveTo(nx - 4 * s, base + 14 * s); ctx.lineTo(nx + 4 * s, base + 14 * s); ctx.lineTo(nx + 7 * s, base + 30 * s); ctx.lineTo(nx - 7 * s, base + 30 * s); ctx.fill(); }
  if (fire > 0) { const L = fire * 520 * s * (1 + 0.04 * Math.sin(u * 7)); const g = ctx.createLinearGradient(0, base + 30 * s, 0, base + 30 * s + L);
    g.addColorStop(0, 'rgba(255,255,240,1)'); g.addColorStop(0.25, 'rgba(255,220,120,0.95)'); g.addColorStop(1, 'rgba(255,140,60,0)'); ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(x - 72 * s, base + 30 * s); ctx.lineTo(x + 72 * s, base + 30 * s); ctx.lineTo(x + 130 * s, base + 30 * s + L); ctx.lineTo(x - 130 * s, base + 30 * s + L); ctx.fill();
    glow(ctx, x, base + 60 * s, 200 * s * fire, '255,210,120', 0.8); }
}
function house(ctx, x, base, w, col, roof, broke = 0, seed = 0) {
  ctx.fillStyle = col; ctx.fillRect(x - w / 2, base - w * 0.7, w, w * 0.7);
  ctx.fillStyle = roof; ctx.save(); ctx.translate(x, base - w * 0.7); ctx.rotate(broke * (seed % 2 ? 0.4 : -0.4)); ctx.translate(0, -broke * w * 0.25);
  ctx.beginPath(); ctx.moveTo(-w * 0.6, 0); ctx.lineTo(0, -w * 0.45); ctx.lineTo(w * 0.6, 0); ctx.fill(); ctx.restore();
  ctx.fillStyle = broke > 0 ? 'rgba(60,60,90,0.8)' : '#bfe8ff'; ctx.fillRect(x - w * 0.32, base - w * 0.5, w * 0.2, w * 0.2); ctx.fillRect(x + w * 0.12, base - w * 0.5, w * 0.2, w * 0.2);
}
function shards(ctx, x, y, dt, seed, n = 50, spread = 1) {   // glass shards blowing toward the camera
  if (dt <= 0) return; const r = rng(seed);
  for (let i = 0; i < n; i++) { const a = r() * 6.283, sp = (200 + r() * 900) * spread, d = sp * dt, px = x + Math.cos(a) * d, py = y + Math.sin(a) * d * 0.7 + 300 * dt * dt, s = (8 + r() * 18) * (1 + dt * 2);
    ctx.save(); ctx.translate(px, py); ctx.rotate(dt * 6 * r() + i); ctx.fillStyle = `rgba(200,236,255,${0.8 * R2(1.6 - dt)})`; ctx.beginPath(); ctx.moveTo(0, -s); ctx.lineTo(s * 0.5, s * 0.6); ctx.lineTo(-s * 0.4, s * 0.3); ctx.fill(); ctx.restore(); }
}

// ================================================================ 1. hook: the skyline, the icon
function vHookE(ctx, u) {
  bgSky(ctx, ['#3a78d8', '#8ac0f0', '#e8f4ff']);
  cityLayer(ctx, u, { base: 1700, seed: 4, hMin: 150, hMax: 420, wMin: 60, wMax: 130, gap: 8, col: '#8a9ac8', win: 'rgba(255,240,200,0.4)', winP: 0.4, ws: 5 });
  esb(ctx, 540, 1700, 2.9 + 0.08 * u, {});
  cityLayer(ctx, u, { base: 1760, seed: 9, hMin: 120, hMax: 300, wMin: 80, wMax: 160, gap: 6, col: '#6a7aa8', win: 'rgba(255,240,200,0.45)', winP: 0.4, ws: 6, x0: -80, x1: W + 80 });
  ctx.fillStyle = '#5a6488'; ctx.fillRect(0, 1760, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (u < 3.4) { ctx.save(); ctx.globalAlpha = 1 - easeInOut(prog(u, 3.0, 3.4)); shadowed(ctx, () => blip(ctx, u, 880, 1720, u > 1.6 ? 'shock' : 'happy', 0.8, 0.3), 30, 14, 'rgba(0,0,0,0.35)'); ctx.restore(); }
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['What if the', 'EMPIRE STATE', 'BUILDING became a', 'supersonic missile?'], 200, 0.15, { size: 78, out: OUT('hook'), mark: { line: 1, from: 0, to: 12, color: '#ffd25a' } });
}

// ================================================================ 2. the rig: engines under the podium (cut-away)
function vRigE(ctx, u) {
  bgSky(ctx, ['#2a3a7a', '#4a5aa0', '#7a8ac0']);
  const s = 2.6, base = 1450, k = easeOut(prog(u, 0.3, 1.6));
  esb(ctx, 540, base, s);
  ctx.save(); ctx.translate(0, (1 - k) * 600); ctx.globalAlpha = R2(k * 1.5); nozzles(ctx, 540, base, s, 0, u); ctx.restore();
  ctx.fillStyle = '#6a7a5a'; ctx.fillRect(0, base + 90, W, H);
  ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.setLineDash([12, 10]); ctx.lineWidth = 3; ctx.strokeRect(540 - 200, base - 8, 400, 100); ctx.setLineDash([]);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `700 30px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.textAlign = 'center'; ctx.fillText('Hypothetical: reinforced so it holds together', 540, 1800);
  say(ctx, u, ['Bolt rocket engines', 'under it and fill it', 'with fuel'], 230, 0.15, { size: 84, out: OUT('rig') });
}

// ================================================================ 3. the numbers
function vNumbersE(ctx, u) {
  bgSky(ctx, ['#141a44', '#1e2458', '#2a2a66']); stars(ctx, u, 0.5);
  ctx.save(); ctx.globalAlpha = 0.35; esb(ctx, 540, 1900, 3.0, { col: '#8a94c8', lit: 0 }); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  bigNum(ctx, u, '~330,000 tonnes', 420, 0.2, { size: 96, color: '#ffd25a', out: OUT('numbers') });
  bigNum(ctx, u, 'of steel and stone', 520, 0.4, { size: 60, color: '#ffffff', out: OUT('numbers') });
  bigNum(ctx, u, 'Thrust of ~260', 720, 1.4, { size: 84, color: '#ffb07a', out: OUT('numbers') });
  bigNum(ctx, u, 'Saturn V rockets', 810, 1.6, { size: 66, color: '#ffffff', out: OUT('numbers') });
  bigNum(ctx, u, '~250,000 t of fuel', 1010, 2.6, { size: 80, color: '#8ad8ff', out: OUT('numbers') });
  bigNum(ctx, u, 'gone in ~80 seconds', 1100, 2.8, { size: 60, color: '#ffffff', out: OUT('numbers') });
}

// ================================================================ 4. street level: ignition flattens Midtown
function vIgniteE(ctx, u) {
  const d = Math.max(0, u - 0.5), [sx, sy] = shakeOffset(u, 0.5, 4.5, 30);
  bgSky(ctx, ['#4a7ad0', '#9ac4f0', '#f0e8d8']); ctx.translate(sx, sy);
  const lift = Math.max(0, u - 2.4) ** 2 * 60;
  esb(ctx, 540, 1380 - lift, 1.9, {}); nozzles(ctx, 540, 1380 - lift, 1.9, R2(d * 2), u);
  const hit = x => 0.5 + Math.abs(x - 540) / 700;
  cityLayer(ctx, u, { base: 1500, seed: 13, hMin: 200, hMax: 640, wMin: 70, wMax: 150, gap: 8, col: '#7a8ab8', win: 'rgba(255,240,200,0.45)', winP: 0.4, ws: 7, hit: x => (Math.abs(x - 540) < 200 ? 1e9 : hit(x)), dir: 1, x0: 640, x1: W + 80 });
  cityLayer(ctx, u, { base: 1500, seed: 14, hMin: 200, hMax: 640, wMin: 70, wMax: 150, gap: 8, col: '#7a8ab8', win: 'rgba(255,240,200,0.45)', winP: 0.4, ws: 7, hit, dir: -1, x0: -80, x1: 440 });
  ctx.fillStyle = '#9a9aa8'; ctx.fillRect(-60, 1500, W + 120, H);
  if (d > 0) { const R = 120 + d * 600; for (const side of [-1, 1]) dustBlast(ctx, 540 + side * R * 0.3, 1500, d, 40 + side, { n: 34, spread: R, col: '#e8c8a0', up: 380 });
    glow(ctx, 540, 1480, 300 + d * 260, '255,200,120', 0.7 * R2(1.4 - d * 0.25)); debrisAtCam(ctx, 540, 1450, d * 0.7, 7, 50, '#6a6a8a'); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Ignition. The exhaust', 'alone flattens', 'Midtown'], 230, 0.15, { size: 88, out: OUT('ignite') });
}

// ================================================================ 5. bird's-eye: a fire ring tears across Manhattan
function vLiftoffE(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0, 5, 10); ctx.fillStyle = '#3a8ac8'; ctx.fillRect(0, 0, W, H); ctx.translate(sx, sy);
  ctx.save(); ctx.translate(540, 1000); ctx.rotate(0.5); ctx.scale(1 + u * 0.03, 1 + u * 0.03);
  ctx.fillStyle = '#9aa0b0'; ctx.beginPath(); ctx.moveTo(-250, -1500); ctx.quadraticCurveTo(-330, 0, -160, 1300); ctx.lineTo(120, 1500); ctx.quadraticCurveTo(320, 0, 220, -1500); ctx.fill();
  const R = 120 + u * 260, r = rng(51);
  for (let y = -1500; y < 1500; y += 70) for (let x = -340; x < 340; x += 56) { const dd = Math.hypot(x, y); ctx.fillStyle = dd < R ? mixHex('#a89a8a', '#7a6a6a', r()) : mixHex('#c8ccd8', '#e8e0d0', r()); ctx.fillRect(x + 6, y + 6, 44, 58); }
  ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.arc(540, 1000, Math.min(R, 2000), 0, 6.283); ctx.clip(); ctx.globalAlpha = 0.25; ctx.fillStyle = '#5a4a4a'; ctx.fillRect(0, 0, W, H); ctx.restore();
  const r2 = rng(52); for (let i = 0; i < 70; i++) { const a = r2() * 6.283, rr = R * (0.9 + r2() * 0.2); puff(ctx, 540 + Math.cos(a) * rr, 1000 + Math.sin(a) * rr, 60 + r2() * 60, mixHex('#f0d8b0', '#c8a890', r2()), 0.85); }
  const sc = 1 / (1 + u * 0.6); glow(ctx, 540, 1000, 340 * sc + 80, '255,220,140', 0.95); ctx.fillStyle = '#fff4d0'; ctx.beginPath(); ctx.arc(540, 1000, 70 * sc, 0, 6.283); ctx.fill();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['From above: a ring of', 'fire and rubble tears', 'across Manhattan'], 230, 0.15, { size: 82, out: OUT('liftoff') });
}

// ================================================================ 6. an office across the river: the roar arrives
function vWindowE(ctx, u) {
  const d = Math.max(0, u - 1.5), [sx, sy] = shakeOffset(u, 1.5, 2.5, 26);
  bgSky(ctx, ['#e8e0f0', '#f0e8e0', '#e0d8d0']); ctx.translate(sx, sy);
  ctx.save(); ctx.beginPath(); ctx.rect(120, 560, 840, 900); ctx.clip();
  ctx.fillStyle = grad(ctx, ['#5a8ae0', '#a8d0f8']); ctx.fillRect(120, 560, 840, 900);
  const ty = 1300 - u * 180; ctx.fillStyle = 'rgba(255,240,220,0.85)'; ctx.beginPath(); ctx.moveTo(520, 1450); ctx.lineTo(580, 1450); ctx.lineTo(560, ty); ctx.lineTo(545, ty); ctx.fill(); glow(ctx, 552, ty, 90, '255,220,140', 0.9);
  for (let i = 0; i < 10; i++) puff(ctx, 380 + i * 60, 1400 + Math.sin(i) * 30, 90, '#c8b8a8', 0.9);
  cityLayer(ctx, u, { base: 1460, seed: 61, hMin: 80, hMax: 240, wMin: 50, wMax: 100, gap: 6, col: '#6a7aa8', x0: 120, x1: 960 });
  ctx.restore();
  if (d <= 0) { ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(120, 560, 840, 900); }
  ctx.strokeStyle = '#8a90a8'; ctx.lineWidth = 24; ctx.strokeRect(120, 560, 840, 900); ctx.beginPath(); ctx.moveTo(540, 560); ctx.lineTo(540, 1460); ctx.stroke();
  ctx.fillStyle = '#b8a898'; ctx.fillRect(0, 1560, W, H); ctx.fillStyle = '#9a8a7a'; ctx.fillRect(0, 1460, W, 100);
  for (let i = 0; i < 3; i++) person2(ctx, 260 + i * 280, 1880, 240, { seed: i + 1, t: u, fall: 0.5 * easeOut(prog(u, 1.6 + i * 0.1, 2.3)), dir: i % 2 ? 1 : -1 });
  shards(ctx, 540, 1000, d, 9, 70, 1.2);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Louder than any rocket', 'ever. Windows burst', 'for miles'], 200, 0.15, { size: 82, out: OUT('window') });
}

// ================================================================ 7. sky: Mach 3, shock cone, facade peeling away
function vMachE(ctx, u) {
  bgSky(ctx, ['#1e4aa8', '#4a8ae0', '#a8d4f8']);
  const r = rng(71); for (let i = 0; i < 14; i++) { const x = ((r() * 1600 - u * 2200 * (0.6 + r())) % 1600 + 1600) % 1600 - 260, y = r() * H; puff(ctx, x, y, 60 + r() * 80, '#ffffff', 0.6); ctx.fillStyle = 'rgba(255,255,255,0.4)'; ctx.fillRect(x, y - 3, 300, 6); }
  const [sx, sy] = shakeOffset(u, 0.3, 4, 8);
  ctx.save(); ctx.translate(560 + sx, 1050 + sy); ctx.rotate(Math.PI / 2 - 0.35);
  ctx.save(); ctx.rotate(-Math.PI / 2); ctx.translate(0, 0); ctx.restore();
  ctx.translate(0, 230); esb(ctx, 0, 0, 1.15, { lit: 0 }); nozzles(ctx, 0, 0, 1.15, 1, u); ctx.restore();
  const nose = [560 + Math.cos(-0.35) * 270, 1050 + Math.sin(-0.35) * 270];
  ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = 6; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.moveTo(nose[0], nose[1]); const a = -0.35 + Math.PI + sg * 0.42; ctx.lineTo(nose[0] + Math.cos(a) * 1400, nose[1] + Math.sin(a) * 1400); ctx.stroke(); }
  const r3 = rng(72); for (let i = 0; i < 40; i++) { const ph = (u * 1.3 + r3()) % 1, x = 560 + (r3() - 0.5) * 300 - ph * 900, y = 1050 + (r3() - 0.5) * 200 + ph * 300; ctx.fillStyle = mixHex('#cfc6b4', '#8a94c8', r3()); ctx.save(); ctx.translate(x, y); ctx.rotate(ph * 8 + i); ctx.fillRect(-10, -6, 20, 12); ctx.restore(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Mach 3: ~1 km', 'every second. Its stone', 'skin peels away'], 230, 0.15, { size: 84, out: OUT('mach') });
}

// ================================================================ 8. map: the arc and its sonic-boom carpet
function vMapE(ctx, u) {
  ctx.fillStyle = '#4aa0d8'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#8ac07a'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, 520); ctx.lineTo(760, 600); ctx.lineTo(700, 720); ctx.lineTo(640, 760); ctx.lineTo(600, 900); ctx.lineTo(560, 1100); ctx.lineTo(520, 1350); ctx.lineTo(470, 1600); ctx.lineTo(360, 1860); ctx.lineTo(0, H); ctx.fill();
  ctx.fillStyle = '#7ab06a'; ctx.beginPath(); ctx.moveTo(760, 600); ctx.lineTo(W, 560); ctx.lineTo(W, 640); ctx.lineTo(780, 660); ctx.fill();
  ctx.fillStyle = 'rgba(200,190,210,0.6)'; for (const [x, y, rr] of [[680, 680, 90], [600, 560, 70], [420, 1180, 40], [380, 900, 50], [260, 1500, 40]]) { ctx.beginPath(); ctx.arc(x, y, rr, 0, 6.283); ctx.fill(); }
  const A = [690, 690], B = [400, 1500], k = easeInOut(prog(u, 0.3, 4.2));
  const P = t => [lerp(A[0], B[0], t) - Math.sin(t * Math.PI) * 120, lerp(A[1], B[1], t)];
  ctx.strokeStyle = 'rgba(255,210,90,0.35)'; ctx.lineWidth = 150; ctx.lineCap = 'round'; ctx.beginPath(); for (let t = 0; t <= k; t += 0.02) { const p = P(t); t ? ctx.lineTo(...p) : ctx.moveTo(...p); } ctx.stroke();
  ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 8; ctx.setLineDash([22, 14]); ctx.beginPath(); for (let t = 0; t <= k; t += 0.02) { const p = P(t); t ? ctx.lineTo(...p) : ctx.moveTo(...p); } ctx.stroke(); ctx.setLineDash([]);
  const p = P(k); glow(ctx, p[0], p[1], 70, '255,230,150', 0.9); ctx.fillStyle = '#fff4d0'; ctx.beginPath(); ctx.arc(p[0], p[1], 16, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.arc(A[0], A[1], 14, 0, 6.283); ctx.fill();
  ctx.font = `900 40px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff'; ctx.fillText('New York', A[0] + 30, A[1] + 14);
  if (k > 0.97) { ctx.fillStyle = '#ff9a5a'; ctx.beginPath(); ctx.arc(B[0], B[1], 26, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fillRect(640, 1700, 300, 8); ctx.font = `800 32px ${FONT}`; ctx.fillText('~50 km', 720, 1680);
  ctx.font = `800 30px ${FONT}`; ctx.fillStyle = 'rgba(255,240,180,0.95)'; ctx.fillText('yellow = sonic-boom carpet', 560, 1790);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['It can’t steer. It arcs', '~25 km high and comes', 'down ~100 km away'], 200, 0.15, { size: 80, out: OUT('map') });
}

// ================================================================ 9. ground: a suburb under the boom
function vSuburbE(ctx, u) {
  const d = Math.max(0, u - 1.8), [sx, sy] = shakeOffset(u, 1.8, 2, 24);
  bgSky(ctx, ['#3a78d8', '#8ac0f0', '#e8f4ff']); ctx.translate(sx, sy);
  const bx = lerp(-300, 1500, prog(u, 0.6, 2.4)); ctx.save(); ctx.translate(bx, 520); ctx.rotate(Math.PI / 2 + 0.25); ctx.fillStyle = '#7a84a8'; ctx.fillRect(-14, -60, 28, 120); ctx.restore(); glow(ctx, bx - 80, 500, 60, '255,220,140', 0.8);
  ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 4; for (const sg of [-1, 1]) { ctx.beginPath(); ctx.moveTo(bx + 60, 520); ctx.lineTo(bx - 900, 520 + sg * 700); ctx.stroke(); }
  ctx.fillStyle = '#7ab060'; ctx.fillRect(-60, 1350, W + 120, H);
  const cols = ['#ffd8b0', '#bfe0ff', '#ffc8d8', '#d8f0c0', '#f0e0a8'];
  for (let i = 0; i < 5; i++) { const x = 110 + i * 215; house(ctx, x, 1400, 170, cols[i], '#8a6aa8', R2(d * 1.5) * 0.6, i); if (d > 0) shards(ctx, x, 1320, d * 0.8, 20 + i, 14, 0.4); }
  for (let i = 0; i < 4; i++) { const x = 180 + i * 240; house(ctx, x, 1700, 260, cols[(i + 2) % 5], '#6a7ab8', R2(d * 1.5) * 0.8, i + 1); }
  person2(ctx, 520, 1900, 220, { seed: 6, t: u, fall: 0.6 * easeOut(prog(u, 1.9, 2.5)) });
  if (d > 0) dustBlast(ctx, 540, 1700, d, 33, { n: 24, spread: 900, col: '#d8c8b0', up: 200 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['Its sonic boom rips', 'through every town', 'beneath it'], 200, 0.15, { size: 86, out: OUT('suburb') });
}

// ================================================================ 10. impact: nose-first at Mach 3
function vImpactE(ctx, u) {
  const d = Math.max(0, u - 1.1), [sx, sy] = shakeOffset(u, 1.1, 3.5, 40);
  bgSky(ctx, ['#4a80d8', '#9ac8f0', '#f0ecd8']); ctx.translate(sx, sy);
  cityLayer(ctx, u, { base: 1380, seed: 81, hMin: 40, hMax: 120, wMin: 60, wMax: 120, gap: 14, col: '#9aa0c0', hit: x => 1.1 + Math.abs(x - 600) / 900, dir: 1 });
  ctx.fillStyle = '#8ab070'; ctx.fillRect(-60, 1380, W + 120, H);
  if (u < 1.15) { const k = prog(u, 0.2, 1.1), x = lerp(1300, 600, k), y = lerp(-400, 1360, k); ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI - 0.4); esb(ctx, 0, -10, 1.0, { lit: 0 }); ctx.restore(); glow(ctx, x, y, 120, '255,230,170', 0.6); }
  if (d > 0) { const f = R2(1 - d * 1.5); ctx.fillStyle = `rgba(255,248,230,${0.85 * f})`; ctx.fillRect(-60, -60, W + 120, H + 120);
    const hR = 200 + d * 520; const g = ctx.createRadialGradient(600, 1380, 0, 600, 1380, hR); g.addColorStop(0, 'rgba(255,230,170,0.95)'); g.addColorStop(0.6, 'rgba(220,180,140,0.9)'); g.addColorStop(1, 'rgba(200,170,150,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(600, 1380, hR, Math.PI, 0); ctx.fill();
    dustBlast(ctx, 600, 1380, d, 82, { n: 50, spread: 1300, col: '#d8b898', up: 700, life: 4 }); debrisAtCam(ctx, 600, 1300, d * 0.8, 83, 60, '#6a5a6a'); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['It hits nose-first.', '~40 kilotons of', 'pure momentum'], 200, 0.15, { size: 88, out: OUT('impact') });
}

// ================================================================ 11. bird's-eye: the crater and the flattened ring
function vCraterE(ctx, u) {
  ctx.fillStyle = '#8ab070'; ctx.fillRect(0, 0, W, H);
  const cx = 540, cy = 1100, k = easeOut(prog(u, 0, 2)), r = rng(91);
  for (let y = 0; y < H; y += 80) for (let x = 0; x < W; x += 80) { const dd = Math.hypot(x + 40 - cx, y + 40 - cy); ctx.fillStyle = '#b8b8c0'; ctx.fillRect(x, y + 70, 80, 10);
    if (dd < 520 * k) { ctx.fillStyle = mixHex('#a89a88', '#8a7a78', r()); ctx.save(); ctx.translate(x + 40, y + 36); ctx.rotate(r() * 3); ctx.fillRect(-26, -10, 52, 20); ctx.restore(); }
    else { ctx.fillStyle = COLS[(x / 80 + y / 80) % COLS.length]; ctx.fillRect(x + 18, y + 18, 44, 40); ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(x + 18, y + 18, 44, 8); r(); } }
  const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, 240); g.addColorStop(0, '#6a5a5a'); g.addColorStop(0.75, '#8a7a6a'); g.addColorStop(0.9, '#c8b090'); g.addColorStop(1, 'rgba(200,176,144,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, 240, 0, 6.283); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 4; ctx.setLineDash([16, 12]); ctx.beginPath(); ctx.arc(cx, cy, 520 * k, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
  for (let i = 0; i < 3; i++) { const rr = ((u * 260 + i * 330) % 1000); ctx.strokeStyle = `rgba(255,255,255,${0.3 * (1 - rr / 1000)})`; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(cx, cy, rr, 0, 6.283); ctx.stroke(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  bigNum(ctx, u, '~350 m crater', 1440, 0.8, { size: 70, color: '#ffd25a', out: OUT('crater') });
  bigNum(ctx, u, 'Homes flattened for ~1 km · M~3.6 quake', 1540, 1.4, { size: 40, color: '#ffffff', out: OUT('crater') });
  scrim(ctx, 520, 0.55);
  say(ctx, u, ['A crater where', 'a town used to be'], 200, 0.15, { size: 90, out: OUT('crater') });
}

// ================================================================ 12. toll: the launch zone on a workday
function vTollE(ctx, u) {
  bgSky(ctx, ['#14163a', '#1e1e4a', '#2a2a5a']);
  const r = rng(101); for (let i = 0; i < 1600; i++) { const x = r() * W, y = 900 + r() * 1000, dd = Math.hypot(x - 540, y - 1400); ctx.fillStyle = dd < 330 * easeOut(prog(u, 0.3, 1.6)) ? 'rgba(255,150,80,0.9)' : 'rgba(255,230,160,0.7)'; ctx.fillRect(x, y, 5, 5); }
  ctx.strokeStyle = 'rgba(255,190,110,0.9)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(540, 1400, 330 * easeOut(prog(u, 0.3, 1.6)), 0, 6.283); ctx.stroke();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  bigNum(ctx, u, '~500,000 people', 300, 0.2, { size: 92, color: '#ffd25a', out: OUT('toll') });
  bigNum(ctx, u, 'work within 1.5 km of it', 400, 0.4, { size: 56, color: '#ffffff', out: OUT('toll') });
  bigNum(ctx, u, 'No evacuation:', 600, 1.4, { size: 60, color: '#ffffff', out: OUT('toll') });
  bigNum(ctx, u, 'likely 100,000s dead', 700, 1.6, { size: 80, color: '#ffb07a', out: OUT('toll') });
}

// ================================================================ 13. final: the skyline from New Jersey, a gap and a 100 km contrail
function vFinalE(ctx, u) {
  bgSky(ctx, ['#4a5ab0', '#c890c0', '#ffc8a0']);
  glow(ctx, 860, 1100, 260, '255,220,160', 0.7);
  ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 34; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(560, 1180); ctx.quadraticCurveTo(300, -200, -200, 300); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 80; ctx.stroke();
  cityLayer(ctx, u, { base: 1300, seed: 111, hMin: 120, hMax: 420, wMin: 50, wMax: 110, gap: 6, col: '#5a6098', win: 'rgba(255,230,170,0.6)', winP: 0.4, ws: 5, x0: -80, x1: 380 });
  cityLayer(ctx, u, { base: 1300, seed: 112, hMin: 120, hMax: 420, wMin: 50, wMax: 110, gap: 6, col: '#5a6098', win: 'rgba(255,230,170,0.6)', winP: 0.4, ws: 5, x0: 760, x1: W + 80 });
  for (let i = 0; i < 14; i++) puff(ctx, 570 + Math.sin(i * 1.3) * 60 + i * 4, 1260 - i * 60 - (u * 30) % 60, 70 + i * 10, mixHex('#b8a8b8', '#8a7a9a', i / 14), 0.8);
  ctx.fillStyle = '#4a6aa8'; ctx.fillRect(0, 1300, W, H); ctx.fillStyle = 'rgba(255,220,170,0.25)'; for (let y = 1320; y < 1700; y += 30) ctx.fillRect(200 + Math.sin(y + u) * 40, y, 600, 4);
  ctx.fillStyle = '#3a4a78'; ctx.fillRect(0, 1720, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.5);
  say(ctx, u, ['A hole where Midtown', 'stood, and a trail', 'across the sky'], 200, 0.15, { size: 84, out: OUT('final') });
}
function vEndE(ctx, u) {
  space(ctx, u);
  globe(ctx, W / 2, 1420, 260, { lon0: -74 + u * 4, lat0: 30, t: u, ink: false });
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
