// What if the Allies suddenly had 2026 weapons and technology in the middle of World War II?   (history counterfactual)
//
// STRUCTURE: "✓ REAL HISTORY" / "⚠ WHAT IF" badge + year, red frame in the what-if, explicit fork beat (1942).
// Real history ~14 s; the rest on how the war and today's world could differ. Capabilities only (no how-to);
// no Axis insignia anywhere (plain grey vehicles); faceless figures; no gore.
//
// FACTS (real history):
//  - By 1942 the Axis controlled most of continental Europe and much of East Asia and the Pacific.
//  - Battle of the Atlantic: ~3,500 Allied merchant ships and ~175 warships sunk; ~72,000 Allied sailors and merchant
//    seamen killed (Imperial War Museums / Royal Navy figures).
//  - Total WWII deaths ~70-85 million (widely cited range; National WWII Museum).
//  - Hiroshima & Nagasaki, Aug 1945 (~110,000-210,000 deaths by end of 1945).
//  - Bombing accuracy: US Strategic Bombing Survey - only ~20% of bombs aimed at precision targets fell within 1,000 ft
//    of the aiming point -> "hundreds of bombs to hit one target".
//  - Gawande 2004 (NEJM): ~30% of US soldiers wounded in combat died in WWII vs ~10% in Iraq/Afghanistan.
//  - May-July 1944: ~437,000 Jews deported from Hungary to Auschwitz (USHMM).
// COUNTERFACTUAL (labelled WHAT IF, hedged "could/might"): satellites, sonar/patrol aircraft, stealth jets, guided bombs,
// drones, modern medicine from 1942 -> war could end ~1943; tech leaps decades ahead; post-war balance changes.

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['reel', 3.0, [[0.2, 'rumble:2.8'], [1.4, 'boom']]],
  ['tear', 3.5, [[0.85, 'impact'], [0.9, 'roar:2.4'], [1.0, 'boom']]],
  ['sats', 4.0, [[0.2, 'swell:3.6']]],
  ['uboat', 4.0, [[0.4, 'rumble:3.4'], [1.8, 'boom']]],
  ['jets', 4.0, [[0.3, 'roar:3.4'], [1.6, 'impact']]],
  ['precise', 4.0, [[0.6, 'impact'], [1.6, 'boom']]],
  ['drones', 4.0, [[0.2, 'air'], [1.2, 'impact'], [2.4, 'boom']]],
  ['medic', 3.5, [[0.2, 'heart:3.2']]],
  ['peace', 4.0, [[0.2, 'swell:3.6']]],
  ['lives', 4.0, [[0.2, 'swell:3.6']]],
  ['japan', 3.5, [[0.2, 'swell:3.2']]],
  ['tech', 4.0, [[0.3, 'swell:3.6']]],
  ['space', 4.0, [[0.3, 'rumble:3.4']]],
  ['power', 4.0, [[0.2, 'swell:3.6']]],
  ['final', 4.5, [[0.2, 'swell:4.2']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if the Allies had 2026 technology in WWII?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 96, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleW, reel: vReelW, tear: vTearW, sats: vSatsW, uboat: vUboatW, jets: vJetsW,
              precise: vPreciseW, drones: vDronesW, medic: vMedicW, peace: vPeaceW, lives: vLivesW, japan: vJapanW, tech: vTechW, space: vSpaceW, power: vPowerW, final: vFinalW, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const REAL_S = ['reel'], TEAR_AT = 0.95, WIF_S = ['sats', 'uboat', 'jets', 'precise', 'drones', 'medic', 'peace', 'lives', 'japan', 'tech', 'space', 'power', 'final'];
const YEARS = { reel: [1942, 1942], tear: [1942, 1942], sats: [1942, 1942], uboat: [1942, 1942], jets: [1942, 1943], precise: [1943, 1943], drones: [1943, 1943], medic: [1943, 1943],
  peace: [1943, 1943], lives: [1944, 1944], japan: [1945, 1945], tech: [1950, 1960], space: [1955, 1965], power: [1970, 2000], final: [2026, 2026] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  modeHudW(ctx, t);
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.12, vignette: 0.34 });
}
function modeHudW(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const yr = YEARS[n]; if (!yr) return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], a = (n === 'tear' ? 1 : R2(prog(u, 0, 0.3))) * R2(1 - prog(u, dur - 0.1, dur + 0.1)), real = REAL_S.includes(n) || (n === 'tear' && u < TEAR_AT), wif = WIF_S.includes(n) || (n === 'tear' && u >= TEAR_AT);
  ctx.save();
  if (wif) { ctx.globalAlpha = R2(prog(t - START.tear - TEAR_AT, 0, 0.4)); ctx.strokeStyle = 'rgba(230,57,70,0.85)'; ctx.lineWidth = 16; ctx.strokeRect(8, 8, W - 16, H - 16); }
  ctx.globalAlpha = a;
  const y = Math.floor(lerp(yr[0], yr[1], easeInOut(prog(u, 0.2, dur - 0.4)))); ctx.fillStyle = 'rgba(20,16,50,0.82)'; roundRect(ctx, 50, 48, 190, 60, 30); ctx.fill(); ctx.font = `900 40px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText(String(y), 145, 92);
  if (real || wif) { const txt = real ? '✓ REAL HISTORY' : '⚠ WHAT IF', col = real ? '#2a9d5a' : '#e63946'; ctx.font = `900 36px ${FONT}`; const w = ctx.measureText(txt).width + 44, x = W - 60 - w;
    ctx.fillStyle = col; roundRect(ctx, x, 48, w, 60, 30); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.textAlign = 'left'; ctx.fillText(txt, x + 22, 91); }
  ctx.restore();
}

// ---------------------------------------------------------------- props (generic, no insignia)
function starsW(ctx, n, seed, a = 0.7, yMax = H) { const r = rng(seed); ctx.fillStyle = `rgba(255,255,255,${a})`; for (let i = 0; i < n; i++) ctx.fillRect(r() * W, r() * yMax, 2 + r() * 2, 2 + r() * 2); }
function tankW(ctx, x, y, s, dir = 1, col = '#6a6e6a') { ctx.save(); ctx.translate(x, y); ctx.scale(s * dir, s); ctx.fillStyle = '#3a3a3a'; roundRect(ctx, -110, -20, 220, 40, 20); ctx.fill(); ctx.fillStyle = '#5a5a5a'; for (let i = -4; i <= 4; i++) { ctx.beginPath(); ctx.arc(i * 24, 0, 12, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = col; ctx.fillRect(-100, -60, 200, 42); ctx.fillRect(-50, -100, 100, 42); ctx.fillRect(48, -86, 120, 12); ctx.restore(); }
function shipW(ctx, x, y, s, col = '#7a7e8a', modern = false) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-200, -30); ctx.lineTo(220, -30); ctx.lineTo(180, 20); ctx.lineTo(-180, 20); ctx.fill();
  if (modern) { ctx.beginPath(); ctx.moveTo(-60, -30); ctx.lineTo(-40, -110); ctx.lineTo(60, -110); ctx.lineTo(80, -30); ctx.fill(); ctx.fillStyle = '#4a4e5a'; ctx.fillRect(-10, -150, 20, 40); }
  else { ctx.fillRect(-80, -80, 80, 50); ctx.fillRect(40, -60, 60, 30); ctx.fillStyle = '#5a5a5a'; ctx.fillRect(-60, -120, 20, 40); } ctx.restore(); }
function subW(ctx, x, y, s) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#4a4e52'; ctx.beginPath(); ctx.ellipse(0, 0, 180, 24, 0, 0, 6.283); ctx.fill(); ctx.fillRect(-30, -56, 60, 40); ctx.restore(); }
function propPlane(ctx, x, y, s, u, col = '#6a6e6a') { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, 0, 90, 16, 0, 0, 6.283); ctx.fill(); ctx.fillRect(-20, -6, 50, 12); ctx.fillRect(-14, -90, 28, 180);
  ctx.fillRect(-90, -30, 16, 60); ctx.strokeStyle = 'rgba(200,200,200,0.6)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(92, -26 * Math.sin(u * 40)); ctx.lineTo(92, 26 * Math.sin(u * 40)); ctx.stroke(); ctx.restore(); }
function stealthJet(ctx, x, y, s, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.fillStyle = '#3a3e4a'; ctx.beginPath(); ctx.moveTo(140, 0); ctx.lineTo(-60, -110); ctx.lineTo(-90, -70); ctx.lineTo(-60, -20); ctx.lineTo(-100, 0); ctx.lineTo(-60, 20); ctx.lineTo(-90, 70); ctx.lineTo(-60, 110); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#6a8ab8'; ctx.beginPath(); ctx.ellipse(70, 0, 30, 10, 0, 0, 6.283); ctx.fill(); ctx.restore(); }
function droneW(ctx, x, y, s, u) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#2a2e3a'; ctx.fillRect(-16, -8, 32, 16); ctx.strokeStyle = '#2a2e3a'; ctx.lineWidth = 5;
  for (const [dx, dy] of [[-30, -18], [30, -18], [-30, 18], [30, 18]]) { ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(dx, dy); ctx.stroke(); ctx.fillStyle = 'rgba(200,200,220,0.5)'; ctx.beginPath(); ctx.ellipse(dx, dy, 18, 4 + 2 * Math.sin(u * 50), 0, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = '#e85a4a'; ctx.beginPath(); ctx.arc(14, 0, 3, 0, 6.283); ctx.fill(); ctx.restore(); }
function satW(ctx, x, y, s, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.fillStyle = '#d8c070'; ctx.fillRect(-24, -24, 48, 48); ctx.fillStyle = '#3a5ac8'; ctx.fillRect(-120, -16, 90, 32); ctx.fillRect(30, -16, 90, 32); ctx.restore(); }
function sepia(ctx, a = 0.35) { ctx.fillStyle = `rgba(150,110,60,${a})`; ctx.fillRect(0, 0, W, H); }

// ================================================================ 1. title
function vTitleW(ctx, u) {
  bgSky(ctx, ['#4a5a8a', '#8a8aa8', '#d8c8b0']); zoomB(ctx, 1 + u * 0.04, 540, 1400); ctx.fillStyle = '#7a7060'; ctx.fillRect(0, 1450, W, H);
  propPlane(ctx, 300 + u * 40, 900, 1.2, u); stealthJet(ctx, 760 - u * 30, 1150, 1.3, -0.1);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1740, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 640, 0.65);
  say(ctx, u, ['What if the Allies got', '2026 TECH in the', 'middle of WW2?'], 270, 0.1, { size: 86, out: OUT('title'), mark: { line: 1, from: 0, to: 9, color: '#ffd25a' } });
}

// ================================================================ 2. REAL: a 1942 newsreel (the only real-history beat)
function reelShot(ctx, u) {   // sepia newsreel: convoy under attack, prop planes overhead, film bars + grain
  bgSky(ctx, ['#5a5a60', '#8a8a88', '#b0aca0']); sea(ctx, u, 1150, ['#5a6068', '#3a4048'], null, 3);
  for (let i = 0; i < 3; i++) { const x = 180 + i * 360 + u * 12, y = 1260 + i * 110, sink = i === 1 ? R2(prog(u, 0.6, 6)) : 0; ctx.save(); ctx.translate(x, y + sink * 120); ctx.rotate(sink * 0.25); shipW(ctx, 0, 0, 0.95 + i * 0.12, '#38383e'); ctx.restore(); }
  for (let j = 0; j < 7; j++) puff(ctx, 540 + j * 16, 1300 - j * 70 - u * 20, 50 + j * 12, '#4a4a50', 0.55);
  for (let i = 0; i < 4; i++) propPlane(ctx, ((i * 300 + u * 160) % (W + 400)) - 200, 520 + (i % 2) * 140, 0.55, u, '#5a5e5a');
  ctx.fillStyle = 'rgba(160,120,70,0.38)'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = 'rgba(40,30,20,0.12)'; ctx.fillRect(0, 0, W, H);
  const gr = rng(Math.floor(u * 4) + 3); ctx.fillStyle = 'rgba(255,245,220,0.22)'; for (let i = 0; i < 30; i++) ctx.fillRect(gr() * W, gr() * H, 2 + gr() * 3, 2 + gr() * 3);
  ctx.fillStyle = 'rgba(255,245,220,0.12)'; ctx.fillRect(220 + Math.floor(u * 2) * 37 % 600, 0, 2, H);
  for (const x of [0, W - 64]) { ctx.fillStyle = '#1e1a16'; ctx.fillRect(x, 0, 64, H); ctx.fillStyle = '#d8cbb0'; for (let y = -120 + (u * 240) % 120; y < H; y += 120) { roundRect(ctx, x + 16, y, 32, 60, 8); ctx.fill(); } }
}
function colorShot(ctx, u) {   // the same sea in full 2026 colour: carrier group, stealth jets, satellite
  bgSky(ctx, ['#2a7ae8', '#7ab8f0', '#e8f4ff']); sea(ctx, u, 1150, ['#1a7ac8', '#0a4a90'], null, 3);
  shipW(ctx, 600 + u * 10, 1400, 1.5, '#8a96a8', true); shipW(ctx, 220, 1280, 0.8, '#7a8698', true); shipW(ctx, 900, 1250, 0.7, '#7a8698', true);
  for (let i = 0; i < 2; i++) { const jx = lerp(-300, W + 500, easeIn2(prog(u, TEAR_AT + 0.1 + i * 0.35, TEAR_AT + 1.9 + i * 0.35))); stealthJet(ctx, jx, 640 + i * 180, 1.0 - i * 0.2, 0.04); ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(jx - 110, 640 + i * 180); ctx.lineTo(jx - 800, 640 + i * 180); ctx.stroke(); }
  satW(ctx, 860, 920, 0.5, 0.3);
}
function vReelW(ctx, u) {
  zoomB(ctx, 1.04 + u * 0.02, 540, 1200); reelShot(ctx, u); ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['1942. The Axis is', 'winning, and the war', 'will kill 70-85 million'], 330, 0.1, { size: 82, out: OUT('reel') });
}
// ================================================================ 3. THE FORK: the old film rips open and 2026 tears through in colour
function vTearW(ctx, u) {
  const k = easeInOut(prog(u, TEAR_AT, TEAR_AT + 1.1)), off = k * 760, [sx, sy] = shakeOffset(u, TEAR_AT, 0.8, 10);
  ctx.translate(sx, sy); zoomB(ctx, 1.06 - k * 0.04, 540, 1100); colorShot(ctx, u); ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (k < 1) {
    const r = rng(42), pts = []; for (let y = -40; y <= H + 40; y += 48) pts.push([540 + (r() - 0.5) * 90 + Math.sin(y * 0.01) * 40, y]);
    const crack = u < TEAR_AT ? 0 : 1;   // before the rip: one sepia frame, a hairline glow starts along the tear line
    for (const side of [-1, 1]) {
      ctx.save(); ctx.translate(side * off, side * off * 0.08); ctx.rotate(side * k * 0.06);
      ctx.beginPath(); ctx.moveTo(side < 0 ? -200 : W + 200, -200); for (const [x, y] of pts) ctx.lineTo(x, y); ctx.lineTo(side < 0 ? -200 : W + 200, H + 200); ctx.closePath(); ctx.clip();
      ctx.translate(-sx, -sy); zoomB(ctx, 1.06 + u * 0.02, 540, 1200); reelShot(ctx, u + 3); ctx.restore();
      if (crack) { ctx.save(); ctx.translate(side * off, side * off * 0.08); ctx.rotate(side * k * 0.06); ctx.strokeStyle = '#f4ead8'; ctx.lineWidth = 14; ctx.lineJoin = 'round'; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke(); ctx.restore(); }
    }
    const pre = R2(prog(u, 0.2, TEAR_AT)); if (pre > 0 && !crack) { ctx.strokeStyle = `rgba(255,236,170,${0.8 * pre})`; ctx.lineWidth = 3 + 5 * pre; ctx.beginPath(); pts.slice(0, Math.ceil(pts.length * pre)).forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke(); glow(ctx, pts[Math.max(0, Math.ceil(pts.length * pre) - 1)][0], pts[Math.max(0, Math.ceil(pts.length * pre) - 1)][1], 120, '255,230,160', 0.6 * pre); }
  }
  const fl = R2(1 - prog(u, TEAR_AT, TEAR_AT + 0.35)) * (u >= TEAR_AT ? 1 : 0); if (fl > 0) { ctx.fillStyle = `rgba(255,250,235,${0.45 * fl})`; ctx.fillRect(0, 0, W, H); }   // one soft flash, no strobe
  scrim(ctx, 560, 0.55);
  say(ctx, u, ['...until the Allies', 'get a 2026 arsenal'], 360, TEAR_AT + 0.55, { size: 92, out: OUT('tear'), mark: { line: 1, from: 6, to: 10, color: '#ffd25a' } });
}

// ================================================================ WHAT IF 7. satellites see everything
function vSatsW(ctx, u) {
  ctx.fillStyle = '#2a4a6a'; ctx.fillRect(0, 0, W, H); zoomB(ctx, 1.3 - u * 0.06, 540, 1200);
  ctx.fillStyle = '#6a7a5a'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, 700); ctx.quadraticCurveTo(540, 900, 0, 760); ctx.fill();
  const r = rng(7); for (let i = 0; i < 9; i++) { const x = 120 + r() * 840, y = 1000 + r() * 700; ctx.save(); ctx.translate(x, y); ctx.rotate(0.2); ctx.fillStyle = '#5a5e66'; ctx.fillRect(-40, -8, 80, 16); ctx.restore();
    const k = R2(prog(u, 0.3 + i * 0.15, 0.6 + i * 0.15)); if (k > 0) { ctx.strokeStyle = `rgba(106,232,160,${k})`; ctx.lineWidth = 4; ctx.strokeRect(x - 60, y - 34, 120, 68); ctx.font = `800 20px monospace`; ctx.fillStyle = '#6ae8a0'; ctx.textAlign = 'left'; ctx.fillText(`TRK-${100 + i}`, x - 58, y - 42); } }
  for (let i = 0; i < 6; i++) { const x = 160 + i * 150, y = 400 + (i % 2) * 120; ctx.fillStyle = '#5a5e5a'; ctx.fillRect(x - 20, y - 10, 40, 20); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.strokeStyle = 'rgba(106,232,160,0.4)'; ctx.lineWidth = 2; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.moveTo(0, 400 + i * 250); ctx.lineTo(W, 400 + i * 250); ctx.stroke(); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Satellites track every', 'ship, tank and convoy,', 'live, worldwide'], 330, 0.1, { size: 84, out: OUT('sats') });
}

// ================================================================ WHAT IF 8. nowhere to hide underwater
function vUboatW(ctx, u) {
  bgSky(ctx, ['#2a6aa8', '#1a4a80', '#0a2040']); ctx.fillStyle = 'rgba(200,230,255,0.05)'; for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(120 + i * 200, 0); ctx.lineTo(180 + i * 200, 0); ctx.lineTo(100 + i * 220, 1300); ctx.lineTo(i * 220, 1300); ctx.fill(); }
  shipW(ctx, 540, 520, 1.1, '#5a6070', true);
  for (let i = 0; i < 3; i++) { const r = (u * 500 + i * 250) % 900; ctx.strokeStyle = `rgba(106,232,160,${0.6 * (1 - r / 900)})`; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(540, 560, r, 0.3, Math.PI - 0.3); ctx.stroke(); }
  subW(ctx, lerp(200, 300, prog(u, 0, 4)), 1250, 1.3); subW(ctx, lerp(800, 700, prog(u, 0, 4)), 1550, 1.0);
  const k = R2(prog(u, 0.8, 1.6)); if (k > 0) { for (const [x, y] of [[lerp(200, 300, prog(u, 0, 4)), 1250], [lerp(800, 700, prog(u, 0, 4)), 1550]]) { ctx.strokeStyle = `rgba(255,176,74,${k})`; ctx.lineWidth = 5; ctx.strokeRect(x - 210, y - 70, 420, 120); } }
  stampB(ctx, u, 1.0, OUT('uboat'), ['NO PLACE TO HIDE', 'the U-boat war could end in weeks'], 1700, '#6ae8a0', 104);
  scrim(ctx, 420, 0.5);
}

// ================================================================ WHAT IF 9. stealth jets vs propeller fighters
function vJetsW(ctx, u) {
  const [sx, sy] = shakeOffset(u, 1.6, 1.4, 8); bgSky(ctx, ['#3a7ad8', '#8ab8e8', '#e0f0ff']); ctx.translate(sx, sy);
  for (let i = 0; i < 4; i++) { const x = ((i * 320 + u * 300) % (W + 300)) - 150; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.ellipse(x, 500 + i * 380, 200, 50, 0, 0, 6.283); ctx.fill(); }
  for (let i = 0; i < 8; i++) propPlane(ctx, 160 + (i % 4) * 220 + Math.sin(u + i) * 10, 1150 + Math.floor(i / 4) * 180, 0.7, u, '#7a7e7a');
  const jx = lerp(-300, W + 400, easeIn2(prog(u, 0.6, 2.6))); stealthJet(ctx, jx, 900, 1.4, 0.05); ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(jx - 120, 900); ctx.lineTo(jx - 900, 900); ctx.stroke();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Stealth jets: twice', 'the speed of sound,', 'invisible to radar'], 330, 0.1, { size: 80, out: OUT('jets') });
}

// ================================================================ WHAT IF 10. one guided bomb vs hundreds
function vPreciseW(ctx, u) {
  ctx.fillStyle = '#5a6a4a'; ctx.fillRect(0, 0, W, H); zoomB(ctx, 1.2 - u * 0.04, 540, 1200);
  const r = rng(11); ctx.fillStyle = 'rgba(60,50,40,0.6)'; for (let i = 0; i < 120; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 700; ctx.beginPath(); ctx.arc(200 + Math.cos(a) * d * 0.6, 1200 + Math.sin(a) * d, 12, 0, 6.283); ctx.fill(); }
    ctx.fillStyle = '#7a7a6a'; ctx.fillRect(720, 1120, 160, 160); const hit = u > 1.6; if (hit) { dustBlast(ctx, 800, 1200, u - 1.6, 5, { n: 18, spread: 250, up: 250, col: '#c8b0a0', life: 2.5 }); }
  ctx.strokeStyle = '#6ae8a0'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(800, 1200, 120, 0, 6.283); ctx.moveTo(800, 1040); ctx.lineTo(800, 1360); ctx.moveTo(640, 1200); ctx.lineTo(960, 1200); ctx.stroke();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.font = `900 44px ${FONT}`; ctx.textAlign = 'center'; for (const [tx, ty, l] of [[260, 1760, '1940s: hundreds'], [800, 1560, '2026: one']]) { ctx.fillStyle = 'rgba(20,16,50,0.75)'; const w = ctx.measureText(l).width + 40; roundRect(ctx, tx - w / 2, ty - 46, w, 64, 32); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.fillText(l, tx, ty); }
  stampB(ctx, u, 1.7, OUT('precise'), ['ONE BOMB, ONE HIT', 'vs hundreds in 1943'], 470, '#6ae8a0', 92);
}

// ================================================================ WHAT IF 11. drones vs heavy tanks
function vDronesW(ctx, u) {
  bgSky(ctx, ['#8a9ab8', '#b8c0c8', '#e0d8c8']); ctx.fillStyle = '#8a8060'; ctx.fillRect(0, 1300, W, H);
  for (let i = 0; i < 3; i++) { const x = 220 + i * 320, hitAt = 1.2 + i * 0.6; tankW(ctx, x - u * 20, 1500 + i * 120, 1.0, -1); if (u > hitAt) { dustBlast(ctx, x - u * 20, 1450 + i * 120, u - hitAt, i + 7, { n: 14, spread: 200, up: 260, col: '#6a6060', life: 3 }); } }
  for (let i = 0; i < 6; i++) { const t0 = 0.2 + i * 0.3, f = prog(u, t0, t0 + 1.0), tx = 220 + (i % 3) * 320, ty = 1450 + (i % 3) * 120; if (f >= 1) continue; droneW(ctx, lerp(W + 100 - i * 80, tx, f), lerp(300 + i * 60, ty, f * f), 1.4, u); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Swarms of cheap drones', 'hunt down the heaviest', 'tanks of the war'], 330, 0.1, { size: 82, out: OUT('drones') });
}

// ================================================================ WHAT IF 12. modern trauma care
function vMedicW(ctx, u) {
  ctx.fillStyle = '#e8ecf4'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#c8ccd8'; ctx.fillRect(0, 1500, W, H);
  ctx.fillStyle = '#ffffff'; roundRect(ctx, 220, 1300, 640, 120, 20); ctx.fill(); ctx.fillStyle = '#8a8ea8'; ctx.fillRect(260, 1420, 20, 160); ctx.fillRect(800, 1420, 20, 160);
  ctx.save(); ctx.translate(540, 1290); ctx.rotate(-Math.PI / 2); person2(ctx, 0, 0, 240, { seed: 5, shadow: false }); ctx.restore();
  for (const [x, sd] of [[220, 1], [870, -1]]) person2(ctx, x, 1800, 260, { seed: sd > 0 ? 9 : 4 });
  ctx.fillStyle = '#141830'; roundRect(ctx, 700, 900, 260, 180, 16); ctx.fill(); ctx.strokeStyle = '#6ae8a0'; ctx.lineWidth = 4; ctx.beginPath(); for (let x = 0; x < 220; x += 4) { const p = (x / 220 + u * 0.8) % 1; ctx.lineTo(720 + x, 990 - (p > 0.45 && p < 0.5 ? 60 : 0)); } ctx.stroke();
  stampB(ctx, u, 0.5, OUT('medic'), ['WOUNDED WHO DIE', '~30% → ~10%'], 470, '#2a9d5a', 96);
}

// ================================================================ WHAT IF 13. 1943: the war could end
function vPeaceW(ctx, u) {
  bgSky(ctx, ['#4a8ae0', '#9ac8f0', '#f0f4ff']); cityLayer(ctx, u, { base: 1400, seed: 21, hMin: 200, hMax: 500, wMin: 90, wMax: 160, gap: 8, col: '#b8a890', win: 'rgba(80,80,120,0.4)', winP: 0.4, ws: 7 });
  ctx.fillStyle = '#9a9080'; ctx.fillRect(0, 1400, W, H);
  for (let i = 0; i < 7; i++) person2(ctx, 90 + i * 150, 1780 - Math.abs(Math.sin(u * 4 + i)) * 30, 220, { seed: i + 1 });
  const r = rng(3); for (let i = 0; i < 70; i++) { const x = r() * W, y = ((r() * 1400 + u * 200) % 1400) + 200, c = ['#ffd25a', '#6ae8a0', '#ff8a94', '#8ad0ff'][i % 4]; ctx.fillStyle = c; ctx.save(); ctx.translate(x, y); ctx.rotate(u * 3 + i); ctx.fillRect(-6, -3, 12, 6); ctx.restore(); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['A war set to kill', '70-85 million could', 'be over by 1943'], 330, 0.1, { size: 90, out: OUT('peace') });
}

// ================================================================ WHAT IF 14. lives that could be spared
function vLivesW(ctx, u) {
  ctx.fillStyle = '#1a1838'; ctx.fillRect(0, 0, W, H); const r = rng(14);
  for (let i = 0; i < 60; i++) { const x = 80 + (i % 10) * 100 + (Math.floor(i / 10) % 2) * 50, y = 1100 + Math.floor(i / 10) * 120, k = R2(prog(u, 0.1 + i * 0.03, 0.5 + i * 0.03)); if (k <= 0) continue;
    ctx.fillStyle = '#e8e0d0'; ctx.fillRect(x - 8, y - 40, 16, 40); const fl = 0.8 + 0.2 * Math.sin(u * 5 + i); glow(ctx, x, y - 52, 40 * k, '255,200,120', 0.6 * fl); ctx.fillStyle = '#ffd88a'; ctx.beginPath(); ctx.ellipse(x, y - 52, 5, 10, 0, 0, 6.283); ctx.fill(); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Millions could live,', 'like ~437,000 Jews', 'deported from Hungary'], 330, 0.1, { size: 74, out: OUT('lives') });
}

// ================================================================ WHAT IF 15. no atomic bombs
function vJapanW(ctx, u) {
  bgSky(ctx, ['#7ab0e8', '#b8d8f0', '#f8eef0']); mountainsS(ctx, 1200, 6, '#8a9ab8', 220); ctx.fillStyle = '#a8b8a0'; ctx.fillRect(0, 1300, W, H);
  for (let i = 0; i < 6; i++) { const x = 100 + i * 180; ctx.fillStyle = '#8a8a9a'; ctx.fillRect(x - 60, 1180, 120, 120); ctx.fillStyle = '#4a4e6a'; ctx.beginPath(); ctx.moveTo(x - 80, 1190); ctx.lineTo(x, 1130); ctx.lineTo(x + 80, 1190); ctx.fill(); }
  ctx.fillStyle = '#6a4a3a'; ctx.fillRect(150, 1350, 26, 300); ctx.fillStyle = '#ffc8d8'; for (let i = 0; i < 14; i++) { ctx.beginPath(); ctx.arc(160 + Math.cos(i) * 110, 1330 + Math.sin(i * 1.7) * 70, 60, 0, 6.283); ctx.fill(); }
  const r = rng(8); ctx.fillStyle = '#ffd8e4'; for (let i = 0; i < 30; i++) { const x = (r() * W + u * 60) % W, y = (r() * 900 + 900 + u * 80) % 1920; ctx.beginPath(); ctx.ellipse(x, y, 7, 4, u + i, 0, 6.283); ctx.fill(); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Hiroshima and', 'Nagasaki might never', 'be bombed'], 330, 0.1, { size: 88, out: OUT('japan') });
}

// ================================================================ WHAT IF 16. computers 80 years early
function vTechW(ctx, u) {
  bgSky(ctx, ['#f0d8b0', '#f8e8c8', '#fff4e0']); ctx.fillStyle = '#b88a5a'; ctx.fillRect(0, 1450, W, H); ctx.fillStyle = '#8ac8a8'; ctx.fillRect(0, 600, W, 850);
  ctx.fillStyle = '#c86a4a'; roundRect(ctx, 160, 1300, 760, 160, 40); ctx.fill();
  for (let i = 0; i < 3; i++) { person2(ctx, 300 + i * 240, 1380, 230, { seed: i + 3, shadow: false }); ctx.fillStyle = '#1a1e2a'; roundRect(ctx, 300 + i * 240 + 20, 1170, 44, 76, 8); ctx.fill(); ctx.fillStyle = '#6ac8ff'; ctx.fillRect(300 + i * 240 + 24, 1176, 36, 62); glow(ctx, 300 + i * 240 + 42, 1200, 40, '106,200,255', 0.4); }
  ctx.fillStyle = '#5a4a3a'; roundRect(ctx, 400, 760, 280, 220, 20); ctx.fill(); ctx.fillStyle = '#8ad0ff'; ctx.fillRect(430, 790, 220, 160); ctx.font = `800 24px ${FONT}`; ctx.fillStyle = '#1a2a4a'; ctx.textAlign = 'center'; ctx.fillText('STREAMING', 540, 880);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Engineers copy it all:', 'computers, GPS, the', 'internet, decades early'], 330, 0.1, { size: 82, out: OUT('tech') });
}

// ================================================================ WHAT IF 17. space race on fast-forward
function vSpaceW(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.3, 3, 8); bgSky(ctx, ['#0a0c28', '#2a2a6a', '#6a6aa8']); starsW(ctx, 160, 8, 0.7, 1200); ctx.translate(sx, sy);
  const k = easeIn2(prog(u, 0.6, 3.8)), ry = lerp(1450, 300, k); ctx.fillStyle = '#e8ecf4'; ctx.fillRect(500, ry - 300, 80, 300); ctx.beginPath(); ctx.moveTo(500, ry - 300); ctx.lineTo(540, ry - 400); ctx.lineTo(580, ry - 300); ctx.fill();
  for (let i = 0; i < 12; i++) puff(ctx, 540 + Math.sin(i * 2 + u * 10) * 20, ry + 20 + i * 40, 40 + i * 8, i < 3 ? '#ffd88a' : '#e8e0d8', 0.9 - i * 0.05);
  ctx.fillStyle = '#3a3a4a'; ctx.fillRect(-50, 1600, W + 100, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['A Moon landing in the', '1950s? Footprints on', 'Mars by now, maybe'], 330, 0.1, { size: 82, out: OUT('space') });
}

// ================================================================ WHAT IF 18. a lopsided postwar world
function vPowerW(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1250, R = 480, lon0 = -30 + u * 8, lat0 = 30; globe(ctx, cx, cy, R, { lon0, lat0, t: 0, ink: false });
  const v = gView(lon0, lat0); for (let i = 0; i < 3; i++) { ringOnGlobe(ctx, v, cx, cy, R, [-77, 39], 0.15 + i * 0.12 + (u * 0.05 % 0.12), `rgba(76,201,240,${0.6 - i * 0.15})`, 5); ringOnGlobe(ctx, v, cx, cy, R, [-0.1, 51.5], 0.1 + i * 0.1 + (u * 0.05 % 0.1), `rgba(76,201,240,${0.5 - i * 0.15})`, 4); }
  for (let i = 0; i < 3; i++) satW(ctx, 540 + Math.cos(u * 0.6 + i * 2.1) * 620, 1250 + Math.sin(u * 0.6 + i * 2.1) * 200, 0.7, u);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['A world where one side', 'is 80 years ahead:', 'no Cold War as we know it'], 330, 0.1, { size: 78, out: OUT('power') });
}

// ================================================================ WHAT IF 19. final: our 2026 might look like 2106
function vFinalW(ctx, u) {
  bgSky(ctx, ['#2a1a5a', '#6a4aa8', '#ff9ac8']); zoomB(ctx, 1.12 - u * 0.04, 540, 1400);
  for (let i = 0; i < 9; i++) { const x = 60 + i * 120, h = 500 + ((i * 7919) % 600); ctx.fillStyle = mixHex('#4a3a8a', '#8a7ac8', (i % 3) / 3); roundRect(ctx, x, 1600 - h, 100, h, 40); ctx.fill(); ctx.fillStyle = 'rgba(106,232,255,0.5)'; ctx.fillRect(x + 20, 1600 - h + 40, 60, 8); }
  for (let i = 0; i < 5; i++) { const x = ((i * 260 + u * 180) % (W + 200)) - 100, y = 700 + i * 110; ctx.fillStyle = '#e8ecf8'; ctx.beginPath(); ctx.ellipse(x, y, 40, 12, 0, 0, 6.283); ctx.fill(); glow(ctx, x - 40, y, 30, '106,232,255', 0.5); }
  ctx.fillStyle = '#2a1a4a'; ctx.fillRect(0, 1600, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 720, 0.6);
  say(ctx, u, ['Our 2026 might look', 'more like 2106 to us.', 'For better, or worse'], 330, 0.4, { size: 84, out: OUT('final') });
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
