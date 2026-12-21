// ================================================================ What if the Moon fell to Earth? — scenes (16:9). Each: v_<name>(ctx, u, d), u = local seconds.
// Physics (sim/fall.py; output in sim/fall_out.txt). The Moon loses its orbital speed (1.02 km/s) and falls radially from 384,400 km.
//   μ = G(M⊕+M☾) = 4.035e14; t(r) = √(r0³/2μ)·[√(x(1−x)) + acos √x], x = r/r0. Contact at r = 6371 + 1737 = 8,108 km after 4.817 days (115.6 h) at 9.87 km/s.
//   After 1 / 2 / 3 / 4 days: 374,117 / 342,068 / 283,710 / 185,461 km. 200,000 km at 22.4 h left (tidal pull 7×), 100,000 km at 7.0 h left (57×, looks 4× wider),
//   50,000 km at 2.25 h left (8.7× wider, 3.75 km/s), geostationary ring at 1.7 h left, fluid Roche limit 18,365 km at 22.1 min left, contact: Moon spans 90° of sky.
//   Collision energy (CM frame, μ = 7.26e22 kg): 3.5e30 J = 8.4 million × Chicxulub (4.2e23 J); boils the oceans (3.6e27 J) ~980×; 1.6% of Earth's binding energy.
//   Open-ocean lunar tide today: a few tens of cm. Solar tide ≈ 46% of the lunar tide. Moon = 1.23% of Earth's mass. Moon diameter 3,474 km vs contiguous US ~4,500 km.
//   Hedged on screen and in narration: quakes/eruptions from tidal stress ("could"), the eclipse ("could"), global magma ocean ("most likely"), debris ring ("may"),
//   tilt wobble without the Moon ("some studies suggest"; Laskar et al. 1993 vs Lissauer et al. 2012).
const VTITLE = 'What if the Moon fell to Earth?';
const MU = 4.0347e14, R0 = 3.844e8, RC = 8.108e6, TF = Math.sqrt(R0 ** 3 / (2 * MU)), tOf = r => TF * (Math.sqrt((r / R0) * (1 - r / R0)) + Math.acos(Math.sqrt(r / R0))), TC = tOf(RC);
function rLeft(left) { if (left <= 0) return RC; let lo = RC, hi = R0; for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (TC - tOf(m) > left) hi = m; else lo = m; } return lo; }  // distance with `left` seconds to go
const vAt = r => Math.sqrt(2 * MU * Math.max(0, 1 / r - 1 / R0)), angAt = r => 2 * Math.atan(1.7374e6 / (r - 6.371e6)) * 57.2958, A0 = angAt(R0);
// HUD windows: seconds relative to impact (negative = before) at scene start and end
const D = 86400, Hh = 3600, M = 60;
const HUDT = { impact: [-12, 0], stop: [-TC, -TC + 2 * Hh], day1: [-TC, -TC + D], day2: [-TC + D, -TC + 2 * D], day3: [-TC + 2 * D, -TC + 3 * D], accelerate: [-TC + 3 * D, -TC + 4 * D], day4: [-TC + 4 * D, -TC + 4.15 * D], panic: [-TC + 4.15 * D, -27 * Hh], ships: [-20 * Hh, -15 * Hh], flash: [-3, -0.05], quake: [5 * M, 25 * M],
  tide1: [-26 * Hh, -23 * Hh], tide2: [-23 * Hh, -20 * Hh], tide3: [-7.5 * Hh, -6.5 * Hh], ground: [-6 * Hh, -4 * Hh], night: [-4 * Hh, -2.4 * Hh],
  geo: [-2.3 * Hh, -1.6 * Hh], eclipse: [-1.5 * Hh, -1 * Hh], sky: [-60 * M, -24 * M], roche: [-22.5 * M, -20 * M], cracks: [-15 * M, -5 * M], wind: [-5 * M, -1],
  contact: [0, 90], peel: [2 * M, 40 * M], boil: [Hh, 12 * Hh], magma: [D, 7 * D], orbit: [D, 2 * D], sky2: [2 * D, 10 * D] };
const leftAt = (name, u, d) => { const w = HUDT[name]; return w ? lerp(w[0], w[1], Math.min(1, u / d)) : null; };
function fmtLeft(s) { const a = Math.abs(s), p = s < 0 ? 'IMPACT IN ' : 'T + ';
  if (a >= D) return p + `${Math.floor(a / D)} D ${Math.floor(a % D / Hh)} H`; if (a >= Hh) return p + `${Math.floor(a / Hh)} H ${Math.floor(a % Hh / M)} MIN`; if (a >= 60) return p + `${Math.floor(a / M)} MIN`; return p + `${Math.floor(a)} SEC`; }
function HUD(ctx, t) { const s = sceneAt(t), L = leftAt(s.name, t - s.start, s.dur); if (L === null) return; const lines = [];
  if (L < 0) { const r = rLeft(-L); lines.push(['MOON DISTANCE', `${Math.round(r / 1e3).toLocaleString('en-US')} KM`], ['FALLING AT', `${(vAt(r) / 1e3).toFixed(vAt(r) < 1e3 ? 2 : 1)} KM/S`], ['SIZE IN THE SKY', `${(angAt(r) / A0).toFixed(1)}× NORMAL`]);
    if (s.chapter === 'tides' || s.chapter === 'final') lines.push(['TIDAL PULL', `${Math.round((R0 / r) ** 3).toLocaleString('en-US')}× TODAY`]); }
  else lines.push(['ENERGY', '8.4 MILLION DINO IMPACTS'], ['OCEANS', L > Hh ? 'BOILING' : 'STILL HERE']);
  const x = W - 560, y = 40, h = 76 + lines.length * 44; ctx.save(); ctx.fillStyle = 'rgba(8,10,40,0.62)'; roundRect(ctx, x, y, 520, h, 18); ctx.fill();
  ctx.font = `900 42px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = L < 0 ? '#ffd25a' : '#ff9a6a'; ctx.fillText(fmtLeft(L), x + 24, y + 58);
  lines.forEach(([a, b], i) => { ctx.font = `800 20px ${FONT}`; ctx.fillStyle = '#bfe6ff'; ctx.textAlign = 'left'; ctx.fillText(a, x + 24, y + 104 + i * 44); ctx.font = `900 ${b.length > 16 ? 22 : 28}px ${FONT}`; ctx.fillStyle = '#fff'; ctx.textAlign = 'right'; ctx.fillText(b, x + 496, y + 106 + i * 44); });
  ctx.restore(); }
const CHAPTER = { moon: 'THE FALLING MOON', fall: 'FIVE DAYS', tides: 'THE TIDES', final: 'THE LAST HOURS', impact: 'IMPACT', after: 'AFTER', end: 'ALONE' };
const SFX = { impact: [[0, 'boom'], [0, 'roar:8']], title: [[0.1, 'swell:5'], [6, 'rumble:5']], today: [[0.3, 'air:8']], size: [[0.5, 'swell:6']], pull: [[0.5, 'air:6']], stop: [[1.5, 'impact'], [2, 'rumble:6']],
  day1: [[0.3, 'air:8']], day2: [[0.3, 'air:8']], day3: [[0.5, 'heart:6']], accelerate: [[0.5, 'swell:8']], panic: [[0.3, 'rumble:6'], [2, 'heart:5']],
  tide1: [[0.3, 'air:6']], day4: [[0.4, 'swell:6']], ships: [[0.4, 'air:8']], flash: [[0.2, 'roar:4'], [2.5, 'boom']], quake: [[0.3, 'rumble:8'], [2, 'impact']], tide2: [[0.4, 'drawback:3'], [3, 'roar:5']], tide3: [[0.4, 'roar:8'], [4, 'boom']], ground: [[0.3, 'rumble:7'], [2, 'boom']], night: [[0.4, 'air:7']],
  geo: [[0.3, 'swell:8']], eclipse: [[0.5, 'swell:6']], sky: [[0.3, 'rumble:8']], roche: [[0.4, 'swell:6'], [4, 'impact']], cracks: [[0.3, 'rumble:6'], [2, 'impact']], wind: [[0.2, 'roar:9']],
  contact: [[0, 'boom'], [0.2, 'roar:8']], peel: [[0.3, 'rumble:8'], [2, 'boom']], boil: [[0.3, 'roar:8']], magma: [[0.3, 'rumble:8']], orbit: [[0.5, 'swell:8']], sky2: [[0.3, 'roar:7']],
  life: [[0.4, 'heart:7']], merge: [[0.4, 'swell:8']], cool: [[0.4, 'air:8']], notides: [[0.4, 'air:8']], tilt: [[0.4, 'swell:6']], last: [[0.5, 'swell:10'], [14, 'boom']] };

// ---------------------------------------------------------------- shared shots
const MSUN = [-0.55, -0.3, 0.78];
function moonB(ctx, x, y, R, o = {}) { if (R < 3) { ctx.fillStyle = '#f4f2ea'; ctx.beginPath(); ctx.arc(x, y, Math.max(1.5, R), 0, 6.283); ctx.fill(); return; } moonFx(ctx, x, y, R, { sun: o.sun || MSUN, crack: o.crack || 0 }); }
// the Moon in a ground-level sky: px per degree of sky (a ~30° wide view: 64 px/°)
const PXD = 64; const skyR = r => angAt(r) * PXD / 2;
function nightSky(ctx, k = 1) { bgSky(ctx, [mixHex('#0a1030', '#1a3060', 1 - k), mixHex('#141c48', '#3a5a90', 1 - k), mixHex('#24285a', '#7a90b8', 1 - k)]); starsL(ctx, k, 380, 3); }
function ground(ctx, y, col = '#141a30') { ctx.fillStyle = col; ctx.fillRect(0, y, W, H - y); }
function town(ctx, u, base = 900, seed = 5, col = '#161c38') { cityLayer(ctx, u, { base, seed, hMin: 60, hMax: 260, wMin: 40, wMax: 110, gap: 8, col, win: 'rgba(255,220,150,0.7)', winP: 0.35, ws: 5 }); ground(ctx, base, col); }
function crowd(ctx, u, n, y, s, seed = 1) { for (let i = 0; i < n; i++) person2(ctx, 60 + (i * (W - 120)) / Math.max(1, n - 1) + Math.sin(i * 7) * 20, y + (i % 3) * 12, s, { seed: seed + i, t: u }); }
// Earth with the Moon some distance away along a line (space view). sep in Earth radii scaled for the screen
function pair(ctx, u, ex, ey, ER, mx, my, MR, o = {}) { globe(ctx, ex, ey, ER, { lon0: u * (o.spin ?? 6), lat0: 12, t: u, clouds: 0.5, lights: true, sun: o.esun || [-0.6, -0.3, 0.74] }); moonB(ctx, mx, my, MR, { sun: o.msun || MSUN, crack: o.crack || 0 }); }
function arrow(ctx, x0, y0, x1, y1, col = '#ffd25a', w = 8) { const a = Math.atan2(y1 - y0, x1 - x0); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1 - Math.cos(a) * w * 2, y1 - Math.sin(a) * w * 2); ctx.stroke();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x1 - Math.cos(a - 0.45) * w * 4, y1 - Math.sin(a - 0.45) * w * 4); ctx.lineTo(x1 - Math.cos(a + 0.45) * w * 4, y1 - Math.sin(a + 0.45) * w * 4); ctx.fill(); }
function magmaGlobe(ctx, x, y, R, u, hot = 1) { globe(ctx, x, y, R, { lon0: u * 5, lat0: 12, t: u, clouds: 0.2, lights: false }); ctx.save(); ctx.beginPath(); ctx.arc(x, y, R, 0, 6.283); ctx.clip();
  ctx.globalCompositeOperation = 'color'; ctx.fillStyle = `rgba(255,110,40,${hot})`; ctx.fillRect(x - R, y - R, 2 * R, 2 * R); ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = `rgba(170,50,20,${0.6 * hot})`; ctx.fillRect(x - R, y - R, 2 * R, 2 * R); ctx.globalCompositeOperation = 'source-over';
  const r = rng(3); ctx.strokeStyle = `rgba(255,230,150,${0.6 * hot})`; ctx.lineWidth = 4; for (let i = 0; i < 30; i++) { const a = r() * 6.283, dd = r() * R; ctx.beginPath(); ctx.moveTo(x + Math.cos(a) * dd, y + Math.sin(a) * dd); ctx.lineTo(x + Math.cos(a + 0.4) * (dd + 70), y + Math.sin(a + 0.4) * (dd + 70)); ctx.stroke(); } ctx.restore(); glow(ctx, x, y, R * 1.4, '255,140,60', 0.4 * hot); }
function debris(ctx, u, x, y, n, spread, seed, k = 1, col = ['#ffb050', '#c85a2a', '#8a8090']) { const r = rng(seed); for (let i = 0; i < n; i++) { const a = r() * 6.283, sp = spread * (0.3 + r()), q = Math.min(1, k);
  const px = x + Math.cos(a) * sp * q, py = y + Math.sin(a) * sp * q * 0.8; rock(ctx, px, py, 4 + r() * 12, u * 2 + i, col[i % col.length]); } }

// ---------------------------------------------------------------- COLD OPEN
function shotImpact(ctx, u, z = 1) { const [sx, sy] = shakeOffset(u, 0, 2.5, 18); ctx.save(); ctx.translate(sx, sy); zoomB(ctx, z); spaceL(ctx, 0.8, u * 10);
  globe(ctx, 700, 640, 440, { lon0: 40 + u * 2, lat0: 12, t: u, clouds: 0.5, lights: false }); moonB(ctx, 1230 - u * 6, 520 + u * 3, 130, { sun: [-0.7, -0.2, 0.68], crack: 0.6 });
  glow(ctx, 1110, 560, 260 + 20 * Math.sin(u * 2), '255,200,120', 0.9); debris(ctx, u, 1110, 560, 90, 300 + u * 40, 7, 1); glow(ctx, 1110, 560, 120, '255,250,230', 0.9); ctx.restore(); }
function v_impact(ctx, u, d) { shotImpact(ctx, u, 1.04 + u * 0.004); const f = Math.max(0, 1 - u / 0.4); if (f) { ctx.fillStyle = `rgba(255,250,240,${0.7 * f})`; ctx.fillRect(0, 0, W, H); }
  stampL(ctx, u, 1.2, d - 0.3, ['10 KM/S', '3,474 km of rock, hitting Earth'], 1450, 430, '#ffd25a', 120); }
function v_title(ctx, u, d) { shotImpact(ctx, u + 9, 1.1 - u * 0.004); ctx.fillStyle = 'rgba(10,8,40,0.4)'; ctx.fillRect(0, 0, W, H);
  outlined(ctx, 'WHAT IF THE', 560, 380, 100, '#ffffff'); outlined(ctx, 'MOON FELL', 560, 560, 190, '#ffd25a'); outlined(ctx, 'TO EARTH?', 560, 730, 150, '#ffffff'); }

// ---------------------------------------------------------------- THE FALLING MOON
function v_today(ctx, u, d) { spaceL(ctx, 0.9); const cx = 760, cy = 560, OR = 420, a = -0.8 + u * 0.05, mx = cx + Math.cos(a) * OR, my = cy + Math.sin(a) * OR;
  ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.setLineDash([10, 10]); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, OR, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
  pair(ctx, u, cx, cy, 120, mx, my, 34); const k = easeOut(prog(u, 1, 2.5)), k2 = easeOut(prog(u, 3, 4.5));
  if (k) arrow(ctx, mx, my, mx + (cx - mx) * 0.4 * k, my + (cy - my) * 0.4 * k, '#ff9a6a'); if (k2) arrow(ctx, mx, my, mx - Math.sin(a) * 260 * k2, my + Math.cos(a) * 260 * k2, '#9ad8ff');
  if (k) label(ctx, 'FALLING', mx + (cx - mx) * 0.2 + 20, my + (cy - my) * 0.2 + 40, 30, '#ff9a6a'); if (k2) label(ctx, 'SIDEWAYS 1 KM/S', mx - Math.sin(a) * 260 + 20, my + Math.cos(a) * 260, 30, '#9ad8ff');
  stampL(ctx, u, 5.5, d, ['ALWAYS FALLING', '...and always missing'], 1500, 760, '#ffd25a', 96); }
function v_size(ctx, u, d) { spaceL(ctx, 0.8); const k = easeOut(prog(u, 0.4, 2)); moonB(ctx, 640, 560, 300 * k + 1);
  const w = 300 * 2 * 4500 / 3474; ctx.fillStyle = 'rgba(8,10,40,0.6)'; roundRect(ctx, 1050, 470, 760, 220, 18); ctx.fill();
  ctx.fillStyle = '#ffd25a'; ctx.fillRect(1080, 520, 600 * 3474 / 4500, 30); ctx.fillStyle = '#9ad8ff'; ctx.fillRect(1080, 600, 600, 30); label(ctx, 'MOON 3,474 KM', 1080, 510, 28, '#ffd25a'); label(ctx, 'USA ~4,500 KM', 1080, 668, 28, '#9ad8ff');
  if (u > 3) stampL(ctx, u, 3, d, ['384,400 KM', 'away from us'], 1430, 860, '#ffffff', 90); }
function v_pull(ctx, u, d) { spaceL(ctx, 0.7); const cx = 700, cy = 560, R = 260, b = 1 + 0.12 * (0.5 + 0.5 * Math.sin(u * 0.8));
  ctx.fillStyle = 'rgba(70,160,240,0.55)'; ctx.beginPath(); ctx.ellipse(cx, cy, R * 1.12 * b, R * 1.04, 0, 0, 6.283); ctx.fill(); globe(ctx, cx, cy, R, { lon0: u * 10, lat0: 12, t: u, clouds: 0.5, lights: false });
  moonB(ctx, 1600, 560, 60); arrow(ctx, 1500, 560, 1040, 560, 'rgba(255,210,90,0.8)'); label(ctx, 'tidal bulge (exaggerated)', cx, cy + R + 70, 28, '#bfe6ff', 'center');
  stampL(ctx, u, 1.5, d, ['TWICE A DAY', 'the Moon lifts the oceans'], 1400, 300, '#9ad8ff', 96); }
function v_stop(ctx, u, d) { spaceL(ctx, 0.9); const cx = 760, cy = 560, OR = 420, a = -0.8, s = prog(u, 1.5, d), r = lerp(OR, OR * 0.93, easeIn2(s)), mx = cx + Math.cos(a) * r, my = cy + Math.sin(a) * r;
  pair(ctx, u, cx, cy, 120, mx, my, 34); const k2 = 1 - prog(u, 0.6, 1.5); if (k2 > 0) arrow(ctx, mx, my, mx - Math.sin(a) * 260 * k2 + 1, my + Math.cos(a) * 260 * k2, '#9ad8ff');
  if (u > 1.5) { arrow(ctx, mx, my, mx + (cx - mx) * 0.45, my + (cy - my) * 0.45, '#ff9a6a', 10); outlined(ctx, 'HYPOTHETICAL', 1500, 860, 40, '#9ad8ff'); }
  stampL(ctx, u, 1.5, d, ['SIDEWAYS SPEED: 0', 'it falls straight down'], 1400, 860, '#ff9a6a', 90); }

// ---------------------------------------------------------------- FIVE DAYS
function skyShot(ctx, u, r, o = {}) { const k = o.night ?? 1; nightSky(ctx, k); const R = skyR(r) * (o.zoom || 1), x = o.x || 1280, y = o.y || 360;
  if (R > 6) glow(ctx, x, y, R * 3.2, '230,235,255', Math.min(0.6, 0.2 + R / 400)); moonB(ctx, x, y, R, { sun: [-0.2, -0.1, 0.97], crack: o.crack || 0 }); if (o.town !== false) town(ctx, u, o.base || 900, o.seed || 5); }
const rS = (name, u, d) => rLeft(-leftAt(name, u, d));
function v_day1(ctx, u, d) { skyShot(ctx, u, rS('day1', u, d), { zoom: 1 }); crowd(ctx, u, 3, 1000, 90, 2); label(ctx, 'telephoto view (~30° of sky)', 60, 120, 24, 'rgba(255,255,255,0.6)'); }
function v_day2(ctx, u, d) { nightSky(ctx); ctx.fillStyle = '#d8dce8'; ctx.beginPath(); ctx.arc(520, 820, 220, Math.PI, 0); ctx.fill(); ctx.fillRect(300, 820, 440, 200); ctx.fillStyle = '#1a2040'; ctx.fillRect(500, 600, 40, 220);
  ground(ctx, 1000, '#141a30'); ctx.save(); ctx.beginPath(); ctx.arc(1300, 480, 300, 0, 6.283); ctx.clip(); ctx.fillStyle = '#05060e'; ctx.fillRect(1000, 180, 600, 600); moonB(ctx, 1300, 480, 260); ctx.restore();
  ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(1300, 480, 300, 0, 6.283); ctx.stroke(); label(ctx, 'TELESCOPE: IT IS COMING CLOSER', 1300, 830, 28, '#ffd25a', 'center'); }
function v_day3(ctx, u, d) { skyShot(ctx, u, rS('day3', u, d), { zoom: 1, seed: 8 }); crowd(ctx, u, 12, 990, 110, 4); stampL(ctx, u, 2, d, ['1.4× WIDER', 'than a normal Moon'], 520, 380, '#ffd25a', 110); }
function v_accelerate(ctx, u, d) { bgSky(ctx, ['#0a1030', '#101a44', '#141e50']); const x0 = 160, y0 = 140, w = 1500, h = 760; ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 3; ctx.strokeRect(x0, y0, w, h);
  for (let dd = 0; dd <= 5; dd++) { label(ctx, `DAY ${dd}`, x0 + w * dd / TC * D - 30, y0 + h + 40, 24, '#bfe6ff'); } label(ctx, '384,400 km', x0 - 14, y0 + 10, 22, '#bfe6ff', 'right'); label(ctx, 'IMPACT', x0 - 14, y0 + h, 22, '#ff9a6a', 'right');
  const k = easeInOut(prog(u, 0.4, d - 1.5)); ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 7; ctx.beginPath(); for (let i = 0; i <= 200 * k; i++) { const tt = TC * i / 200, r = rLeft(TC - tt), x = x0 + w * tt / TC, y = y0 + h * (1 - (r - RC) / (R0 - RC)); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
  const tt = TC * k, r = rLeft(TC - tt); moonB(ctx, x0 + w * k, y0 + h * (1 - (r - RC) / (R0 - RC)), 22); label(ctx, 'MOON DISTANCE', x0 + 20, y0 + 50, 30, '#fff');
  if (k > 0.85) stampL(ctx, u, d - 3, d, ['LAST 100,000 KM:', 'under 7 hours'], 700, 640, '#ff9a6a', 90); }
function v_panic(ctx, u, d) { skyShot(ctx, u, rS('panic', u, d), { seed: 12, x: 1500, y: 300 });
  ctx.fillStyle = '#2a2a3a'; ctx.fillRect(0, 960, W, 120); for (let i = 0; i < 18; i++) { const x = ((i * 120 + u * 20) % (W + 200)) - 100; carSide(ctx, x, 1040, 0.7, CARCOL[i % 8], 0, 1); ctx.fillStyle = 'rgba(255,60,60,0.8)'; ctx.fillRect(x - 60, 1020, 8, 6); }
  stampL(ctx, u, 1.5, d, ['NOWHERE TO GO', 'every place on Earth is in the way'], 640, 360, '#ffd25a', 96); }

// ---------------------------------------------------------------- THE TIDES
function v_tide1(ctx, u, d) { spaceL(ctx, 0.7); const r = rS('tide1', u, d), k = Math.min(1, (R0 / r) ** 3 / 60), cx = 700, cy = 560, R = 260, b = 1 + 0.08 + 0.25 * k;
  ctx.fillStyle = 'rgba(70,160,240,0.55)'; ctx.beginPath(); ctx.ellipse(cx, cy, R * b, R * 1.03, 0, 0, 6.283); ctx.fill(); globe(ctx, cx, cy, R, { lon0: u * 10, lat0: 12, t: u, clouds: 0.5, lights: false });
  moonB(ctx, 1500, 560, 90); arrow(ctx, 1380, 560, 1000, 560, 'rgba(255,210,90,0.8)'); label(ctx, 'tidal bulge (exaggerated)', cx, cy + R + 70, 28, '#bfe6ff', 'center');
  stampL(ctx, u, 2, d, ['PULL ∝ 1 / DISTANCE³', 'half the distance = 8× the tide'], 1350, 760, '#9ad8ff', 72); }
function coastShot(ctx, u, lvl, o = {}) { const [sx, sy] = shakeOffset(u, o.shakeAt ?? 99, 3, 14); ctx.save(); ctx.translate(sx, sy); skyShot(ctx, u, o.r, { town: false, night: o.night ?? 0.3, x: 1500, y: 260 });
  cityLayer(ctx, u, { base: 880, seed: o.seed || 31, hMin: 80, hMax: 360, wMin: 50, wMax: 120, gap: 8, col: '#4a4a6a', win: 'rgba(255,230,180,0.5)', winP: 0.3, ws: 5, x0: 700, x1: 2000, hit: o.hit || null, dir: 1 });
  ctx.fillStyle = '#c8b890'; ctx.fillRect(0, 880, W, H); ctx.fillStyle = '#8a8070'; ctx.fillRect(0, 870, 700, 14);
  const g = ctx.createLinearGradient(0, lvl, 0, H); g.addColorStop(0, '#3a8ac8'); g.addColorStop(1, '#0e3a6a'); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, H); for (let x = 0; x <= W; x += 30) ctx.lineTo(x, lvl + Math.sin(x / 80 + u * 2.5) * 12); ctx.lineTo(W, H); ctx.fill();
  ctx.fillStyle = 'rgba(240,250,255,0.6)'; for (let x = 0; x < W; x += 110) ctx.fillRect(x + (u * 60) % 110, lvl - 6 + Math.sin(x / 80 + u * 2.5) * 12, 50, 6); ctx.restore(); }
function v_tide2(ctx, u, d) { const lvl = lerp(960, 830, easeInOut(prog(u, 0.5, d - 0.5))); coastShot(ctx, u, lvl, { r: rS('tide2', u, d) });
  for (let i = 0; i < 4; i++) { ctx.fillStyle = '#f4f4f4'; ctx.fillRect(160 + i * 140, lvl - 26 + Math.sin(u * 2 + i) * 4, 90, 22); }
  stampL(ctx, u, 1.5, d, ['7× TODAY\'S PULL', 'every coast floods, twice a day'], 520, 400, '#9ad8ff', 96); }
function v_tide3(ctx, u, d) { const k = easeIn2(prog(u, 0.4, d - 0.5)), lvl = lerp(900, 430, k); coastShot(ctx, u, lvl, { r: rS('tide3', u, d), shakeAt: 2, hit: x => 2.2 + (x - 700) / 1200 * 2, seed: 32 });
  if (u > 1) waveWall(ctx, u, lerp(-300, 900, k), 880, Math.max(0, 880 - lvl), 5, '#2a8ac8'); stampL(ctx, u, 1.2, d, ['~57× THE PULL', 'surges far bigger than any tide'], 520, 300, '#ffffff', 100); }
function v_ground(ctx, u, d) { const [sx, sy] = shakeOffset(u, 0.5, d, 12); ctx.save(); ctx.translate(sx, sy); skyShot(ctx, u, rS('ground', u, d), { town: false, night: 0.8, x: 1500, y: 260 });
  mountainsS(ctx, 800, 5, '#2a2440', 220); const k = prog(u, 1.5, 3.5); ctx.fillStyle = '#3a2a3a'; ctx.beginPath(); ctx.moveTo(500, 800); ctx.lineTo(760, 460); ctx.lineTo(1020, 800); ctx.fill();
  if (k > 0) { plume(ctx, u - 1.5, 760, 470, { height: 500 * k, width: 180, seed: 5, col: [60, 50, 60], light: [255, 160, 90], count: 50, alpha: 0.6, drift: 0.15 }); glow(ctx, 760, 470, 180 * k, '255,150,60', 0.9); }
  ground(ctx, 800, '#20182c'); ctx.strokeStyle = '#ff9a5a'; ctx.lineWidth = 5; const r = rng(4); ctx.beginPath(); let x = 0, y = 900; ctx.moveTo(x, y); while (x < W) { x += 40 + r() * 60; y = 880 + r() * 80; ctx.lineTo(x, y); } ctx.globalAlpha = Math.min(1, u); ctx.stroke(); ctx.globalAlpha = 1; ctx.restore();
  stampL(ctx, u, 1.2, d, ['THE GROUND STRETCHES', 'quakes and eruptions could follow'], 560, 360, '#ff9a6a', 76); }
function v_night(ctx, u, d) { const r = rS('night', u, d), lit = Math.min(1, (angAt(r) / A0) ** 2 / 25); bgSky(ctx, [mixHex('#060a24', '#3a5a8a', lit), mixHex('#0e1440', '#6a8ab0', lit), mixHex('#1a1e4a', '#a8b8d0', lit)]); starsL(ctx, 1 - lit, 380, 3);
  const R = skyR(r); glow(ctx, 1300, 320, R * 4, '230,240,255', 0.6); moonB(ctx, 1300, 320, R, { sun: [0, 0, 1] }); mountainsS(ctx, 820, 7, mixHex('#141830', '#4a5a70', lit), 140); ground(ctx, 820, mixHex('#10142a', '#3a4a5a', lit));
  for (let i = 0; i < 9; i++) treeT(ctx, 120 + i * 210, 900, 160, 0, mixHex('#142a20', '#2a5a3a', lit)); person2(ctx, 760, 1000, 130, { seed: 3, t: u });
  stampL(ctx, u, 1.5, d, ['16× BRIGHTER', 'a full Moon, 4× wider than normal'], 560, 300, '#ffffff', 100); }

// ---------------------------------------------------------------- THE LAST HOURS
function v_geo(ctx, u, d) { spaceL(ctx, 0.8); const cx = 560, cy = 560, ER = 170, r = rS('geo', u, d), sc = ER / 6371e3, mr = Math.min(1800, r * sc), MR = 1737e3 * sc;
  ctx.strokeStyle = 'rgba(160,220,255,0.35)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(cx, cy, 42164e3 * sc, 0, 6.283); ctx.stroke(); const s = rng(2); for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283 + u * 0.02; ctx.fillStyle = '#e8f0ff'; ctx.fillRect(cx + Math.cos(a) * 42164e3 * sc - 3, cy + Math.sin(a) * 42164e3 * sc - 3, 6, 6); }
  pair(ctx, u, cx, cy, ER, cx + mr * 0.94, cy - mr * 0.34, MR); label(ctx, 'GEOSTATIONARY SATELLITES', cx + 42164e3 * sc * 0.7 + 30, cy + 42164e3 * sc * 0.7, 26, '#9ad8ff'); label(ctx, 'to scale', 80, 1000, 24, 'rgba(255,255,255,0.6)'); }
function v_eclipse(ctx, u, d) { const k = easeInOut(prog(u, 0.5, d - 1)); bgSky(ctx, [mixHex('#3a7ad0', '#0a1028', k), mixHex('#7ab0e8', '#141c40', k), mixHex('#d8ecff', '#2a2a50', k)]); starsL(ctx, k * 0.6, 300, 6);
  const sx = 1100, sy = 330; glow(ctx, sx, sy, 300, '255,240,200', 0.8 * (1 - k)); ctx.fillStyle = '#fff8e0'; ctx.beginPath(); ctx.arc(sx, sy, 17, 0, 6.283); ctx.fill(); if (k > 0.6) { ctx.strokeStyle = `rgba(255,250,230,${(k - 0.6) * 2})`; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(sx, sy, 20, 0, 6.283); ctx.stroke(); }
  const R = skyR(rS('eclipse', u, d)) * 0.5; ctx.fillStyle = '#0a0c18'; ctx.beginPath(); ctx.arc(lerp(sx - 500, sx + 40, k), lerp(sy + 200, sy, k), R, 0, 6.283); ctx.fill(); town(ctx, u, 900, 14, mixHex('#3a4060', '#0e1226', k));
  crowd(ctx, u, 10, 990, 100, 7); stampL(ctx, u, 2, d, ['NOON, IN THE DARK', 'a sudden eclipse could cover a whole region'], 560, 420, '#ffd25a', 90); }
function v_sky(ctx, u, d) { const r = rS('sky', u, d); skyShot(ctx, u, r, { x: 1200, y: 420, night: 0.85, seed: 18, base: 920 }); crowd(ctx, u, 14, 1000, 110, 9);
  stampL(ctx, u, 1.5, d, ['ANOTHER WORLD', 'hanging over the horizon'], 520, 300, '#ffffff', 100); }
function v_roche(ctx, u, d) { spaceL(ctx, 0.7); const cx = 560, cy = 560, ER = 240, sc = ER / 6371e3, r = rS('roche', u, d), MR = 1737e3 * sc, mx = cx + r * sc * 0.97, my = cy - r * sc * 0.24;
  ctx.strokeStyle = '#ff9a6a'; ctx.setLineDash([14, 10]); ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(cx, cy, 18365e3 * sc, -0.9, 0.9); ctx.stroke(); ctx.setLineDash([]); label(ctx, 'ROCHE LIMIT', cx + 18365e3 * sc * 0.62, cy - 18365e3 * sc * 0.8, 30, '#ff9a6a');
  globe(ctx, cx, cy, ER, { lon0: u * 6, lat0: 12, t: u, clouds: 0.5, lights: true, sun: [-0.6, -0.3, 0.74] }); ctx.save(); ctx.translate(mx, my); ctx.rotate(Math.atan2(cy - my, cx - mx)); ctx.scale(1 + 0.08 * prog(u, 1, d), 1 - 0.04 * prog(u, 1, d)); moonB(ctx, 0, 0, MR, { crack: 0.3 * prog(u, 1, d) }); ctx.restore();
  stampL(ctx, u, 1.5, d, ['22 MINUTES LEFT', 'Earth\'s gravity starts tearing it apart'], 1400, 860, '#ff9a6a', 84); }
function v_cracks(ctx, u, d) { spaceL(ctx, 0.5, u * 20); const k = easeIn2(prog(u, 0, d)), R = lerp(420, 620, k); const [sx, sy] = shakeOffset(u, 1, d, 8); ctx.save(); ctx.translate(sx, sy);
  moonB(ctx, 960, 560, R, { sun: [-0.5, -0.4, 0.77], crack: 0.4 + 0.6 * k }); const r = rng(5); for (let i = 0; i < 40 * k; i++) { const a = r() * 6.283; rock(ctx, 960 + Math.cos(a) * (R + 20 + r() * 80), 560 + Math.sin(a) * (R + 20 + r() * 80), 6 + r() * 12, i, '#a8a098'); } ctx.restore();
  stampL(ctx, u, 2, d, ['TOO FAST TO BREAK UP', 'there isn\'t enough time'], 1380, 900, '#ffd25a', 72); }
function v_wind(ctx, u, d) { const [sx, sy] = shakeOffset(u, 0.5, d, 20); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#2a2a4a', '#5a5a7a', '#a8a0a8']); const R = lerp(700, 1300, easeIn2(prog(u, 0, d)));
  moonB(ctx, 960, -R * 0.35, R, { sun: [0, 0.6, 0.8], crack: 0.9 }); const g = ctx.createLinearGradient(0, 600, 0, 900); g.addColorStop(0, 'rgba(255,240,220,0)'); g.addColorStop(1, 'rgba(255,220,180,0.6)'); ctx.fillStyle = g; ctx.fillRect(0, 600, W, 300);
  for (let i = 0; i < 20; i++) cloudPuff(ctx, ((i * 137 + u * 900 * (i % 3 + 1)) % (W + 400)) - 200, 700 + (i % 5) * 50, 60 + (i % 4) * 20, 0.8); windLines(ctx, u, 60, 3, 4000, 0.5, 600, 1000);
  mountainsS(ctx, 900, 3, '#3a3048', 120); ground(ctx, 900, '#2a2438'); ctx.restore(); stampL(ctx, u, 1.2, d, ['HALF THE SKY', 'at nearly 10 km/s'], 520, 860, '#ffd25a', 110); }

// ---------------------------------------------------------------- IMPACT
function v_contact(ctx, u, d) { const [sx, sy] = shakeOffset(u, 0, 3, 24); ctx.save(); ctx.translate(sx, sy); spaceL(ctx, 0.8); const k = easeOut(prog(u, 0, d));
  globe(ctx, 760, 600, 470, { lon0: 40, lat0: 12, t: u, clouds: 0.5, lights: false }); moonB(ctx, 1260 - 60 * k, 520 + 20 * k, 128, { sun: [-0.7, -0.2, 0.68], crack: 0.9 });
  glow(ctx, 1150, 560, 300 + 600 * k, '255,200,120', 0.9 * (1 - 0.3 * k)); debris(ctx, u, 1150, 560, 160, 200 + 700 * k, 9, 1); glow(ctx, 1150, 560, 200 * (1 - k) + 40, '255,252,240', 0.95); ctx.restore();
  const f = Math.max(0, 1 - u / 0.5); if (f) { ctx.fillStyle = `rgba(255,250,240,${0.9 * f})`; ctx.fillRect(0, 0, W, H); }
  stampL(ctx, u, 1.5, d, ['8.4 MILLION×', 'the dinosaur-killing impact'], 560, 800, '#ffd25a', 120); }
function v_peel(ctx, u, d) { const [sx, sy] = shakeOffset(u, 0.2, d, 18); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#2a1030', '#7a2a30', '#e8703a']); const k = easeOut(prog(u, 0.2, d));
  ctx.fillStyle = '#5a4a5a'; ctx.beginPath(); ctx.moveTo(0, 820); for (let x = 0; x <= W; x += 40) { const dx = x - 960, lift = Math.max(0, 1 - Math.abs(dx) / (300 + 900 * k)) * 500 * k; ctx.lineTo(x, 820 - lift + Math.sin(x / 50) * 8); } ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
  glow(ctx, 960, 760, 600 + 500 * k, '255,170,80', 0.8); const r = rng(2); for (let i = 0; i < 140; i++) { const a = -Math.PI / 2 + (r() - 0.5) * 2.6, sp = 400 + r() * 1200, x = 960 + Math.cos(a) * sp * k, y = 760 + Math.sin(a) * sp * k * 0.8 + 300 * k * k; rock(ctx, x, y, 6 + r() * 20, i + u, r() < 0.5 ? '#ffb050' : '#6a5a5a'); }
  ctx.restore(); stampL(ctx, u, 1.5, d, ['THOUSANDS OF KM', 'of crust peeled open'], 560, 300, '#ffffff', 96); }
function v_boil(ctx, u, d) { const [sx, sy] = shakeOffset(u, 1, 2, 10); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#6a2a3a', '#c86a4a', '#f8c080']); const lvl = 760 + 220 * easeIn2(prog(u, 0.4, d));
  const g = ctx.createLinearGradient(0, lvl, 0, H); g.addColorStop(0, '#5a90b8'); g.addColorStop(1, '#2a5a80'); ctx.fillStyle = g; ctx.fillRect(0, lvl, W, H);
  for (let i = 0; i < 8; i++) plume(ctx, u + i * 2, 80 + i * 250, lvl, { height: 800, width: 300, seed: 60 + i, col: [240, 230, 225], light: [255, 255, 255], count: 40, alpha: 0.55, drift: 0.1 }); ctx.restore();
  stampL(ctx, u, 1.5, d, ['~1,000× OVER', 'enough heat to boil every ocean'], 560, 300, '#ffd25a', 110); }
function v_magma(ctx, u, d) { const k = easeInOut(prog(u, 0.2, d * 0.6)); bgSky(ctx, ['#3a1028', '#8a3030', '#e87040']);
  const g = ctx.createLinearGradient(0, 700, 0, H); g.addColorStop(0, mixHex('#6a4a3a', '#ffb050', k)); g.addColorStop(1, mixHex('#4a3028', '#e8602a', k)); ctx.fillStyle = g; ctx.fillRect(0, 700, W, H);
  const r = rng(23); for (let row = 0; row < 6; row++) for (let i = 0; i < 10; i++) { const y = 720 + row * row * 14 + row * 30, sc = 0.4 + row * 0.2, x = (i + 0.5 + (row % 2) * 0.5) * 200 - 100 + u * 15 * (row - 3), s = 60 * sc * (1 - 0.8 * k);
    if (s < 3) continue; ctx.fillStyle = '#3a2a2c'; ctx.beginPath(); ctx.ellipse(x, y, s * 1.6, s * 0.5, 0, 0, 6.283); ctx.fill(); }
  glow(ctx, 960, 900, 1200, '255,140,60', 0.4 * k); stampL(ctx, u, 1.5, d, ['A MAGMA OCEAN', 'across the whole planet'], 560, 300, '#ffd25a', 110); }
function v_orbit(ctx, u, d) { spaceL(ctx, 0.8); const k = easeInOut(prog(u, 0, d)); magmaGlobe(ctx, 960, 560, lerp(420, 440, k), u, 0.6 + 0.3 * k);
  ctx.save(); ctx.globalAlpha = 1 - k; moonB(ctx, 960 + 380 * (1 - k * 0.6), 480, 140 * (1 - 0.7 * k), { crack: 1 }); ctx.restore(); debris(ctx, u, 960, 560, 120, 560, 4, 1, ['#ffb070', '#c86a3a']); }
function v_sky2(ctx, u, d) { bgSky(ctx, ['#ff9a50', '#ffc070', '#ffe0a0']); const r = rng(7); for (let i = 0; i < 70; i++) { const p = (u * (0.3 + r() * 0.5) + r()) % 1, x = r() * 2200 - p * 400, y = -50 + p * 1000; rock(ctx, x, y, 3 + r() * 8, i, '#ff7a3a'); glow(ctx, x, y, 30, '255,240,200', 0.6); }
  mountainsS(ctx, 860, 6, '#6a2a2a', 150); ground(ctx, 860, '#ff8a3a'); stampL(ctx, u, 1.5, d, ['A GLOWING SKY', 'hot enough to melt metal'], 560, 300, '#ffffff', 100); }

// ---------------------------------------------------------------- AFTER
function v_life(ctx, u, d) { bgSky(ctx, ['#ff9a50', '#ffb070', '#ffd090']); const k = easeInOut(prog(u, 0.5, d)); for (let y = 300; y < H; y += 100) { const q = (y - 300) / 780; ctx.fillStyle = mixHex(mixHex('#ff8a3a', '#5a4040', q), '#ff7030', k * (1 - q) * 0.9); ctx.fillRect(0, y, W, 100); }
  const r = rng(5); for (let i = 0; i < 40; i++) { const x = r() * W, y = 600 + r() * 450; ctx.fillStyle = mixHex('#8aff9a', '#5a3030', k); ctx.beginPath(); ctx.ellipse(x, y, 10, 5, r() * 3, 0, 6.283); ctx.fill(); }
  label(ctx, 'MICROBES, KILOMETERS DEEP', 960, 560, 34, '#ffffff', 'center'); stampL(ctx, u, 2, d, ['ALMOST CERTAINLY', 'nothing survives'], 1400, 200, '#ffffff', 96); }
function v_merge(ctx, u, d) { spaceL(ctx, 0.8); magmaGlobe(ctx, 960, 560, 430, u, 0.8); ctx.save(); ctx.translate(960, 560); ctx.scale(1, 0.22); const r = rng(3); for (let i = 0; i < 600; i++) { const a = r() * 6.283 + u * 0.05, rr = 560 + r() * 320; if (Math.sin(a) < 0 && Math.abs(Math.cos(a) * rr) < 430) continue; ctx.fillStyle = `rgba(230,200,170,${0.5 + 0.4 * r()})`; ctx.fillRect(Math.cos(a) * rr, Math.sin(a) * rr, 4, 4); } ctx.restore();
  stampL(ctx, u, 1.5, d, ['+1.2% MASS', 'the Moon becomes part of Earth'], 1450, 860, '#ffd25a', 96); }
function v_cool(ctx, u, d) { bgSky(ctx, ['#3a3a4a', '#5a5a68', '#7a7a88']); ground(ctx, 760, '#3a3438'); const r = rng(3); for (let i = 0; i < 120; i++) { const x = r() * W, y = (r() * H + u * 900) % H; ctx.strokeStyle = 'rgba(220,230,255,0.35)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 10, y + 40); ctx.stroke(); }
  const lvl = lerp(1000, 820, easeInOut(prog(u, 0.5, d))); const g = ctx.createLinearGradient(0, lvl, 0, H); g.addColorStop(0, '#4a7aa0'); g.addColorStop(1, '#1a3a5a'); ctx.fillStyle = g; ctx.fillRect(0, lvl, W, H);
  stampL(ctx, u, 1.5, d, ['NEW OCEANS', 'after a very long time'], 560, 300, '#9ad8ff', 100); }
function v_notides(ctx, u, d) { bgSky(ctx, ['#2a1a4a', '#7a4a7a', '#f0a070']); sunDisc(ctx, 1300, 600, 50); starsL(ctx, 0.3, 200, 2);
  const g = ctx.createLinearGradient(0, 700, 0, H); g.addColorStop(0, '#4a6aa0'); g.addColorStop(1, '#1a2a50'); ctx.fillStyle = g; ctx.fillRect(0, 700, W, H); ctx.fillStyle = '#c8a878'; ctx.beginPath(); ctx.moveTo(0, 900); ctx.quadraticCurveTo(700, 820, W, 960); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
  stampL(ctx, u, 1.5, d, ['NO MOON', 'no moonlight, no eclipses'], 560, 300, '#ffffff', 110); stampL(ctx, u, 4, d, ['SOLAR TIDES ONLY', '~half as strong as today\'s tides'], 560, 520, '#9ad8ff', 70); }
function v_tilt(ctx, u, d) { spaceL(ctx, 0.7); const a = 0.41 + 0.25 * Math.sin(u * 0.9) * prog(u, 1, 3); ctx.save(); ctx.translate(960, 560); ctx.rotate(a); globe(ctx, 0, 0, 300, { lon0: u * 10, lat0: 0, t: u, clouds: 0.5, lights: false }); ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(0, -420); ctx.lineTo(0, 420); ctx.stroke(); ctx.restore();
  label(ctx, 'some studies suggest', 960, 960, 28, 'rgba(255,255,255,0.7)', 'center'); stampL(ctx, u, 1.5, d, ['A WOBBLIER TILT', 'and shifting seasons'], 1500, 300, '#ffd25a', 90); }
function v_last(ctx, u, d) { spaceL(ctx, 1, u * 2); const z = 1 + u * 0.008; ctx.save(); zoomB(ctx, z); sunDisc(ctx, 160, 300, 100); globe(ctx, 1100, 600, 420, { lon0: u * 4, lat0: 15, t: u, clouds: 0.5, lights: true, sun: [-0.8, -0.3, 0.5] });
  const k = easeInOut(prog(u, 0, 8)); moonB(ctx, lerp(1650, 1700, k), lerp(240, 200, k), 46); ctx.restore();
  if (u > d - 8) { const a = Math.min(1, (u - d + 8) * 1.5); ctx.save(); ctx.globalAlpha = a; outlined(ctx, 'WATCH IT FALL', 480, 760, 76, '#ffd25a'); outlined(ctx, 'or', 480, 850, 50, '#fff'); outlined(ctx, 'NEVER LOOK UP?', 480, 940, 76, '#9ad8ff'); ctx.restore(); } }

// ---------------------------------------------------------------- added beats
function v_day4(ctx, u, d) { skyShot(ctx, u, rS('day4', u, d), { seed: 21, x: 1300, y: 330 }); crowd(ctx, u, 10, 990, 110, 11); stampL(ctx, u, 1.5, d, ['2× WIDER', 'falling at 1.5 km/s'], 520, 380, '#ffd25a', 120); }
function v_ships(ctx, u, d) { const r = rS('ships', u, d); skyShot(ctx, u, r, { town: false, night: 0.5, x: 1500, y: 260 }); const sw = 30 * Math.sin(u * 0.6);
  sea(ctx, u, 760 + sw, ['#2a6aa8', '#0e3a6a']); ctx.save(); ctx.translate(820, 760 + sw); ctx.rotate(Math.sin(u * 0.6) * 0.02); ctx.fillStyle = '#3a3a4a'; ctx.beginPath(); ctx.moveTo(-260, -10); ctx.lineTo(260, -10); ctx.lineTo(220, 40); ctx.lineTo(-230, 40); ctx.fill();
  ctx.fillStyle = '#e8e8f0'; ctx.fillRect(-160, -80, 200, 70); ctx.fillStyle = '#e63946'; for (let i = 0; i < 5; i++) ctx.fillRect(-240 + i * 90, -50, 70, 40); ctx.restore();
  stampL(ctx, u, 1.5, d, ['A GENTLE SWELL', 'in the deep ocean, the tide is spread out'], 560, 300, '#9ad8ff', 90); }
function v_flash(ctx, u, d) { const sh = 26 * Math.min(1, u / d), sx = sh * Math.sin(u * 37), sy = sh * Math.cos(u * 29); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#3a3a5a', '#8a7a8a', '#e8c8a8']); moonB(ctx, 960, -900, 1500, { sun: [0, 0.6, 0.8], crack: 1 });
  const k = Math.pow(Math.min(1, u / d), 2); const g = ctx.createLinearGradient(0, 400, 0, 760); g.addColorStop(0, `rgba(255,250,235,${0.2 + 0.7 * k})`); g.addColorStop(1, `rgba(255,200,140,${0.4 * k})`); ctx.fillStyle = g; ctx.fillRect(0, 400, W, 360);
  mountainsS(ctx, 860, 3, '#3a3048', 120); ground(ctx, 860, '#2a2438'); ctx.restore(); ctx.fillStyle = `rgba(255,252,245,${0.85 * k * k})`; ctx.fillRect(0, 0, W, H);
  stampL(ctx, u, 0.8, d - 0.8, ['NOWHERE FOR THE AIR TO GO', 'crushed and heated into a blinding flash'], 760, 760, '#ffd25a', 70); }
function v_quake(ctx, u, d) { spaceL(ctx, 0.8); const cx = 900, cy = 560, R = 420; magmaGlobe(ctx, cx, cy, R, u, 0.35); const ix = cx + R * 0.55, iy = cy - R * 0.3;
  ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.283); ctx.clip(); for (let i = 0; i < 5; i++) { const p = ((u * 0.3 + i / 5) % 1); ctx.strokeStyle = `rgba(255,240,200,${0.8 * (1 - p)})`; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(ix, iy, p * R * 2, 0, 6.283); ctx.stroke(); } ctx.restore();
  stampL(ctx, u, 1.5, d, ['THE PLANET RINGS', 'shaking reaches the far side in ~20 min'], 1500, 780, '#ffffff', 80); }
