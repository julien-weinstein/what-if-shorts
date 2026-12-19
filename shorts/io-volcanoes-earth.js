// What if Earth had Io's volcanoes?   (current format: frame 1 = spectacle + question, ~29 s, loops)
//
// Running device: a volcano counter (bottom): "ERUPTING NOW" climbing from Earth's ~45 to Io's ~400.
//
// NUMBERS (Io = Jupiter's moon, the most volcanic world known; hypothetical: Earth gets Io's level of volcanism):
//  - Io: ~400 active volcanoes (NASA). Earth: ~40–50 volcanoes erupting on a typical day (Smithsonian GVP weekly reports) -> "~45".
//  - Io's surface heat flow ≈ 2.5 W/m² (Veeder et al.) vs Earth ≈ 0.09 W/m² -> "~30× the heat pouring out of the ground".
//  - Io lava temperatures: estimates up to ~1,600 °C (Galileo/Pillan; hedged "~"); Earth basalt ≈ 1,100–1,200 °C.
//  - Loki Patera: a lava lake ~200 km across. Greater London ≈ 50 km across -> "~4× wider than London".
//  - Io's plumes rise up to ~400 km on Io (low gravity, no air); on Earth we only show plumes reaching the stratosphere (no on-screen claim of 400 km here).
//  - Io is resurfaced at ~1 cm per year on average -> "~1 cm of fresh rock a year, everywhere".
//  - Sulfur: Io's plumes are rich in SO2; on Earth SO2 makes sulfate haze that cools the planet (volcanic winter; header-only history: Tambora 1815).
// No gore; faceless figures only.
const TITLE = 'What if Earth had Io\'s volcanoes?';
const HOOK = [["What if Earth had", '#ffffff', 92, -110, 0], ["IO'S VOLCANOES?", '#ffbe3a', 108, 50, -0.06], ["(Jupiter's moon)", '#ffffff', 64, 170, 0]];
const SCENES = [
  ['hook', 2.8, [[0, 'boom'], [0, 'roar:2.7']]],
  ['io', 3.6, [[0.1, 'swell:3.3'], [1.3, 'impact']]],
  ['city', 3.7, [[0.1, 'rumble:3.4'], [0.7, 'boom'], [2.2, 'boom']]],
  ['loki', 3.6, [[0.1, 'roar:3.3'], [1.4, 'impact']]],
  ['sea', 3.6, [[0.1, 'roar:3.3'], [1.0, 'boom']]],
  ['haze', 3.6, [[0.1, 'air:3.3'], [1.4, 'impact']]],
  ['bury', 3.6, [[0.1, 'rumble:3.3'], [1.5, 'boom']]],
  ['final', 3.7, [[0.1, 'swell:3.1'], [3.3, 'boom']]],
];
const FNS = { hook: vHook, io: vIo, city: vCity, loki: vLoki, sea: vSea, haze: vHaze, bury: vBury, final: vFinal };
function hudS(ctx, t) { if (t < START.io || t >= START.final) return; const n = Math.round(lerp(45, 400, easeInOut(prog(t, START.io + 1, START.bury + 1))));
  panelS(ctx, [['ERUPTING RIGHT NOW', `${n}`, '#ffbe3a'], ['EARTH TODAY', '~45', '#fff']]); }
// Io-style umbrella plume: particles fountain up and fall in an arc
function umbrella(ctx, u, x, y, h, seed, a = 1, col = '255,200,90') { const r = rng(seed); for (let i = 0; i < 70; i++) { const ph = (u * (0.35 + 0.2 * r()) + r()) % 1, ang = (r() - 0.5) * 1.6, sp = h * (0.8 + 0.4 * r());
    const px = x + Math.sin(ang) * sp * ph * 1.1, py = y - sp * (2 * ph - ph * ph) * Math.cos(ang * 0.5); ctx.fillStyle = `rgba(${col},${a * (1 - ph * 0.7)})`; ctx.fillRect(px - 3, py - 3, 6 + r() * 4, 6 + r() * 4); }
  glow(ctx, x, y, h * 0.25, '255,150,60', 0.8 * a); }
// Earth dotted with erupting volcanoes (k = fraction of the 400 shown)
function volcGlobe(ctx, x, y, R, u, k, haze = 0) { globe(ctx, x, y, R, { lon0: u * 8, lat0: 15, t: u, clouds: 0.3, lights: false }); const v = gView(u * 8, 15), r = rng(41);
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, R, 0, 6.283); ctx.clip();
  if (haze > 0) { ctx.fillStyle = `rgba(230,200,90,${0.55 * haze})`; ctx.fillRect(x - R, y - R, 2 * R, 2 * R); }
  for (let i = 0; i < 400 * k; i++) { const lo = r() * 360 - 180, la = Math.asin(r() * 2 - 1) * 57.3, [px, py, pz] = v(lo, la); if (pz < 0.08) continue; const s = R * 0.012 * (0.6 + r());
    glow(ctx, x + px * R, y + py * R, s * 4, '255,140,50', 0.8 * pz); ctx.fillStyle = '#fff3c0'; ctx.fillRect(x + px * R - s / 2, y + py * R - s / 2, s, s); }
  ctx.restore(); const r2 = rng(7); for (let i = 0; i < 10 * k; i++) { const a = r2() * 6.283, px = x + Math.cos(a) * R * 0.99, py = y + Math.sin(a) * R * 0.99; ctx.save(); ctx.translate(px, py); ctx.rotate(a + Math.PI / 2); umbrella(ctx, u + i, 0, 0, R * 0.16, 50 + i, 0.8); ctx.restore(); } }

// ================================================================ 1. HOOK: Earth from orbit, hundreds of volcanoes glowing
function hookShot(ctx, u, z) { spaceS(ctx); ctx.save(); zoomB(ctx, z, 540, 1250); volcGlobe(ctx, 540, 1300, 470, u, 0.9); ctx.restore(); }
function vHook(ctx, u) { hookIntroS(ctx, u, hookShot); }

// ================================================================ 2. Io itself
function vIo(ctx, u) { spaceS(ctx, u * 20); const z = lerp(1, 1.1, u / 3.6); ctx.save(); zoomB(ctx, z, 540, 1150);
  bodyS(ctx, 540, 1180, 430, { base: [250, 220, 110], dark: [190, 120, 60], sun: [-0.5, -0.3, 0.8], seed: 3, scale: 3 });
  const r = rng(3); for (let i = 0; i < 30; i++) { const a = r() * 6.283, d = Math.sqrt(r()) * 380; ctx.fillStyle = r() < 0.5 ? 'rgba(80,40,30,0.7)' : 'rgba(255,120,40,0.8)'; ctx.beginPath(); ctx.arc(540 + Math.cos(a) * d, 1180 + Math.sin(a) * d, 6 + r() * 14, 0, 6.283); ctx.fill(); }
  for (const [a, s] of [[-2.4, 0], [-0.6, 1], [0.4, 2]]) { ctx.save(); ctx.translate(540 + Math.cos(a) * 428, 1180 + Math.sin(a) * 428); ctx.rotate(a + Math.PI / 2); umbrella(ctx, u + s, 0, 0, 130, 60 + s, 0.9, '200,220,255'); ctx.restore(); }
  ctx.restore(); capS(ctx, u, ['Io: the most', 'volcanic world known'], OUT('io'), 96);
  stampS(ctx, u, 1.3, OUT('io'), ['~400 VOLCANOES', 'erupting at the same time'], 1700 - 200, '#ffbe3a', 104); }

// ================================================================ 3. ground level: lava fountains on every horizon
function vCity(ctx, u) { const [sx, sy] = shakeOffset(u, 0.7, 2.8, 16); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#2a1030', '#7a2a30', '#e8703a']);
  for (const [x, at, h] of [[220, 0, 700], [800, 0.7, 900], [520, 2.2, 600]]) { const k = easeOut(prog(u, at, at + 0.6)); if (k <= 0) continue; ctx.fillStyle = '#3a1a28'; ctx.beginPath(); ctx.moveTo(x - 260, 1250); ctx.lineTo(x, 1000); ctx.lineTo(x + 260, 1250); ctx.fill();
    plume(ctx, u - at, x, 1000, { height: h * k, width: 200, seed: 7 + x, col: [70, 50, 60], light: [255, 160, 90], count: 50, alpha: 0.6, drift: 0.15 });
    const r = rng(x); for (let i = 0; i < 40; i++) { const ph = (u * 0.7 + r()) % 1, ang = (r() - 0.5) * 0.9, px = x + Math.sin(ang) * 400 * ph, py = 1000 - h * 0.55 * k * (2 * ph - ph * ph); ctx.fillStyle = `rgba(255,${180 + 60 * r()},80,${1 - ph * 0.5})`; ctx.beginPath(); ctx.arc(px, py, 6 + r() * 8, 0, 6.283); ctx.fill(); }
    glow(ctx, x, 1000, 260 * k, '255,170,80', 0.9); }
  cityLayer(ctx, 0, { base: 1560, seed: 160, col: '#2a1630', win: '#ffd890', winP: 0.4, hMin: 140, hMax: 460, wMin: 60, wMax: 130 }); ctx.fillStyle = '#1e1226'; ctx.fillRect(0, 1560, W, H);
  ctx.restore(); capS(ctx, u, ['Lava fountains on', 'every horizon'], OUT('city'), 100);
  stampS(ctx, u, 1.6, OUT('city'), ['~1,600 °C', 'lava, hotter than any on Earth today'], 1420, '#ffbe3a', 120); }

// ================================================================ 4. drone shot: a 200 km lava lake swallowing a city grid
function vLoki(ctx, u) { const k = easeInOut(prog(u, 0.2, 3.4)); bgSky(ctx, ['#4a5a3a', '#4a5a3a', '#4a5a3a']); ctx.save(); zoomB(ctx, lerp(1.25, 1, k), 540, 1100);
  ctx.fillStyle = '#5a6a48'; ctx.fillRect(0, 0, W, H); for (let i = 0; i < 26; i++) for (let j = 0; j < 44; j++) { const x = 20 + i * 42, y = 20 + j * 44; ctx.fillStyle = (i + j) % 5 ? '#c8c0b0' : '#8aa070'; ctx.fillRect(x, y, 34, 36); }
  ctx.strokeStyle = '#e8e0d0'; ctx.lineWidth = 6; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.moveTo(0, 200 + i * 320); ctx.lineTo(W, 260 + i * 320); ctx.stroke(); }
  const R = lerp(120, 1300, k), cx = 540, cy = 1150; ctx.fillStyle = '#2a1414'; ctx.beginPath(); for (let a = 0; a <= 6.3; a += 0.1) { const rr = R * (1 + 0.06 * Math.sin(a * 5 + u)); a ? ctx.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr) : ctx.moveTo(cx + rr, cy); } ctx.fill();
  const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, R); g.addColorStop(0, 'rgba(255,120,40,0.5)'); g.addColorStop(0.92, 'rgba(255,170,60,0.9)'); g.addColorStop(1, 'rgba(255,230,150,1)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R * 0.98, 0, 6.283); ctx.fill();
  const r = rng(5); ctx.strokeStyle = 'rgba(60,20,20,0.6)'; ctx.lineWidth = 4; for (let i = 0; i < 18; i++) { const a = r() * 6.283, d = r() * R * 0.8; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * d, cy + Math.sin(a) * d); ctx.lineTo(cx + Math.cos(a + 0.3) * (d + 80), cy + Math.sin(a + 0.3) * (d + 80)); ctx.stroke(); }
  ctx.restore(); capS(ctx, u, ['A lake of lava', 'eats a city'], OUT('loki'), 104);
  stampS(ctx, u, 1.4, OUT('loki'), ['200 KM WIDE', '~4× wider than London (Io\'s Loki)'], 1480, '#ffbe3a', 124); }

// ================================================================ 5. coast: lava pours into the ocean
function vSea(ctx, u) { const [sx, sy] = shakeOffset(u, 1.0, 2.5, 14); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#4a3a5a', '#9a6a6a', '#e8b090']);
  sea(ctx, u, 1150, ['#3a6a90', '#1a3a5a']); const k = easeOut(prog(u, 0.2, 3)); ctx.fillStyle = '#3a1a1a'; ctx.beginPath(); ctx.moveTo(-50, 1050); ctx.lineTo(lerp(200, 700, k), 1200); ctx.lineTo(lerp(150, 650, k), H); ctx.lineTo(-50, H); ctx.fill();
  const g = ctx.createLinearGradient(0, 1000, 0, H); g.addColorStop(0, '#ffd070'); g.addColorStop(1, '#ff6a2a'); ctx.fillStyle = g; for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(-50, 1080 + i * 120); ctx.quadraticCurveTo(lerp(100, 500, k), 1150 + i * 140, lerp(180, 680, k), 1210 + i * 150); ctx.lineTo(lerp(160, 640, k), 1240 + i * 150); ctx.quadraticCurveTo(lerp(80, 460, k), 1180 + i * 140, -50, 1110 + i * 120); ctx.fill(); }
  for (let i = 0; i < 5; i++) plume(ctx, u + i, lerp(250, 720, k) + i * 60 - 120, 1180 + i * 40, { height: 1000, width: 260, seed: 90 + i, col: [235, 232, 235], light: [255, 255, 255], count: 40, alpha: 0.55, drift: 0.2 });
  ctx.restore(); capS(ctx, u, ['Lava pours', 'into the sea'], OUT('sea'), 110);
  stampS(ctx, u, 1.0, OUT('sea'), ['STEAM BLASTS', 'along whole coastlines'], 1600 - 220, '#ffffff', 110); }

// ================================================================ 6. orbit: sulfur haze swallows the planet
function vHaze(ctx, u) { spaceS(ctx); const k = easeInOut(prog(u, 0.2, 3.2)); volcGlobe(ctx, 540, 1150, 460, u, 1, k);
  sunDiscS(ctx, 900, 560, 60, 1 - 0.6 * k); capS(ctx, u, ['Sulfur haze', 'covers the sky'], OUT('haze'), 110);
  stampS(ctx, u, 1.4, OUT('haze'), ['SUNLIGHT DIMS', 'volcanic winter, worldwide'], 1480, '#ffe07a', 112); }
function sunDiscS(ctx, x, y, r, a = 1) { glow(ctx, x, y, r * 5, '255,220,140', 0.5 * a); ctx.fillStyle = `rgba(255,248,220,${a})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); }

// ================================================================ 7. cross-section: lava layers bury a town, layer on layer
function vBury(ctx, u) { const [sx, sy] = shakeOffset(u, 1.5, 2, 12); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#2a1a30', '#6a3a40', '#c8704a']);
  for (let y = 1500; y < H; y += 60) { ctx.fillStyle = mixHex('#6a5040', '#3a2a28', (y - 1500) / 420); ctx.fillRect(0, y, W, 60); }
  cityLayer(ctx, 0, { base: 1500, seed: 77, col: '#3a2a44', win: '#ffd890', winP: 0.35, hMin: 120, hMax: 380, wMin: 60, wMax: 120 });
  const n = Math.floor(easeIn2(prog(u, 0.3, 3.2)) * 9); for (let i = 0; i < n; i++) { const top = 1500 - (i + 1) * 70; ctx.fillStyle = i === n - 1 ? '#ff8a3a' : mixHex('#4a2a28', '#2a1a1e', i / 9); ctx.fillRect(0, top, W, 72); if (i === n - 1) glow(ctx, 540, top, 600, '255,160,70', 0.6); }
  ctx.restore(); capS(ctx, u, ['Every city buried,', 'layer by layer'], OUT('bury'), 100);
  stampS(ctx, u, 1.5, OUT('bury'), ['~30× THE HEAT', 'pouring out of the ground'], 860, '#ffbe3a', 112); }

// ================================================================ 8. final: a glowing, sulfur-yellow Earth — then back to the hook
function vFinal(ctx, u) { loopOutS(ctx, u, (c, u) => { spaceS(c); glow(c, 540, 1200, 700, '255,150,60', 0.45); volcGlobe(c, 540, 1200, lerp(380, 450, easeOut(prog(u, 0, 2))), u, 1, 0.6);
  capS(c, u, ['Earth, turned', 'into Io'], 1.9, 110); }, hookShot); }
// ---------------------------------------------------------------- shared helpers for #160–#166 (sequencing, hook title, stamps, loop-out, bodies)
const START = {}; let _acc = 0; const _sfx = [];
for (const [n, d, cues] of SCENES) { START[n] = _acc; if (_acc > 0) _sfx.push([_acc, 'air']); for (const [lt, s] of cues) _sfx.push([+(_acc + lt).toFixed(2), s]); _acc += d; }
const TOTAL = _acc;
const SHORT = { title: TITLE, duration: TOTAL, fps: 60, motionSamples: 1, sfx: _sfx, music: { bpm: 96, mode: 'cinematic', until: TOTAL - 0.1, duckAt: [] } };
const OUT = n => SCENES.find(s => s[0] === n)[1] - 0.25;
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  sequence(ctx, t, SCENES.map(([n]) => [START[n], (c, tt) => FNS[n](c, Math.max(0, tt - START[n]))]), 0.12);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  ctx.font = `800 26px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 70, 1850);
  if (typeof hudS === 'function') hudS(ctx, t);
  post(ctx, { bloom: 0.35, contrast: 1.06, saturate: 1.15, vignette: 0.25 });
}
function starsS(ctx, a = 1, n = 150, par = 0) { const r = rng(5); for (let i = 0; i < n; i++) { ctx.fillStyle = `rgba(240,245,255,${(0.4 + 0.5 * r()) * a})`; ctx.fillRect(((r() * W - par) % W + W) % W, r() * H, 2 + r() * 2, 2 + r() * 2); } }
function spaceS(ctx, par = 0) { bgSky(ctx, ['#060a2a', '#0e1848', '#162058']); starsS(ctx, 1, 150, par); }
function hookTitleS(ctx, u, out) {
  if (u > out + 0.3) return; const s = lerp(1.12, 1, easeOut(prog(u, 0, 0.25))), e = 1 - prog(u, out, out + 0.3);
  ctx.save(); ctx.globalAlpha = e; ctx.translate(540, 290); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.lineJoin = 'round';
  for (const [txt, col, sz, y, rot] of HOOK) { ctx.save(); ctx.translate(0, y); ctx.rotate(rot); ctx.font = `900 ${sz}px ${FONT}`; ctx.lineWidth = sz * 0.16; ctx.strokeStyle = 'rgba(30,10,30,0.95)'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = col; ctx.fillText(txt, 0, 0); ctx.restore(); }
  ctx.restore(); }
function stampS(ctx, u, at, out, lines, y, col = '#ffd25a', size = 96, x = 540) {
  if (u < at || u > out + 0.25) return; const p = prog(u, at, at + 0.15), s = lerp(1.6, 1, easeOut(p)), e = 1 - prog(u, out, out + 0.25);
  ctx.save(); ctx.globalAlpha = R2(p * 3) * e; ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(-0.04); ctx.textAlign = 'center'; ctx.lineJoin = 'round';
  lines.forEach((l, i) => { const sz = i ? size * 0.42 : size; ctx.font = `900 ${sz}px ${FONT}`; ctx.lineWidth = sz * 0.16; ctx.strokeStyle = 'rgba(30,10,30,0.95)'; const yy = i ? size * 0.75 : 0; ctx.strokeText(l, 0, yy); ctx.fillStyle = i ? '#ffffff' : col; ctx.fillText(l, 0, yy); });
  ctx.restore(); }
function hookIntroS(ctx, u, shot) {
  const [sx, sy] = shakeOffset(u, 0, 0.8, 14); ctx.save(); ctx.translate(sx, sy); shot(ctx, u, 1.12 - u * 0.04); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0); const f = Math.max(0, 1 - u / 0.35); if (f > 0) { ctx.fillStyle = `rgba(255,248,236,${0.8 * f})`; ctx.fillRect(0, 0, W, H); }
  scrim(ctx, 720, 0.5); hookTitleS(ctx, u, OUT('hook')); }
// final scene: first 2.1 s = fn(ctx,u), then push back into the hook shot so the short loops
function loopOutS(ctx, u, fn, shot) {
  if (u < 2.1) fn(ctx, u);
  else { const k = easeInOut(prog(u, 2.1, 3.6)); ctx.save(); shot(ctx, 0, lerp(1.3, 1.12, k)); ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0); const f = 1 - prog(u, 2.1, 2.5); if (f > 0) { ctx.fillStyle = `rgba(255,248,236,${0.7 * f})`; ctx.fillRect(0, 0, W, H); } } }
function capS(ctx, u, lines, out, size = 104) { scrim(ctx, 600, 0.55); say(ctx, u, lines, 330, 0.05, { size, out }); }
function rockS(ctx, x, y, s, seed, rot = 0, col = '#8a8090') { const r = rng(seed); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = col; ctx.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283, rr = s * (0.7 + 0.3 * r()); ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } ctx.fill();
  ctx.fillStyle = 'rgba(40,30,50,0.3)'; ctx.beginPath(); ctx.arc(s * 0.2, s * 0.1, s * 0.25, 0, 6.283); ctx.fill(); ctx.restore(); }
function fireballS(ctx, x, y, s, ang, a = 1, hot = '255,170,80') { ctx.save(); ctx.translate(x, y); ctx.rotate(ang); const g = ctx.createLinearGradient(0, 0, -s * 8, 0); g.addColorStop(0, `rgba(255,250,220,${a})`); g.addColorStop(0.3, `rgba(${hot},${0.8 * a})`); g.addColorStop(1, `rgba(${hot},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, -s); ctx.lineTo(-s * 8, 0); ctx.lineTo(0, s); ctx.arc(0, 0, s, Math.PI / 2, -Math.PI / 2, true); ctx.fill(); ctx.restore(); glow(ctx, x, y, s * 3, '255,220,160', 0.6 * a); }
// a shaded, textured body (planet / moon / nucleus), cached per look. o: { base:[r,g,b], dark:[r,g,b], sun:[x,y,z], seed, squash, heart, bands, glowCol }
const _BF = {};
function bodyS(ctx, cx, cy, R, o = {}) { const { base = [200, 180, 160], dark = [120, 100, 90], sun = [-0.5, -0.3, 0.8], seed = 1, squash = 1, heart = false, bands = 0, scale = 2.2, rot = 0 } = o;
  const key = JSON.stringify([base, dark, sun, seed, heart, bands, scale]); if (!_BF[key]) { const N = 420, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), img = g.createImageData(N, N), d = img.data;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i + 0.5) / N * 2 - 1, y = (j + 0.5) / N * 2 - 1, rr = x * x + y * y, q = (j * N + i) * 4; if (rr > 1) { d[q + 3] = 0; continue; }
      const z = Math.sqrt(1 - rr); let n = 0.5 + 0.5 * fbm(x * scale + seed, y * scale, z * scale, 4); if (bands) n = 0.5 + 0.35 * Math.sin(y * bands * 3.1 + fbm(x * 2, y * 6, z * 2 + seed, 3) * 2.5) + 0.15 * n;
      let col = [lerp(dark[0], base[0], n), lerp(dark[1], base[1], n), lerp(dark[2], base[2], n)];
      if (heart) { const hx = (x + 0.05) / 0.62, hy = (y - 0.12) / 0.62, hv = (hx * hx + hy * hy - 0.3) ** 3 - hx * hx * (-hy) ** 3; if (hv < 0 && z > 0.3) col = [248, 242, 236]; }
      const lit = Math.max(0.06, x * sun[0] + y * sun[1] + z * sun[2]); const sh = Math.min(1, lit * 1.3) * (0.85 + 0.15 * z);
      d[q] = col[0] * sh; d[q + 1] = col[1] * sh; d[q + 2] = col[2] * sh; d[q + 3] = 255; }
    g.putImageData(img, 0, 0); _BF[key] = c; }
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(1, squash); ctx.drawImage(_BF[key], -R, -R, 2 * R, 2 * R); ctx.restore(); }
// flash + expanding shock ring on a globe at (x,y)
function impactFlashS(ctx, x, y, R, dt, col = '255,230,170') { if (dt <= 0) return; glow(ctx, x, y, R * (0.3 + 1.2 * easeOut(_c(dt / 1.2))), col, 0.95 * (1 - _c(dt / 2.5)));
  ctx.strokeStyle = `rgba(255,245,220,${0.8 * (1 - _c(dt / 2))})`; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(x, y, R * 1.3 * easeOut(_c(dt / 2)) + 1, 0, 6.283); ctx.stroke(); }
const _c = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// HUD panel bottom-left: rows [[label, value, colour]]
function panelS(ctx, rows, y = 1600) { ctx.save(); ctx.fillStyle = 'rgba(30,10,30,0.72)'; roundRect(ctx, 50, y, 680, 70 + rows.length * 70, 18); ctx.fill();
  rows.forEach(([a, b, col], i) => { ctx.font = `800 26px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = '#ffd0a8'; ctx.fillText(a, 80, y + 60 + i * 72); ctx.textAlign = 'right'; ctx.font = `900 46px ${FONT}`; ctx.fillStyle = col || '#fff'; ctx.fillText(b, 700, y + 64 + i * 72); }); ctx.restore(); }
const zoomB = (ctx, k, cx = W / 2, cy = H / 2) => { ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy); };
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
