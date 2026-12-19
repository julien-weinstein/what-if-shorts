// ================================================================ What if Earth stopped spinning? — scenes (16:9). Each: v_<name>(ctx, u, d), u = local seconds.
// Numbers (worked out in sim/oceans.py and below; R = 6371 km, ω = 7.292e-5 rad/s, g = 9.81):
//   ground speed v = ωR·cosφ: equator 465 m/s = 1,674 km/h (speed of sound ~1,235 km/h → supersonic below ~42° latitude); London 1,042, New York 1,269, 80° 291 km/h.
//   rotational energy ½Iω² with I = 8.0e37 kg m² → 2.1e29 J = 9.3 min of the Sun's 3.83e26 W. Strongest measured tornado wind ~480 km/h (Bridge Creek 1999 radar) → 1,674 is >3×.
//   stagnation heating of air ΔT = v²/2cp = 465²/2010 ≈ 108 K (upper bound). Ocean KE ≈ ½·1.4e21 kg·⟨v²⟩ ≈ 1e26 J ≈ 230× Chicxulub (4.2e23 J) → ~15–18 K if all of it heats the ocean.
//   equatorial bulge 21.4 km in radius (43 km in diameter). New sea surface after the water settles: C − 11.0 km·cos²φ with C = 6,842 m (volume conserved over real
//   bathymetry, AWS Terrain Tiles): equator −4,158 m, poles +6,842 m, crossing today's level at ~38° (Athens). City results: sim/oceans.py output.
//   Equatorial air pressure ≈ exp(−4158/8400) ≈ 61% of today. No rotation → no Coriolis force → no hurricanes. High tide every half lunar sidereal month ≈ 13.7 days.
//   Solar day = 1 year (the planet still orbits). Geostationary satellites drift west across the sky once per sidereal day. Dynamo weakening: hedged ("could").
const VTITLE = 'What if Earth stopped spinning?';
// HUD clock: seconds after the stop for each scene window (null = no HUD)
const HUDT = { jolt: [0, 1.5], launch: [0, 4], wind: [4, 40], shock: [40, 90], scour: [90, 600], heat: [600, 3600], poles: [3600, 7200],
  surge: [900, 7200], coasts: [3600, 14400], waves: [7200, 86400], warm: [86400, 2.6e6], bulge: [2.6e6, 3e6], flow: [86400, 5e6], map: [5e6, 6e6], cities: [6e6, 7e6],
  ice: [7e6, 7.5e6], peaks: [7.5e6, 8e6], newland: [8e6, 8.5e6], thin: [8.5e6, 9e6], year: [0, 3.15e7], storm: [1e7, 1.2e7], loop: [1.2e7, 1.4e7], sky: [1.4e7, 1.5e7],
  field: [1.5e7, 1.6e7], toll: [3600, 86400], planes: [60, 1800], survive: [86400, 4e6], after: [3.15e7, 3.3e7], last: [3.3e7, 3.4e7] };
function fmtT(s) { if (s < 60) return `T + ${Math.floor(s)} SEC`; if (s < 3600) return `T + ${Math.floor(s / 60)} MIN`; if (s < 86400) return `T + ${Math.floor(s / 3600)} HR`;
  if (s < 86400 * 60) { const d = Math.floor(s / 86400); return `T + ${d} DAY${d > 1 ? 'S' : ''}`; } const m = Math.floor(s / 2.63e6); return `T + ${m} MONTHS`; }
function HUD(ctx, t) { const s = sceneAt(t), w = HUDT[s.name]; if (!w) return; const sec = lerp(w[0], w[1], Math.min(1, (t - s.start) / s.dur));
  const ch = s.chapter, lines = [["EARTH'S SPIN", 'STOPPED']];
  if (ch === 'stop' || ch === 'water' || s.name === 'planes') lines.push(['WIND AT EQUATOR', 'UP TO 1,674 KM/H']);
  if (ch === 'drain') lines.push(['SEA LEVEL, EQUATOR', '−4.2 KM'], ['SEA LEVEL, POLES', '+6.8 KM']);
  if (ch === 'day' || ch === 'end' || s.name === 'after') lines.push(['ONE DAY LASTS', '1 YEAR']);
  const x = W - 560, y = 40, h = 76 + lines.length * 44; ctx.save(); ctx.fillStyle = 'rgba(8,10,40,0.62)'; roundRect(ctx, x, y, 520, h, 18); ctx.fill();
  ctx.font = `900 46px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = '#ffd25a'; ctx.fillText(fmtT(sec), x + 24, y + 58);
  lines.forEach(([a, b], i) => { ctx.font = `800 20px ${FONT}`; ctx.fillStyle = '#bfe6ff'; ctx.textAlign = 'left'; ctx.fillText(a, x + 24, y + 104 + i * 44); ctx.font = `900 ${b.length > 18 ? 22 : 28}px ${FONT}`; ctx.fillStyle = '#fff'; ctx.textAlign = 'right'; ctx.fillText(b, x + 496, y + 106 + i * 44); });
  ctx.restore(); }
const CHAPTER = { spin: 'THE SPIN', stop: 'THE STOP', water: 'THE OCEANS', drain: 'THE GREAT DRAINING', day: 'ONE DAY, ONE YEAR', toll: 'WHO SURVIVES', end: 'THE STILL EARTH' };
const SFX = { jolt: [[0, 'boom'], [0, 'roar:6']], title: [[0.1, 'swell:4'], [2.4, 'impact']], speed: [[0.3, 'air:8']], latitudes: [[0.5, 'swell:6']], impossible: [[0.5, 'rumble:6'], [9, 'impact']],
  bulge0: [[0.5, 'air:6']], launch: [[0.2, 'boom'], [0.3, 'roar:6']], wind: [[0.2, 'roar:10']], shock: [[0.6, 'boom'], [0.8, 'roar:8']], scour: [[0.3, 'roar:6'], [2, 'impact']],
  heat: [[0.4, 'rumble:7']], poles: [[0.3, 'air:8']], surge: [[0.3, 'roar:8']], coasts: [[0.4, 'drawback:3'], [6, 'roar:5']], waves: [[0.4, 'roar:10'], [4, 'boom']],
  warm: [[0.4, 'swell:6']], bulge: [[0.3, 'air:8']], flow: [[0.4, 'rumble:8']], map: [[0.4, 'swell:8']], cities: [[0.5, 'rumble:8']], ice: [[0.5, 'rumble:6'], [5, 'impact']],
  peaks: [[0.5, 'swell:8']], newland: [[0.5, 'air:8']], thin: [[0.4, 'air:8'], [3, 'heart:5']], year: [[0.4, 'swell:8']], storm: [[0.5, 'rumble:8']], loop: [[0.4, 'air:10']],
  sky: [[0.4, 'air:8']], field: [[0.5, 'swell:6']], toll: [[0.5, 'heart:8']], planes: [[0.3, 'air:8']], survive: [[0.4, 'rumble:6']], after: [[0.5, 'swell:8']], last: [[0.5, 'swell:10'], [14, 'boom']] };
const KMH = lat => Math.round(1674 * Math.cos(lat * Math.PI / 180));
const SUNV = [-0.62, -0.25, 0.74];

// ---------------------------------------------------------------- shared shots
function dawnSky(ctx, a = 0) { bgSky(ctx, [mixHex('#ff9a6a', '#6a7aa8', a), mixHex('#ffc890', '#9aa8c8', a), mixHex('#ffe8c0', '#c8c8d0', a)]); }
// a street at ground level; `hitT` = local time the stop happens (everything loose flies east = right)
function streetShot(ctx, u, hitT, o = {}) { const dt = Math.max(0, u - hitT), base = 860, [sx, sy] = shakeOffset(u, hitT, 2.5, 26);
  ctx.save(); ctx.translate(sx, sy); dawnSky(ctx, prog(dt, 0, 2) * 0.7);
  ctx.fillStyle = '#c8a898'; ctx.beginPath(); ctx.arc(1500, 360, 70, 0, 6.283); ctx.fill(); glow(ctx, 1500, 360, 260, '255,220,170', 0.5);
  mountainsS(ctx, 640, 4, '#a88aa0', 140);
  cityLayer(ctx, u, { base: 700, seed: 21, hMin: 120, hMax: 360, wMin: 50, wMax: 110, gap: 6, col: '#8a7aa0', win: 'rgba(255,230,180,0.5)', winP: 0.3, ws: 5, hit: x => hitT + 0.5 + x / W * 0.6, dir: 1 });
  cityLayer(ctx, u, { base: base, seed: 9, hMin: 200, hMax: 620, wMin: 90, wMax: 180, gap: 14, col: '#5a4a78', win: 'rgba(255,220,160,0.6)', winP: 0.35, ws: 7, hit: x => hitT + 0.15 + x / W * 0.4, dir: 1 });
  ctx.fillStyle = '#4a4058'; ctx.fillRect(-60, base, W + 120, H - base + 60); ctx.fillStyle = '#e8d8a0'; for (let x = -((dt * 1400) % 160); x < W; x += 160) ctx.fillRect(x, base + 110, 80, 10);
  // trees and lamp posts bend and snap
  for (let i = 0; i < 7; i++) { const x = 120 + i * 290, b = _cl(dt * 2.2 - i * 0.05); if (b < 1) treeT(ctx, x, base + 30, 220, b * 0.9); else { const fl = dt - 0.45; ctx.save(); ctx.translate(x + fl * 1800, base - 120 - fl * 260 + fl * fl * 300); ctx.rotate(fl * 6); treeT(ctx, 0, 110, 220, 0); ctx.restore(); } }
  // cars, rocks and debris thrown east
  const r = rng(31); for (let i = 0; i < 9; i++) { const x0 = -200 + r() * 2000, y0 = base + 70 + r() * 120, sp = 1700 + r() * 1300, col = CARCOL[i % CARCOL.length];
    const x = x0 + dt * sp, y = y0 - dt * (200 + r() * 400) + dt * dt * 420; if (x < W + 300) carSide(ctx, x, y, 0.9 + r() * 0.4, col, dt * (2 + r() * 4), 1); }
  for (let i = 0; i < 60; i++) { const x = r() * W + dt * (2400 + r() * 2000), y = base + r() * 200 - dt * r() * 600 + dt * dt * 300; if (dt > 0 && x < W + 50) rock(ctx, x % (W + 200), y, 6 + r() * 16, dt * 9 * r(), r() < 0.5 ? '#8a7a6a' : '#6a5a70'); }
  if (dt > 0) { ctx.save(); ctx.globalAlpha = _cl(dt * 2) * 0.7; windLines(ctx, u, 70, 3, 4200, 0.6); ctx.restore(); ctx.save(); ctx.globalAlpha = 0.45; dustBlast(ctx, -100, base, dt * 0.6, 5, { n: 12, spread: 1400, up: 300, col: '#c8a890', life: 5 }); ctx.restore(); }
  ctx.restore(); const f = Math.max(0, 1 - Math.abs(u - hitT) / 0.25); if (f) { ctx.fillStyle = `rgba(255,250,240,${0.6 * f})`; ctx.fillRect(0, 0, W, H); } }

// ---------------------------------------------------------------- COLD OPEN
function v_jolt(ctx, u, d) { streetShot(ctx, u + 0.2, 0.2); stampL(ctx, u, 0.9, d - 0.3, ['1,674 KM/H', 'everything not bolted down flies east'], 1380, 430, '#ffd25a', 130); }
function v_title(ctx, u, d) { spaceL(ctx, 1, u * 6); const stop = 2.4, rot = u < stop ? -u * 140 : -stop * 140, [sx, sy] = shakeOffset(u, stop, 1.4, 14);
  ctx.save(); ctx.translate(sx, sy); spinGlobe(ctx, 1240, 640, 400, rot + 60, 12, { k: 0, sun: SUNV }); ctx.restore();
  if (u < stop) { ctx.save(); ctx.globalAlpha = 0.35; ctx.strokeStyle = '#bfe6ff'; ctx.lineWidth = 6; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.ellipse(1240, 640, 470 + i * 26, 90 + i * 8, 0, 0.2 + i, 1.4 + i); ctx.stroke(); } ctx.restore(); }
  ctx.fillStyle = 'rgba(10,8,40,0.35)'; ctx.fillRect(0, 0, W, H);
  outlined(ctx, 'WHAT IF EARTH', 560, 380, 104, '#ffffff'); outlined(ctx, 'STOPPED', 560, 540, 190, '#ffd25a'); outlined(ctx, 'SPINNING?', 560, 710, 170, '#ffd25a');
  if (u > stop) stampL(ctx, u, stop, d, ['0 KM/H', ''], 1240, 1010, '#9ad8ff', 70); }

// ---------------------------------------------------------------- THE SPIN
function v_speed(ctx, u, d) { spaceL(ctx, 1, u * 4); const lon0 = 20 - u * 6, R = 430; spinGlobe(ctx, 760, 560, R, lon0, 8, { k: 0, sun: SUNV });
  // the equator, with a runner dot travelling round
  const v = gView(lon0, 8); ctx.strokeStyle = 'rgba(255,210,90,0.9)'; ctx.lineWidth = 5; ctx.beginPath(); let on = false;
  for (let lo = -180; lo <= 180; lo += 3) { const [x, y, z] = v(lo, 0); if (z > 0) { on ? ctx.lineTo(760 + x * R, 560 + y * R) : ctx.moveTo(760 + x * R, 560 + y * R); on = true; } else on = false; } ctx.stroke();
  const [x, y] = v(lon0, 0); glow(ctx, 760 + x * R, 560 + y * R, 50, '255,220,120', 0.9);
  const k = easeOut(prog(u, 0.5, 3)); label(ctx, 'EQUATOR', 1220, 380, 34, '#ffd25a');
  outlined(ctx, `${Math.round(40075 * k).toLocaleString('en-US')} KM`, 1480, 520, 96, '#fff'); label(ctx, 'every 24 hours', 1480, 580, 34, '#bfe6ff', 'center');
  stampL(ctx, u, 4, d, ['1,674 KM/H', 'at the equator, right now'], 1480, 800, '#ffd25a', 120); }
function v_latitudes(ctx, u, d) { spaceL(ctx, 0.8); const lon0 = -20 + u * 1.5, lat0 = 22, R = 460, cx = 700, cy = 560; spinGlobe(ctx, cx, cy, R, lon0, lat0, { k: 0, sun: SUNV, night: 0.4 });
  const v = gView(lon0, lat0); ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); ctx.globalAlpha = 0.28 * easeOut(prog(u, 6, 7.5)); ctx.fillStyle = '#ffd25a';
  for (let la = -41.6; la < 41.6; la += 1.2) for (let lo = -180; lo < 180; lo += 2.4) { const [x, y, z] = v(lo, la); if (z > 0) ctx.fillRect(cx + x * R - 7, cy + y * R - 7, 14, 14); } ctx.restore();
  const pins = [['London', -0.1, 51.5, 0.8], ['New York', -74, 40.7, 2.2], ['Rome', 12.5, 41.9, 5.8], ['Lagos', 3.4, 6.45, 7], ['Rio', -43.2, -22.9, 7.6]];
  for (const [n, lo, la, at] of pins) { if (u < at) continue; const [x, y, z] = v(lo, la); if (z < 0.1) continue; const px = cx + x * R, py = cy + y * R, a = _cl((u - at) * 3);
    ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(px, py, 9, 0, 6.283); ctx.fill(); label(ctx, `${n} ${KMH(la).toLocaleString('en-US')} km/h`, px + 16, py - 12, 30); ctx.restore(); }
  if (u > 6) { outlined(ctx, 'FASTER THAN SOUND', 1520, 560, 72, '#ffd25a'); label(ctx, 'everywhere in the yellow band', 1520, 620, 34, '#fff', 'center'); label(ctx, '(speed of sound ≈ 1,235 km/h)', 1520, 670, 28, '#bfe6ff', 'center'); } }
function v_impossible(ctx, u, d) { spaceL(ctx, 1); sunDisc(ctx, 280, 540, 170); const k = prog(u, 0.6, 6);
  spinGlobe(ctx, 1380, 560, 280, -u * 25 * (1 - easeInOut(prog(u, d - 6, d - 2))), 10, { k: 0, sun: [-0.9, 0, 0.45] });
  ctx.fillStyle = 'rgba(8,10,40,0.6)'; roundRect(ctx, 560, 860, 820, 120, 18); ctx.fill(); ctx.fillStyle = '#ffd25a'; roundRect(ctx, 580, 900, 780 * easeOut(k), 44, 12); ctx.fill();
  label(ctx, `SUN'S TOTAL OUTPUT: ${Math.round(9 * easeOut(k))} MIN`, 580, 890, 28, '#fff');
  stampL(ctx, u, 3, d - 6.2, ['2 × 10²⁹ J', 'energy in Earth\'s spin'], 970, 300, '#ffd25a', 100);
  if (u > d - 5.5) { outlined(ctx, 'HYPOTHETICAL', 970, 220, 46, '#9ad8ff'); stampL(ctx, u, d - 3.2, d, ['STOP.', 'instantly'], 1380, 300, '#9ad8ff', 120); } }
function v_bulge0(ctx, u, d) { spaceL(ctx, 0.7); const k = easeInOut(prog(u, 0.5, 3)), R = 360, cx = 900, cy = 560, sq = 1 + 0.14 * k;  // bulge exaggerated ~40× for the eye
  ctx.save(); ctx.translate(cx, cy); ctx.scale(sq, 1 / sq); spinGlobe(ctx, 0, 0, R, -u * 8, 0, { k: 0, sun: SUNV, halo: false }); ctx.restore();
  ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.setLineDash([12, 10]); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
  for (const s of [-1, 1]) { const x0 = cx + s * R * sq; ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x0 + s * 20, cy); ctx.lineTo(x0 + s * (60 + 40 * k), cy); ctx.stroke();
    ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.moveTo(x0 + s * (90 + 40 * k), cy); ctx.lineTo(x0 + s * (55 + 40 * k), cy - 22); ctx.lineTo(x0 + s * (55 + 40 * k), cy + 22); ctx.fill(); }
  stampL(ctx, u, 2.4, d, ['+43 KM', 'wider at the equator'], 1580, 300, '#ffd25a', 96); label(ctx, 'bulge exaggerated for clarity', 900, 1000, 26, 'rgba(255,255,255,0.7)', 'center'); }

// ---------------------------------------------------------------- THE STOP
function v_launch(ctx, u, d) { // countryside, side view: trees, cars, boulders thrown east
  const dt = Math.max(0, u - 0.3), [sx, sy] = shakeOffset(u, 0.3, 3, 30); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#7ab8f0', '#a8d4f8', '#e8f4ff']);
  mountainsS(ctx, 640, 8, '#8aa8c8', 160); ctx.fillStyle = '#7ac860'; ctx.fillRect(-60, 640, W + 120, H); ctx.fillStyle = '#5aa848'; ctx.fillRect(-60, 760, W + 120, H);
  ctx.fillStyle = '#6a6a78'; ctx.fillRect(-60, 860, W + 120, 90);
  const r = rng(44); for (let i = 0; i < 14; i++) { const x = r() * W, b = _cl(dt * 1.6 - r() * 0.4), s = 140 + r() * 160; if (b < 0.95) treeT(ctx, x, 700 + r() * 60, s, b); else { const f = dt - 0.6; ctx.save(); ctx.translate(x + f * 2200, 640 - f * 300 + f * f * 200); ctx.rotate(f * 5); treeT(ctx, 0, 0, s, 0); ctx.restore(); } }
  for (let i = 0; i < 5; i++) { const x = 200 + i * 380 + dt * (2000 + i * 300), y = 930 - dt * 260 + dt * dt * 300; carSide(ctx, x, y, 1.1, CARCOL[i], dt * 3, 1); }
  for (let i = 0; i < 26; i++) { const x = r() * W + dt * (1200 + r() * 1800), y = 800 + r() * 200 - dt * 200 * r() + dt * dt * 120; rock(ctx, x, y, 16 + r() * 40, dt * 4 * r()); }
  // a river sloshing east out of its bed
  ctx.fillStyle = '#4aa8e8'; ctx.beginPath(); ctx.moveTo(-60, 780); for (let x = -60; x <= W + 60; x += 40) ctx.lineTo(x, 780 - Math.max(0, Math.sin((x - dt * 1600) / 300)) * 90 * _cl(dt)); ctx.lineTo(W + 60, 830); ctx.lineTo(-60, 830); ctx.fill();
  if (dt > 0) { ctx.globalAlpha = 0.6; windLines(ctx, u, 60, 8, 3800, 0.6); ctx.globalAlpha = 1; } ctx.restore();
  stampL(ctx, u, 1.2, d, ['EAST', 'at the speed the ground just had'], 1400, 300, '#ffd25a', 130);
  ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.moveTo(1780, 440); ctx.lineTo(1720, 400); ctx.lineTo(1720, 480); ctx.fill(); }
function v_wind(ctx, u, d) { // the wall of air: dust front rolling over a plain toward a city
  bgSky(ctx, ['#8a9ac0', '#c0b8b0', '#e0d0b8']); const fx = lerp(-300, 1500, easeIn2(prog(u, 0, d * 0.8))), [sx, sy] = shakeOffset(u, d * 0.3, d, 14);
  ctx.save(); ctx.translate(sx, sy); mountainsS(ctx, 700, 2, '#9a8aa0', 120);
  cityLayer(ctx, u, { base: 760, seed: 77, hMin: 80, hMax: 300, wMin: 40, wMax: 90, gap: 6, col: '#6a6a8a', win: 'rgba(255,240,200,0.4)', winP: 0.3, ws: 4, x0: 900, x1: 2000, hit: x => (x + 300) / 1800 * d * 0.8 / 1, dir: 1 });
  ctx.fillStyle = '#b8a078'; ctx.fillRect(-60, 760, W + 120, H);
  const g = ctx.createLinearGradient(fx - 900, 0, fx + 120, 0); g.addColorStop(0, 'rgba(150,120,100,0.95)'); g.addColorStop(0.85, 'rgba(180,150,120,0.9)'); g.addColorStop(1, 'rgba(200,170,140,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-100, H); ctx.lineTo(-100, 0); ctx.lineTo(fx - 200, 0); for (let y = 0; y <= H; y += 60) ctx.lineTo(fx + Math.sin(y / 70 + u * 3) * 60 + (y / H) * 120, y); ctx.lineTo(-100, H); ctx.fill();
  for (let i = 0; i < 18; i++) puff(ctx, fx - 40 + Math.sin(i * 7) * 50, 80 + i * 60, 90 + (i % 3) * 30, '#c0a888', 0.8);
  ctx.save(); ctx.beginPath(); ctx.rect(-100, 0, fx, H); ctx.clip(); windLines(ctx, u, 80, 12, 4000, 0.4); ctx.restore(); ctx.restore();
  stampL(ctx, u, 1.5, d, ['1,674 KM/H', '3× the strongest tornado ever measured'], 1380, 300, '#ffd25a', 120); }
function v_shock(ctx, u, d) { // supersonic flow: shock fronts stacking up on a hillside (schlieren-style view)
  bgSky(ctx, ['#2a3a6a', '#3a4a7a', '#5a6a9a']); const hx = 1180; ctx.fillStyle = '#4a3a5a'; ctx.beginPath(); ctx.moveTo(600, H); ctx.quadraticCurveTo(hx, 380, 1700, H); ctx.fill();
  const k = prog(u, 0.6, 1.6); for (let i = 0; i < 7; i++) { const a = _cl(k * 7 - i), x = hx - 560 + i * 18; if (a <= 0) continue; ctx.strokeStyle = `rgba(255,230,160,${0.75 * a * (1 - i / 9)})`; ctx.lineWidth = 8 - i;
    ctx.beginPath(); ctx.moveTo(x - 420, H); ctx.quadraticCurveTo(x + 40, 620, hx - 40 + i * 4, 380 + i * 6); ctx.stroke(); }
  windLines(ctx, u, 90, 14, 4200, 0.5, 0, 900, '200,220,255');
  const p = _cl((u - 0.6) * 2); glow(ctx, hx - 520, 760, 420 * p, '255,210,140', 0.35 * p);
  // pressure jump readout
  ctx.fillStyle = 'rgba(8,10,40,0.6)'; roundRect(ctx, 80, 640, 520, 300, 18); ctx.fill(); label(ctx, 'AIR PRESSURE AT THE HILL', 110, 690, 26, '#bfe6ff');
  const bars = 40; for (let i = 0; i < bars; i++) { const x = 110 + i * 11, jump = i > 22 ? 1 : 0, hh = 40 + jump * 140 * _cl((u - 0.6) * 3); ctx.fillStyle = jump ? '#ffd25a' : '#8ad8ff'; ctx.fillRect(x, 920 - hh, 8, hh); }
  label(ctx, 'shock front', 380, 740, 26, '#ffd25a'); stampL(ctx, u, 1.2, d, ['SONIC BOOM', 'that never stops'], 1380, 260, '#ffd25a', 120); }
function v_scour(ctx, u, d) { // aerial: a forest flattening and a town stripped, all pointing east
  bgSky(ctx, ['#6a8a5a', '#5a7a4a', '#4a6a3a']); const fx = lerp(-200, 2400, prog(u, 0.2, d * 0.7)), r = rng(5);
  ctx.save(); ctx.translate(CX, CY); ctx.rotate(-0.12); ctx.translate(-CX, -CY);
  for (let i = 0; i < 520; i++) { const x = r() * (W + 400) - 200, y = r() * (H + 200) - 100, s = 16 + r() * 18, hit = x < fx;
    if (!hit) { ctx.fillStyle = mixHex('#2f7a3a', '#4aa04a', r()); ctx.beginPath(); ctx.arc(x, y, s, 0, 6.283); ctx.fill(); }
    else { ctx.strokeStyle = '#7a5a3a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + s * 2.4, y + s * 0.2); ctx.stroke(); ctx.fillStyle = 'rgba(70,120,60,0.7)'; ctx.beginPath(); ctx.ellipse(x + s * 2.8, y + s * 0.2, s * 0.9, s * 0.5, 0, 0, 6.283); ctx.fill(); } }
  // town blocks: roofs peeled to bare frames
  for (let i = 0; i < 40; i++) { const x = 1100 + (i % 8) * 90, y = 300 + Math.floor(i / 8) * 110, hit = x < fx; ctx.fillStyle = hit ? '#8a8078' : CARCOL[i % 7]; ctx.fillRect(x, y, 60, 60);
    if (hit) { ctx.strokeStyle = '#5a5050'; ctx.lineWidth = 3; ctx.strokeRect(x + 6, y + 6, 48, 48); ctx.beginPath(); ctx.moveTo(x + 6, y + 30); ctx.lineTo(x + 54, y + 30); ctx.moveTo(x + 30, y + 6); ctx.lineTo(x + 30, y + 54); ctx.stroke(); }
    else { ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(x + 30, y, 30, 60); } }
  ctx.fillStyle = 'rgba(190,160,120,0.5)'; ctx.fillRect(-200, -100, fx + 200, H + 200); ctx.restore();
  windLines(ctx, u, 50, 22, 3600, 0.35); stampL(ctx, u, 2, d, ['FORESTS FLATTENED', 'buildings stripped to the frame'], 1300, 860, '#ffd25a', 74); }
function v_heat(ctx, u, d) { // thermal camera: windward faces glowing
  const k = easeOut(prog(u, 0.3, 4)); bgSky(ctx, ['#1a0a3a', '#2a1050', '#3a1a60']);
  const r = rng(9); for (let l = 0; l < 3; l++) { const base = 640 + l * 150; ctx.fillStyle = ['#3a2a7a', '#4a2a8a', '#5a2a9a'][l]; ctx.beginPath(); ctx.moveTo(-50, H);
    let x = -50; ctx.lineTo(x, base); while (x < W + 50) { const w = 180 + r() * 220, top = base - 120 - r() * 220; ctx.lineTo(x + w * 0.6, top); ctx.lineTo(x + w, base - r() * 40); x += w; } ctx.lineTo(W + 50, H); ctx.fill(); }
  // hot windward (west) faces: false-colour gradient
  const r2 = rng(9); for (let l = 0; l < 3; l++) { const base = 640 + l * 150; let x = -50; while (x < W + 50) { const w = 180 + r2() * 220, top = base - 120 - r2() * 220; r2();
    const g = ctx.createLinearGradient(x, base, x + w * 0.6, top); g.addColorStop(0, 'rgba(255,90,40,0)'); g.addColorStop(1, `rgba(255,${200 - 80 * k},60,${0.85 * k})`); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, base); ctx.lineTo(x + w * 0.6, top); ctx.lineTo(x + w * 0.45, base); ctx.fill(); x += w; } }
  for (let i = 0; i < 16; i++) { const x = (i * 137) % W, y = 700 + (i * 53) % 300, a = _cl((u - 2 - i * 0.15) * 2); if (a > 0) { glow(ctx, x, y, 90, '255,170,60', 0.8 * a); puff(ctx, x + (u - 2) * 120, y - 60 - (u - 2) * 40, 50 + 30 * a, '#5a4a6a', 0.5 * a); } }
  windLines(ctx, u, 40, 2, 3600, 0.3, 0, 700, '255,200,160');
  ctx.fillStyle = 'rgba(8,10,40,0.7)'; roundRect(ctx, 80, 80, 400, 70, 14); ctx.fill(); label(ctx, '● THERMAL VIEW', 104, 128, 30, '#ff9a6a');
  stampL(ctx, u, 1.5, d, [`+${Math.round(100 * k)} °C`, 'air slamming into slopes heats up'], 1380, 320, '#ffd25a', 130); }
function v_poles(ctx, u, d) { // looking down on the North Pole: wind arrows grow with distance from the pole
  spaceL(ctx, 0.8); const R = 470, cx = 820, cy = 560; spinGlobe(ctx, cx, cy, R, 0, 90, { k: 0, sun: [0.3, -0.2, 0.93], night: 0.3 }); const v = gView(0, 90);
  for (const la of [80, 70, 60, 50]) for (let lo = 0; lo < 360; lo += 30) { const [x, y, z] = v(lo, la), [x2, y2] = v(lo + 4, la), px = cx + x * R, py = cy + y * R, dx = (x2 - x) * R, dy = (y2 - y) * R, L = Math.hypot(dx, dy) || 1;
    const len = KMH(la) / 18 * easeOut(prog(u, 0.4, 2.5)), ux = dx / L, uy = dy / L; ctx.strokeStyle = la === 80 ? '#9ad8ff' : '#ffd25a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px + ux * len, py + uy * len); ctx.stroke(); }
  glow(ctx, cx, cy, 90, '200,240,255', 0.6); label(ctx, 'NORTH POLE: CALM', cx, cy + 10, 30, '#fff', 'center');
  const [x8, y8] = v(135, 80); label(ctx, '80°N', cx + x8 * R - 30, cy + y8 * R, 28, '#9ad8ff');
  stampL(ctx, u, 2, d, ['~290 KM/H', 'at 80° north: "only" a hurricane'], 1560, 320, '#9ad8ff', 100); }

// ---------------------------------------------------------------- THE OCEANS
function v_surge(ctx, u, d) { // orbital: every ocean sloshing east
  spaceL(ctx, 0.8); const lon0 = -150 + u * 3, R = 470, cx = 860, cy = 560; spinGlobe(ctx, cx, cy, R, lon0, 10, { k: 0, sun: SUNV, night: 0.4 }); const v = gView(lon0, 10);
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); const r = rng(3);
  for (let i = 0; i < 260; i++) { const la = -60 + r() * 120, lo = -180 + r() * 360, ph = (u * 0.8 + r()) % 1; const ll = lo + ph * 25, [x, y, z] = v(ll, la), c = Math.floor((90 - la) * 4) * 1440 + Math.floor((ll + 540) % 360 * 4);
    if (z < 0.05 || SPIN.z()[c] >= 0) continue; const [x2, y2] = v(ll + 6, la); ctx.strokeStyle = `rgba(220,245,255,${0.7 * z * Math.sin(ph * Math.PI)})`; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(cx + x * R, cy + y * R); ctx.lineTo(cx + x2 * R, cy + y2 * R); ctx.stroke(); }
  ctx.restore(); stampL(ctx, u, 1.5, d, ['460 M/S', 'the whole ocean, moving east'], 1560, 320, '#9ad8ff', 110); }
function v_coasts(ctx, u, d) { // split screen: west-facing coast hit, east-facing coast drained
  const k = easeOut(prog(u, 0.4, 4)); ctx.save(); ctx.beginPath(); ctx.rect(0, 0, CX - 4, H); ctx.clip(); bgSky(ctx, ['#5a7ab0', '#8aa8d0', '#c8d8e8']);
  sea(ctx, u, 640, ['#2a7ac0', '#1a4a8a']); ctx.translate(-480, 0); waveWall(ctx, u, lerp(-200, 900, k), 900, 120 + 480 * k, 5, '#2a8ac8'); ctx.translate(480, 0);
  ctx.fillStyle = '#5a5a7a'; ctx.fillRect(760, 520, 200, 380); cityLayer(ctx, u, { base: 900, seed: 3, hMin: 80, hMax: 300, wMin: 30, wMax: 60, gap: 4, col: '#6a6a8a', x0: 720, x1: 960, win: 'rgba(255,240,200,0.4)', winP: 0.3, ws: 3, hit: () => 2.6, dir: 1 });
  outlined(ctx, 'WEST-FACING COAST', 480, 330, 56, '#ffd25a'); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.rect(CX + 4, 0, CX, H); ctx.clip(); bgSky(ctx, ['#5a7ab0', '#8aa8d0', '#c8d8e8']); ctx.translate(CX, 0);
  ctx.fillStyle = '#d8c08a'; ctx.fillRect(0, 640, CX, H); const sx = lerp(300, 960, k); const g = ctx.createLinearGradient(0, 640, 0, H); g.addColorStop(0, '#2a7ac0'); g.addColorStop(1, '#1a4a8a'); ctx.fillStyle = g; ctx.fillRect(sx, 640, CX, H);
  ctx.fillStyle = '#b8a070'; for (let i = 0; i < 12; i++) ctx.fillRect(300 + i * 50, 700 + (i % 3) * 60, 30, 8);
  for (let i = 0; i < 4; i++) { const bx = 360 + i * 140, by = 760 + (i % 2) * 80, tilt = (i % 2 ? 0.25 : -0.3) * k; ctx.save(); ctx.translate(bx, by); ctx.rotate(tilt); ctx.fillStyle = '#f4f4f4'; ctx.beginPath(); ctx.moveTo(-60, 0); ctx.lineTo(60, 0); ctx.lineTo(40, 24); ctx.lineTo(-40, 24); ctx.fill(); ctx.fillStyle = '#e63946'; ctx.fillRect(-6, -60, 6, 60); ctx.restore(); }
  ctx.fillStyle = '#7a8a6a'; ctx.fillRect(0, 520, 260, 120); cityLayer(ctx, u, { base: 640, seed: 6, hMin: 60, hMax: 220, wMin: 30, wMax: 60, gap: 4, col: '#6a6a8a', x0: 0, x1: 260, win: 'rgba(255,240,200,0.4)', winP: 0.3, ws: 3 });
  outlined(ctx, 'EAST-FACING COAST', 420, 330, 56, '#9ad8ff'); if (u > 3) label(ctx, 'the sea runs away from the shore', 420, 390, 32, '#fff', 'center'); ctx.restore();
  ctx.fillStyle = '#fff'; ctx.fillRect(CX - 4, 0, 8, H); }
function v_waves(ctx, u, d) { // a wave climbing a mountain range
  const k = easeInOut(prog(u, 0.3, d - 1)), [sx, sy] = shakeOffset(u, 3.5, 3, 22); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#4a6a9a', '#7a9ac0', '#b8c8d8']);
  ctx.fillStyle = '#7a6a8a'; ctx.beginPath(); ctx.moveTo(500, H); ctx.lineTo(1100, 260); ctx.lineTo(1300, 340); ctx.lineTo(1500, 200); ctx.lineTo(2000, 600); ctx.lineTo(2000, H); ctx.fill(); ctx.fillStyle = '#f0f4ff'; ctx.beginPath(); ctx.moveTo(1040, 340); ctx.lineTo(1100, 260); ctx.lineTo(1160, 330); ctx.fill();
  cityLayer(ctx, u, { base: 1000, seed: 12, hMin: 40, hMax: 160, wMin: 30, wMax: 60, gap: 4, col: '#8a8aa8', x0: 150, x1: 900, win: 'rgba(255,240,200,0.4)', winP: 0.3, ws: 3, hit: x => 0.5 + x / 900 * 2, dir: 1 });
  const top = lerp(1000, 330, k), front = lerp(-200, 1180, k); ctx.fillStyle = '#2a7ab8'; ctx.beginPath(); ctx.moveTo(-100, H); ctx.lineTo(-100, top + 60);
  for (let x = -100; x <= front; x += 30) ctx.lineTo(x, top + 60 + Math.sin(x / 90 + u * 4) * 16 + (x - front) * -0.04); ctx.lineTo(front + 60, top + 80 + (1000 - top) * 0.3); ctx.lineTo(front - 100, H); ctx.fill();
  for (let i = 0; i < 14; i++) puff(ctx, front - i * 60 + Math.sin(i) * 20, top + 40 - Math.abs(Math.sin(i * 3)) * 70, 50 + (i % 3) * 20, '#e8f4ff', 0.8);
  ctx.restore(); stampL(ctx, u, 1.8, d, ['230×', 'the energy of the dinosaur-killing impact'], 600, 260, '#ffd25a', 150);
  if (u > 5) label(ctx, 'run-up: kilometers high', 600, 470, 34, '#fff', 'center'); }
function v_warm(ctx, u, d) { // the sea turning warm: ocean cross-section with a thermometer
  const k = easeInOut(prog(u, 0.5, d - 1)); bgSky(ctx, [mixHex('#6a9ad0', '#c8a0a0', k), mixHex('#9ac0e0', '#e0b8a0', k), '#e8e0d0']);
  const g = ctx.createLinearGradient(0, 380, 0, H); g.addColorStop(0, mixHex('#2a7ac0', '#3aa0a8', k)); g.addColorStop(1, mixHex('#0a2a6a', '#2a4a7a', k)); ctx.fillStyle = g; ctx.fillRect(0, 380, W, H);
  const r = rng(4); for (let i = 0; i < 60; i++) { const x = r() * W, y = 400 + r() * 680; ctx.fillStyle = `rgba(255,255,255,${0.12 + 0.2 * k})`; ctx.fillRect(x + Math.sin(u + i) * 20, y, 40 + r() * 80, 3); }
  for (let i = 0; i < 20; i++) { const x = r() * W, y = 380 - ((u * 40 * (0.5 + r()) + r() * 200) % 200); ctx.fillStyle = `rgba(255,255,255,${0.25 * k})`; ctx.beginPath(); ctx.arc(x, y, 30 + r() * 40, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = '#f4f4f4'; roundRect(ctx, 1560, 220, 90, 640, 45); ctx.fill(); ctx.fillStyle = mixHex('#3a86ff', '#ff7a4a', k); roundRect(ctx, 1580, 840 - 480 * k - 60, 50, 480 * k + 60, 25); ctx.fill(); ctx.beginPath(); ctx.arc(1605, 860, 70, 0, 6.283); ctx.fill();
  stampL(ctx, u, 1.5, d, [`+${Math.round(15 * k)} °C`, 'the whole ocean, warmed by its own motion'], 800, 260, '#ffd25a', 140); }

// ---------------------------------------------------------------- THE GREAT DRAINING
function v_bulge(ctx, u, d) { // cross-section: the ocean shell flowing from the equator to the poles (exaggerated)
  spaceL(ctx, 0.6); const k = easeInOut(prog(u, d * 0.45, d - 0.8)), cx = 900, cy = 560, R = 340;
  ctx.fillStyle = '#46aaf0'; ctx.beginPath(); for (let a = 0; a <= 6.3; a += 0.03) { const phi = Math.asin(Math.sin(a)), th = 30 + 70 * ((1 - k) * Math.cos(phi) ** 2 + k * Math.sin(phi) ** 2); const rr = R + th; const x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr; a ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#c8783a'; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.fill(); ctx.fillStyle = '#e8a050'; ctx.beginPath(); ctx.arc(cx, cy, R * 0.55, 0, 6.283); ctx.fill(); ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.arc(cx, cy, R * 0.25, 0, 6.283); ctx.fill();
  if (u < d * 0.45) for (const s of [-1, 1]) { ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(cx + s * (R + 120), cy); ctx.lineTo(cx + s * (R + 200), cy); ctx.stroke(); }
  label(ctx, 'EQUATOR', cx + R + 230, cy + 12, 30, '#ffd25a');
  outlined(ctx, u < d * 0.45 ? 'SPIN HOLDS THE WATER AT THE EQUATOR' : 'NO SPIN: THE WATER RUNS TO THE POLES', 700, 100, 50, u < d * 0.45 ? '#ffd25a' : '#9ad8ff'); label(ctx, 'ocean thickness exaggerated', 900, 1040, 24, 'rgba(255,255,255,0.7)', 'center'); }
function v_flow(ctx, u, d) { // the real map: oceans draining poleward on the globe (camera circles a planet that no longer turns)
  spaceL(ctx, 0.8); const k = easeInOut(prog(u, 0.6, d - 1)), lon0 = 10 + u * 3, R = 470; spinGlobe(ctx, 820, 560, R, lon0, 28, { k, sun: SUNV, night: 0.35 });
  ctx.fillStyle = 'rgba(8,10,40,0.62)'; roundRect(ctx, 1380, 360, 460, 200, 18); ctx.fill(); label(ctx, 'NEW SEA LEVEL', 1410, 410, 26, '#bfe6ff');
  label(ctx, `POLES  +${(6.842 * k).toFixed(1)} KM`, 1410, 470, 40, '#9ad8ff'); label(ctx, `EQUATOR  −${(4.158 * k).toFixed(1)} KM`, 1410, 530, 40, '#ffd25a');
  label(ctx, 'real elevation data', 1610, 600, 24, 'rgba(255,255,255,0.7)', 'center'); }
function v_map(ctx, u, d) { bgSky(ctx, ['#0a1440', '#101c50', '#16245a']); const mx = 120, my = 280, mw = 1460, mh = 730; spinFlat(ctx, mx, my, mw, mh, 1, u > 4);
  ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 2; for (const la of [-60, -30, 0, 30, 60]) { const y = my + (90 - la) / 180 * mh; ctx.beginPath(); ctx.moveTo(mx, y); ctx.lineTo(mx + mw, y); ctx.stroke(); label(ctx, `${la}°`, mx - 14, y + 8, 22, '#bfe6ff', 'right'); }
  const k = prog(u, 6, 8); if (k > 0) { ctx.save(); ctx.globalAlpha = k; ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 5; ctx.setLineDash([16, 10]); for (const la of [38, -38]) { const y = my + (90 - la) / 180 * mh; ctx.beginPath(); ctx.moveTo(mx, y); ctx.lineTo(mx + mw, y); ctx.stroke(); } ctx.setLineDash([]);
    label(ctx, '38°N — the latitude of Athens: north of here, land goes under', mx + 20, my + (90 - 38) / 180 * mh - 14, 30, '#ffd25a'); ctx.restore(); }
  if (u > 4) { ctx.fillStyle = 'rgba(8,10,40,0.72)'; roundRect(ctx, mx + 20, my + mh - 120, 760, 100, 14); ctx.fill(); ctx.fillStyle = '#5ac8d2'; ctx.fillRect(mx + 44, my + mh - 98, 30, 22); label(ctx, 'land that goes under', mx + 86, my + mh - 78, 26);
    ctx.fillStyle = '#ecb060'; ctx.fillRect(mx + 44, my + mh - 58, 30, 22); label(ctx, 'old sea floor, now dry land', mx + 86, my + mh - 38, 26); }
  stampL(ctx, u, 1, 4, ['−4.2 KM', 'sea level at the equator'], 1500, 600, '#ffd25a', 90); stampL(ctx, u, 2.2, 5.5, ['+6.8 KM', 'at the poles'], 1500, 160, '#9ad8ff', 90); }
function v_cities(ctx, u, d) { spaceL(ctx, 0.7); const lon0 = lerp(-70, 30, easeInOut(prog(u, 0, d))), lat0 = 45, R = 480, cx = 760, cy = 600; spinGlobe(ctx, cx, cy, R, lon0, lat0, { k: 1, sun: SUNV, night: 0.25 });
  const pins = [['New York', -74, 40.7, '500 m', 0.5], ['Chicago', -87.6, 41.9, '560 m', 1.5], ['London', -0.1, 51.5, '2.4 km', 3], ['Oslo', 10.75, 59.9, '3.9 km', 4.5], ['Moscow', 37.6, 55.75, '3.2 km', 6]];
  for (const [n, lo, la, dep, at] of pins) { if (u < at) continue; const [px, py, z] = gp(cx, cy, R, lon0, lat0, lo, la); if (z < 0.15) continue; const a = _cl((u - at) * 3) * _cl(z * 4);
    ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(px, py, 9, 0, 6.283); ctx.fill(); const sd = n === 'Chicago' || n === 'London' ? -1 : 1, al = sd < 0 ? 'right' : 'left'; label(ctx, n, px + 14 * sd, py - 8, 30, '#fff', al); label(ctx, `${dep} deep`, px + 14 * sd, py + 26, 26, '#9ad8ff', al); ctx.restore(); }
  // inset: a skyline under the new northern ocean
  ctx.save(); roundRect(ctx, 1340, 560, 500, 380, 20); ctx.clip(); const g = ctx.createLinearGradient(0, 560, 0, 940); g.addColorStop(0, '#2a5aa0'); g.addColorStop(1, '#0a1a4a'); ctx.fillStyle = g; ctx.fillRect(1340, 560, 500, 380);
  cityLayer(ctx, u, { base: 940, seed: 41, hMin: 60, hMax: 260, wMin: 30, wMax: 60, gap: 5, col: '#1a3a6a', x0: 1330, x1: 1850, win: 'rgba(160,220,255,0.25)', winP: 0.3, ws: 3 });
  const r = rng(2); for (let i = 0; i < 30; i++) { ctx.fillStyle = 'rgba(200,240,255,0.5)'; ctx.beginPath(); ctx.arc(1340 + r() * 500, 940 - ((u * 60 + r() * 380) % 380), 3 + r() * 4, 0, 6.283); ctx.fill(); } ctx.restore();
  label(ctx, 'LONDON: 2.4 KM BELOW THE SURFACE', 1590, 990, 26, '#9ad8ff', 'center'); }
function v_ice(ctx, u, d) { spaceL(ctx, 0.7); const k = easeInOut(prog(u, 0.4, 4)), lat0 = lerp(-50, -78, k), lon0 = 40 + u * 2, R = 470, cx = 820, cy = 560; spinGlobe(ctx, cx, cy, R, lon0, lat0, { k: 0.3 + 0.7 * k, sun: SUNV, night: 0.25 });
  const r = rng(8); ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); for (let i = 0; i < 90; i++) { const lo = r() * 360, la = -66 - r() * 22, [px, py, z] = gp(cx, cy, R, lon0, lat0, lo, la); if (z < 0.1 || u < 4) continue;
    ctx.fillStyle = `rgba(240,248,255,${0.9 * _cl(u - 4)})`; ctx.save(); ctx.translate(px, py); ctx.rotate(r() * 3); ctx.fillRect(-10 - r() * 12, -6, 20 + r() * 24, 12 + r() * 8); ctx.restore(); } ctx.restore();
  stampL(ctx, u, 2, d, ['~4 KM', 'of ocean over Antarctica'], 1580, 320, '#9ad8ff', 110); if (u > 4.5) label(ctx, 'ice sheets float off and break up', 1580, 440, 30, '#fff', 'center'); }
function v_peaks(ctx, u, d) { // side view: the Himalaya standing over a sunken sea
  const pan = u * 20; bgSky(ctx, ['#3a6ab0', '#7aa8e0', '#d8e8f8']); const sea = 940;
  ctx.fillStyle = '#7a6a8a'; ctx.beginPath(); ctx.moveTo(-50, sea + 20); ctx.lineTo(200 - pan, 620); ctx.lineTo(500 - pan, 320); ctx.lineTo(760 - pan, 360); ctx.lineTo(980 - pan, 180); ctx.lineTo(1200 - pan, 300); ctx.lineTo(1500 - pan, 260); ctx.lineTo(1800 - pan, 520); ctx.lineTo(2000, sea + 20); ctx.fill();
  ctx.fillStyle = '#f0f4ff'; for (const [x, y] of [[500, 320], [980, 180], [1500, 260]]) { ctx.beginPath(); ctx.moveTo(x - pan - 60, y + 70); ctx.lineTo(x - pan, y); ctx.lineTo(x - pan + 60, y + 70); ctx.fill(); }
  ctx.fillStyle = '#c8b08a'; ctx.fillRect(-50, 820, W + 100, 120); ctx.fillStyle = '#2a7ac0'; ctx.fillRect(-50, sea, W + 100, H);
  ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(1000 - pan, 190); ctx.lineTo(1000 - pan, sea); ctx.stroke(); label(ctx, 'EVEREST', 1020 - pan, 200, 30, '#ffd25a');
  stampL(ctx, u, 1.5, d, ['7.5 KM', 'above the new sea'], 1500, 760, '#ffd25a', 110); label(ctx, 'old sea floor', 300, 880, 26, '#5a4a3a'); }
function v_newland(ctx, u, d) { spaceL(ctx, 0.7); const lon0 = lerp(10, 100, easeInOut(prog(u, 0, d))), lat0 = 0, R = 480, cx = 780, cy = 560; spinGlobe(ctx, cx, cy, R, lon0, lat0, { k: 1, hl: true, sun: SUNV, night: 0.25 });
  for (const [n, lo, la, ht, at] of [['Lagos', 3.4, 6.45, '+4.1 km', 0.5], ['Mumbai', 72.9, 19.1, '+3 km', 3], ['Singapore', 103.8, 1.35, '+4.2 km', 5]]) { if (u < at) continue; const [px, py, z] = gp(cx, cy, R, lon0, lat0, lo, la); if (z < 0.15) continue;
    ctx.save(); ctx.globalAlpha = _cl((u - at) * 3) * _cl(z * 4); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(px, py, 9, 0, 6.283); ctx.fill(); label(ctx, n, px + 14, py - 8, 30); label(ctx, `${ht} above the sea`, px + 14, py + 26, 26, '#ffd25a'); ctx.restore(); }
  ctx.fillStyle = 'rgba(8,10,40,0.7)'; roundRect(ctx, 1400, 820, 440, 70, 14); ctx.fill(); ctx.fillStyle = '#ecb060'; ctx.fillRect(1424, 842, 30, 26); label(ctx, 'old sea floor, now dry', 1466, 866, 28);
  stampL(ctx, u, 1.5, d - 2, ['NEW LAND', 'a belt around the middle of the planet'], 1560, 300, '#ffd25a', 100); }
function v_thin(ctx, u, d) { // a person in Singapore, now high and dry, struggling for breath
  bgSky(ctx, ['#2a5ab0', '#5a8ad8', '#a8c8f0']); mountainsS(ctx, 700, 6, '#c8b090', 120); ctx.fillStyle = '#d8c090'; ctx.fillRect(-50, 700, W + 100, H);
  cityLayer(ctx, u, { base: 760, seed: 15, hMin: 120, hMax: 380, wMin: 50, wMax: 110, gap: 8, col: '#8a8aa8', win: 'rgba(255,240,200,0.4)', winP: 0.3, ws: 5, x0: 300, x1: 1300 }); ctx.fillStyle = '#c8b080'; ctx.fillRect(-50, 760, W + 100, H);
  person2(ctx, 700, 980, 220, { seed: 3, t: u }); person2(ctx, 880, 990, 200, { seed: 6, t: u, fall: _cl((u - 3) * 0.4) * 0.3 });
  ctx.fillStyle = 'rgba(8,10,40,0.66)'; roundRect(ctx, 1260, 520, 560, 300, 18); ctx.fill(); label(ctx, 'AIR PER BREATH', 1290, 570, 28, '#bfe6ff');
  const k = easeOut(prog(u, 0.6, 3)); ctx.fillStyle = '#8ad8ff'; roundRect(ctx, 1290, 600, 500 * (1 - 0.39 * k), 60, 12); ctx.fill(); outlined(ctx, `${Math.round(100 - 39 * k)}%`, 1540, 760, 90, '#ffd25a');
  stampL(ctx, u, 2.5, d, ['4 KM HIGH', 'Singapore, now a mountain town'], 600, 280, '#ffd25a', 110); }

// ---------------------------------------------------------------- ONE DAY, ONE YEAR
function v_year(ctx, u, d) { // top-down orbit: Earth keeps the same face to the stars, so a city sees 6 months of day then 6 of night
  spaceL(ctx, 0.8); const cx = 760, cy = 560, OR = 380, ph = prog(u, 0.6, d - 0.6) * 6.283; sunDisc(ctx, cx, cy, 60);
  ctx.strokeStyle = 'rgba(255,255,255,0.3)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(cx, cy, OR, 0, 6.283); ctx.stroke(); const ex = cx + Math.cos(ph) * OR, ey = cy + Math.sin(ph) * OR, er = 60;
  ctx.fillStyle = '#1a2a5a'; ctx.beginPath(); ctx.arc(ex, ey, er, 0, 6.283); ctx.fill(); const sa = Math.atan2(cy - ey, cx - ex); ctx.fillStyle = '#4aa0ff'; ctx.beginPath(); ctx.arc(ex, ey, er, sa - Math.PI / 2, sa + Math.PI / 2); ctx.fill();
  const mx = ex + er * 0.8, my = ey, lit = Math.cos(sa) > 0; ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.arc(mx, my, 12, 0, 6.283); ctx.fill(); // a fixed city (always faces +x)
  const m = Math.floor(ph / 6.283 * 12) % 12; ctx.fillStyle = 'rgba(8,10,40,0.66)'; roundRect(ctx, 1300, 360, 540, 260, 18); ctx.fill();
  label(ctx, `MONTH ${m + 1}`, 1330, 420, 34, '#bfe6ff'); outlined(ctx, lit ? 'DAYTIME' : 'NIGHT', 1570, 540, 100, lit ? '#ffd25a' : '#9ad8ff'); label(ctx, '● your city', 1330, 600, 26, '#ffd25a'); }
function v_storm(ctx, u, d) { spaceL(ctx, 0.7); const R = 470, cx = 900, cy = 560; spinGlobe(ctx, cx, cy, R, 60 + u * 2, 0, { k: 1, sun: [-0.85, -0.05, 0.52], night: 0.85 });
  const sx = cx - R * 0.55, sy = cy - 10, k = easeOut(prog(u, 0.5, 4)); ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip();
  const r = rng(6); for (let i = 0; i < 70; i++) { const a = r() * 6.283, rr = Math.sqrt(r()) * 330 * k; cloudPuff(ctx, sx + Math.cos(a) * rr * 0.7, sy + Math.sin(a) * rr, 26 + r() * 30, 0.85); } ctx.restore();
  sunDisc(ctx, 80, 540, 90); label(ctx, 'DAY SIDE: ONE ENDLESS STORM', 420, 160, 40, '#ffd25a', 'center'); label(ctx, 'NIGHT SIDE: COLDER THAN ANTARCTICA', 1480, 330, 40, '#9ad8ff', 'center');
  label(ctx, 'possibly, models differ', 1480, 380, 26, 'rgba(255,255,255,0.7)', 'center'); }
function v_loop(ctx, u, d) { // cross-section of the atmosphere: rising over the day side, sinking on the night side
  const g = ctx.createLinearGradient(0, 0, W, 0); g.addColorStop(0, '#f4b86a'); g.addColorStop(0.5, '#8a8ac8'); g.addColorStop(1, '#1a2050'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#6a5a48'; ctx.fillRect(0, 900, W, 180); ctx.fillStyle = '#e8f0ff'; ctx.fillRect(W * 0.75, 880, W * 0.25, 20);
  const path = p => { // loop: up on the left, east across the top, down on the right, back along the ground
    const L = [[240, 880], [240, 200], [1680, 200], [1680, 880]]; const s = p * 4, i = Math.floor(s) % 4, f = s - Math.floor(s), a = L[i], b = L[(i + 1) % 4]; return [lerp(a[0], b[0], f), lerp(a[1], b[1], f)]; };
  for (let i = 0; i < 40; i++) { const p = (i / 40 + u * 0.06) % 1, [x, y] = path(p), [x2, y2] = path((p + 0.012) % 1); ctx.strokeStyle = p > 0.75 ? '#9ad8ff' : '#ffd25a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x2, y2); ctx.stroke(); }
  sunDisc(ctx, 120, 120, 60); label(ctx, 'HOT AIR RISES', 280, 560, 36, '#fff'); label(ctx, 'COLD AIR SINKS', 1350, 560, 36, '#fff'); label(ctx, 'cold wind back across the ground', 960, 860, 30, '#fff', 'center');
  stampL(ctx, u, 3, d, ['0 HURRICANES', 'no spin, nothing to start them turning'], 960, 420, '#ffd25a', 100); }
function v_sky(ctx, u, d) { // night sky: satellites crawling; tide gauge
  bgSky(ctx, ['#050822', '#0b1240', '#1a2060']); starsL(ctx, 1, 500, 3); ctx.fillStyle = '#1a1a30'; ctx.fillRect(0, 880, W, 200); cityLayer(ctx, u, { base: 880, seed: 33, hMin: 40, hMax: 160, wMin: 30, wMax: 70, gap: 6, col: '#14142a', win: 'rgba(255,220,160,0.6)', winP: 0.25, ws: 3 });
  for (let i = 0; i < 6; i++) { const y = 260 + i * 34, x0 = 1700 - ((u * 120 + i * 220) % 1900); ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x0 + 220, y); ctx.lineTo(x0, y); ctx.stroke(); ctx.fillStyle = '#fff'; ctx.fillRect(x0 - 3, y - 3, 7, 7); }
  label(ctx, 'GEOSTATIONARY SATELLITES, NO LONGER STILL', 960, 200, 34, '#bfe6ff', 'center');
  ctx.fillStyle = '#f0f0e0'; ctx.beginPath(); ctx.arc(320, 420, 60, 0, 6.283); ctx.fill();
  ctx.fillStyle = 'rgba(8,10,40,0.66)'; roundRect(ctx, 1260, 560, 560, 260, 18); ctx.fill(); label(ctx, 'HIGH TIDE', 1290, 610, 28, '#bfe6ff'); outlined(ctx, 'EVERY ~2 WEEKS', 1540, 700, 62, '#ffd25a'); label(ctx, '(today: twice a day)', 1540, 770, 28, '#fff', 'center'); }
function v_field(ctx, u, d) { spaceL(ctx, 0.7); const cx = 900, cy = 560, R = 300, k = 1 - 0.6 * easeInOut(prog(u, 1.5, d - 1));
  for (let i = 1; i <= 6; i++) { ctx.strokeStyle = `rgba(150,200,255,${0.6 * k})`; ctx.lineWidth = 4; for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(cx + s * (R * 0.4 + i * 70) * 0.6, cy, (R * 0.4 + i * 70) * 0.6, R * 0.5 + i * 90, 0, 0, 6.283); ctx.stroke(); } }
  ctx.fillStyle = '#c8783a'; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.fill(); ctx.fillStyle = '#e8a050'; ctx.beginPath(); ctx.arc(cx, cy, R * 0.55, 0, 6.283); ctx.fill();
  const r = rng(4); for (let i = 0; i < 40; i++) { const a = r() * 6.283 + u * (0.5 + r()) * k, rr = R * (0.28 + r() * 0.24); ctx.fillStyle = 'rgba(255,230,120,0.7)'; ctx.beginPath(); ctx.arc(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, 6, 0, 6.283); ctx.fill(); }
  ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.arc(cx, cy, R * 0.22, 0, 6.283); ctx.fill(); label(ctx, 'LIQUID IRON CORE', cx, cy + R + 60, 32, '#fff', 'center');
  stampL(ctx, u, 2, d, ['WEAKER?', 'the spin helps organize the dynamo'], 1580, 320, '#9ad8ff', 110); }

// ---------------------------------------------------------------- WHO SURVIVES
function v_toll(ctx, u, d) { // night globe: city lights go out, worst near the equator
  spaceL(ctx, 0.8); const lon0 = 30 + u * 2, lat0 = 15, R = 480, cx = 820, cy = 560; spinGlobe(ctx, cx, cy, R, lon0, lat0, { k: 0, sun: [0.9, 0, -0.4], night: 0.88 });
  const r = rng(12); for (let i = 0; i < 900; i++) { const lo = -180 + r() * 360, la = -45 + r() * 110, c = Math.floor((90 - la) * 4) * 1440 + Math.floor((lo + 180) * 4); if (SPIN.z()[c] < 0) continue;
    const [px, py, z] = gp(cx, cy, R, lon0, lat0, lo, la); if (z < 0.05) continue; const out = _cl((u - 1 - (Math.abs(la) / 60) * 5 - r() * 2) * 1.2); ctx.fillStyle = `rgba(255,210,120,${0.85 * (1 - out) * z})`; ctx.fillRect(px - 2, py - 2, 4, 4); }
  stampL(ctx, u, 2, d, ['MOST OF 8 BILLION', 'would not survive the first day'], 1480, 400, '#ffd25a', 66); }
function v_planes(ctx, u, d) { bgSky(ctx, ['#3a6ab0', '#6a9ad8', '#b8d4f0']); const r = rng(9);
  for (let i = 0; i < 26; i++) { const x = ((r() * 2400 - u * 900 * (0.5 + r())) % 2400 + 2400) % 2400 - 240, y = 300 + r() * 700; cloudPuff(ctx, x, y, 40 + r() * 60, 0.85); }
  plane(ctx, 900, 480 + Math.sin(u * 1.5) * 12, 2, -0.02); windLines(ctx, u, 30, 4, 1200, 0.25);
  ctx.fillStyle = 'rgba(8,10,40,0.66)'; roundRect(ctx, 1300, 700, 520, 240, 18); ctx.fill(); label(ctx, 'AIRSPEED', 1330, 750, 26, '#bfe6ff'); label(ctx, '900 km/h', 1790, 750, 30, '#fff', 'right');
  label(ctx, 'TAILWIND', 1330, 810, 26, '#bfe6ff'); label(ctx, 'up to 1,600 km/h', 1790, 810, 30, '#fff', 'right'); label(ctx, 'SPEED OVER THE GROUND', 1330, 880, 26, '#ffd25a'); label(ctx, '~2,500 km/h', 1790, 880, 34, '#ffd25a', 'right');
  if (u > d - 4) stampL(ctx, u, d - 4, d, ['LANDING?', ''], 600, 820, '#9ad8ff', 110); }
function v_survive(ctx, u, d) { // cross-section: a deep bunker inland, and a polar station
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, CX - 4, H); ctx.clip(); bgSky(ctx, ['#8a9ac0', '#c0b0a0', '#d8c0a0']); windLines(ctx, u, 40, 2, 3000, 0.5, 0, 300);
  for (let y = 320; y < H; y += 120) { ctx.fillStyle = mixHex('#8a6a4a', '#4a3a3a', (y - 320) / 760); ctx.fillRect(0, y, CX, 120); }
  ctx.fillStyle = '#e8e0c8'; roundRect(ctx, 260, 820, 440, 160, 20); ctx.fill(); ctx.fillStyle = '#ffe0a0'; ctx.fillRect(300, 860, 360, 80); ctx.fillStyle = '#5a5050'; ctx.fillRect(470, 320, 20, 500);
  for (let i = 0; i < 4; i++) person2(ctx, 340 + i * 80, 935, 70, { seed: i + 2, t: u, shadow: false });
  outlined(ctx, 'DEEP UNDERGROUND', 480, 330, 56, '#ffd25a'); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.rect(CX + 4, 0, CX, H); ctx.clip(); ctx.translate(CX, 0); bgSky(ctx, ['#6a9ad8', '#a8c8f0', '#e8f4ff']); ctx.fillStyle = '#f4f8ff'; ctx.fillRect(0, 700, CX, H);
  ctx.fillStyle = '#e63946'; ctx.fillRect(360, 560, 260, 140); ctx.fillStyle = '#f4f4f4'; ctx.fillRect(380, 590, 60, 40); ctx.fillRect(460, 590, 60, 40); ctx.fillStyle = '#5a5a6a'; ctx.fillRect(620, 480, 8, 220);
  ctx.fillStyle = '#ffd25a'; ctx.beginPath(); ctx.moveTo(628, 480); ctx.lineTo(628 + 60 + Math.sin(u * 4) * 6, 496); ctx.lineTo(628, 512); ctx.fill();
  person2(ctx, 300, 760, 120, { seed: 4, t: u }); outlined(ctx, 'NEAR THE POLES', 420, 330, 56, '#9ad8ff'); label(ctx, 'the ground barely moved', 420, 390, 30, '#fff', 'center'); ctx.restore(); ctx.fillStyle = '#fff'; ctx.fillRect(CX - 4, 0, 8, H); }
function v_after(ctx, u, d) { spaceL(ctx, 0.8); const lon0 = -40 + u * 4, lat0 = 30, R = 470, cx = 960, cy = 560; spinGlobe(ctx, cx, cy, R, lon0, lat0, { k: 1, sun: SUNV, night: 0.4 });
  label(ctx, 'TWO POLAR OCEANS', 320, 260, 40, '#9ad8ff', 'center'); label(ctx, 'ONE BELT OF LAND', 1620, 760, 40, '#ffd25a', 'center'); }
function v_last(ctx, u, d) { // the still Earth: half lit, a sun that takes a year to cross the sky
  spaceL(ctx, 1, u * 2); const z = 1 + u * 0.008; ctx.save(); zoomB(ctx, z); sunDisc(ctx, 140, 300, 110); spinGlobe(ctx, 1100, 600, 440, -30, 20, { k: 1, sun: [-0.8, -0.3, 0.5], night: 0.82 }); ctx.restore();
  if (u > d - 7) { const a = _cl((u - d + 7) * 1.5); ctx.save(); ctx.globalAlpha = a; outlined(ctx, 'SIX-MONTH DAY', 480, 760, 76, '#ffd25a'); outlined(ctx, 'or', 480, 850, 50, '#fff'); outlined(ctx, 'SIX-MONTH NIGHT?', 480, 940, 76, '#9ad8ff'); ctx.restore(); } }
