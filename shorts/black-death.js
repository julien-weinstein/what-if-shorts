// What if the Black Death never happened?   (history counterfactual)
//
// STRUCTURE (owner rules): "What if" title -> ONE real beat (~3 s, sepia manuscript map darkening 1347-51) -> the fork happens
// on screen as a PAGE TURN (new device: the manuscript page curls away and reveals the colour what-if world; the badge flips
// as the page passes the halfway point) -> red frame; everything after is how the world differs.
// Running device: population counter pill (year + Europe's population).
// Pathogen kept at outbreak level only: no biology of the disease, no symptoms, no gore.
//
// FACTS / NUMBERS (sources):
//  - The pandemic reaches Sicily (Messina) on Genoese galleys in October 1347 and sweeps Europe 1347-1351.
//  - Europe's population c.1340: ~75 million (McEvedy & Jones; Biraben ~74M). Deaths: roughly 30-50%+ (Benedictow argues ~60%).
//    -> "up to half" died; ~25-50 million. HUD shows ~75M -> ~45M over the real beat (rough, "~").
//  - Europe needed ~150 years to regain its pre-plague population (c.1500). Before 1347 it was near what its farms could feed:
//    the Great Famine of 1315-17 killed roughly 5-12% in northern Europe ("~1 in 10" used as a rough comparison).
//  - After the plague, labour was scarce: real wages of English labourers roughly doubled between ~1350 and ~1450 (Clark 2007;
//    Allen 2001). Serfdom faded in western Europe (while the east saw a "second serfdom"). Without the shock, low wages and
//    serfdom "could" last longer (hedged; a common view among economic historians, e.g. Pamuk 2007).
//  - Abandoned farmland reforested in many regions (pollen records; Izdebski et al. 2022 found the impact varied by region).
//  - Herlihy (The Black Death and the Transformation of the West, 1997) argued labour scarcity pushed labour-saving
//    technology, including printing. Shown as "some historians think" / "might".
//  - Siena's huge new cathedral extension (Duomo Nuovo) was abandoned after the plague (1357; structural problems too).
//    Its unfinished facade still stands. -> "might get finished" (hedged).
//  - 1348-51: hundreds of Jewish communities were blamed and attacked (e.g. Strasbourg, Feb 1349). Without the plague, that
//    wave of massacres "might never happen" (hedged; persecution existed before and after).
//  - Klunk et al. 2022 (Nature): variants of the immune gene ERAP2 were strongly favoured during the Black Death and are
//    still common today. -> "our immune genes might be different".
// Faceless figures only; no likenesses of real people.

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['real', 3.0, [[0.2, 'rumble:2.8'], [0.3, 'heart:2.6']]],
  ['fork', 5.0, [[0.2, 'heart:1.6'], [1.0, 'air'], [2.1, 'impact'], [2.2, 'swell:2.6']]],
  ['alive', 4.5, [[0.2, 'swell:4.0'], [0.6, 'impact']]],
  ['comm', 4.5, [[0.2, 'swell:4.0']]],
  ['siena', 4.5, [[0.3, 'rumble:3.8'], [1.0, 'kick:0.4'], [2.4, 'kick:0.4']]],
  ['crowded', 4.5, [[0.2, 'roar:4.0']]],
  ['famine', 4.5, [[0.1, 'rumble:4.0'], [0.6, 'boom']]],
  ['wages', 4.5, [[0.2, 'swell:3.8'], [0.8, 'impact']]],
  ['serf', 4.5, [[0.2, 'rumble:4.0']]],
  ['forest', 4.5, [[0.2, 'roar:4.0'], [0.8, 'impact'], [2.0, 'impact']]],
  ['press', 4.5, [[0.2, 'swell:4.0']]],
  ['genes', 4.5, [[0.2, 'heart:3.6'], [0.4, 'swell:3.8']]],
  ['final', 5.0, [[0.2, 'swell:4.6']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if the Black Death never happened?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 78, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleD, real: vRealD, fork: vForkD, alive: vAliveD, comm: vCommD, siena: vSienaD, crowded: vCrowdedD, famine: vFamineD,
              wages: vWagesD, serf: vSerfD, forest: vForestD, press: vPressD, genes: vGenesD, final: vFinalD, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const FLIP_AT = 2.2;
const POPHUD = { fork: ['1347', '~75M'], alive: ['1351', '~75M'], comm: ['1351', '~75M'], siena: ['1360s', '~75M'], crowded: ['1380', '~75M+'],
  famine: ['1390s', '~75M'], wages: ['1400s', '~75M'], serf: ['1450', '~75M+'], forest: ['1450', '~75M+'], press: ['1450s', '~75M+'], genes: ['2026', null], final: ['2026', null] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  hudD(ctx, t);
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.1, vignette: 0.34 });
}
function hudD(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; if (n === 'title' || n === 'end') return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], a = (n === 'fork' ? 1 : R2(prog(u, 0, 0.3))) * R2(1 - prog(u, dur - 0.1, dur + 0.1));
  const real = n === 'real' || (n === 'fork' && u < FLIP_AT);
  let yr, pop;
  if (n === 'real') { const k = prog(u, 0.2, 2.6); yr = String(1347 + Math.floor(k * 4.99)); pop = `~${Math.round(lerp(75, 45, easeInOut(k)))}M`; }
  else [yr, pop] = POPHUD[n];
  const d = pop ? `${yr} · EUROPE ${pop}` : yr;
  ctx.save();
  if (!real) { ctx.globalAlpha = R2(prog(t - START.fork - FLIP_AT, 0, 0.4)); ctx.strokeStyle = 'rgba(230,57,70,0.85)'; ctx.lineWidth = 16; ctx.strokeRect(8, 8, W - 16, H - 16); }
  ctx.globalAlpha = a; ctx.font = `900 30px ${FONT}`; ctx.textAlign = 'left'; const w = ctx.measureText(d).width + 44; ctx.fillStyle = 'rgba(20,16,50,0.82)'; roundRect(ctx, 50, 48, w, 60, 30); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.fillText(d, 72, 89);
  const txt = real ? '✓ REAL HISTORY' : '⚠ WHAT IF', col = real ? '#2a9d5a' : '#e63946'; ctx.font = `900 32px ${FONT}`; const bw = ctx.measureText(txt).width + 40, x = W - 60 - bw;
  ctx.fillStyle = col; roundRect(ctx, x, 48, bw, 60, 30); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.fillText(txt, x + 20, 89); ctx.restore();
}

// ---------------------------------------------------------------- Europe map from the real elevation grid (cached)
const EU = { lo0: -12, lo1: 44, la0: 33, la1: 63, y0: 560, sx: W / 56, sy: 28.8 };
const mxD = lo => (lo - EU.lo0) * EU.sx, myD = la => EU.y0 + (EU.la1 - la) * EU.sy;
const _EUC = {};
function euroCache(kind) {
  if (_EUC[kind]) return _EUC[kind];
  const pal = { sepia: [[226, 206, 166], [176, 132, 82]], dark: [[226, 206, 166], [92, 62, 40]], colour: [[96, 176, 226], [138, 196, 112]] }[kind];
  const cw = 224, ch = 120, c = document.createElement('canvas'); c.width = cw; c.height = ch; const g = c.getContext('2d'), img = g.createImageData(cw, ch), d = img.data, a = ELEV.arr(), w = ELEV.w, h = ELEV.h;
  for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) { const lon = EU.lo0 + (i + 0.5) * 0.25, lat = EU.la1 - (j + 0.5) * 0.25, idx = Math.floor((90 - lat) / 180 * h) * w + Math.floor((lon + 180) / 360 * w);
    const land = a[idx] > 0, k = (j * cw + i) * 4, col = land ? pal[1] : pal[0]; d[k] = col[0]; d[k + 1] = col[1]; d[k + 2] = col[2]; d[k + 3] = kind === 'dark' && !land ? 0 : 255; }
  g.putImageData(img, 0, 0); _EUC[kind] = c; return c;
}
function euroMap(ctx, kind) { ctx.save(); ctx.imageSmoothingEnabled = true; ctx.drawImage(euroCache(kind), 0, EU.y0, W, 30 * EU.sy); ctx.restore(); }
function parchment(ctx, u) {   // sepia manuscript page: map of Europe with an ink border
  ctx.fillStyle = '#ecdcb4'; ctx.fillRect(0, 0, W, H); euroMap(ctx, 'sepia');
  const r = rng(77); ctx.fillStyle = 'rgba(140,100,50,0.08)'; for (let i = 0; i < 40; i++) { ctx.beginPath(); ctx.arc(r() * W, r() * H, 30 + r() * 90, 0, 6.283); ctx.fill(); }
  ctx.strokeStyle = '#8a6a3a'; ctx.lineWidth = 6; ctx.strokeRect(36, 36, W - 72, H - 72); ctx.lineWidth = 2; ctx.strokeRect(52, 52, W - 104, H - 104);
  ctx.font = `italic 900 46px Georgia, serif`; ctx.textAlign = 'center'; ctx.fillStyle = '#7a5a2a'; ctx.fillText('EVROPA · ANNO 1347', 540, 1560);
}

// ---------------------------------------------------------------- medieval props (bright, cartoony)
function houseD(ctx, x, y, w, h, seed, lit = 0) {   // x = left, y = ground
  const r = rng(seed), wall = ['#f2e2c0', '#e8d4a8', '#f4ecd8', '#e2c89a'][Math.floor(r() * 4)], roof = ['#c8703a', '#8a6a9a', '#5a7a9a', '#b85a3a'][Math.floor(r() * 4)];
  ctx.fillStyle = wall; ctx.fillRect(x, y - h, w, h); ctx.strokeStyle = '#7a5a3a'; ctx.lineWidth = Math.max(2, w * 0.04); ctx.strokeRect(x, y - h, w, h);
  ctx.beginPath(); ctx.moveTo(x, y - h * 0.5); ctx.lineTo(x + w, y - h * 0.5); ctx.moveTo(x, y - h); ctx.lineTo(x + w * 0.5, y - h * 0.5); ctx.lineTo(x + w, y - h); ctx.stroke();
  ctx.fillStyle = roof; ctx.beginPath(); ctx.moveTo(x - w * 0.1, y - h); ctx.lineTo(x + w / 2, y - h - w * 0.6); ctx.lineTo(x + w * 1.1, y - h); ctx.fill();
  ctx.fillStyle = lit ? `rgba(255,214,120,${0.6 + 0.4 * lit})` : '#5a6a8a'; for (const fx of [0.22, 0.62]) ctx.fillRect(x + w * fx, y - h * 0.4, w * 0.16, h * 0.18);
  ctx.fillStyle = '#7a4a2a'; ctx.fillRect(x + w * 0.4, y - h * 0.3, w * 0.2, h * 0.3);
}
function castleD(ctx, x, y, s, col = '#c8c0b0') {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col;
  ctx.fillRect(-160, -200, 320, 200); for (const tx of [-200, 140]) { ctx.fillRect(tx, -300, 60, 300); for (let k = 0; k < 3; k++) ctx.fillRect(tx + k * 24, -322, 14, 24); }
  for (let k = 0; k < 8; k++) ctx.fillRect(-160 + k * 42, -222, 24, 24); ctx.fillRect(-40, -330, 80, 130); ctx.fillStyle = '#8a6a9a'; ctx.beginPath(); ctx.moveTo(-50, -330); ctx.lineTo(0, -410); ctx.lineTo(50, -330); ctx.fill();
  ctx.fillStyle = '#5a4a5a'; ctx.beginPath(); ctx.moveTo(-36, 0); ctx.lineTo(-36, -60); ctx.arc(0, -60, 36, Math.PI, 0); ctx.lineTo(36, 0); ctx.fill();
  ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.moveTo(0, -410); ctx.lineTo(0, -460); ctx.lineTo(40, -448); ctx.lineTo(0, -436); ctx.fill(); ctx.restore();
}
function treeD(ctx, x, y, s, col = '#4a9a4a') { ctx.fillStyle = '#7a5a3a'; ctx.fillRect(x - 6 * s, y - 40 * s, 12 * s, 40 * s); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y - 60 * s, 36 * s, 0, 6.283); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,0.15)'; ctx.beginPath(); ctx.arc(x - 10 * s, y - 72 * s, 14 * s, 0, 6.283); ctx.fill(); }
function galleyD(ctx, x, y, s, u) {   // side view, bow right
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.strokeStyle = '#6a4a2a'; ctx.lineWidth = 5; for (let i = 0; i < 12; i++) { const ox = -300 + i * 52, a = Math.sin(u * 3 + i * 0.2) * 0.35; ctx.beginPath(); ctx.moveTo(ox, -20); ctx.lineTo(ox - 40 * Math.cos(a), 50 + 20 * Math.sin(a)); ctx.stroke(); }
  ctx.fillStyle = '#a8703a'; ctx.beginPath(); ctx.moveTo(-360, -50); ctx.lineTo(380, -50); ctx.lineTo(440, -90); ctx.lineTo(380, 10); ctx.lineTo(-320, 10); ctx.closePath(); ctx.fill(); ctx.fillStyle = '#ffd25a'; ctx.fillRect(-350, -50, 730, 12);
  ctx.fillStyle = '#5a3a2a'; ctx.fillRect(-8, -420, 14, 380); ctx.fillStyle = '#f8f0dc'; ctx.beginPath(); ctx.moveTo(-200, -120); ctx.quadraticCurveTo(60, -200, 220, -430); ctx.lineTo(0, -80); ctx.fill();
  ctx.strokeStyle = '#5a3a2a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-200, -120); ctx.lineTo(220, -430); ctx.stroke(); ctx.restore();
}
function harbourD(ctx, u) {   // colour what-if: a healthy galley ties up at a sunny quay
  bgSky(ctx, ['#6ab0e8', '#a8d4f4', '#f4f0e0']); for (let i = 0; i < 9; i++) houseD(ctx, -20 + i * 128, 1150, 110, 170 + (i % 3) * 40, i + 3);
  castleD(ctx, 840, 900, 0.5); ctx.fillStyle = '#c8b090'; ctx.fillRect(0, 1150, W, 90);
  sea(ctx, u, 1240, ['#3a90c8', '#1a5a90'], null, 21); galleyD(ctx, lerp(320, 470, easeOut(prog(u, 0, 4))), 1300, 0.95, u);
  for (let i = 0; i < 6; i++) person2(ctx, 100 + i * 170, 1140 - (i % 2) * 8, 120, { seed: i + 61, t: u });
}

// ================================================================ 1. title
function vTitleD(ctx, u) {
  bgSky(ctx, ['#3a3a7a', '#8a6aa8', '#ffc89a']); glow(ctx, 540, 1150, 260, '255,210,150', 0.6); zoomB(ctx, 1 + u * 0.04, 540, 1350);
  castleD(ctx, 760, 1180, 0.75, '#b8a8b8'); for (let i = 0; i < 10; i++) houseD(ctx, -30 + i * 115, 1380 + (i % 2) * 30, 100, 150 + (i % 3) * 30, i + 31, 1);
  ctx.fillStyle = '#6a7a5a'; ctx.fillRect(0, 1400, W, H);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1740, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 680, 0.65);
  say(ctx, u, ['What if the', 'BLACK DEATH', 'never happened?'], 300, 0.1, { size: 92, out: OUT('title'), mark: { line: 1, from: 0, to: 11, color: '#ffd25a' } });
}

// ================================================================ 2. REAL (the only real beat): the stain spreads across the manuscript map
function vRealD(ctx, u) {
  zoomB(ctx, 1.02 + u * 0.03, 540, 1000); parchment(ctx, u);
  const k = easeInOut(prog(u, 0.2, 2.7)); ctx.save(); ctx.beginPath();
  for (const [lo, la, rMax] of [[15.5, 38.2, 1500], [29, 41, 900], [5.4, 43.3, 1300]]) { const rr = Math.max(1, rMax * k); ctx.moveTo(mxD(lo) + rr, myD(la)); ctx.arc(mxD(lo), myD(la), rr, 0, 6.283); }
  ctx.clip(); ctx.globalAlpha = 0.85; euroMap(ctx, 'dark'); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  say(ctx, u, ['Real history: plague', 'kills up to half of Europe'], 280, 0.1, { size: 80, out: OUT('real') });
}

// ================================================================ 3. THE FORK: the manuscript page turns, revealing the colour what-if
function clipHalf(poly, M, n, sign) { const out = []; for (let i = 0; i < poly.length; i++) { const A = poly[i], B = poly[(i + 1) % poly.length], da = sign * ((A[0] - M[0]) * n[0] + (A[1] - M[1]) * n[1]), db = sign * ((B[0] - M[0]) * n[0] + (B[1] - M[1]) * n[1]);
    if (da >= 0) out.push(A); if ((da >= 0) !== (db >= 0)) { const t = da / (da - db); out.push([A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t]); } } return out; }
function polyPath(ctx, p) { ctx.beginPath(); p.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); }
function vForkD(ctx, u) {
  const k = 0.82 * easeInOut(prog(u, 1.0, 3.4));
  harbourD(ctx, Math.max(0, u - 1.0));
  if (k < 0.82) {
    const C = [W, H], P = [W - 3456 * k - 0.01, H - 4224 * k - 0.01], M = [(C[0] + P[0]) / 2, (C[1] + P[1]) / 2], L = Math.hypot(P[0] - C[0], P[1] - C[1]), n = [(P[0] - C[0]) / L, (P[1] - C[1]) / L];
    const page = [[0, 0], [W, 0], [W, H], [0, H]], keep = clipHalf(page, M, n, 1), turned = clipHalf(page, M, n, -1);
    ctx.save(); if (keep.length > 2) { polyPath(ctx, keep); ctx.clip(); parchment(ctx, u); } ctx.restore();
    if (turned.length > 2) {
      const flap = turned.map(([x, y]) => { const dd = (x - M[0]) * n[0] + (y - M[1]) * n[1]; return [x - 2 * dd * n[0], y - 2 * dd * n[1]]; });
      ctx.save(); ctx.shadowColor = 'rgba(40,20,0,0.45)'; ctx.shadowBlur = 50; polyPath(ctx, flap); ctx.fillStyle = '#e4d0a4'; ctx.fill(); ctx.restore();
      ctx.save(); polyPath(ctx, flap); ctx.clip(); const g = ctx.createLinearGradient(M[0], M[1], M[0] + n[0] * 400, M[1] + n[1] * 400); g.addColorStop(0, 'rgba(255,250,230,0.7)'); g.addColorStop(1, 'rgba(150,110,60,0.25)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    }
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 520, 0.5);
  if (u < 2.3) say(ctx, u, ['Now turn the page', 'of history...'], 300, 0.1, { size: 84, out: 2.05 });
  else say(ctx, u - 2.3, ['...the ships dock,', 'and no plague', 'comes ashore'], 300, 0.1, { size: 84, out: OUT('fork') - 2.3 });
}

// ================================================================ 4. drone over a packed market square: the people who'd have died, alive
function vAliveD(ctx, u) {
  ctx.fillStyle = '#d8c8a0'; ctx.fillRect(0, 0, W, H); zoomB(ctx, 1.25 - u * 0.06, 540, 1150);
  const r = rng(5); for (let i = 0; i < 22; i++) { const x = (i % 6) * 190 - 40, y = 300 + Math.floor(i / 6) * 520; if (i % 6 === 2 || i % 6 === 3) if (Math.floor(i / 6) === 1) continue; ctx.fillStyle = ['#c8703a', '#8a6a9a', '#5a7a9a', '#b85a3a'][i % 4]; ctx.fillRect(x, y, 170, 220); ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(x + 85, y, 85, 220); }
  ctx.fillStyle = '#e8dcc0'; ctx.fillRect(330, 800, 420, 480); ctx.fillStyle = '#9ad0e8'; ctx.beginPath(); ctx.arc(540, 1040, 50, 0, 6.283); ctx.fill();
  for (let i = 0; i < 260; i++) { const x = 340 + r() * 400 + Math.sin(u * 2 + i) * 6, y = 300 + r() * 1500, c = ['#e8743a', '#3a9ad8', '#ffd25a', '#5ac87a', '#c87ae8', '#f4f4f4'][i % 6]; if (Math.hypot(x - 540, y - 1040) < 60) continue; ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, 9, 0, 6.283); ctx.fill(); ctx.fillStyle = '#f0c8a0'; ctx.beginPath(); ctx.arc(x, y, 5, 0, 6.283); ctx.fill(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.5, OUT('alive'), ['~25–50 MILLION', 'who died in real history: alive'], 520, '#ffd25a', 104);
}

// ================================================================ 5. night street: communities that are never attacked
function vCommD(ctx, u) {
  bgSky(ctx, ['#1a2a5a', '#3a4a8a', '#6a6aa8']); const r = rng(9); ctx.fillStyle = 'rgba(255,255,255,0.7)'; for (let i = 0; i < 60; i++) ctx.fillRect(r() * W, r() * 700, 3, 3);
  ctx.fillStyle = '#f4ecc8'; ctx.beginPath(); ctx.arc(820, 300 + 400, 60, 0, 6.283); ctx.fill();
  zoomB(ctx, 1.05 + u * 0.04, 540, 1400);
  for (let i = 0; i < 4; i++) houseD(ctx, -20 + i * 280, 1350, 240, 420 + (i % 2) * 80, i + 51, 1);
  ctx.fillStyle = '#7a7088'; ctx.fillRect(0, 1350, W, H); for (const x of [130, 540, 950]) glow(ctx, x, 1180, 90, '255,200,120', 0.6);
  for (let i = 0; i < 7; i++) person2(ctx, 90 + i * 150, 1620 + (i % 2) * 60, 210, { seed: i + 71, t: u });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 620, 0.6);
  say(ctx, u, ['Hundreds of Jewish', 'communities, blamed and', 'attacked in 1348–51, live on'], 320, 0.1, { size: 74, out: OUT('comm') });
}

// ================================================================ 6. Siena: the giant cathedral gets finished (cranes, camera tilt-up)
function vSienaD(ctx, u) {
  bgSky(ctx, ['#5a9ad8', '#a8d0f0', '#f8f0dc']); const tilt = lerp(-260, 60, easeInOut(prog(u, 0, 4))); ctx.translate(0, tilt);
  const lv = easeOut(prog(u, 0.3, 4.2));
  ctx.fillStyle = '#f2ead8'; ctx.fillRect(120, 700, 840, 1300); ctx.fillStyle = '#4a4a5a'; for (let i = 0; i < 9; i++) ctx.fillRect(120 + i * 105, 700 + (i % 2) * 0, 10, 1300);
  for (let i = 0; i < 4; i++) { ctx.fillStyle = '#7a8a9a'; ctx.beginPath(); ctx.moveTo(200 + i * 200, 1500); ctx.lineTo(200 + i * 200, 1100); ctx.arc(250 + i * 200, 1100, 50, Math.PI, 0); ctx.lineTo(300 + i * 200, 1500); ctx.fill(); }
  const topY = lerp(700, 420, lv); ctx.fillStyle = '#e8dcc0'; ctx.fillRect(220, topY, 640, 700 - topY + 2); ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.arc(540, topY + 120, 70 * lv, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#e8dcc0'; ctx.beginPath(); ctx.moveTo(220, topY); ctx.lineTo(540, topY - 220 * lv); ctx.lineTo(860, topY); ctx.fill();
  ctx.strokeStyle = '#8a6a3a'; ctx.lineWidth = 8; for (const sx of [80, 1000]) { ctx.beginPath(); ctx.moveTo(sx, 1500); ctx.lineTo(sx, topY - 100); ctx.lineTo(sx + (sx < 500 ? 260 : -260), topY - 100); ctx.stroke(); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(sx + (sx < 500 ? 230 : -230), topY - 100); ctx.lineTo(sx + (sx < 500 ? 230 : -230), topY - 20 + Math.sin(u * 2) * 15); ctx.stroke(); ctx.lineWidth = 8;
    ctx.fillStyle = '#e8dcc0'; ctx.fillRect(sx + (sx < 500 ? 200 : -260), topY - 20 + Math.sin(u * 2) * 15, 60, 40); }
  ctx.fillStyle = '#c8b090'; ctx.fillRect(0, 1500, W, 600); for (let i = 0; i < 7; i++) person2(ctx, 80 + i * 150, 1700 + (i % 2) * 50, 190, { seed: i + 81, t: u });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ["Siena's giant cathedral,", 'left unfinished by the', 'plague, might get built'], 320, 0.1, { size: 76, out: OUT('siena') });
}

// ================================================================ 7. top-down: fields packed to the limit
function vCrowdedD(ctx, u) {
  const sc = 1.6 - 0.5 * easeInOut(prog(u, 0, 4.3)); ctx.fillStyle = '#7aa85a'; ctx.fillRect(0, 0, W, H); ctx.save(); ctx.translate(540, 1150); ctx.scale(sc, sc); ctx.translate(-540, -1150);
  const r = rng(12); for (let j = 0; j < 14; j++) for (let i = 0; i < 9; i++) { const x = -200 + i * 170, y = 100 + j * 160; ctx.fillStyle = ['#d8c068', '#a8c860', '#c8a050', '#8ab858', '#e0d080'][Math.floor(r() * 5)]; ctx.fillRect(x + 4, y + 4, 162, 152);
    ctx.strokeStyle = 'rgba(90,70,40,0.25)'; ctx.lineWidth = 3; for (let s = 0; s < 6; s++) { ctx.beginPath(); ctx.moveTo(x + 10, y + 16 + s * 24); ctx.lineTo(x + 160, y + 16 + s * 24); ctx.stroke(); }
    for (let p = 0; p < 3; p++) { const px = x + 20 + r() * 130, py = y + 20 + r() * 120 + Math.sin(u * 2 + p + i) * 4; ctx.fillStyle = ['#e8743a', '#3a9ad8', '#c87ae8', '#f4f4f4'][(i + j + p) % 4]; ctx.beginPath(); ctx.arc(px, py, 8, 0, 6.283); ctx.fill(); ctx.fillStyle = '#f0c8a0'; ctx.beginPath(); ctx.arc(px, py, 4, 0, 6.283); ctx.fill(); } }
  for (let i = 0; i < 6; i++) houseD(ctx, 380 + (i % 3) * 120, 1150 + Math.floor(i / 3) * 140, 90, 70, i + 91);
  ctx.restore();
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Europe stays packed,', 'right at the limit of', 'what its farms can feed'], 320, 0.1, { size: 78, out: OUT('crowded') });
}

// ================================================================ 8. ground level, storm: one wet summer could mean famine
function vFamineD(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0.6, 0.6, 7); ctx.translate(sx, sy); bgSky(ctx, ['#5a6a8a', '#8a9aaa', '#b8c0c8']);
  ctx.fillStyle = '#6a7a5a'; ctx.fillRect(0, 1250, W, H); zoomB(ctx, 1.04 + u * 0.03, 540, 1500);
  for (let i = 0; i < 60; i++) { const x = (i * 37) % W, lean = 0.9 + 0.1 * Math.sin(u + i); ctx.strokeStyle = '#a89a5a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x, 1350 + (i % 5) * 60); ctx.lineTo(x + 70 * lean, 1330 + (i % 5) * 60 - 20 * (1 - lean)); ctx.stroke(); }
  person2(ctx, 380, 1700, 300, { seed: 7, t: u }); person2(ctx, 700, 1740, 260, { seed: 8, t: u });
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.strokeStyle = 'rgba(220,230,250,0.45)'; ctx.lineWidth = 3; const r = rng(4); for (let i = 0; i < 140; i++) { const x = (r() * W + u * 200) % W, y = (r() * H + u * 1400) % H; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 14, y + 50); ctx.stroke(); }
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['So one wet summer', 'could mean famine'], 330, 0.1, { size: 88, out: OUT('famine') });
  stampB(ctx, u, 1.4, OUT('famine'), ['LIKE 1315–17', '~1 in 10 died in the north'], 1150, '#ffd25a', 96);
}

// ================================================================ 9. pay day: wages stay flat
function vWagesD(ctx, u) {
  bgSky(ctx, ['#f0c88a', '#f8dcaa', '#fff0d0']); ctx.fillStyle = '#b8a07a'; ctx.fillRect(0, 1300, W, H); zoomB(ctx, 1.12 - u * 0.04, 540, 1300);
  ctx.fillStyle = '#8a5a3a'; ctx.fillRect(200, 1050, 680, 40); ctx.fillRect(220, 1090, 30, 210); ctx.fillRect(830, 1090, 30, 210); ctx.fillStyle = '#e8743a'; ctx.beginPath(); ctx.moveTo(160, 800); ctx.lineTo(920, 800); ctx.lineTo(880, 900); ctx.lineTo(200, 900); ctx.fill();
  for (let i = 0; i < 3; i++) { const fall = prog(u, 0.6 + i * 0.25, 1.0 + i * 0.25); ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.ellipse(500 + i * 40, lerp(700, 1035, easeIn2(fall)), 26, 10, 0, 0, 6.283); ctx.fill(); ctx.strokeStyle = '#c89a2a'; ctx.lineWidth = 3; ctx.stroke(); }
  person2(ctx, 300, 1600, 320, { seed: 21, t: u }); person2(ctx, 760, 1620, 330, { seed: 22, t: u, grey: false });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['No worker shortage,', 'so wages stay low'], 330, 0.1, { size: 90, out: OUT('wages') });
  stampB(ctx, u, 1.6, OUT('wages'), ['WAGES: FLAT', 'real history: they ~doubled'], 1500, '#ffd25a', 104);
}

// ================================================================ 10. the manor from the castle wall: serfs stay bound to the land
function vSerfD(ctx, u) {
  bgSky(ctx, ['#7ab0e0', '#b8d8f0', '#f0f4f8']); ctx.fillStyle = '#8ab858'; ctx.fillRect(0, 900, W, H);
  const pan = lerp(0, -120, easeInOut(prog(u, 0, 4.3))); ctx.translate(pan, 0);
  castleD(ctx, 900, 980, 0.8); for (let j = 0; j < 4; j++) for (let i = 0; i < 6; i++) { ctx.fillStyle = ['#d8c068', '#a8c860', '#c8a050'][(i + j) % 3]; ctx.beginPath(); ctx.moveTo(i * 220 - 60 + j * 30, 1050 + j * 220); ctx.lineTo(i * 220 + 150 + j * 30, 1050 + j * 220); ctx.lineTo(i * 220 + 170 + j * 40, 1250 + j * 220); ctx.lineTo(i * 220 - 50 + j * 40, 1250 + j * 220); ctx.fill(); }
  ctx.strokeStyle = '#7a5a3a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-100, 1030); ctx.lineTo(1300, 1030); ctx.stroke(); for (let x = -100; x < 1300; x += 60) { ctx.beginPath(); ctx.moveTo(x, 1000); ctx.lineTo(x, 1060); ctx.stroke(); }
  for (let i = 0; i < 8; i++) person2(ctx, 60 + i * 150, 1500 + (i % 3) * 120, 190, { seed: i + 101, t: u });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.55);
  say(ctx, u, ['Serfdom in the west', 'could hang on for', 'centuries longer'], 330, 0.1, { size: 88, out: OUT('serf') });
}

// ================================================================ 11. aerial time-lapse: the forest keeps falling
function vForestD(ctx, u) {
  ctx.fillStyle = '#d8c068'; ctx.fillRect(0, 0, W, H); zoomB(ctx, 1.1 + u * 0.03, 540, 1100); const k = easeInOut(prog(u, 0.4, 4.2)), r = rng(31);
  for (let j = 0; j < 26; j++) for (let i = 0; i < 14; i++) { const x = i * 80 + (j % 2) * 40, y = 120 + j * 72, cut = (x / W * 0.6 + (1 - y / H) * 0.4 + r() * 0.2) < k * 1.15;
    if (cut) { ctx.fillStyle = ['#d8c068', '#c8a050', '#a8c860'][(i + j) % 3]; ctx.fillRect(x - 40, y - 36, 80, 72); } else { ctx.fillStyle = '#2a7a3a'; ctx.beginPath(); ctx.arc(x, y, 44, 0, 6.283); ctx.fill(); ctx.fillStyle = '#4a9a4a'; ctx.beginPath(); ctx.arc(x - 8, y - 8, 30, 0, 6.283); ctx.fill(); } }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 600, 0.6);
  say(ctx, u, ['Farms that would go', 'back to forest stay plowed.', 'The axes keep going'], 330, 0.1, { size: 76, out: OUT('forest') });
}

// ================================================================ 12. candle-lit scriptorium: the printing press might come later
function vPressD(ctx, u) {
  ctx.fillStyle = '#4a3a6a'; ctx.fillRect(0, 0, W, H); glow(ctx, 640, 1150, 420, '255,200,120', 0.55); zoomB(ctx, 1.18 - u * 0.05, 600, 1250);
  ctx.globalAlpha = 0.35 * (1 - prog(u, 0.8, 3.0)); ctx.strokeStyle = '#c8b8e8'; ctx.lineWidth = 14; ctx.strokeRect(120, 600, 260, 600); ctx.beginPath(); ctx.moveTo(250, 600); ctx.lineTo(250, 800); ctx.moveTo(150, 800); ctx.lineTo(350, 800); ctx.stroke(); ctx.globalAlpha = 1;
  ctx.fillStyle = '#8a5a3a'; ctx.beginPath(); ctx.moveTo(420, 1250); ctx.lineTo(980, 1180); ctx.lineTo(980, 1230); ctx.lineTo(420, 1300); ctx.fill(); ctx.fillRect(460, 1300, 30, 400); ctx.fillRect(920, 1230, 30, 470);
  ctx.fillStyle = '#f8f0dc'; ctx.beginPath(); ctx.moveTo(560, 1220); ctx.lineTo(820, 1190); ctx.lineTo(830, 1215); ctx.lineTo(570, 1248); ctx.fill();
  ctx.strokeStyle = '#5a4a6a'; ctx.lineWidth = 2; for (let l = 0; l < 4; l++) { const len = Math.min(1, prog(u, l * 0.9, l * 0.9 + 0.9)); ctx.beginPath(); ctx.moveTo(580, 1228 - l * 6 + 4); ctx.lineTo(580 + 220 * len, 1228 - l * 6 - 24 * len + 4); ctx.stroke(); }
  ctx.fillStyle = '#f4ecc8'; ctx.fillRect(870, 1100, 24, 80); ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.ellipse(882, 1085 + Math.sin(u * 5) * 2, 10, 20, 0, 0, 6.283); ctx.fill();
  person2(ctx, 640, 1560, 360, { seed: 33, t: u });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.55);
  say(ctx, u, ['Cheap hands, less push', 'for labor-saving machines.', 'Printing might come later'], 330, 0.1, { size: 74, out: OUT('press') });
  ctx.font = `800 30px ${FONT}`; ctx.textAlign = 'center'; ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.globalAlpha = R2(prog(u, 1.2, 1.6)) * R2(1 - prog(u, OUT('press'), OUT('press') + 0.25)); ctx.fillText("(one historian's theory)", 540, 1820); ctx.globalAlpha = 1;
}

// ================================================================ 13. microscope / DNA: even your immune genes
function vGenesD(ctx, u) {
  ctx.fillStyle = '#1a3a6a'; ctx.fillRect(0, 0, W, H); ctx.save(); ctx.beginPath(); ctx.arc(540, 1200, 470, 0, 6.283); ctx.clip();
  const g = ctx.createRadialGradient(540, 1200, 50, 540, 1200, 470); g.addColorStop(0, '#5ab8e8'); g.addColorStop(1, '#2a6aa8'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.translate(540, 1200); ctx.rotate(0.5); const sp = u * 1.4;
  for (let i = -24; i <= 24; i++) { const y = i * 22, a = i * 0.32 + sp, x1 = Math.sin(a) * 140, x2 = -x1, z = Math.cos(a); const hl = i === 2 || i === 3;
    ctx.strokeStyle = hl ? `rgba(255,210,90,${0.6 + 0.4 * Math.abs(Math.sin(u * 2))})` : 'rgba(255,255,255,0.45)'; ctx.lineWidth = hl ? 10 : 6; ctx.beginPath(); ctx.moveTo(x1, y); ctx.lineTo(x2, y); ctx.stroke();
    ctx.fillStyle = z > 0 ? '#f4f4ff' : '#a8c8e8'; ctx.beginPath(); ctx.arc(x1, y, 12, 0, 6.283); ctx.fill(); ctx.fillStyle = z > 0 ? '#a8c8e8' : '#f4f4ff'; ctx.beginPath(); ctx.arc(x2, y, 12, 0, 6.283); ctx.fill(); }
  ctx.restore(); ctx.strokeStyle = '#c8d0e0'; ctx.lineWidth = 26; ctx.beginPath(); ctx.arc(540, 1200, 482, 0, 6.283); ctx.stroke();
  scrim(ctx, 620, 0.5);
  say(ctx, u, ['Even your immune genes', 'might differ: the plague', 'favored some variants'], 320, 0.1, { size: 80, out: OUT('genes') });
  stampB(ctx, u, 1.6, OUT('genes'), ['ERAP2', 'still common today (2022 study)'], 1690, '#ffd25a', 90);
}

// ================================================================ 14. final: the crowded hill town at sunset, pull back
function vFinalD(ctx, u) {
  bgSky(ctx, ['#2a2a6a', '#8a5a9a', '#ffb88a']); glow(ctx, 540, 1000, 300, '255,210,150', 0.7);
  zoomB(ctx, 1.35 - 0.3 * easeOut(prog(u, 0, 4.6)), 540, 1150);
  ctx.fillStyle = '#5a6a5a'; ctx.beginPath(); ctx.moveTo(-200, 1500); ctx.quadraticCurveTo(540, 900, 1280, 1500); ctx.lineTo(1280, H + 300); ctx.lineTo(-200, H + 300); ctx.fill();
  castleD(ctx, 540, 1060, 0.7, '#b8a8c0'); for (let i = 0; i < 16; i++) { const x = -60 + i * 75, y = 1500 - Math.max(0, 300 - Math.abs(x + 20 - 540) * 0.55); houseD(ctx, x, y + 40, 66, 70 + (i % 3) * 16, i + 111, 1); }
  for (let j = 0; j < 3; j++) for (let i = 0; i < 9; i++) person2(ctx, 40 + i * 125 + j * 30, 1600 + j * 110, 120 + j * 30, { seed: i * 3 + j + 120, t: u });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['More people,', 'less change. Maybe a', 'slower road to today'], 320, 0.3, { size: 86, out: OUT('final') });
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
