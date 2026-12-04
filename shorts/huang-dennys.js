// What if Jensen Huang had kept working at Denny's instead of starting Nvidia?   (history counterfactual)
//
// STRUCTURE: "✓ REAL HISTORY" / "⚠ WHAT IF" badge + year counter; real history compressed (~15 s), explicit
// "history splits here" fork, then ~40 s on how today could differ. Faceless caricature only (black jacket), no likeness.
//
// FACTS (checked Dec 2026):
//  - Huang's first job, at 15 in Oregon: dishwasher, then busboy and waiter at Denny's (Fortune 2024; NVIDIA blog 2023).
//  - 1993: Huang, Chris Malachowsky and Curtis Priem planned Nvidia at a booth in a Denny's in San Jose; Denny's put a
//    plaque on it in Sept 2023: "The booth that launched a $1 trillion company" (NVIDIA blog, 26 Sept 2023).
//  - GeForce 256 (1999) marketed as the first "GPU". CUDA (2006) opened GPUs to general computing.
//  - AlexNet (2012), the deep-learning breakthrough, was trained on two Nvidia GTX 580 GPUs (Krizhevsky et al. 2012).
//  - Nvidia market cap ~$3.6 trillion (3 Dec 2026, StockAnalysis / CompaniesMarketCap); 2nd most valuable company.
//  - Denny's taken private in a deal valuing it at ~$620 million incl. debt (announced Nov 2025). 3.6T / 0.62B ~ 5,800.
//  - Rivals that existed: 3dfx, ATI (now AMD); Google's own AI chips (TPUs, announced 2016); OpenCL (2009).
// COUNTERFACTUAL (labelled WHAT IF, hedged with "could"/"might"): no Nvidia; graphics led by rivals; GPU computing and
// the deep-learning boom possibly later; AI perhaps on other chips. Nobody can know the exact outcome.

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['dish', 3.5, [[0.2, 'air'], [0.4, 'swell:3']]],
  ['booth', 4.0, [[0.3, 'swell:3.6']]],
  ['rise', 4.0, [[0.4, 'impact'], [1.6, 'impact'], [2.8, 'impact']]],
  ['today', 3.5, [[0.4, 'boom'], [0.42, 'impact']]],
  ['split', 3.5, [[0.3, 'impact'], [1.6, 'boom']]],
  ['stays', 4.5, [[0.3, 'swell:4']]],
  ['coffee', 4.5, [[0.3, 'heart:4']]],
  ['games', 4.5, [[0.4, 'impact'], [0.6, 'rumble:3.6']]],
  ['cuda', 4.5, [[0.3, 'swell:4']]],
  ['ai', 4.5, [[0.3, 'heart:4'], [2.6, 'impact']]],
  ['chips', 4.5, [[0.3, 'rumble:4'], [1.0, 'kick:3.2']]],
  ['market', 4.0, [[0.4, 'boom'], [0.42, 'impact']]],
  ['world', 4.5, [[0.3, 'swell:4']]],
  ['final', 5.0, [[0.2, 'swell:4.6']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: "What if Jensen Huang had stayed at Denny's?",
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 96, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleJ, dish: vDishJ, booth: vBoothJ, rise: vRiseJ, today: vTodayJ, split: vSplitJ, stays: vStaysJ, coffee: vCoffeeJ, games: vGamesJ,
              cuda: vCudaJ, ai: vAiJ, chips: vChipsJ, market: vMarketJ, world: vWorldJ, final: vFinalJ, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const REAL_S = ['dish', 'booth', 'rise', 'today'], WIF_S = ['stays', 'coffee', 'games', 'cuda', 'ai', 'chips', 'market', 'world', 'final'];
const YEARS = { dish: [1978, 1978], booth: [1993, 1993], rise: [1999, 2012], today: [2026, 2026], split: [1980, 1980], stays: [1980, 1990], coffee: [1993, 1993],
  games: [1999, 2002], cuda: [2006, 2008], ai: [2012, 2012], chips: [2016, 2022], market: [2026, 2026], world: [2026, 2026], final: [2026, 2026] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  modeHud(ctx, t);
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.15, vignette: 0.34 });
}
function modeHud(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const yr = YEARS[n]; if (!yr) return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], a = R2(prog(u, 0, 0.3)) * R2(1 - prog(u, dur - 0.1, dur + 0.1)), real = REAL_S.includes(n), wif = WIF_S.includes(n);
  ctx.save();
  if (wif) { ctx.globalAlpha = R2(prog(t - START.stays, 0, 0.4)); ctx.strokeStyle = 'rgba(230,57,70,0.85)'; ctx.lineWidth = 16; ctx.strokeRect(8, 8, W - 16, H - 16); }
  ctx.globalAlpha = a;
  const y = Math.floor(lerp(yr[0], yr[1], easeInOut(prog(u, 0.2, dur - 0.4)))); ctx.fillStyle = 'rgba(20,16,50,0.82)'; roundRect(ctx, 50, 48, 190, 60, 30); ctx.fill(); ctx.font = `900 40px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText(String(y), 145, 92);
  if (real || wif) { const txt = real ? '✓ REAL HISTORY' : '⚠ WHAT IF', col = real ? '#2a9d5a' : '#e63946'; ctx.font = `900 36px ${FONT}`; const w = ctx.measureText(txt).width + 44, x = W - 60 - w;
    ctx.fillStyle = col; roundRect(ctx, x, 48, w, 60, 30); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.textAlign = 'left'; ctx.fillText(txt, x + 22, 91); }
  ctx.restore();
}

// ---------------------------------------------------------------- props
// faceless caricature: black jacket, optional apron, optional grey hair; never a likeness
function jh(ctx, x, y, s, o = {}) {
  const { apron = false, grey = false, arm = 0, t = 0, dir = 1, jacket = true } = o; ctx.save(); ctx.translate(x, y); ctx.scale(dir, 1);
  ctx.fillStyle = 'rgba(20,20,60,0.2)'; ctx.beginPath(); ctx.ellipse(0, 0, s * 0.3, s * 0.05, 0, 0, 6.283); ctx.fill();
  ctx.fillStyle = '#2a2e48'; roundRect(ctx, -s * 0.16, -s * 0.34, s * 0.13, s * 0.34, s * 0.05); ctx.fill(); roundRect(ctx, s * 0.03, -s * 0.34, s * 0.13, s * 0.34, s * 0.05); ctx.fill();
  const body = jacket ? '#23232e' : '#f4f4f8'; ctx.lineCap = 'round';
  for (const side of [-1, 1]) { const a = side > 0 ? 0.15 + arm : 0.15, sx = side * s * 0.2, sy = -s * 0.62, ex = sx + side * Math.sin(a) * s * 0.32, ey = sy + Math.cos(a) * s * 0.32;
    ctx.strokeStyle = body; ctx.lineWidth = s * 0.11; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.stroke(); ctx.fillStyle = '#e8c09a'; ctx.beginPath(); ctx.arc(ex, ey, s * 0.05, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = body; roundRect(ctx, -s * 0.23, -s * 0.7, s * 0.46, s * 0.42, s * 0.12); ctx.fill();
  if (jacket) { ctx.fillStyle = 'rgba(255,255,255,0.14)'; ctx.fillRect(-s * 0.16, -s * 0.66, s * 0.05, s * 0.3); ctx.fillStyle = '#3a3a4a'; ctx.beginPath(); ctx.moveTo(-s * 0.08, -s * 0.7); ctx.lineTo(0, -s * 0.56); ctx.lineTo(s * 0.08, -s * 0.7); ctx.fill(); }
  if (apron) { ctx.fillStyle = '#ffffff'; roundRect(ctx, -s * 0.17, -s * 0.5, s * 0.34, s * 0.36, s * 0.04); ctx.fill(); }
  ctx.fillStyle = '#e8c09a'; ctx.beginPath(); ctx.arc(0, -s * 0.85, s * 0.155, 0, 6.283); ctx.fill();
  ctx.fillStyle = grey ? '#c8c8d0' : '#1e1a24'; ctx.beginPath(); ctx.ellipse(0, -s * 0.96, s * 0.16, s * 0.075, 0, 0, 6.283); ctx.fill();
  ctx.restore();
}
function dinerBg(ctx, u, night = false) {   // generic diner interior (no logo)
  bgSky(ctx, night ? ['#1a1a4a', '#2a2a5a', '#3a3a6a'] : ['#ffd88a', '#ffc86a', '#f0a85a']);
  ctx.fillStyle = night ? '#141838' : '#8ad0f0'; for (let i = 0; i < 3; i++) { roundRect(ctx, 80 + i * 330, 560, 260, 380, 20); ctx.fill(); }
  ctx.fillStyle = '#e8c84a'; ctx.fillRect(0, 960, W, 30); ctx.fillStyle = '#c83a3a'; ctx.fillRect(0, 990, W, 16);
  ctx.fillStyle = '#d8d0c0'; ctx.fillRect(0, 1500, W, H); ctx.fillStyle = '#c8c0b0'; for (let i = 0; i < 12; i++) for (let j = 0; j < 6; j++) if ((i + j) % 2) ctx.fillRect(i * 90, 1500 + j * 70, 90, 70);
}
function booth(ctx, x, y, s, col = '#c8483a') { ctx.fillStyle = col; roundRect(ctx, x - 260 * s, y - 380 * s, 120 * s, 380 * s, 30 * s); ctx.fill(); roundRect(ctx, x + 140 * s, y - 380 * s, 120 * s, 380 * s, 30 * s); ctx.fill();
  ctx.fillStyle = '#f0e8d8'; roundRect(ctx, x - 150 * s, y - 210 * s, 300 * s, 40 * s, 10 * s); ctx.fill(); ctx.fillStyle = '#8a8a9a'; ctx.fillRect(x - 10 * s, y - 170 * s, 20 * s, 170 * s); }
function seated(ctx, x, y, s, seed, dir) { ctx.save(); ctx.translate(x, y); ctx.scale(dir, 1); ctx.fillStyle = COLS[seed % COLS.length]; roundRect(ctx, -s * 0.21, -s * 0.68, s * 0.42, s * 0.5, s * 0.16); ctx.fill();
  ctx.fillStyle = SKN[seed % SKN.length]; ctx.beginPath(); ctx.arc(0, -s * 0.86, s * 0.17, 0, 6.283); ctx.fill(); ctx.restore(); }
function plate(ctx, x, y, r, food = true) { ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.35, 0, 0, 6.283); ctx.fill(); ctx.strokeStyle = '#c8c8d8'; ctx.lineWidth = 3; ctx.stroke();
  if (food) { ctx.fillStyle = '#e8a84a'; ctx.beginPath(); ctx.ellipse(x, y - r * 0.12, r * 0.6, r * 0.2, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = '#ffe08a'; ctx.fillRect(x - r * 0.12, y - r * 0.3, r * 0.24, r * 0.1); } }
function gpuJ(ctx, x, y, s, u, col = '#6ae8a0') { ctx.save(); ctx.translate(x, y); glow(ctx, 0, 0, 220 * s, '106,232,160', 0.4); ctx.fillStyle = '#2a2e4a'; roundRect(ctx, -220 * s, -90 * s, 440 * s, 180 * s, 20 * s); ctx.fill();
  for (const fx of [-110, 110]) { ctx.fillStyle = '#141838'; ctx.beginPath(); ctx.arc(fx * s, 0, 70 * s, 0, 6.283); ctx.fill(); ctx.fillStyle = '#5a5e8a'; for (let b = 0; b < 5; b++) { ctx.save(); ctx.translate(fx * s, 0); ctx.rotate(u * 8 + b * 1.256); ctx.beginPath(); ctx.ellipse(0, -36 * s, 14 * s, 32 * s, 0.3, 0, 6.283); ctx.fill(); ctx.restore(); } }
  ctx.fillStyle = col; ctx.fillRect(-220 * s, 80 * s, 440 * s, 10 * s); ctx.restore(); }
function starsJ(ctx, n, seed, a = 0.7) { const r = rng(seed); ctx.fillStyle = `rgba(255,255,255,${a})`; for (let i = 0; i < n; i++) ctx.fillRect(r() * W, r() * H, 2 + r() * 2, 2 + r() * 2); }

// ================================================================ 1. title
function vTitleJ(ctx, u) {
  dinerBg(ctx, u); zoomB(ctx, 1 + u * 0.04, 540, 1300); plate(ctx, 540, 1350, 220); ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1720, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 640, 0.65);
  say(ctx, u, ['What if Jensen Huang', 'had never left', 'DENNY’S?'], 270, 0.1, { size: 92, out: OUT('title'), mark: { line: 2, from: 0, to: 7, color: '#ffd25a' } });
}

// ================================================================ REAL 2. teen dishwasher
function vDishJ(ctx, u) {
  dinerBg(ctx, u); ctx.fillStyle = '#b8c0d0'; ctx.fillRect(0, 1250, W, 260); ctx.fillStyle = '#8ad0f0'; ctx.fillRect(140, 1270, 420, 80);
  const n = Math.floor(u * 5); for (let i = 0; i < 4 + n; i++) plate(ctx, 780, 1300 - i * 26, 110, false);
  jh(ctx, 360, 1800, 520, { apron: true, jacket: false, arm: 0.9 + Math.sin(u * 8) * 0.2 });
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['At 15 he washes', 'dishes at Denny’s,', 'then waits tables'], 330, 0.1, { size: 84, out: OUT('dish') });
}

// ================================================================ REAL 3. the booth, 1993
function vBoothJ(ctx, u) {
  dinerBg(ctx, u, true); zoomB(ctx, 1.05 + u * 0.03, 540, 1300); booth(ctx, 540, 1700, 1.6);
  seated(ctx, 240, 1560, 300, 3, 1); seated(ctx, 840, 1560, 300, 5, -1); jh(ctx, 540, 1880, 300, { arm: 0.8 });
  ctx.fillStyle = '#ffffff'; ctx.save(); ctx.translate(540, 1370); ctx.rotate(-0.08); ctx.fillRect(-80, -50, 160, 100); ctx.strokeStyle = '#4a6ae8'; ctx.lineWidth = 4; ctx.strokeRect(-40, -25, 80, 50);
  for (let i = -30; i <= 30; i += 15) { ctx.beginPath(); ctx.moveTo(i, -25); ctx.lineTo(i, -38); ctx.moveTo(i, 25); ctx.lineTo(i, 38); ctx.stroke(); } ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['1993: he and two', 'engineers plan Nvidia', 'in a Denny’s booth'], 330, 0.1, { size: 82, out: OUT('booth') });
}

// ================================================================ REAL 4. GPU -> CUDA -> AI
function vRiseJ(ctx, u) {
  ctx.fillStyle = '#0e1240'; ctx.fillRect(0, 0, W, H); starsJ(ctx, 80, 3, 0.4); zoomB(ctx, 1 + u * 0.08, 540, 1250); gpuJ(ctx, 540, 1250, 1.6, u);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const steps = [[0.4, '1999', 'the “GPU”'], [1.6, '2006', 'CUDA: GPUs do science'], [2.8, '2012', 'AI breakthrough on 2 GPUs']];
  for (const [at, yr, txt] of steps) { if (u < at) continue; const k = easeOut(prog(u, at, at + 0.3)), i = steps.findIndex(s => s[0] === at), y = 1560 + i * 90;
    ctx.globalAlpha = k; ctx.font = `900 44px ${FONT}`; ctx.fillStyle = '#6ae8a0'; ctx.textAlign = 'left'; ctx.fillText(yr, 110 - (1 - k) * 60, y); ctx.fillStyle = '#ffffff'; ctx.font = `800 40px ${FONT}`; ctx.fillText(txt, 260 - (1 - k) * 60, y); ctx.globalAlpha = 1; }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Nvidia graphics chips', 'end up powering', 'the AI boom'], 330, 0.1, { size: 88, out: OUT('rise') });
}

// ================================================================ REAL 5. today: worth thousands of Denny's
function vTodayJ(ctx, u) {
  ctx.fillStyle = '#0e1240'; ctx.fillRect(0, 0, W, H); const r = rng(5);
  for (let i = 0; i < 9; i++) { ctx.font = `800 30px ${FONT}`; ctx.fillStyle = 'rgba(106,232,160,0.25)'; ctx.textAlign = 'left'; ctx.fillText('NVDA ▲  NVDA ▲  NVDA ▲  NVDA ▲', ((-u * 120 + i * 77) % 300) - 300, 700 + i * 130); }
  const k = R2(prog(u, 0.4, 2.8)); for (let i = 0; i < Math.floor(k * 60); i++) { const x = 90 + (i % 10) * 100, y = 1250 + Math.floor(i / 10) * 90; ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.moveTo(x - 30, y); ctx.lineTo(x, y - 26); ctx.lineTo(x + 30, y); ctx.fill(); ctx.fillStyle = '#f0e8d8'; ctx.fillRect(x - 24, y, 48, 30); }
  ctx.font = `800 28px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.textAlign = 'center'; ctx.fillText('each = one whole Denny’s chain (~$620M deal)', 540, 1830);
  stampB(ctx, u, 0.4, OUT('today'), ['~$3.6 TRILLION', '≈ 5,800 Denny’s chains'], 470, '#6ae8a0', 116);
}

// ================================================================ 6. history splits here
function vSplitJ(ctx, u) {
  ctx.fillStyle = '#141838'; ctx.fillRect(0, 0, W, H); const k = easeInOut(prog(u, 0.3, 1.6));
  ctx.lineCap = 'round'; ctx.lineWidth = 30; ctx.strokeStyle = '#2a9d5a'; ctx.beginPath(); ctx.moveTo(540, 1900); ctx.lineTo(540, 1350); ctx.quadraticCurveTo(540, 1150, lerp(540, 260, k), lerp(1150, 800, k)); ctx.stroke();
  ctx.strokeStyle = '#e63946'; ctx.beginPath(); ctx.moveTo(540, 1350); ctx.quadraticCurveTo(540, 1150, lerp(540, 820, k), lerp(1150, 800, k)); ctx.stroke();
  ctx.font = `900 40px ${FONT}`; ctx.textAlign = 'center'; ctx.globalAlpha = k; ctx.fillStyle = '#6ae8a0'; ctx.fillText('NVIDIA', 260, 750); ctx.fillStyle = '#ff8a94'; ctx.fillText('DENNY’S', 820, 750); ctx.globalAlpha = 1;
  glow(ctx, 540, 1350, 60 + 20 * Math.sin(u * 2), '255,255,255', 0.5);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['History splits here:', 'he never leaves', 'the diner'], 330, 0.1, { size: 90, out: OUT('split') });
}

// ================================================================ WHAT IF 7. he stays
function vStaysJ(ctx, u) {
  dinerBg(ctx, u); zoomB(ctx, 1.08 - u * 0.02, 540, 1400); ctx.fillStyle = '#c8c0b0'; ctx.fillRect(0, 1300, W, 200);
  const x = lerp(160, 720, easeInOut(prog(u, 0.3, 3.6))); jh(ctx, x, 1820, 440, { apron: true, arm: 1.4 });
  for (let i = 0; i < 3; i++) plate(ctx, x + 150 + (i - 1) * 10, 1380 - i * 34, 80);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['He stays. Pancakes', 'instead of processors.', 'He’s great at it'], 330, 0.1, { size: 84, out: OUT('stays') });
}

// ================================================================ WHAT IF 8. 1993: he pours the coffee at the booth
function vCoffeeJ(ctx, u) {
  dinerBg(ctx, u, true); zoomB(ctx, 1.05 + u * 0.03, 540, 1300); booth(ctx, 540, 1700, 1.6);
  seated(ctx, 240, 1560, 300, 3, 1); seated(ctx, 840, 1560, 300, 5, -1);
  ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.setLineDash([10, 10]); ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(540, 1400, 90, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.textAlign = 'center'; ctx.fillText('empty seat', 540, 1530);
  jh(ctx, 900, 1880, 420, { apron: true, arm: 1.6, dir: -1 }); ctx.fillStyle = '#5a3a2a'; ctx.beginPath(); ctx.arc(720, 1500, 26, 0, 6.283); ctx.fill();
  if (u > 1) { ctx.strokeStyle = '#6a4a2a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(705, 1520); ctx.quadraticCurveTo(690, 1560, 680, 1590); ctx.stroke(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['1993: he refills the', 'coffee at a booth where', 'nothing gets founded'], 330, 0.1, { size: 80, out: OUT('coffee') });
}

// ================================================================ WHAT IF 9. gaming: rivals take over
function vGamesJ(ctx, u) {
  ctx.fillStyle = '#1a1a3a'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#c8c0a8'; roundRect(ctx, 120, 760, 840, 700, 40); ctx.fill(); ctx.fillStyle = '#0a2a4a'; roundRect(ctx, 170, 810, 740, 560, 20); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.rect(170, 810, 740, 560); ctx.clip(); ctx.fillStyle = '#4a8ac8'; ctx.fillRect(170, 810, 740, 260); ctx.fillStyle = '#3a6a3a'; ctx.fillRect(170, 1070, 740, 300);
  for (let i = 0; i < 6; i++) { const z = ((i / 6 + u * 0.3) % 1), s = 0.2 + z * 1.4; ctx.fillStyle = '#8a6a4a'; ctx.fillRect(540 - 300 * s - 60 * s, 1070 - 40 * s, 120 * s, 200 * s); ctx.fillRect(540 + 300 * s - 60 * s, 1070 - 40 * s, 120 * s, 200 * s); }
  ctx.fillStyle = '#e8e8f0'; ctx.beginPath(); ctx.moveTo(500, 1370); ctx.lineTo(540, 1250); ctx.lineTo(580, 1370); ctx.fill(); ctx.restore();
  ctx.fillStyle = 'rgba(255,255,255,0.04)'; for (let y = 810; y < 1370; y += 6) ctx.fillRect(170, y, 740, 2);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['3D gaming still', 'happens. Rivals like', '3dfx and ATI could lead'], 330, 0.1, { size: 82, out: OUT('games') });
}

// ================================================================ WHAT IF 10. no CUDA: scientists wait
function vCudaJ(ctx, u) {
  ctx.fillStyle = '#e8ecf4'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#c8ccd8'; ctx.fillRect(0, 1450, W, H);
  ctx.fillStyle = '#2a2e4a'; roundRect(ctx, 200, 820, 680, 420, 20); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.font = `800 34px ${FONT}`; ctx.textAlign = 'center'; ctx.fillText('SIMULATION', 540, 900);
  const k = prog(u, 0, 4.5) * 0.08; ctx.fillStyle = 'rgba(255,255,255,0.2)'; roundRect(ctx, 260, 980, 560, 50, 25); ctx.fill(); ctx.fillStyle = '#ffd25a'; roundRect(ctx, 260, 980, Math.max(50, 560 * k), 50, 25); ctx.fill();
  ctx.fillStyle = '#ffffff'; ctx.font = `800 30px ${FONT}`; ctx.fillText(`${(k * 100).toFixed(1)}%   ETA: weeks`, 540, 1100);
  for (let i = 0; i < 3; i++) person2(ctx, 260 + i * 280, 1800, 260, { seed: i + 4 });
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['No CUDA: using graphics', 'chips for science could', 'arrive years later'], 330, 0.1, { size: 80, out: OUT('cuda') });
}

// ================================================================ WHAT IF 11. 2012: the AI breakthrough stalls
function vAiJ(ctx, u) {
  ctx.fillStyle = '#141838'; ctx.fillRect(0, 0, W, H); const L = [3, 5, 5, 4, 2], cx0 = 180, gap = 180, nodes = [];
  L.forEach((n, l) => { for (let i = 0; i < n; i++) nodes.push([l, cx0 + l * gap, 1250 + (i - (n - 1) / 2) * 140]); });
  const lit = prog(u, 0.3, 2.6) * 2.2; ctx.lineWidth = 3;
  for (const a of nodes) for (const b of nodes) if (b[0] === a[0] + 1) { ctx.strokeStyle = b[0] <= lit ? 'rgba(200,122,255,0.6)' : 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.moveTo(a[1], a[2]); ctx.lineTo(b[1], b[2]); ctx.stroke(); }
  for (const [l, x, y] of nodes) { ctx.fillStyle = l <= lit ? '#c87aff' : '#3a3e6a'; ctx.beginPath(); ctx.arc(x, y, 30, 0, 6.283); ctx.fill(); }
  ctx.font = `800 28px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.textAlign = 'center'; ctx.fillText('in real life, this ran on 2 Nvidia GPUs', 540, 1760);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['2012’s deep-learning', 'breakthrough could', 'come years later'], 330, 0.1, { size: 86, out: OUT('ai') });
}

// ================================================================ WHAT IF 12. AI runs on other chips
function vChipsJ(ctx, u) {
  ctx.fillStyle = '#0a0e2a'; ctx.fillRect(0, 0, W, H); zoomB(ctx, 1.1 - u * 0.03, 540, 1200);
  for (let i = 0; i < 4; i++) { const x = 90 + i * 240; ctx.fillStyle = '#2a2e5a'; ctx.fillRect(x, 700, 180, 1100); const r = rng(i + 30);
    for (let j = 0; j < 16; j++) { ctx.fillStyle = r() < 0.5 ? '#4cc9f0' : '#ffd25a'; ctx.fillRect(x + 20, 730 + j * 66, 140, 40); ctx.fillStyle = '#0a0e2a'; ctx.fillRect(x + 30 + r() * 80, 745 + j * 66, 20, 10); } }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['AI might run on chips', 'from Google, AMD or', 'Intel instead'], 330, 0.1, { size: 84, out: OUT('chips') });
}

// ================================================================ WHAT IF 13. the missing trillions
function vMarketJ(ctx, u) {
  ctx.fillStyle = '#0e1240'; ctx.fillRect(0, 0, W, H); const r = rng(13);
  for (let i = 0; i < 14; i++) { const x = 60 + i * 72, h = 200 + r() * 500; ctx.fillStyle = '#3a4a8a'; ctx.fillRect(x, 1700 - h, 50, h); }
  const k = R2(prog(u, 0.4, 1.2)); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 6; ctx.setLineDash([16, 12]); ctx.strokeRect(420, 700, 240, 1000); ctx.setLineDash([]);
  ctx.fillStyle = `rgba(106,232,160,${0.8 * (1 - k)})`; ctx.fillRect(420, 700 + 1000 * k, 240, 1000 * (1 - k));
  ctx.font = `800 30px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('NVIDIA', 540, 1760);
  stampB(ctx, u, 0.4, OUT('market'), ['$3.6 TRILLION', 'that never exists'], 470, '#ff8a94', 120);
}

// ================================================================ WHAT IF 14. orbit: a smaller, later AI boom
function vWorldJ(ctx, u) {
  space(ctx, u); const cx = 540, cy = 1200, R = 440, lon0 = -100 + u * 5, lat0 = 30; zoomB(ctx, 1.08 - u * 0.03, cx, cy);
  globe(ctx, cx, cy, R, { lon0, lat0, t: 0, ink: false, sun: [0.9, -0.2, -0.4], lights: true, clouds: 0.3 });
  const v = gView(lon0, lat0), P = gProj(v, cx, cy, R), k = 1 - 0.7 * easeOut(prog(u, 0.4, 3));
  for (const [lo, la] of [[-77.5, 39], [-122, 37.5], [-97, 32.8], [-112, 33.4], [-83.8, 36], [-73.8, 42.6], [-117, 46], [-90, 41.8]]) { if (v(lo, la)[2] < 0.1) continue; const [px, py] = P([lo, la]);
    glow(ctx, px, py, 70 * k, '106,232,160', 0.8 * k); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Today’s AI boom: maybe', 'smaller, later, or built', 'by someone else'], 330, 0.1, { size: 82, out: OUT('world') });
}

// ================================================================ WHAT IF 15. final: the legendary waiter
function vFinalJ(ctx, u) {
  dinerBg(ctx, u); zoomB(ctx, 1.12 - u * 0.04, 540, 1400);
  ctx.fillStyle = '#23232e'; ctx.beginPath(); ctx.moveTo(150, 1000); ctx.lineTo(270, 1000); ctx.lineTo(290, 1250); ctx.lineTo(130, 1250); ctx.fill(); ctx.fillStyle = '#6a6a7a'; ctx.fillRect(195, 980, 30, 24);
  ctx.font = `800 24px ${FONT}`; ctx.fillStyle = 'rgba(60,40,20,0.8)'; ctx.textAlign = 'center'; ctx.fillText('the jacket', 210, 1290);
  jh(ctx, 600, 1840, 480, { apron: true, grey: true, arm: 2.6, jacket: false });
  const wob = Math.sin(u * 2) * 3; for (let i = 0; i < 10; i++) { const side = i % 2 ? 1 : -1; plate(ctx, 775 + side * 55 + wob * (1 + i * 0.2), 1385 - Math.floor(i / 2) * 36, 62); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 720, 0.65);
  say(ctx, u, ['And Denny’s has one', 'legendary waiter who', 'never drops a plate'], 330, 0.4, { size: 82, out: OUT('final') });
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
