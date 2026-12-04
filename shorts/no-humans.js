// What if humans never existed?
//
// STRUCTURE (no formula): a running "WITH US | NO HUMANS" comparison HUD that changes topic every cut. Orbital night
// side going dark (cold open), mammoth herd in a blizzard, giant-beast savanna in the Americas, drone over endless
// forest, bison stampede at ground level, a sky darkened by pigeons, underwater whale pod, a canyon river with no dam,
// a mammal-weight scale, ice and air, a Neanderthal campfire, final: a dark planet with only lightning and aurora.
//
// FACTS (hedged on screen):
//  - Late-Pleistocene megafauna losses (mammoths, ground sloths, glyptodonts...) are strongly linked to human arrival
//    (Sandom et al. 2014, Proc. R. Soc. B), with climate also playing a role -> "could". Faurby & Svenning 2015
//    (Diversity & Distributions): without humans, large-mammal diversity would resemble Africa's across much of the
//    world, Americas and Europe included (elephants, rhinos).
//  - Forests: about 1/3 of the world's forests lost since the last ice age (Our World in Data / FAO).
//  - Bison: ~30-60 million before European colonisation, under 1,000 by 1889; today ~0.5 million, mostly ranched.
//  - Passenger pigeon: ~3-5 billion; extinct 1914.
//  - Whaling: ~2.9 million whales killed in the 20th century (Rocha et al. 2014, Marine Fisheries Review).
//  - Rivers: only 37% of rivers >1,000 km long remain free-flowing (Grill et al. 2019, Nature).
//  - Mammal biomass: livestock 60%, humans 36%, wild 4% (Bar-On et al. 2018, PNAS).
//  - CO2 ~280 ppm pre-industrial vs ~425 ppm now (NOAA); ~1.3 C of warming since 1850-1900 (WMO).
//  - Neanderthals disappeared ~40,000 years ago; competition with Homo sapiens is a leading hypothesis -> "might".

const SCENES = [
  ['title', 2.5, [[0.1, 'swell:2.3']]],
  ['lights', 3.5, [[0.6, 'drawback:1'], [1.6, 'impact']]],
  ['mammoth', 4.0, [[0.2, 'rumble:3.6'], [1.2, 'roar:1.2']]],
  ['americas', 4.0, [[0.2, 'swell:3.6']]],
  ['forest', 4.0, [[0.2, 'air'], [0.3, 'swell:3.6']]],
  ['bison', 3.5, [[0.1, 'rumble:3.3'], [0.5, 'kick:2.8']]],
  ['pigeons', 3.5, [[0.2, 'roar:3'], [0.3, 'swell:3']]],
  ['whales', 4.0, [[0.2, 'swell:3.6']]],
  ['river', 3.5, [[0.1, 'roar:3.2']]],
  ['scale', 4.0, [[0.6, 'impact'], [2.0, 'boom']]],
  ['air', 4.0, [[0.2, 'swell:3.6']]],
  ['neander', 4.0, [[0.2, 'heart:3.6']]],
  ['final', 4.5, [[0.2, 'swell:4.2']]],
  ['end', 2.5, [[0.1, 'swell:2.2']]],
];
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;

const SHORT = {
  title: 'What if humans never existed?',
  duration: TOTAL,
  fps: 60,
  motionSamples: 1,
  sfx: _sfx,
  music: { bpm: 92, mode: 'cinematic', until: TOTAL - 0.3, duckAt: [] },
};

const FNS = { title: vTitleN, lights: vLightsN, mammoth: vMammothN, americas: vAmericasN, forest: vForestN, bison: vBisonN, pigeons: vPigeonsN, whales: vWhalesN,
              river: vRiverN, scale: vScaleN, air: vAirN, neander: vNeanderN, final: vFinalN, end: vEnd };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
const CMP = { lights: ['CITY LIGHTS', 'everywhere', 'none'], mammoth: ['MAMMOTHS', '0', 'roaming'], americas: ['GIANT BEASTS', 'mostly gone', 'everywhere'],
  forest: ['FORESTS', '~⅓ cut down', 'all standing'], bison: ['N. AMERICAN BISON', '~0.5 million', '30-60 million'], pigeons: ['PASSENGER PIGEONS', '0', '3-5 billion'],
  whales: ['WHALES KILLED (1900s)', '~2.9 million', '0'], river: ['LONG RIVERS FLOWING FREE', '37%', '100%'], scale: ['WILD MAMMALS (BY WEIGHT)', '4%', '100%'],
  air: ['CO₂ IN THE AIR', '~425 ppm', '~280 ppm'], neander: ['OTHER HUMANS', 'extinct', 'maybe alive'] };
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.16);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  cmpHud(ctx, t);
  if (t < START.end) { ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850); }
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.18, vignette: 0.34 });
}
function cmpHud(ctx, t) {
  let n = null; for (const [k] of SCENES) if (t >= START[k]) n = k; const m = CMP[n]; if (!m) return;
  const u = t - START[n], dur = SCENES.find(s => s[0] === n)[1], a = R2(prog(u, 0, 0.25)) * R2(1 - prog(u, dur - 0.1, dur + 0.1)), k2 = easeOut(prog(u, 0.3, 0.8));
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = 'rgba(20,16,50,0.84)'; roundRect(ctx, 40, 50, W - 80, 130, 16); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.15)'; ctx.fillRect(W / 2 - 1, 100, 2, 66);
  ctx.textAlign = 'center'; ctx.font = `800 22px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillText(m[0], W / 2, 84);
  ctx.font = `800 20px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillText('WITH US', W / 4 + 20, 114); ctx.fillText('NO HUMANS', W * 3 / 4 - 20, 114);
  ctx.font = `900 40px ${FONT}`; ctx.fillStyle = '#c8ccff'; ctx.fillText(m[1], W / 4 + 20, 160); ctx.globalAlpha = a * k2; ctx.fillStyle = '#6ae8a0'; ctx.fillText(m[2], W * 3 / 4 - 20, 160);
  ctx.restore();
}

// ---------------------------------------------------------------- props
function starsN(ctx, n, seed, a = 0.7, yMax = H) { const r = rng(seed); ctx.fillStyle = `rgba(255,255,255,${a})`; for (let i = 0; i < n; i++) ctx.fillRect(r() * W, r() * yMax, 2 + r() * 2, 2 + r() * 2); }
function mammoth(ctx, x, y, s, ph, dir = 1) { ctx.save(); ctx.translate(x, y); ctx.scale(dir * s, s); const leg = a => Math.sin(ph + a) * 10;
  ctx.fillStyle = '#6a4a3a'; for (const [lx, o] of [[-60, 0], [-30, 2], [40, 1], [70, 3]]) ctx.fillRect(lx - 14 + leg(o), -40, 28, 80);
  ctx.beginPath(); ctx.ellipse(0, -80, 110, 75, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.arc(95, -120, 55, 0, 6.283); ctx.fill();
  ctx.strokeStyle = '#6a4a3a'; ctx.lineWidth = 22; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(130, -100); ctx.quadraticCurveTo(160, -30, 140, 10); ctx.stroke();
  ctx.strokeStyle = '#f4ecd8'; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(120, -85); ctx.quadraticCurveTo(200, -40, 175, -110); ctx.stroke();
  ctx.fillStyle = 'rgba(140,100,70,0.6)'; for (let i = 0; i < 8; i++) ctx.fillRect(-90 + i * 22, -20, 6, 30); ctx.restore(); }
function sloth(ctx, x, y, s, ph) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#8a6a4a'; ctx.beginPath(); ctx.ellipse(0, -130, 70, 130, 0.15, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.arc(30, -270, 40, 0, 6.283); ctx.fill();
  ctx.strokeStyle = '#8a6a4a'; ctx.lineWidth = 26; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(40, -180); ctx.lineTo(110, -260 + Math.sin(ph) * 10); ctx.stroke(); ctx.restore(); }
function glyptodon(ctx, x, y, s) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#7a6a4a'; ctx.beginPath(); ctx.ellipse(0, -60, 110, 70, 0, Math.PI, 0); ctx.fill();
  ctx.strokeStyle = '#5a4a3a'; ctx.lineWidth = 3; for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.arc(i * 28, -60, 30, Math.PI, 0); ctx.stroke(); } ctx.fillStyle = '#6a5a3a'; ctx.beginPath(); ctx.arc(110, -40, 26, 0, 6.283); ctx.fill(); ctx.restore(); }
function bisonN(ctx, x, y, s, ph) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#4a3020'; for (const [lx, o] of [[-50, 0], [-25, 2], [30, 1], [55, 3]]) ctx.fillRect(lx - 8 + Math.sin(ph + o) * 12, -20, 16, 50);
  ctx.beginPath(); ctx.ellipse(-10, -50, 80, 45, 0, 0, 6.283); ctx.fill(); ctx.fillStyle = '#5a3a24'; ctx.beginPath(); ctx.ellipse(45, -70, 50, 55, 0, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.arc(85, -40, 26, 0, 6.283); ctx.fill(); ctx.restore(); }
function treeN(ctx, x, base, h, col = '#2a7a4a') { ctx.fillStyle = '#5a3a2a'; ctx.fillRect(x - h * 0.04, base - h * 0.3, h * 0.08, h * 0.3); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x, base - h); ctx.lineTo(x + h * 0.25, base - h * 0.25); ctx.lineTo(x - h * 0.25, base - h * 0.25); ctx.fill(); }
function whaleN(ctx, x, y, s, ph) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#3a5a8a'; ctx.beginPath(); ctx.moveTo(-200, 0); ctx.quadraticCurveTo(-60, -70, 140, -30); ctx.quadraticCurveTo(200, 0, 140, 30); ctx.quadraticCurveTo(-60, 60, -200, 0); ctx.fill();
  const f = Math.sin(ph) * 30; ctx.beginPath(); ctx.moveTo(-190, 0); ctx.lineTo(-260, -40 + f); ctx.lineTo(-240, 0); ctx.lineTo(-260, 40 + f); ctx.fill(); ctx.fillStyle = '#c8d8e8'; ctx.beginPath(); ctx.moveTo(-120, 20); ctx.quadraticCurveTo(0, 50, 130, 25); ctx.quadraticCurveTo(0, 30, -120, 20); ctx.fill(); ctx.restore(); }
function birdN(ctx, x, y, s, f, col = '#3a3a5a') { ctx.strokeStyle = col; ctx.lineWidth = 3 * s; ctx.lineCap = 'round'; const w = Math.sin(f) * 8 * s; ctx.beginPath(); ctx.moveTo(x - 14 * s, y - w); ctx.quadraticCurveTo(x - 6 * s, y - 7 * s, x, y); ctx.quadraticCurveTo(x + 6 * s, y - 7 * s, x + 14 * s, y - w); ctx.stroke(); }

// ================================================================ 1. title
function vTitleN(ctx, u) {
  space(ctx, u); zoomB(ctx, 1 + u * 0.04, 540, 1250); globe(ctx, 540, 1250, 380, { lon0: 20 + u * 4, lat0: 15, t: u, ink: false });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  shadowed(ctx, () => blip(ctx, u, 880, 1740, u > 1.2 ? 'shock' : 'happy', 0.8, 0.2), 30, 14, 'rgba(0,0,0,0.35)');
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['What if humans', 'NEVER', 'existed?'], 270, 0.1, { size: 96, out: OUT('title'), mark: { line: 1, from: 0, to: 5, color: '#6ae8a0' } });
}

// ================================================================ 2. orbit: the night side goes dark
function vLightsN(ctx, u) {
  space(ctx, u); const on = u < 1.6; zoomB(ctx, 1.05 + u * 0.03, 540, 1300);
  globe(ctx, 540, 1300, 520, { lon0: 10, lat0: 35, t: 0, ink: false, sun: [0.95, -0.1, -0.3], lights: on, clouds: 0.3 });
  if (u > 1.6) { ctx.strokeStyle = `rgba(255,255,255,${0.4 * Math.exp(-(u - 1.6) * 2)})`; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(540, 1300, 520 + (u - 1.6) * 80, 0, 6.283); ctx.stroke(); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 1.7, OUT('lights'), ['LIGHTS OUT', 'no cities, ever'], 500, '#6ae8a0', 130);
}

// ================================================================ 3. mammoths in a blizzard
function vMammothN(ctx, u) {
  bgSky(ctx, ['#8aa8c8', '#b8cce0', '#e8f0f8']); zoomB(ctx, 1.1 - u * 0.03, 540, 1500);
  ctx.fillStyle = '#c8d8e8'; ctx.beginPath(); ctx.moveTo(0, 1200); ctx.lineTo(300, 1050); ctx.lineTo(600, 1180); ctx.lineTo(900, 1020); ctx.lineTo(W, 1150); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
  ctx.fillStyle = '#e8eef4'; ctx.fillRect(0, 1450, W, H);
  for (let i = 0; i < 4; i++) mammoth(ctx, lerp(-200 + i * 300, 100 + i * 300, prog(u, 0, 4)), 1520 + (i % 2) * 140, 0.9 + (i % 2) * 0.4, u * 6 + i);
  const r = rng(3); ctx.fillStyle = 'rgba(255,255,255,0.8)'; for (let i = 0; i < 160; i++) { const x = (r() * W + u * 300) % W, y = (r() * H + u * 200) % H; ctx.fillRect(x, y, 4, 4); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Mammoths could still', 'roam the frozen', 'north'], 330, 0.1, { size: 90, out: OUT('mammoth') });
}

// ================================================================ 4. the Americas like Africa
function vAmericasN(ctx, u) {
  bgSky(ctx, ['#f0a860', '#f8c880', '#f8e0b0']); ctx.fillStyle = '#c8a860'; ctx.fillRect(0, 1250, W, H);
  ctx.fillStyle = '#6a8a4a'; for (let i = 0; i < 3; i++) { const x = 150 + i * 380; ctx.fillStyle = '#5a3a2a'; ctx.fillRect(x - 10, 1100, 20, 160); ctx.fillStyle = '#6a8a4a'; ctx.beginPath(); ctx.ellipse(x, 1100, 150, 40, 0, 0, 6.283); ctx.fill(); }
  sloth(ctx, 760, 1550, 1.1, u * 2); glyptodon(ctx, lerp(200, 380, prog(u, 0, 4)), 1700, 1.2); mammoth(ctx, lerp(-150, 120, prog(u, 0, 4)), 1450, 0.6, u * 5);
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(60,40,20,0.85)'; ctx.textAlign = 'center'; ctx.fillText('giant ground sloth', 790, 1600); ctx.fillText('glyptodont', lerp(220, 400, prog(u, 0, 4)), 1750);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['The Americas, even', 'Europe, could teem', 'with giants, like Africa'], 330, 0.1, { size: 82, out: OUT('americas') });
}

// ================================================================ 5. drone over endless forest
function vForestN(ctx, u) {
  bgSky(ctx, ['#6aa8e8', '#a8d0f0', '#e0f0f8']); ctx.fillStyle = '#1e5a3a'; ctx.fillRect(0, 900, W, H);
  for (let row = 0; row < 14; row++) { const z = 14 - row, s = 1 / (0.3 + z * 0.18), base = 900 + row * row * 6 + ((u * 60 * s) % (60 * s)); for (let i = -1; i < 12; i++) treeN(ctx, i * 100 * s * 0.5 + (row % 2) * 30 * s, base + 40 * s, 90 * s, mixHex('#2a7a4a', '#4aa86a', (row % 3) / 3)); }
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; for (let i = 0; i < 4; i++) { const x = (i * 300 + u * 40) % (W + 300) - 150; ctx.beginPath(); ctx.ellipse(x, 960, 160, 30, 0, 0, 6.283); ctx.fill(); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Forests never get', 'cleared. Billions of', 'trees still standing'], 330, 0.1, { size: 84, out: OUT('forest') });
}

// ================================================================ 6. bison stampede at ground level
function vBisonN(ctx, u) {
  const [sx, sy] = shakeOffset(u, 0, 3.5, 7); bgSky(ctx, ['#7ab0e8', '#b8d8f0', '#f0e8c8']); ctx.translate(sx, sy); ctx.fillStyle = '#b8a860'; ctx.fillRect(0, 1150, W, H);
  for (let row = 0; row < 5; row++) { const s = 0.4 + row * 0.25, y = 1200 + row * row * 30 + row * 60; for (let i = 0; i < 9; i++) { const x = ((i * 190 + row * 70 - u * (300 + row * 120)) % (W + 400) + W + 400) % (W + 400) - 200; bisonN(ctx, x, y, s, u * 14 + i + row); } }
  for (let i = 0; i < 10; i++) puff(ctx, (i * 130 + u * 100) % W, 1300 + (i % 3) * 120, 80, '#d8c8a0', 0.45);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  stampB(ctx, u, 0.5, OUT('bison'), ['30-60 MILLION', 'bison shake the plains'], 480, '#ffd25a', 116);
}

// ================================================================ 7. a sky full of pigeons
function vPigeonsN(ctx, u) {
  bgSky(ctx, ['#8ab0d8', '#b8d0e8', '#e8f0f8']); const dim = R2(prog(u, 0.2, 2.4)); ctx.fillStyle = `rgba(40,40,70,${0.45 * dim})`; ctx.fillRect(0, 0, W, 1450);
  ctx.fillStyle = '#4a7a4a'; ctx.fillRect(0, 1450, W, H); for (let i = 0; i < 10; i++) treeN(ctx, 50 + i * 110, 1480, 260, '#2a6a3a');
  const r = rng(7), n = Math.floor(200 + dim * 900); for (let i = 0; i < n; i++) { const x = ((r() * W * 1.5 - u * (300 + r() * 200)) % (W + 100) + W + 100) % (W + 100) - 50, y = 400 + r() * 950 + Math.sin(u * 2 + i) * 10; birdN(ctx, x, y, 0.8 + r() * 0.8, u * 14 + i, '#3a3a5a'); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Flocks of billions of', 'pigeons dim the sky', 'for hours'], 330, 0.1, { size: 86, out: OUT('pigeons') });
}

// ================================================================ 8. underwater: whale pod
function vWhalesN(ctx, u) {
  bgSky(ctx, ['#4ab0e0', '#1a6aa8', '#0a2a5a']);
  for (let i = 0; i < 6; i++) { ctx.fillStyle = 'rgba(200,240,255,0.05)'; ctx.beginPath(); ctx.moveTo(100 + i * 180, 0); ctx.lineTo(180 + i * 180, 0); ctx.lineTo(80 + i * 200, 1500); ctx.lineTo(i * 200, 1500); ctx.fill(); }
  for (let i = 0; i < 5; i++) { const s = 0.75 + (i % 3) * 0.4, x = lerp(W + 300 - i * 120, -300 + i * 140, prog(u, 0, 4) * (0.4 + s * 0.4)), y = 800 + i * 200; whaleN(ctx, x, y, -s, u * 2 + i); }
  const r = rng(9); ctx.fillStyle = 'rgba(200,240,255,0.6)'; for (let i = 0; i < 30; i++) { const y = H - ((u * 80 + r() * H) % H); ctx.beginPath(); ctx.arc(r() * W, y, 4 + r() * 6, 0, 6.283); ctx.fill(); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Oceans full of whales:', 'none of the ~3 million', 'hunted last century'], 330, 0.1, { size: 82, out: OUT('whales') });
}

// ================================================================ 9. a canyon river with no dam
function vRiverN(ctx, u) {
  bgSky(ctx, ['#6ab0e8', '#a8d4f0', '#e8f4f8']); ctx.fillStyle = '#c87a4a'; ctx.beginPath(); ctx.moveTo(0, 700); ctx.lineTo(380, 900); ctx.lineTo(430, H); ctx.lineTo(0, H); ctx.fill(); ctx.beginPath(); ctx.moveTo(W, 650); ctx.lineTo(700, 900); ctx.lineTo(650, H); ctx.lineTo(W, H); ctx.fill();
  ctx.fillStyle = '#a85a3a'; for (let y = 950; y < H; y += 90) { ctx.fillRect(0, y, 400, 8); ctx.fillRect(680, y, 400, 8); }
  ctx.fillStyle = '#3a8ac8'; ctx.beginPath(); ctx.moveTo(380, 900); ctx.lineTo(700, 900); ctx.lineTo(650, H); ctx.lineTo(430, H); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 4; for (let i = 0; i < 16; i++) { const f = ((i / 16 + u * 0.6) % 1), y = 900 + f * f * 1020, x = lerp(420, 460, (i % 4) / 4) + f * 40; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 60 + f * 80, y + 6); ctx.stroke(); }
  ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.setLineDash([12, 10]); ctx.lineWidth = 5; ctx.strokeRect(390, 1180, 290, 140); ctx.setLineDash([]); ctx.font = `800 26px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText('no dam here', 535, 1360);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['No dams. Every great', 'river runs wild to', 'the sea'], 330, 0.1, { size: 86, out: OUT('river') });
}

// ================================================================ 10. the mammal weight scale tips
function vScaleN(ctx, u) {
  ctx.fillStyle = '#1a2a4a'; ctx.fillRect(0, 0, W, H); const tilt = lerp(-0.25, 0.25, easeInOut(prog(u, 1.2, 2.6)));
  ctx.fillStyle = '#8a90c8'; ctx.fillRect(530, 1050, 20, 650); ctx.beginPath(); ctx.moveTo(420, 1720); ctx.lineTo(660, 1720); ctx.lineTo(540, 1640); ctx.fill();
  ctx.save(); ctx.translate(540, 1050); ctx.rotate(tilt); ctx.fillStyle = '#c8ccff'; ctx.fillRect(-420, -8, 840, 16);
  for (const [sd, lab, cols] of [[-1, u < 1.2 ? 'us + livestock: 96%' : 'livestock: 0', ['#f0e0d0', '#e8a8a8', '#f8d8b8']], [1, u < 1.2 ? 'wild: 4%' : 'wild: 100%', ['#6a8a4a', '#8a6a4a', '#4a3020']]]) {
    ctx.save(); ctx.translate(sd * 380, 0); ctx.rotate(-tilt); ctx.strokeStyle = '#c8ccff'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-120, 150); ctx.lineTo(0, 0); ctx.lineTo(120, 150); ctx.stroke(); ctx.fillStyle = '#c8ccff'; ctx.fillRect(-140, 150, 280, 14);
    const heavy = (sd < 0) === (u < 1.2), nn = heavy ? 9 : 1; for (let i = 0; i < nn; i++) { ctx.fillStyle = cols[i % 3]; ctx.beginPath(); ctx.ellipse(-90 + (i % 3) * 90, 120 - Math.floor(i / 3) * 50, 40, 26, 0, 0, 6.283); ctx.fill(); }
    ctx.font = `800 28px ${FONT}`; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.fillText(lab, 0, 210); ctx.restore(); }
  ctx.restore();
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.textAlign = 'center'; ctx.fillText('all the mammals on Earth, by weight', 540, 1800);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Today, wild mammals', 'are just 4% by weight.', 'Here: all of them'], 330, 0.1, { size: 84, out: OUT('scale') });
}

// ================================================================ 11. ice and air
function vAirN(ctx, u) {
  bgSky(ctx, ['#4a8ae0', '#8ac0f0', '#e0f0ff']); zoomB(ctx, 1.08 - u * 0.02, 540, 1300);
  ctx.fillStyle = '#7a8aa8'; ctx.beginPath(); ctx.moveTo(0, 1000); ctx.lineTo(250, 650); ctx.lineTo(480, 950); ctx.lineTo(720, 600); ctx.lineTo(W, 980); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
  ctx.fillStyle = '#eef6ff'; ctx.beginPath(); ctx.moveTo(0, 1100); ctx.lineTo(250, 650); ctx.lineTo(380, 820); ctx.lineTo(560, 900); ctx.lineTo(720, 600); ctx.lineTo(880, 820); ctx.lineTo(W, 1050); ctx.lineTo(W, 1500); ctx.quadraticCurveTo(540, 1700, 0, 1500); ctx.fill();
  ctx.fillStyle = '#c8e8ff'; for (let i = 0; i < 6; i++) { ctx.fillRect(160 + i * 140, 1500 - i % 2 * 20, 100, 8); }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['Glaciers stay put.', 'The planet runs', '~1.3 °C cooler'], 330, 0.1, { size: 90, out: OUT('air') });
}

// ================================================================ 12. Neanderthal campfire
function vNeanderN(ctx, u) {
  ctx.fillStyle = '#1a1838'; ctx.fillRect(0, 0, W, H); starsN(ctx, 150, 12, 0.6, 1000);
  ctx.fillStyle = '#3a2a3a'; ctx.beginPath(); ctx.moveTo(0, 600); ctx.quadraticCurveTo(540, 300, W, 600); ctx.lineTo(W, 900); ctx.quadraticCurveTo(540, 700, 0, 900); ctx.fill();
  ctx.fillStyle = '#2a2030'; ctx.fillRect(0, 1500, W, H);
  const fl = 0.85 + 0.1 * Math.sin(u * 5); glow(ctx, 540, 1480, 420 * fl, '255,170,80', 0.55); ctx.fillStyle = '#ffb04a'; ctx.beginPath(); ctx.moveTo(490, 1500); ctx.quadraticCurveTo(540, 1320 - 20 * Math.sin(u * 6), 590, 1500); ctx.fill(); ctx.fillStyle = '#ffe08a'; ctx.beginPath(); ctx.moveTo(515, 1500); ctx.quadraticCurveTo(540, 1400, 565, 1500); ctx.fill();
  for (const [x, sd, seed] of [[260, 1, 3], [820, -1, 5], [400, 1, 8], [690, -1, 9]]) { ctx.save(); ctx.translate(x, x === 400 || x === 690 ? 1640 : 1560); ctx.scale(1.25, 1); person2(ctx, 0, 0, 260, { seed, dir: sd }); ctx.restore(); }
  scrim(ctx, 640, 0.6);
  say(ctx, u, ['And Neanderthals', 'might still be', 'around'], 330, 0.1, { size: 92, out: OUT('neander') });
}

// ================================================================ 13. final: a dark planet, lit only by nature
function vFinalN(ctx, u) {
  space(ctx, u); zoomB(ctx, 1.12 - u * 0.04, 540, 1250); globe(ctx, 540, 1250, 470, { lon0: -30 + u * 3, lat0: 40, t: 0, ink: false, sun: [0.95, -0.1, -0.3], lights: false, clouds: 0.35 });
  for (const [x, y, at] of [[430, 1300, 1.2], [650, 1180, 3.0]]) { const f = Math.exp(-Math.max(0, u - at) * 6) * (u > at ? 1 : 0); if (f > 0.02) glow(ctx, x, y, 50, '220,230,255', 0.6 * f); }   // two single soft flashes
  ctx.save(); ctx.globalAlpha = 0.5 + 0.1 * Math.sin(u); const g = ctx.createLinearGradient(0, 760, 0, 900); g.addColorStop(0, 'rgba(106,232,160,0)'); g.addColorStop(1, 'rgba(106,232,160,0.6)'); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(540, 870, 300, 60, 0, Math.PI, 0); ctx.fill(); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  scrim(ctx, 720, 0.6);
  say(ctx, u, ['A wilder, cooler,', 'darker planet, with', 'no one to see it'], 330, 0.4, { size: 86, out: OUT('final') });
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
