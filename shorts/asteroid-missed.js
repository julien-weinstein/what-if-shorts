// What if the dinosaur-killing asteroid had missed Earth?   (history counterfactual)
//
// STRUCTURE (owner rules): "What if" title -> ONE real beat (~3 s: the asteroid heading in) -> the fork happens ON SCREEN
// (impact freezes, tape rewinds, replay with Earth a few minutes further along its orbit -> the rock flies through empty space),
// badge flips at the miss, red frame from there. Running device: geologic clock pill "66 MYA" -> "TODAY".
//
// FACTS:
//  - Chicxulub impactor: ~10 km wide, ~66 million years ago (Alvarez et al. 1980; Renne et al. 2013 dating 66.04 Ma).
//  - ~75% of species went extinct at the K-Pg boundary, including all non-avian dinosaurs, pterosaurs, mosasaurs, plesiosaurs.
//  - Earth's orbital speed ~29.8 km/s; diameter ~12,742 km -> Earth moves its own width every ~7.1 minutes.
//    (Whether a given timing shift turns a hit into a miss depends on geometry; "a few minutes" is the right order.)
//  - Late-Cretaceous mammals were mostly small (most under ~5-10 kg); mammals grew large only after the extinction (hedged "likely").
//  - Whales evolved from land mammals ~50 Mya; with dinosaurs and sea reptiles still around they "might never" appear (hedged).
//  - Quetzalcoatlus wingspan ~10-11 m. Argentinosaurus-class titanosaurs ~70 t (estimates 50-95 t); African elephant ~6-7 t.
//  - Antarctica's ice sheet formed ~34 Mya from plate motion + falling CO2: would likely happen anyway (hedged "still").
//  - Birds are dinosaurs: ~11,000 living species.
//  - "Dinosauroid": Dale Russell & Ron Séguin (1982), a thought experiment based on Troodon. Labelled pure speculation on screen.
//  - Deccan Traps volcanism was also under way; whether it alone could have caused a mass extinction is debated -> hedged wording.
// The Cretaceous planet in the orbital shots is a stylised globe (continents were in different places 66 Mya).

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['real', 3.0, [[0.2, 'rumble:2.7'], [2.55, 'impact']]],
  ['rewind', 5.0, [[0.5, 'drawback:1.2'], [2.2, 'roar:1.6'], [3.0, 'boom'], [3.1, 'swell:1.8']]],
  ['flyby', 4.0, [[0.3, 'air'], [0.6, 'swell:3.2']]],
  ['spared', 3.5, [[0.2, 'rumble:3.2'], [0.5, 'impact']]],
  ['burrow', 4.0, [[1.4, 'boom'], [2.6, 'boom']]],
  ['hunt', 3.5, [[0.1, 'rumble:3.2'], [1.2, 'air']]],
  ['ocean', 4.0, [[0.3, 'swell:3.6'], [2.0, 'impact']]],
  ['skies', 4.0, [[0.2, 'air'], [0.4, 'swell:3.4']]],
  ['ice', 4.0, [[0.2, 'swell:3.6']]],
  ['giants', 4.0, [[0.9, 'boom'], [2.1, 'boom'], [3.3, 'boom'], [0.5, 'impact']]],
  ['dinoid', 4.0, [[0.2, 'swell:3.6']]],
  ['humans', 4.0, [[0.2, 'swell:3.6']]],
  ['today', 4.0, [[0.4, 'rumble:3.2']]],
  ['final', 4.5, [[0.6, 'roar:2.6'], [0.6, 'impact'], [1.0, 'swell:3.2']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if the dinosaur asteroid missed?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 84, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleA, real: vRealA, rewind: vRewindA, flyby: vFlybyA, spared: vSparedA, burrow: vBurrowA, hunt: vHuntA, ocean: vOceanA, skies: vSkiesA,
              ice: vIceA, giants: vGiantsA, dinoid: vDinoidA, humans: vHumansA, today: vTodayA, final: vFinalA, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const MISS_AT = 3.0;
const MYA = { real: [66, 66], rewind: [66, 66], flyby: [66, 66], spared: [66, 65], burrow: [65, 60], hunt: [60, 50], ocean: [50, 40], skies: [40, 35], ice: [34, 3],
  giants: [3, 1], dinoid: [1, 0.1], humans: [0, 0], today: [0, 0], final: [0, 0] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  hudA(ctx, t);
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.12, vignette: 0.34 });
}
function hudA(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const my = MYA[n]; if (!my) return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], a = (n === 'rewind' ? 1 : R2(prog(u, 0, 0.3))) * R2(1 - prog(u, dur - 0.1, dur + 0.1));
  const real = n === 'real' || (n === 'rewind' && u < MISS_AT), wif = !real;
  ctx.save();
  if (wif) { ctx.globalAlpha = R2(prog(t - START.rewind - MISS_AT, 0, 0.4)); ctx.strokeStyle = 'rgba(230,57,70,0.85)'; ctx.lineWidth = 16; ctx.strokeRect(8, 8, W - 16, H - 16); }
  ctx.globalAlpha = a;
  const v = lerp(my[0], my[1], easeInOut(prog(u, 0.2, dur - 0.4))), lab = v <= 0 ? 'TODAY' : v < 1 ? `${v.toFixed(1)} MYA` : `${Math.round(v)} MYA`;
  ctx.font = `900 40px ${FONT}`; const pw = ctx.measureText(lab).width + 50; ctx.fillStyle = 'rgba(20,16,50,0.82)'; roundRect(ctx, 50, 48, pw, 60, 30); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.textAlign = 'left'; ctx.fillText(lab, 75, 92);
  const txt = real ? '✓ REAL HISTORY' : '⚠ WHAT IF', col = real ? '#2a9d5a' : '#e63946'; ctx.font = `900 36px ${FONT}`; const w = ctx.measureText(txt).width + 44, x = W - 60 - w;
  ctx.fillStyle = col; roundRect(ctx, x, 48, w, 60, 30); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.fillText(txt, x + 22, 91);
  ctx.restore();
}

// ---------------------------------------------------------------- props
function starsA(ctx, n, seed, a = 0.7, yMax = H) { const r = rng(seed); ctx.fillStyle = `rgba(255,255,255,${a})`; for (let i = 0; i < n; i++) ctx.fillRect(r() * W, r() * yMax, 2 + r() * 2, 2 + r() * 2); }
function cretEarth(ctx, cx, cy, R, rot) {   // stylised Cretaceous planet (no modern coastlines)
  glow(ctx, cx, cy, R * 1.25, '120,190,255', 0.35);
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip();
  const g = ctx.createRadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R); g.addColorStop(0, '#4ab0f0'); g.addColorStop(1, '#1a5aa8'); ctx.fillStyle = g; ctx.fillRect(cx - R, cy - R, 2 * R, 2 * R);
  const blobs = [[0.3, 0.5, 0.5, '#5aa85a'], [1.4, -0.2, 0.6, '#8aa850'], [2.6, 0.3, 0.45, '#5aa060'], [3.6, -0.5, 0.55, '#a8a060'], [4.7, 0.1, 0.5, '#5aa85a'], [5.6, 0.6, 0.35, '#7aa858']];
  for (const [L, B, s, c] of blobs) { const a = L + rot, cz = Math.cos(a) * Math.cos(B); if (cz < -0.1) continue; const x = cx + R * Math.cos(B) * Math.sin(a), y = cy - R * Math.sin(B);
    ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x, y, R * s * 0.5 * Math.max(0.1, cz), R * s * 0.32, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.ellipse(x + R * 0.08 * cz, y + R * 0.12, R * s * 0.3 * Math.max(0.1, cz), R * s * 0.22, 0.4, 0, 6.283); ctx.fill(); }
  const r = rng(9); ctx.fillStyle = 'rgba(255,255,255,0.55)'; for (let i = 0; i < 14; i++) { const a = r() * 6.283 + rot * 1.2, B = (r() - 0.5) * 2.4, cz = Math.cos(a) * Math.cos(B); if (cz < 0) continue; ctx.beginPath(); ctx.ellipse(cx + R * Math.cos(B) * Math.sin(a), cy - R * Math.sin(B), R * 0.14 * cz, R * 0.03, 0.2, 0, 6.283); ctx.fill(); }
  const s = ctx.createLinearGradient(cx - R, cy - R * 0.4, cx + R, cy + R * 0.4); s.addColorStop(0, 'rgba(5,8,30,0.85)'); s.addColorStop(0.45, 'rgba(5,8,30,0.1)'); s.addColorStop(1, 'rgba(255,255,255,0.05)'); ctx.fillStyle = s; ctx.fillRect(cx - R, cy - R, 2 * R, 2 * R);
  ctx.restore(); ctx.strokeStyle = 'rgba(140,210,255,0.6)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.stroke();
}
function rock(ctx, x, y, r, trail = 0, ang = 0) {   // asteroid with an optional hot trail pointing back along `ang`
  if (trail > 0) { const tx = x - Math.cos(ang) * trail, ty = y - Math.sin(ang) * trail, g = ctx.createLinearGradient(x, y, tx, ty); g.addColorStop(0, 'rgba(255,210,140,0.9)'); g.addColorStop(1, 'rgba(255,160,90,0)');
    ctx.strokeStyle = g; ctx.lineWidth = r * 1.6; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(tx, ty); ctx.stroke(); }
  ctx.fillStyle = '#6a5a52'; ctx.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283, rr = r * (0.8 + 0.2 * Math.sin(i * 2.7)); ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } ctx.fill();
  ctx.fillStyle = '#8a7a6a'; ctx.beginPath(); ctx.arc(x - r * 0.3, y - r * 0.3, r * 0.35, 0, 6.283); ctx.fill();
}
function mosa(ctx, x, y, s, u) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const w = Math.sin(u * 4);
  ctx.fillStyle = '#3a6a8a'; ctx.beginPath(); ctx.moveTo(230, 0); ctx.quadraticCurveTo(150, -42, 0, -36); ctx.quadraticCurveTo(-160, -30, -300, -6 + w * 16); ctx.lineTo(-380, -60 + w * 24); ctx.lineTo(-350, 2 + w * 16); ctx.lineTo(-390, 50 + w * 24); ctx.lineTo(-300, 12 + w * 16); ctx.quadraticCurveTo(-150, 36, 0, 34); ctx.quadraticCurveTo(150, 30, 230, 0); ctx.fill();
  ctx.fillStyle = '#9ac0d0'; ctx.beginPath(); ctx.ellipse(20, 18, 170, 12, 0, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#2a5a7a'; for (const [fx, fr] of [[70, 0.6], [-150, 0.5]]) { ctx.save(); ctx.translate(fx, 28); ctx.rotate(fr + Math.sin(u * 4 + fx) * 0.2); ctx.beginPath(); ctx.ellipse(-30, 0, 44, 12, 0, 0, 6.283); ctx.fill(); ctx.restore(); }
  ctx.strokeStyle = '#1a3a4a'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(228, 4); ctx.lineTo(120, 10); ctx.stroke(); ctx.fillStyle = '#fff4e0'; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.moveTo(130 + i * 16, 8); ctx.lineTo(136 + i * 16, 18); ctx.lineTo(142 + i * 16, 8); ctx.fill(); }
  ctx.fillStyle = '#1a2a3a'; ctx.beginPath(); ctx.arc(160, -14, 6, 0, 6.283); ctx.fill(); ctx.restore(); }
function ptero(ctx, x, y, s, u, col = '#c86a4a') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const f = Math.sin(u * 3);   // side view, flapping
  for (const [k, c] of [[0.8, mixHex(col, '#4a2a3a', 0.4)], [1, mixHex(col, '#ffd8a8', 0.3)]]) { const ty = -220 * f * k; ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(10, -4); ctx.quadraticCurveTo(-10, ty * 0.6, -40 * k, ty); ctx.quadraticCurveTo(-90, ty * 0.5, -120, 6); ctx.lineTo(-30, 10); ctx.fill(); }
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(-30, 6, 60, 16, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(24, -6); ctx.lineTo(170, 10); ctx.lineTo(24, 10); ctx.fill();
  ctx.beginPath(); ctx.moveTo(30, -6); ctx.lineTo(-40, -50); ctx.lineTo(44, 2); ctx.fill(); ctx.fillStyle = '#2a1a2a'; ctx.beginPath(); ctx.arc(44, 0, 4, 0, 6.283); ctx.fill(); ctx.restore(); }
function mammal(ctx, x, y, s, col = '#5a4030') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col;
  ctx.beginPath(); ctx.ellipse(0, 0, 60, 32, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.ellipse(56, -16, 30, 24, -0.2, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(78, -14); ctx.lineTo(104, -6); ctx.lineTo(80, 0); ctx.fill();
  ctx.beginPath(); ctx.ellipse(46, -40, 10, 16, -0.3, 0, 6.283); ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-56, 6); ctx.quadraticCurveTo(-110, 20, -120, -20); ctx.stroke();
  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(66, -22, 4, 0, 6.283); ctx.fill(); ctx.restore(); }
function dinoid(ctx, x, y, s, u, col = '#5aa86a') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const dk = mixHex(col, '#1e3a2a', 0.35), sw = Math.sin(u * 2) * 0.05;
  ctx.fillStyle = dk; ctx.fillRect(-34, -160, 24, 160); ctx.fillRect(10, -160, 24, 160); ctx.fillStyle = col; roundRect(ctx, -50, -330, 100, 190, 46); ctx.fill();
  ctx.save(); ctx.translate(-48, -300); ctx.rotate(0.15 + sw); ctx.fillRect(-14, 0, 22, 130); ctx.restore(); ctx.save(); ctx.translate(48, -300); ctx.rotate(-0.15 - sw); ctx.fillRect(-8, 0, 22, 130); ctx.restore();
  ctx.beginPath(); ctx.ellipse(6, -400, 60, 70, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.ellipse(40, -386, 40, 26, 0.2, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.ellipse(30, -414, 14, 16, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = '#1a1a2a'; ctx.fillRect(28, -426, 5, 24); ctx.restore(); }
function fern(ctx, x, base, h, sway, col = '#2a6a3a') { ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 5; for (let i = -3; i <= 3; i++) { const a = -Math.PI / 2 + i * 0.32 + sway * 0.1;
  const tx = x + Math.cos(a) * h, ty = base + Math.sin(a) * h * (1 - Math.abs(i) * 0.08); ctx.beginPath(); ctx.moveTo(x, base); ctx.quadraticCurveTo(x + Math.cos(a) * h * 0.5, base + Math.sin(a) * h * 0.7, tx, ty); ctx.stroke();
  for (let k = 0.3; k < 1; k += 0.14) { const px = lerp(x, tx, k), py = lerp(base, ty, k) - (1 - k) * 10; ctx.beginPath(); ctx.ellipse(px, py, 16 * (1.1 - k), 5, a + 1.2, 0, 6.283); ctx.fill(); } } }
function cretLand(ctx, u, sky, ground, seed = 3, horizon = 1250) { bgSky(ctx, sky); mountainsS(ctx, horizon - 20, seed, mixHex(sky[1], ground, 0.5), 160); ctx.fillStyle = ground; ctx.fillRect(0, horizon, W, H); }

// ================================================================ 1. title
function vTitleA(ctx, u) {
  cretLand(ctx, u, ['#4a3a8a', '#c86aa0', '#ffb86a'], '#4a6a3a', 4); zoomB(ctx, 1 + u * 0.04, 540, 1400);
  rock(ctx, 820 - u * 60, 520 + u * 40, 34, 260, Math.atan2(40, -60)); trex(ctx, 380, 1500, 1.3, u, '#3a7a5a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1740, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 640, 0.65);
  say(ctx, u, ['What if the dinosaur', 'asteroid MISSED?'], 300, 0.1, { size: 92, out: OUT('title'), mark: { line: 1, from: 9, to: 16, color: '#ffd25a' } });
}

// ================================================================ 2. REAL: the rock comes in (the only real-history beat)
function realFrame(ctx, u) {   // shared with the freeze at the start of the rewind
  space(ctx, u); zoomB(ctx, 1 + u * 0.05, 540, 1250); cretEarth(ctx, 540, 1250, 470, 0.2);
  const k = easeIn2(prog(u, 0.2, 2.6)), x = lerp(1150, 430, k), y = lerp(250, 1060, k); if (u < 2.6) rock(ctx, x, y, lerp(14, 30, k), 60 + k * 260, Math.atan2(810, -720));
  const f = prog(u, 2.55, 3.0); if (f > 0) { glow(ctx, 430, 1060, 60 + 380 * easeOut(f), '255,240,200', 0.95); glow(ctx, 430, 1060, 30 + 160 * f, '255,255,255', 1); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}
function vRealA(ctx, u) {
  realFrame(ctx, u);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['66 million years ago:', 'a 10 km rock hits.', '~75% of species die'], 330, 0.1, { size: 84, out: OUT('real') });
}

// ================================================================ 3. THE FORK: freeze, rewind the tape, replay a few minutes late -> MISS
function vRewindA(ctx, u) {
  const R = 220, cy = 1250, gx = 700;
  if (u < 0.5) {   // freeze on the impact flash
    realFrame(ctx, 3.0); ctx.fillStyle = 'rgba(40,50,90,0.35)'; ctx.fillRect(0, 0, W, H);
  } else {
    space(ctx, u); starsA(ctx, 60, 4, 0.5);
    const rw = easeInOut(prog(u, 0.5, 1.6)), play = prog(u, 1.6, 3.6);
    // orbit path
    ctx.strokeStyle = 'rgba(140,200,255,0.35)'; ctx.lineWidth = 4; ctx.setLineDash([20, 20]); ctx.beginPath(); ctx.moveTo(-100, cy + 60); ctx.quadraticCurveTo(540, cy - 60, W + 100, cy + 60); ctx.stroke(); ctx.setLineDash([]);
    let ex; if (u < 1.6) ex = lerp(gx, 980, rw); else ex = lerp(980, 120, play);
    const ey = cy - 60 * (1 - Math.pow((ex - 540) / 640, 2)) + 60 * 0 ;
    if (u > 1.6) { const ga = R2(prog(u, 1.8, 2.3)); ctx.globalAlpha = ga; ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 4; ctx.setLineDash([14, 14]); ctx.beginPath(); ctx.arc(gx, cy - 60 * (1 - Math.pow((gx - 540) / 640, 2)), R, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
      ctx.font = `800 30px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.textAlign = 'center'; ctx.fillText('where Earth was', gx, cy + R + 10); ctx.globalAlpha = 1; }
    cretEarth(ctx, ex, ey, R, 0.2 + (ex - gx) * 0.002);
    // the rock: rewinds up its path, then replays late
    const gy = cy - 60 * (1 - Math.pow((gx - 540) / 640, 2)), ang = Math.atan2(gy - 260, gx - 1080);
    let k; if (u < 1.6) k = 1 - rw; else k = prog(u, 2.2, 3.0) * 1.0 + Math.max(0, u - 3.0) * 1.1;
    if (k > 0) { const x = lerp(1080, gx, k), y = lerp(260, gy, k); rock(ctx, x, y, 22, u < 1.6 ? 40 : 220, ang); }
    if (u < 1.6) { const f = 1 - rw; if (f > 0.05) glow(ctx, gx - 60, gy + 40, 40 + 200 * f * f, '255,240,200', 0.9 * f); }
    if (u >= 0.5 && u < 1.6) {   // VHS rewind look
      ctx.fillStyle = 'rgba(40,50,90,0.3)'; ctx.fillRect(0, 0, W, H); const r = rng(Math.floor(u * 10)); ctx.fillStyle = 'rgba(255,255,255,0.18)'; for (let i = 0; i < 5; i++) ctx.fillRect(0, r() * H, W, 3 + r() * 6);
    }
  }
  if (u < 1.6) { ctx.font = `900 64px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fillText('◀◀ REWIND', 70, 1720); }
  else if (u < MISS_AT + 0.6) { ctx.font = `900 54px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fillText('▶ REPLAY: ~7 MIN LATER', 70, 1720); }
  const fl = R2(1 - prog(u, 0.5, 0.75)) * (u >= 0.5 ? 1 : 0); if (fl > 0) { ctx.fillStyle = `rgba(255,255,255,${0.35 * fl})`; ctx.fillRect(0, 0, W, H); }
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Earth moves its own', 'width every ~7 minutes'], 330, 0.1, { size: 86, out: 2.6 });
  say(ctx, u, ['A few minutes late,', 'and it MISSES'], 330, 2.75, { size: 96, out: OUT('rewind'), mark: { line: 1, from: 7, to: 13, color: '#ffd25a' } });
}

// ================================================================ 4. a bright star slides past; nobody notices
function vFlybyA(ctx, u) {
  cretLand(ctx, u, ['#2a2a6a', '#8a5aa8', '#ff9a6a'], '#3a5a3a', 7, 1300); starsA(ctx, 50, 11, 0.5, 900);
  const k = prog(u, 0.2, 3.8), sx = lerp(1000, 80, k), sy = lerp(560, 760, k); glow(ctx, sx, sy, 50, '255,230,190', 0.8); ctx.strokeStyle = 'rgba(255,230,190,0.5)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 160, sy - 34); ctx.stroke();
  zoomB(ctx, 1.02 + u * 0.03, 540, 1500);
  for (let i = 0; i < 4; i++) cerat(ctx, 560 + i * 150, 1520 + (i % 2) * 40, 0.7, u * 0.5 + i, '#b88a4a');
  trex(ctx, 260, 1640, 1.5, 0, '#3a6a4a'); for (let i = 0; i < 5; i++) fern(ctx, 80 + i * 240, 1900, 200, Math.sin(u + i), '#1e4a2a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Dinosaurs see a bright', 'star slide by.', 'That’s all'], 330, 0.1, { size: 86, out: OUT('flyby') });
}

// ================================================================ 5. drone shot over the herds that never die
function vSparedA(ctx, u) {
  bgSky(ctx, ['#6ab0e8', '#b8e0f0', '#e8f4e0']); ctx.fillStyle = '#7ab060'; ctx.fillRect(0, 800, W, H);
  zoomB(ctx, 1.25 - u * 0.06, 540, 1300); const px = -u * 60;
  ctx.fillStyle = '#4a9ad0'; ctx.beginPath(); ctx.moveTo(-100, 1250); ctx.quadraticCurveTo(400 + px, 1100, W + 200, 1350); ctx.lineTo(W + 200, 1420); ctx.quadraticCurveTo(400 + px, 1180, -100, 1320); ctx.fill();
  for (let i = 0; i < 4; i++) sauropod(ctx, 160 + i * 260 + px + Math.sin(i) * 40, 1100 + (i % 2) * 40, 0.45, u + i, '#8a7ab0');
  for (let i = 0; i < 7; i++) cerat(ctx, 80 + i * 150 + px * 1.3, 1560 + (i % 3) * 70, 0.55, u * 2 + i, '#c89a4a');
  for (let i = 0; i < 6; i++) fern(ctx, 60 + i * 200 + px * 1.8, 1950, 160, Math.sin(u * 2 + i), '#2a6a3a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.5, OUT('spared'), ['~75% OF SPECIES', 'that should have died, live'], 470, '#ffd25a', 96);
}

// ================================================================ 6. POV from a mammal burrow: giant feet outside
function vBurrowA(ctx, u) {
  const [sx, sy] = shakeOffset(u, 1.4, 0.5, 14), [sx2, sy2] = shakeOffset(u, 2.6, 0.5, 14); ctx.translate(sx + sx2, sy + sy2);
  cretLand(ctx, u, ['#6ab0e8', '#b8e0f0', '#e8f0d0'], '#8aa860', 5, 1300);
  const step = (t0) => R2(prog(u, t0 - 0.4, t0)); ctx.save(); ctx.translate(lerp(900, 360, prog(u, 0, 4)), 0); trex(ctx, 0, 1300 + 120 * 0, 3.2, u * 0.8, '#3a7a5a'); ctx.restore();
  if (u > 1.4) dustBlast(ctx, 620, 1300, u - 1.4, 3, { n: 10, spread: 200, up: 120, col: '#b8a880', life: 1.6 });
  ctx.strokeStyle = '#3a2a1e'; ctx.lineWidth = 2400; ctx.beginPath(); ctx.ellipse(540, 1250, 400 + 1200, 300 + 1200, 0, 0, 6.283); ctx.stroke();
  ctx.strokeStyle = '#5a4030'; ctx.lineWidth = 40; ctx.beginPath(); ctx.ellipse(540, 1250, 420, 320, 0, 0, 6.283); ctx.stroke();
  ctx.fillStyle = '#3a2a1e'; ctx.fillRect(0, 1560, W, H);
  mammal(ctx, 820, 1640, 1.6, '#2a1e16');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.6);
  say(ctx, u, ['Mammals likely stay', 'small, and stay hidden'], 330, 0.1, { size: 88, out: OUT('burrow') });
}

// ================================================================ 7. chase cam: predators keep evolving
function vHuntA(ctx, u) {
  cretLand(ctx, u, ['#e8a05a', '#f0c88a', '#f8e8c0'], '#c8a860', 8, 1200);
  const cam = u * 900; for (let i = 0; i < 10; i++) { const x = ((i * 240 - cam * 0.4) % (W + 300) + W + 300) % (W + 300) - 150; fern(ctx, x, 1300, 120, 0, '#7a8a40'); }
  cerat(ctx, 860 + Math.sin(u * 3) * 20, 1560, 0.6, u * 4, '#a8b860');
  for (let i = 0; i < 3; i++) raptor(ctx, 220 + i * 170 + Math.sin(u * 3 + i) * 30 + u * 40, 1560 + (i % 2) * 60, 2.4, u * 2 + i, '#c8783a');
  ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 3; const r = rng(Math.floor(u * 6) + 2); for (let i = 0; i < 12; i++) { const y = 1300 + r() * 500, x = r() * W; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 160, y); ctx.stroke(); }
  for (let i = 0; i < 6; i++) { const x = ((i * 300 - cam) % (W + 600) + W + 600) % (W + 600) - 300; fern(ctx, x, 1960, 280, 0, '#4a5a2a'); }
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Predators get 66 million', 'more years to evolve'], 330, 0.1, { size: 82, out: OUT('hunt') });
}

// ================================================================ 8. underwater: sea reptiles keep the oceans
function vOceanA(ctx, u) {
  bgSky(ctx, ['#4ac0e8', '#1a7ab8', '#0a3a6a']); ctx.fillStyle = 'rgba(220,245,255,0.06)'; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.moveTo(100 + i * 190, 0); ctx.lineTo(160 + i * 190, 0); ctx.lineTo(60 + i * 220, H); ctx.lineTo(-20 + i * 220, H); ctx.fill(); }
  const k = prog(u, 0, 4), fx = lerp(700, 1100, easeIn2(prog(u, 1.2, 3.4)));
  const r = rng(6); ctx.fillStyle = '#d8e8f0'; for (let i = 0; i < 40; i++) { const x = fx + (r() - 0.5) * 300, y = 1100 + (r() - 0.5) * 260 + Math.sin(u * 3 + i) * 10; ctx.beginPath(); ctx.ellipse(x, y, 16, 6, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(x - 14, y); ctx.lineTo(x - 26, y - 7); ctx.lineTo(x - 26, y + 7); ctx.fill(); }
  mosa(ctx, lerp(-250, 760, easeInOut(prog(u, 0.2, 3.2))), 1160, 1.6, u);
  for (let i = 0; i < 20; i++) { const bx = (i * 97) % W, by = H - ((u * 120 + i * 140) % H); ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(bx, by, 4 + (i % 3) * 3, 0, 6.283); ctx.stroke(); }
  scrim(ctx, 600, 0.5);
  say(ctx, u, ['Giant sea reptiles keep', 'the oceans. Whales', 'might never evolve'], 330, 0.1, { size: 82, out: OUT('ocean') });
}

// ================================================================ 9. pterosaurs share the sky with birds
function vSkiesA(ctx, u) {
  bgSky(ctx, ['#3a8ae0', '#8ac0f0', '#f0f8ff']); for (let i = 0; i < 4; i++) { const x = ((i * 330 + u * 80) % (W + 400)) - 200; ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.beginPath(); ctx.ellipse(x, 900 + i * 260, 230, 60, 0, 0, 6.283); ctx.fill(); }
  zoomB(ctx, 1 + u * 0.04, 540, 1100);
  ptero(ctx, lerp(200, 620, prog(u, 0, 4)), 1150 + Math.sin(u * 1.5) * 40, 2.2, u, '#c86a4a');
  for (let i = 0; i < 3; i++) ptero(ctx, 150 + i * 300 + u * 50, 1600 + i * 60, 0.6, u * 1.3 + i, '#a85a6a');
  for (let i = 0; i < 9; i++) { const x = (i * 120 + u * 140) % W, y = 760 + (i % 3) * 40; ctx.strokeStyle = '#2a2a3a'; ctx.lineWidth = 4; const f = Math.sin(u * 8 + i) * 8; ctx.beginPath(); ctx.moveTo(x - 16, y - f); ctx.quadraticCurveTo(x - 6, y - 8, x, y); ctx.quadraticCurveTo(x + 6, y - 8, x + 16, y - f); ctx.stroke(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.8, OUT('skies'), ['~10 M WINGS', 'giraffe-tall flying reptiles'], 1640, '#ffd25a', 96);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Pterosaurs still own', 'the skies, next to', 'the birds'], 330, 0.1, { size: 86, out: OUT('skies') });
}

// ================================================================ 10. ice ages still come
function vIceA(ctx, u) {
  cretLand(ctx, u, ['#8a9ab8', '#c8d0e0', '#eef2f8'], '#eef2f8', 12, 1250); zoomB(ctx, 1.02 + u * 0.03, 540, 1500);
  trex(ctx, lerp(200, 520, prog(u, 0, 4)), 1620, 1.6, u, '#b8a898');
  for (let i = 0; i < 4; i++) raptor(ctx, 720 + i * 90 - u * 30, 1700 + (i % 2) * 30, 1.6, u + i, '#e8d8c8');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const r = rng(3); ctx.fillStyle = 'rgba(255,255,255,0.85)'; for (let i = 0; i < 140; i++) { const x = (r() * W + u * 40 * (0.5 + r())) % W, y = (r() * H + u * 160 * (0.6 + r())) % H; ctx.beginPath(); ctx.arc(x, y, 2 + r() * 4, 0, 6.283); ctx.fill(); }
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Ice ages still come.', 'Feathered dinosaurs', 'could fluff up and adapt'], 330, 0.1, { size: 82, out: OUT('ice') });
}

// ================================================================ 11. worm's-eye: a 70-tonne giant walks over the camera
function vGiantsA(ctx, u) {
  let sx = 0, sy = 0; for (const t0 of [0.9, 2.1, 3.3]) { const [a, b] = shakeOffset(u, t0, 0.4, 18); sx += a; sy += b; } ctx.translate(sx, sy);
  bgSky(ctx, ['#4a8ae0', '#9ac8f0', '#f0f4ff']); ctx.fillStyle = '#8aa860'; ctx.fillRect(0, 1700, W, H);
  sauropod(ctx, lerp(1500, -200, prog(u, 0, 4)), 1780, 4.2, u * 0.7, '#8a7ab0');
  for (const t0 of [0.9, 2.1, 3.3]) if (u > t0) dustBlast(ctx, lerp(1500, -200, t0 / 4) - 200, 1760, u - t0, Math.floor(t0 * 10), { n: 10, spread: 260, up: 160, col: '#c8b890', life: 1.8 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.5, OUT('giants'), ['~70 TONNES', '10 elephants, walking'], 470, '#ffd25a', 110);
}

// ================================================================ 12. the "dinosauroid" (pure speculation)
function vDinoidA(ctx, u) {
  cretLand(ctx, u, ['#2a4a6a', '#5a8a8a', '#c8d8a8'], '#3a5a3a', 14, 1350); zoomB(ctx, 1.12 - u * 0.03, 540, 1500);
  for (let i = 0; i < 4; i++) { ctx.fillStyle = '#2a4a2a'; ctx.fillRect(80 + i * 290, 700, 40, 700); ctx.beginPath(); ctx.arc(100 + i * 290, 700, 140, 0, 6.283); ctx.fill(); }
  dinoid(ctx, 540, 1700, 1.6, u, '#5aa86a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `900 34px ${FONT}`; ctx.fillStyle = 'rgba(20,16,50,0.8)'; roundRect(ctx, 330, 1760, 420, 60, 30); ctx.fill(); ctx.fillStyle = '#ffd25a'; ctx.textAlign = 'center'; ctx.fillText('PURE SPECULATION', 540, 1802);
  scrim(ctx, 600, 0.6);
  say(ctx, u, ['One scientist imagined', 'brainy, upright', '“dinosauroids”'], 330, 0.1, { size: 86, out: OUT('dinoid') });
}

// ================================================================ 13. from orbit: a night side with no city lights
function vHumansA(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1250, R = 480, lon0 = -40 + u * 6, lat0 = 30; globe(ctx, cx, cy, R, { lon0, lat0, t: 0, ink: false, lights: false, clouds: 0.3 });
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R + 2, 0, 6.283); ctx.clip(); const g = ctx.createLinearGradient(cx - R, cy, cx + R, cy); g.addColorStop(0, 'rgba(4,6,24,0.92)'); g.addColorStop(0.6, 'rgba(4,6,24,0.8)'); g.addColorStop(0.85, 'rgba(4,6,24,0.1)'); g.addColorStop(1, 'rgba(4,6,24,0)'); ctx.fillStyle = g; ctx.fillRect(cx - R, cy - R, 2 * R, 2 * R); ctx.restore();
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['And humans? Most', 'likely never. Not one', 'city light at night'], 330, 0.1, { size: 86, out: OUT('humans') });
}

// ================================================================ 14. where you're sitting right now
function vTodayA(ctx, u) {
  cretLand(ctx, u, ['#5aa0e0', '#a8d8f0', '#e8f4d8'], '#6a9a4a', 16, 1300); zoomB(ctx, 1.06 - u * 0.02, 540, 1500);
  for (let i = 0; i < 5; i++) { ctx.fillStyle = '#4a7a3a'; ctx.fillRect(60 + i * 240, 900, 36, 420); ctx.beginPath(); ctx.arc(78 + i * 240, 900, 130, 0, 6.283); ctx.fill(); } for (let i = 0; i < 6; i++) fern(ctx, 40 + i * 200, 1330, 140, Math.sin(u + i), '#3a6a2a');
  const hx = 540, hb = 1640; ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 6; ctx.setLineDash([22, 16]); ctx.beginPath(); ctx.moveTo(hx - 260, hb); ctx.lineTo(hx - 260, hb - 300); ctx.lineTo(hx, hb - 480); ctx.lineTo(hx + 260, hb - 300); ctx.lineTo(hx + 260, hb); ctx.closePath(); ctx.stroke();
  ctx.strokeRect(hx - 170, hb - 240, 120, 110); ctx.strokeRect(hx + 50, hb - 240, 120, 110); ctx.strokeRect(hx - 50, hb - 170, 100, 170); ctx.setLineDash([]);
  cerat(ctx, lerp(1300, -300, prog(u, 0, 4)), 1720, 1.0, u * 2, '#c89a4a'); cerat(ctx, lerp(1600, 0, prog(u, 0, 4)), 1780, 0.9, u * 2 + 1, '#b88a4a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `900 34px ${FONT}`; ctx.fillStyle = 'rgba(20,16,50,0.8)'; roundRect(ctx, 370, 1060, 340, 60, 30); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('YOUR HOUSE', 540, 1102);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Where you’re sitting', 'right now: a herd', 'passing through'], 330, 0.1, { size: 86, out: OUT('today') });
}

// ================================================================ 15. final: push in on the king at sunset
function vFinalA(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.6, 1.2, 10); ctx.translate(sx, sy);
  cretLand(ctx, u, ['#3a2a7a', '#d86a8a', '#ffc86a'], '#3a3a4a', 18, 1300); glow(ctx, 540, 1250, 260, '255,220,150', 0.8);
  zoomB(ctx, 1 + easeInOut(prog(u, 0, 4.5)) * 0.35, 640, 1300);
  trex(ctx, 420, 1720, 2.4, u * 0.3, '#2a4a3a');
  for (let i = 0; i < 5; i++) fern(ctx, 60 + i * 240, 1960, 220, Math.sin(u + i), '#1e2e2a');
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Earth, 2026:', 'still the planet', 'of the dinosaurs'], 330, 0.3, { size: 96, out: OUT('final'), mark: { line: 2, from: 7, to: 16, color: '#ffd25a' } });
}

// ---------------------------------------------------------------- dinosaurs (from dinosaurs-back)
function trex(ctx, x, y, s, u, col = '#4a9a6a') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const st = Math.sin(u * 6) * 0.25, dk = mixHex(col, '#1e3a2a', 0.35);
  ctx.fillStyle = dk; ctx.save(); ctx.translate(-10, -90); ctx.rotate(-st); ctx.fillRect(-12, 0, 24, 90); ctx.restore(); ctx.fillStyle = col; ctx.save(); ctx.translate(20, -90); ctx.rotate(st); ctx.fillRect(-14, 0, 28, 92); ctx.restore();
  ctx.beginPath(); ctx.moveTo(-200, -120); ctx.quadraticCurveTo(-90, -170, 40, -175); ctx.quadraticCurveTo(110, -170, 120, -130); ctx.quadraticCurveTo(70, -80, -20, -85); ctx.quadraticCurveTo(-120, -95, -200, -120); ctx.fill();
  ctx.beginPath(); ctx.moveTo(90, -180); ctx.lineTo(190, -175); ctx.quadraticCurveTo(210, -150, 190, -130); ctx.lineTo(120, -128); ctx.quadraticCurveTo(95, -150, 90, -180); ctx.fill();
  ctx.fillStyle = '#fff4e0'; ctx.fillRect(140, -138, 46, 6); ctx.fillStyle = '#2a2a3a'; ctx.beginPath(); ctx.arc(165, -162, 5, 0, 6.283); ctx.fill();
  ctx.strokeStyle = dk; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(95, -120); ctx.lineTo(110, -100); ctx.stroke(); ctx.restore(); }
function spino(ctx, x, y, s, u, col = '#3a8aa0') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = mixHex(col, '#ff9a5a', 0.4); ctx.beginPath(); ctx.moveTo(-120, -110); ctx.quadraticCurveTo(-30, -300 + Math.sin(u) * 4, 60, -120); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-260, -100); ctx.quadraticCurveTo(-100, -150, 60, -140); ctx.quadraticCurveTo(110, -130, 110, -105); ctx.quadraticCurveTo(0, -80, -260, -100); ctx.fill();
  ctx.beginPath(); ctx.moveTo(90, -140); ctx.lineTo(230, -132); ctx.lineTo(230, -120); ctx.lineTo(100, -112); ctx.fill(); ctx.fillStyle = '#2a2a3a'; ctx.beginPath(); ctx.arc(130, -132, 4, 0, 6.283); ctx.fill(); ctx.restore(); }
function sauropod(ctx, x, y, s, u, col = '#8a7ab0') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const st = Math.sin(u * 3) * 0.15, dk = mixHex(col, '#3a2a4a', 0.35);
  for (const [lx, ph] of [[-80, 0], [60, 1]]) { ctx.save(); ctx.translate(lx, -110); ctx.rotate(Math.sin(u * 3 + ph * 3) * 0.12); ctx.fillStyle = dk; ctx.fillRect(-20, 0, 40, 110); ctx.restore(); }
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -150, 140, 70, 0, 0, 6.283); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-120, -160); ctx.quadraticCurveTo(-260, -150, -360, -100); ctx.lineTo(-350, -90); ctx.quadraticCurveTo(-250, -130, -110, -125); ctx.fill();
  ctx.beginPath(); ctx.moveTo(100, -190); ctx.quadraticCurveTo(170, -320, 210, -420 + st * 20); ctx.lineTo(240, -410 + st * 20); ctx.quadraticCurveTo(200, -300, 140, -160); ctx.fill(); ctx.beginPath(); ctx.ellipse(232, -420 + st * 20, 30, 16, 0.2, 0, 6.283); ctx.fill(); ctx.restore(); }
function raptor(ctx, x, y, s, u, col = '#c8783a') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const st = Math.sin(u * 14) * 0.5;
  ctx.strokeStyle = '#8a5a2a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, -30); ctx.lineTo(-8 + st * 10, 0); ctx.moveTo(4, -30); ctx.lineTo(10 - st * 10, 0); ctx.stroke();
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -42, 30, 16, -0.1, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(-26, -44); ctx.lineTo(-80, -52); ctx.lineTo(-26, -36); ctx.fill();
  ctx.fillStyle = mixHex(col, '#fff4e0', 0.4); for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(-40 - i * 8, -50); ctx.lineTo(-48 - i * 8, -62); ctx.lineTo(-36 - i * 8, -50); ctx.fill(); }
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(20, -50); ctx.quadraticCurveTo(34, -70, 46, -68); ctx.lineTo(56, -62); ctx.lineTo(40, -58); ctx.quadraticCurveTo(30, -50, 26, -40); ctx.fill(); ctx.fillStyle = '#2a2a3a'; ctx.beginPath(); ctx.arc(42, -66, 2.5, 0, 6.283); ctx.fill(); ctx.restore(); }
function cerat(ctx, x, y, s, u, col = '#c89a4a') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); const dk = mixHex(col, '#4a3a20', 0.35);
  for (const lx of [-60, -20, 40, 70]) { ctx.fillStyle = dk; ctx.fillRect(lx - 12, -60, 24, 60 + Math.sin(u * 5 + lx) * 3); }
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -80, 110, 50, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.moveTo(-100, -90); ctx.lineTo(-150, -70); ctx.lineTo(-100, -70); ctx.fill();
  ctx.fillStyle = mixHex(col, '#ff9a5a', 0.35); ctx.beginPath(); ctx.ellipse(100, -110, 34, 56, -0.4, 0, 6.283); ctx.fill(); ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(130, -80, 40, 28, 0, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#fff4e0'; ctx.beginPath(); ctx.moveTo(120, -100); ctx.lineTo(170, -130); ctx.lineTo(128, -92); ctx.fill(); ctx.beginPath(); ctx.moveTo(160, -86); ctx.lineTo(186, -96); ctx.lineTo(164, -78); ctx.fill(); ctx.restore(); }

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
