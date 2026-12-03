// What if we filled a gas tank with all the oxygen on Earth... then struck a match?
//
// "All the oxygen" = all the free O2 in the air (oxygen locked in water and rock can't burn anything).
// STRUCTURE (no formula): a HUD that is a COUNTDOWN to the match, then flips to an ENERGY counter in "dinosaur asteroids".
// Orbital suction, side-on scale with the ISS, wall cutaway, a street where every flame dies, astronaut POV, macro match,
// macro burning steel, thermal cross-section, orbital rupture, globe fire, beach POV, rust-haze aftermath.
// Hypothetical: a tank strong enough not to crush itself (one note).
//
// NUMBERS (python):
//  - O2 = 23.1% of the atmosphere's 5.15e18 kg -> ~1.2e18 kg = ~1.2 quadrillion tonnes.
//  - As gas at 200 bar (standard industrial cylinder pressure), 15 C, Z ~0.94 -> 284 kg/m3 -> ~4.2 million km3
//    -> a sphere r ~100 km (~200 km wide; the top would stick out past the 100 km edge of space). (As liquid: r ~63 km.)
//  - Thin-wall sphere: t = pR/(2 sigma), sigma 500 MPa -> ~2 km of steel -> ~2.0e18 kg of steel (as heavy as the oxygen).
//  - Steel burns in pure oxygen (well-known oxygen-system fires): Fe -> Fe2O3 ~7.4 MJ/kg -> ~1.5e25 J if the whole
//    tank burns; Chicxulub ~4e23 J -> ~36x. Burning it consumes ~0.43 kg O per kg Fe -> ~70% of the oxygen, turned to rust.
//  - Rupture of the 200 bar gas alone (adiabatic expansion): ~1.6e23 J (~0.4 Chicxulub, "dinosaur-asteroid scale").
//  - 1.5e25 J / (5.15e18 kg x 1005 J/kgK) ~ 2,800 K if all of it stayed in the air -> "thousands of degrees" (hedged).
//  - With no O2 in the air, people lose consciousness in well under a minute and die within minutes.
//  - Leftover air: ~30% of the original O2 -> breathing like the top of Everest (hedged: "could").

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['suck', 4.0, [[0.2, 'drawback:3.6'], [0.4, 'swell:3.4']]],
  ['tank', 4.0, [[0.2, 'swell:3.6']]],
  ['walls', 3.5, [[0.3, 'impact'], [0.4, 'rumble:3']]],
  ['still', 4.5, [[0.2, 'air'], [0.4, 'heart:3.8']]],
  ['astro', 4.0, [[0.2, 'heart:3.6']]],
  ['match', 4.0, [[1.2, 'impact'], [1.25, 'swell:2.4']]],
  ['steel', 4.0, [[0.1, 'roar:3.8'], [1.4, 'impact']]],
  ['cross', 4.0, [[0.1, 'roar:3.8'], [0.2, 'rumble:3.6']]],
  ['rupture', 4.5, [[0.2, 'rumble:0.8'], [1.0, 'boom'], [1.02, 'impact'], [1.1, 'roar:3.2'], [2.5, 'boom']]],
  ['globe', 4.0, [[0.1, 'roar:3.8'], [1.0, 'boom']]],
  ['beach', 4.0, [[0.1, 'rumble:3.8'], [0.4, 'roar:3.4'], [2.2, 'boom']]],
  ['rust', 4.0, [[0.2, 'swell:3.6']]],
  ['final', 5.0, [[0.2, 'swell:4.6']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if all the oxygen on Earth went into one gas tank, and we struck a match?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 120, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleO, suck: vSuckO, tank: vTankO, walls: vWallsO, still: vStillO, astro: vAstroO, match: vMatchO, steel: vSteelO,
              cross: vCrossO, rupture: vRuptureO, globe: vGlobeO, beach: vBeachO, rust: vRustO, final: vFinalO, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const TANK = [-150, 5];
// HUD: countdown seconds [from,to] or energy in Chicxulubs [from,to]
const HUDO = { astro: ['T', 10, 3], match: ['T', 3, 0], steel: ['E', 0, 0.001], cross: ['E', 0.001, 0.3], rupture: ['E', 0.3, 5], globe: ['E', 5, 36], beach: ['E', 36, 36], rust: ['E', 36, 36] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  oxHud(ctx, t);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.38, contrast: 1.1, saturate: 1.2, vignette: 0.38 });
}
function oxHud(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const m = HUDO[n]; if (!m) return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], a = R2(prog(u, 0, 0.25)) * R2(1 - prog(u, dur - 0.1, dur + 0.1));
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = 'rgba(20,16,50,0.8)'; roundRect(ctx, 40, 50, W - 80, 120, 16); ctx.fill();
  if (m[0] === 'T') {
    const s = n === 'match' ? Math.max(0, lerp(3, 0, prog(u, 0, 1.2))) : lerp(m[1], m[2], prog(u, 0, dur));
    ctx.fillStyle = '#4cc9f0'; ctx.fillRect(40, 50, 14, 120); ctx.textAlign = 'left'; ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillText('TIME TO MATCH STRIKE', 80, 96);
    ctx.font = `900 56px ${FONT}`; ctx.fillStyle = s <= 0 ? '#ffd25a' : '#ffffff'; ctx.fillText(s <= 0 ? 'IGNITION' : `T-${s.toFixed(1)} s`, 80, 152);
    ctx.textAlign = 'right'; ctx.font = `800 24px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillText('TANK: 100% O₂ · 200 bar', W - 70, 140);
  } else {
    const k = n === 'rupture' ? easeIn2(prog(u, 0.9, 3.5)) : easeInOut(prog(u, 0.1, dur - 0.4)), e = lerp(m[1], m[2], k);
    ctx.fillStyle = '#ffb347'; ctx.fillRect(40, 50, 14, 120); ctx.textAlign = 'left'; ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillText('ENERGY RELEASED', 80, 96);
    ctx.font = `900 56px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.fillText(e < 0.01 ? '<0.01×' : e < 1 ? `${e.toFixed(2)}×` : `~${Math.round(e)}×`, 80, 152);
    ctx.textAlign = 'right'; ctx.font = `800 24px ${FONT}`; ctx.fillStyle = '#ffb347'; ctx.fillText('THE DINOSAUR', W - 70, 112); ctx.fillText('ASTEROID', W - 70, 142);
  }
  ctx.restore();
}

// ---------------------------------------------------------------- props
function tankO(ctx, x, y, r, heat = 0) {
  if (r <= 0) return;
  const g = ctx.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.05, x, y, r); g.addColorStop(0, mixHex('#f4f6ff', '#fff2c0', heat)); g.addColorStop(0.5, mixHex('#a8b0d0', '#ffb347', heat)); g.addColorStop(1, mixHex('#5a6290', '#e8603a', heat));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = Math.max(1, r * 0.012); ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.25, 0, 0, 6.283); ctx.stroke();
  ctx.fillStyle = mixHex('#8a90b0', '#ffd25a', heat); roundRect(ctx, x - r * 0.08, y - r * 1.06, r * 0.16, r * 0.1, r * 0.02); ctx.fill();
  ctx.font = `900 ${Math.max(10, r * 0.22)}px ${FONT}`; ctx.fillStyle = `rgba(40,50,120,${0.6 * (1 - heat)})`; ctx.textAlign = 'center'; ctx.fillText('O₂', x, y + r * 0.08);
}
function astronaut(ctx, x, y, s, o = {}) {   // faceless suit, y = feet
  const { arm = 0 } = o; ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.lineCap = 'round';
  ctx.fillStyle = '#e8ecf8'; roundRect(ctx, -46, -60, 36, 60, 14); ctx.fill(); roundRect(ctx, 10, -60, 36, 60, 14); ctx.fill();
  ctx.fillStyle = '#c8cce0'; roundRect(ctx, -70, -190, 50, 110, 16); ctx.fill();   // backpack
  ctx.fillStyle = '#f4f6ff'; roundRect(ctx, -50, -200, 100, 150, 30); ctx.fill(); ctx.fillStyle = '#ff7a59'; ctx.fillRect(-20, -160, 40, 14);
  ctx.strokeStyle = '#e8ecf8'; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(30, -180); ctx.lineTo(70, -140 - arm * 40); ctx.lineTo(80 + arm * 20, -100 - arm * 80); ctx.stroke();
  ctx.fillStyle = '#f4f6ff'; ctx.beginPath(); ctx.arc(0, -240, 52, 0, 6.283); ctx.fill(); ctx.fillStyle = '#ffc860'; ctx.beginPath(); ctx.ellipse(6, -238, 36, 30, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.beginPath(); ctx.ellipse(-6, -250, 12, 7, -0.5, 0, 6.283); ctx.fill();
  ctx.restore();
}
function sparksO(ctx, u, x, y, n, seed, sp = 700, col = '255,220,140') { const r = rng(seed); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (r() - 0.5) * 2.6, v = sp * (0.4 + r()), f = (u * (0.8 + r()) + r()) % 1, px = x + Math.cos(a) * v * f, py = y + Math.sin(a) * v * f + 500 * f * f;
    ctx.strokeStyle = `rgba(${col},${0.9 * (1 - f)})`; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - Math.cos(a) * 26, py - (Math.sin(a) * 26 + 30 * f)); ctx.stroke(); } ctx.restore(); }
function fireDiscGlobe(ctx, v, cx, cy, R, ctr, dRad, col, a) { const P = gProj(v, cx, cy, R); ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); ctx.globalAlpha = a; ctx.fillStyle = col; discsGlobe(ctx, P, [ctr], dRad); ctx.fill(); ctx.restore(); }

// ================================================================ 1. title
function vTitleO(ctx, u) {
  space(ctx, u); zoomB(ctx, 1 + u * 0.04, 540, 1300);
  globe(ctx, 540, 1500, 520, { lon0: TANK[0], lat0: 10, t: u, ink: false });
  const v = gView(TANK[0], 10), [x, y] = v(...TANK); tankO(ctx, 540 + x * 520, 1500 + y * 520 - 30, 40);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1720, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['What if ALL Earth’s', 'oxygen went in one tank,', 'then we struck a MATCH?'], 270, 0.1, { size: 80, out: OUT('title'), mark: { line: 2, from: 17, to: 22, color: '#ffd25a' } });
}

// ================================================================ 2. the air drains into one tank
function vSuckO(ctx, u) {
  space(ctx, u); const R = 560, cx = 540, cy = 1150, lon0 = TANK[0] + 30 - u * 7;
  const k = easeInOut(prog(u, 0, 3.6)); globe(ctx, cx, cy, R, { lon0, lat0: 10, t: u, ink: false, atmo: k > 0.5 ? '160,170,200' : '120,180,255' });
  const v = gView(lon0, 10), [tx, ty] = v(...TANK), T = [cx + tx * R, cy + ty * R];
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const r = rng(5);
  for (let i = 0; i < 300; i++) { const a = r() * 6.283, d0 = R * (1.02 + r() * 0.15), f = ((u * 0.45 + r()) % 1), px = cx + Math.cos(a) * d0, py = cy + Math.sin(a) * d0, x = lerp(px, T[0], easeIn2(f)), y = lerp(py, T[1], easeIn2(f));
    ctx.fillStyle = `rgba(140,210,255,${0.8 * (1 - f * 0.5)})`; ctx.beginPath(); ctx.arc(x, y, 4, 0, 6.283); ctx.fill(); }
  ctx.restore();
  tankO(ctx, T[0], T[1] - 20 * k, 16 + 24 * k);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Every O₂ molecule in', 'the air: ~1.2 quadrillion', 'tonnes'], 330, 0.1, { size: 80, out: OUT('suck') });
}

// ================================================================ 3. side-on scale: past the edge of space
function vTankO(ctx, u) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0a0e30'); g.addColorStop(0.55, '#1e2a7a'); g.addColorStop(1, '#6a9ae0'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const gy = 1700, kmPx = 1300 / 420, k = easeOut(prog(u, 0, 2.2));
  ctx.strokeStyle = 'rgba(255,255,255,0.2)'; ctx.lineWidth = 2; ctx.font = `800 26px ${FONT}`; ctx.textAlign = 'left';
  for (const [km, lab] of [[100, 'EDGE OF SPACE · 100 km'], [200, '200 km'], [400, 'ISS · 400 km']]) { const y = gy - km * kmPx; ctx.setLineDash([16, 12]); ctx.beginPath(); ctx.moveTo(60, y); ctx.lineTo(W, y); ctx.stroke(); ctx.setLineDash([]); ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.fillText(lab, 64, y - 10); }
  tankO(ctx, 560, gy - 100 * kmPx * k, 100 * kmPx * k);
  const ix = lerp(-60, 1140, prog(u, 0, 4)), iy = gy - 400 * kmPx; ctx.fillStyle = '#ffffff'; ctx.fillRect(ix - 30, iy - 4, 60, 8); ctx.fillStyle = '#4cc9f0'; ctx.fillRect(ix - 50, iy - 12, 18, 24); ctx.fillRect(ix + 32, iy - 12, 18, 24);
  ctx.fillStyle = '#2f7fd8'; ctx.fillRect(0, gy, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Squeezed to 200 bar:', 'a tank ~200 km wide,', 'sticking out into space'], 300, 0.1, { size: 82, out: OUT('tank') });
}

// ================================================================ 4. cutaway of the wall
function vWallsO(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.3, 1.0, 8); ctx.fillStyle = '#1e2248'; ctx.fillRect(0, 0, W, H); ctx.translate(sx, sy);
  const k = easeOut(prog(u, 0, 1.2)); ctx.fillStyle = '#8ad0ff'; ctx.globalAlpha = 0.35; ctx.fillRect(0, 700, W, 1200); ctx.globalAlpha = 1;
  const r = rng(3); ctx.fillStyle = 'rgba(200,235,255,0.7)'; for (let i = 0; i < 140; i++) { const x = (r() * W + u * 60 * (r() - 0.5)) % W, y = 760 + r() * 1100; ctx.beginPath(); ctx.arc(x, y, 5, 0, 6.283); ctx.fill(); }
  const g = ctx.createLinearGradient(0, 0, W, 0); g.addColorStop(0, '#6a7090'); g.addColorStop(0.5, '#b8c0d8'); g.addColorStop(1, '#6a7090'); ctx.fillStyle = g; ctx.fillRect(0, 700 - 400 * k, W, 400 * k);
  ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(960, 300); ctx.lineTo(960, 700); ctx.stroke(); ctx.font = `900 40px ${FONT}`; ctx.fillStyle = '#ffd25a'; ctx.textAlign = 'right'; ctx.fillText('2 km of steel', 930, 520);
  ctx.font = `800 30px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('PURE OXYGEN', 540, 1300);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.4, OUT('walls'), ['~2 QUADRILLION t OF STEEL', 'heavier than the oxygen inside'], 1500, '#ffd25a', 80);
}

// ================================================================ 5. the world without oxygen
function vStillO(ctx, u) {
  bgSky(ctx, ['#2a2e6a', '#5a4a9a', '#c88ab8']);
  cityLayer(ctx, u, { base: 1400, seed: 13, hMin: 250, hMax: 700, wMin: 70, wMax: 150, gap: 8, col: '#4a4e8a', win: 'rgba(255,220,150,0.55)', winP: 0.45, ws: 7 });
  ctx.fillStyle = '#5a5a6a'; ctx.fillRect(0, 1400, W, H);
  const out = R2(prog(u, 0.6, 1.6)); for (const x of [180, 900]) { const f = 1 - out; if (f > 0) { glow(ctx, x, 1520, 120 * f, '255,160,60', 0.8 * f); ctx.fillStyle = `rgba(255,190,80,${f})`; ctx.beginPath(); ctx.moveTo(x - 30, 1560); ctx.quadraticCurveTo(x, 1440 - 40 * f, x + 30, 1560); ctx.fill(); } ctx.fillStyle = '#6a4a3a'; ctx.fillRect(x - 50, 1560, 100, 20); if (out > 0.5) puff(ctx, x, 1480 - (u - 1) * 60, 40, '#c8c8d8', 0.5 * (1 - prog(u, 2, 4))); }
  carSide(ctx, 540, 1640, 1.1, CARCOL[1]);
  for (let i = 0; i < 4; i++) person2(ctx, 140 + i * 270, 1880, 280, { seed: i + 2, fall: easeInOut(prog(u, 1.4 + i * 0.25, 2.6 + i * 0.25)), dir: i % 2 ? 1 : -1 });
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['With no O₂ left in the', 'air, every flame dies and', 'every animal suffocates'], 330, 0.1, { size: 78, out: OUT('still') });
}

// ================================================================ 6. the astronaut walks up to the valve
function vAstroO(ctx, u) {
  bgSky(ctx, ['#2a3a8a', '#6a8ad8', '#c8e0ff']); zoomB(ctx, 1 + u * 0.05, 540, 1300);
  tankO(ctx, 540, 5200, 4000);
  ctx.fillStyle = '#8a90b0'; roundRect(ctx, 640, 1080, 200, 120, 20); ctx.fill(); ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.arc(740, 1140, 34, 0, 6.283); ctx.fill(); ctx.fillStyle = '#1e2248'; ctx.beginPath(); ctx.arc(740, 1140, 16, 0, 6.283); ctx.fill();
  astronaut(ctx, lerp(200, 470, easeOut(prog(u, 0, 3))), 1600, 1.6, { arm: prog(u, 2.2, 3.6) });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['One astronaut on bottled', 'air walks up to the valve,', 'holding a match'], 330, 0.1, { size: 78, out: OUT('astro') });
}

// ================================================================ 7. macro: the match in pure oxygen
function vMatchO(ctx, u) {
  const lit = u > 1.2, k = easeOut(prog(u, 1.2, 1.8)); ctx.fillStyle = mixHex('#1e2248', '#3a2a5a', k); ctx.fillRect(0, 0, W, H);
  const x = lerp(300, 540, easeInOut(prog(u, 0, 1.2))), y = 1200;
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.5); ctx.fillStyle = '#e8c890'; roundRect(ctx, -12, 0, 24, 520, 8); ctx.fill(); ctx.fillStyle = lit ? '#2a2030' : '#e94b3a'; ctx.beginPath(); ctx.ellipse(0, -6, 22, 34, 0, 0, 6.283); ctx.fill(); ctx.restore();
  if (lit) { const fx = x - Math.sin(0.5) * 40, fy = y - 60; glow(ctx, fx, fy, 260 + 500 * k, '255,250,230', 0.9); ctx.fillStyle = '#fffbe8'; ctx.beginPath(); ctx.ellipse(fx, fy - 80 * k, 60 + 40 * k, 160 + 120 * k, 0, 0, 6.283); ctx.fill(); sparksO(ctx, u, fx, fy, 50, 7, 900); }
  if (u > 1.2 && u < 1.3) { ctx.fillStyle = 'rgba(255,250,235,0.85)'; ctx.fillRect(0, 0, W, H); }
  scrim(ctx, 640, 0.55);
  say(ctx, u, ['In pure oxygen a match', 'doesn’t flicker. It', 'erupts like a flare'], 330, 0.1, { size: 80, out: OUT('match') });
}

// ================================================================ 8. macro: the steel itself catches
function vSteelO(ctx, u) {
  const [sx, sy] = shakeOffset(u, 1.4, 2.4, 10); ctx.fillStyle = '#2a2050'; ctx.fillRect(0, 0, W, H); ctx.translate(sx, sy);
  const g = ctx.createLinearGradient(0, 600, 0, H); g.addColorStop(0, '#9aa0c0'); g.addColorStop(1, '#5a6090'); ctx.fillStyle = g; ctx.fillRect(0, 900, W, H);
  const front = 540 + easeIn2(prog(u, 0, 3.8)) * 900;
  ctx.fillStyle = '#4a3040'; ctx.beginPath(); ctx.ellipse(540, 1100, front * 0.78, front * 0.48, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(200,110,60,0.6)'; ctx.beginPath(); ctx.ellipse(540, 1100, front * 0.6, front * 0.36, 0, 0, 6.283); ctx.fill();
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = 'rgba(255,200,90,0.95)'; ctx.lineWidth = 24; ctx.beginPath(); ctx.ellipse(540, 1100, front * 0.8, front * 0.5, 0, 0, 6.283); ctx.stroke(); glow(ctx, 540, 1100, front, '255,170,70', 0.55); ctx.restore();
  for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283, px = 540 + Math.cos(a) * front * 0.8, py = 1100 + Math.sin(a) * front * 0.5; sparksO(ctx, u, px, py, 10, 20 + i, 500); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.55);
  say(ctx, u, ['Then the steel tank', 'itself catches fire.'], 330, 0.1, { size: 88, out: 3.75 });
}

// ================================================================ 9. thermal cross-section: the burn races around the wall
function vCrossO(ctx, u) {
  ctx.fillStyle = '#141a48'; ctx.fillRect(0, 0, W, H); const cx = 540, cy = 1150, R = 400, k = easeInOut(prog(u, 0, 3.8));
  ctx.fillStyle = 'rgba(140,210,255,0.25)'; ctx.beginPath(); ctx.arc(cx, cy, R - 30, 0, 6.283); ctx.fill();
  ctx.strokeStyle = '#8a90b0'; ctx.lineWidth = 60; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.stroke();
  const a0 = -Math.PI / 2, span = k * Math.PI; ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const sgn of [-1, 1]) { ctx.strokeStyle = 'rgba(255,170,60,0.95)'; ctx.lineWidth = 70; ctx.beginPath(); ctx.arc(cx, cy, R, sgn < 0 ? a0 - span : a0, sgn < 0 ? a0 : a0 + span); ctx.stroke(); const fa = a0 + sgn * span; glow(ctx, cx + Math.cos(fa) * R, cy + Math.sin(fa) * R, 140, '255,240,180', 0.9); }
  glow(ctx, cx, cy - R, 200, '255,200,120', 0.6); ctx.restore();
  ctx.fillStyle = 'rgba(255,190,120,0.25)'; ctx.beginPath(); ctx.arc(cx, cy, (R - 30) * k, 0, 6.283); ctx.fill();
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.textAlign = 'center'; ctx.fillText('CROSS-SECTION · THERMAL', cx, cy + R + 110); ctx.fillText('BURNING STEEL → RUST', cx, cy + R + 150);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['The fire races around', 'the inside, turning the', 'tank into rust'], 330, 0.1, { size: 82, out: OUT('cross') });
}

// ================================================================ 10. orbital: the tank bursts
function vRuptureO(ctx, u) {
  const ut = tm(u, 1.0, 3.0, 0.4), d = Math.max(0, ut - 1), [sx, sy] = shakeOffset(u, 1.0, 2.6, 30);
  space(ctx, u); ctx.translate(sx, sy);
  globe(ctx, 540, 3200, 2000, { lon0: TANK[0], lat0: 20, t: u, ink: false });
  const tx = 540, ty = 1250; if (d < 0.2) tankO(ctx, tx, ty, 90, R2(u / 1.0));
  if (d > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; glow(ctx, tx, ty, 300 + d * 900, '255,200,120', 0.9 * Math.exp(-d * 0.6)); ctx.strokeStyle = `rgba(255,220,160,${0.8 * Math.exp(-d)})`; ctx.lineWidth = 30; ctx.beginPath(); ctx.arc(tx, ty, Math.max(1, d * 700), 0, 6.283); ctx.stroke(); ctx.restore();
    debrisAtCam(ctx, tx, ty, d, 11, 50, '#8a6a5a'); }
  if (u > 1 && u < 1.1) { ctx.fillStyle = 'rgba(255,248,232,0.85)'; ctx.fillRect(-60, -60, W + 120, H + 120); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (u < 1) { scrim(ctx, 640, 0.55); say(ctx, u, ['The walls weaken...'], 330, 0.1, { size: 88, out: 0.95 }); }
  stampB(ctx, u, 1.3, OUT('rupture'), ['THE TANK BURSTS', 'the blast alone ~ a dinosaur asteroid'], 470, '#ffd25a', 110);
}

// ================================================================ 11. globe: the fire spreads over the Pacific
function vGlobeO(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1200, R = 500, lon0 = TANK[0] + 10 - u * 4, v = gView(lon0, 10);
  globe(ctx, cx, cy, R, { lon0, lat0: 10, t: u, ink: false, atmo: '255,170,100' });
  const k = easeOut(prog(u, 0, 3.8)); fireDiscGlobe(ctx, v, cx, cy, R, TANK, 0.15 + 0.85 * k, '#ff9a4a', 0.75); fireDiscGlobe(ctx, v, cx, cy, R, TANK, 0.05 + 0.4 * k, '#ffe08a', 0.8);
  ringOnGlobe(ctx, v, cx, cy, R, TANK, 0.15 + 0.85 * k, 'rgba(255,240,200,0.9)', 8);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['If the whole tank burns:', '~36x the energy of the', 'dinosaur asteroid'], 330, 0.1, { size: 80, out: OUT('globe') });
}

// ================================================================ 12. beach POV: the sky turns to fire
function vBeachO(ctx, u) {
  const k = easeIn2(prog(u, 0, 3.8)), [sx, sy] = shakeOffset(u, 0.2, 3.8, 14);
  bgSky(ctx, [mixHex('#4a8ae0', '#ff8a4a', k), mixHex('#9ac8f0', '#ffc860', k), mixHex('#e8f4ff', '#fff2c0', k)]); ctx.translate(sx, sy);
  const wy = lerp(1250, 200, k); for (let i = 0; i < 16; i++) puff(ctx, i * 75, wy + Math.sin(i * 2.1 + u * 2) * 40, 120 + 40 * Math.sin(i * 1.3), i % 2 ? '#ffb347' : '#ffd88a', 0.9);
  glow(ctx, 540, wy, 700, '255,200,120', 0.5 * k);
  sea(ctx, u, 1300, [mixHex('#2f7fd8', '#d87a4a', k), mixHex('#14508f', '#8a3a4a', k)]);
  ctx.fillStyle = '#f0d8a0'; ctx.beginPath(); ctx.moveTo(0, 1650); ctx.quadraticCurveTo(540, 1560, W, 1680); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
  palm(ctx, 140, 1700, 560, Math.sin(u * 3) * 0.1 + k * 0.3); palm(ctx, 960, 1720, 480, Math.sin(u * 3 + 1) * 0.1 + k * 0.3);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Enough heat to cook', 'the sky by thousands', 'of degrees'], 330, 0.1, { size: 84, out: OUT('beach') });
}

// ================================================================ 13. aftermath: the oxygen is now rust
function vRustO(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1200, R = 480, lon0 = TANK[0] - 20 + u * 5;
  globe(ctx, cx, cy, R, { lon0, lat0: 10, t: u, ink: false, atmo: '230,150,90' });
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); ctx.fillStyle = 'rgba(200,110,60,0.45)'; ctx.fillRect(cx - R, cy - R, 2 * R, 2 * R); const r = rng(8);
  for (let i = 0; i < 40; i++) puff(ctx, cx + (r() - 0.5) * 2 * R, cy + (r() - 0.5) * 2 * R, 60 + r() * 80, '#c8784a', 0.35); ctx.restore();
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['~70% of the oxygen ends', 'up locked in rust. The', 'rest: thin as Everest air'], 330, 0.1, { size: 78, out: OUT('rust') });
}

// ================================================================ 14. final image
function vFinalO(ctx, u) {
  space(ctx, u); zoomB(ctx, 1.08 - u * 0.03, 540, 1150);
  globe(ctx, 540, 1250, 430, { lon0: TANK[0] + u * 3, lat0: 15, t: u, ink: false, atmo: '255,150,90' });
  ctx.save(); ctx.beginPath(); ctx.arc(540, 1250, 430, 0, 6.283); ctx.clip(); ctx.fillStyle = 'rgba(210,120,70,0.4)'; ctx.fillRect(0, 0, W, H); ctx.restore();
  glow(ctx, 540, 1250, 620, '255,160,90', 0.35);
  // a tiny spent match drifting in front
  ctx.save(); ctx.translate(lerp(140, 220, u / 5), 1480); ctx.rotate(-0.3 + u * 0.05); ctx.fillStyle = '#e8c890'; roundRect(ctx, -8, 0, 16, 200, 6); ctx.fill(); ctx.fillStyle = '#3a3040'; ctx.beginPath(); ctx.ellipse(0, -4, 14, 22, 0, 0, 6.283); ctx.fill(); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 720, 0.6);
  say(ctx, u, ['All the oxygen on Earth,', 'and it only took', 'one match'], 330, 0.5, { size: 84, out: OUT('final') });
  ctx.font = `700 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'center'; ctx.fillText('Hypothetical: a tank strong enough to hold it', 540, 1790);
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
