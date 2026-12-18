// ================================================================ scenes. Each: v_<name>(ctx, u, d) with u = local seconds, d = scene length.
// Simulation-time window per scene (years from the black hole's pass by the Sun): drives the HUD clock and the maps.
const SIMT = { orbit: [0.302, 0.3114], title: [0.3114, 0.33], far: [-9.75, -9.45], lens: [-9.4, -8.6], drift: [-8.6, -7.3], helpless: [-7.3, -6.6], ready: [-6.6, -5.6],
  neptune: [-5.5, -5.25], saturn: [-1.48, -1.3], jupiter: [-0.68, -0.42], normal: [-0.2, -0.15], inward: [-0.15, -0.01], heat: [-0.01, 0.02], pass: [-0.045, 0.06],
  unravel: [0.06, 12], taken: [0.05, 0.2], fade: [0.2, 0.26], plunge: [0.26, 0.3105], ring: [0.3112, 0.3115], tides: [0.3115, 0.3122], quake: [0.3122, 0.313], moon: [0.305, 0.4],
  loop: [0.4, 1.3], star: [1, 10] };
const simT = (n, u, d) => { const w = SIMT[n]; return w ? lerp(w[0], w[1], Math.min(1, u / d)) : null; };
const CHAPTER = { visitor: 'THE INVISIBLE VISITOR', detect: 'TEN YEARS OF WARNING', approach: 'THE APPROACH', flyby: 'THE FLYBY', stolen: 'STOLEN', dark: 'THE DARK YEAR', end: "WHAT'S LEFT" };
const SFX = { orbit: [[0, 'boom'], [0, 'roar:7.5']], title: [[0.1, 'swell:4'], [5, 'rumble:6']], void: [[0.2, 'air:6']], size: [[3.5, 'impact']], birth: [[2.2, 'boom'], [2.4, 'rumble:5']],
  galaxy: [[0.3, 'swell:5']], far: [[0.2, 'air:5']], lens: [[3, 'swell:4']], drift: [[1, 'heart:8']], helpless: [[0.5, 'rumble:6']], ready: [[0.3, 'impact'], [4, 'impact']],
  neptune: [[0.2, 'air:4']], saturn: [[0.4, 'swell:6']], jupiter: [[1.5, 'impact'], [3, 'rumble:6']], normal: [[0.5, 'air:8'], [10, 'heart:5']], inward: [[0.3, 'swell:8']],
  heat: [[0.5, 'air:8']], pass: [[3, 'roar:6'], [8, 'boom']], unravel: [[0.5, 'swell:10'], [12, 'rumble:8']], runs: [[0.5, 'air:6']], taken: [[1, 'drawback:3'], [5, 'boom']],
  fade: [[0.2, 'air:5']], plunge: [[0.3, 'roar:10'], [8, 'impact']], ring: [[0.5, 'swell:6']], tides: [[0.5, 'drawback:3'], [3, 'roar:8'], [6, 'boom']], quake: [[0.3, 'rumble:7'], [2, 'boom']],
  moon: [[2, 'swell:8'], [9, 'boom']], loop: [[0.5, 'air:6'], [9, 'roar:4']], star: [[0.4, 'swell:8']], freeze: [[0.3, 'air:8']], ice: [[0.5, 'rumble:6']], toll: [[0.5, 'heart:8']],
  shelter: [[0.5, 'air:8']], air: [[0.4, 'air:7']], family: [[0.5, 'swell:10']], last: [[0.5, 'swell:8'], [10, 'boom']] };

// ---------------------------------------------------------------- 1. COLD OPEN: Earth whips past the hole at 220 km/s
function shotOrbit(ctx, u, z = 1) { const [sx, sy] = shakeOffset(u, 0, 1.5, 16); ctx.save(); ctx.translate(sx, sy); zoomB(ctx, z, CX, CY);
  const bx = 640, by = 560; spaceL(ctx, 0.35, u * 40); lensStars(ctx, bx, by, 120, 700, 11, u * 60); bhShape(ctx, bx, by, 34);
  const a = -2.2 + u * 0.16, ex = bx + Math.cos(a) * 900, ey = by + Math.sin(a) * 380 + 260; // Earth swinging around below the hole
  ctx.save(); ctx.globalAlpha = 0.5; streaksH(ctx, u, 26, 3, 0.4); ctx.restore();
  globe(ctx, ex, ey, 300, { lon0: u * 30, lat0: 10, t: u, clouds: 0.5, lights: true, sun: [-0.7, -0.3, 0.6] });
  // tidal bulge: the ocean heaped toward the hole (stylised glow on the facing limb)
  const ang = Math.atan2(by - ey, bx - ex); ctx.save(); ctx.translate(ex, ey); ctx.rotate(ang); const g = ctx.createRadialGradient(300, 0, 0, 300, 0, 220); g.addColorStop(0, 'rgba(150,220,255,0.6)'); g.addColorStop(1, 'rgba(150,220,255,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(270, 0, 90, 260, 0, 0, 6.283); ctx.fill(); ctx.restore();
  ctx.restore(); }
function streaksH(ctx, u, n, seed, a = 0.5) { const r = rng(seed); for (let i = 0; i < n; i++) { const y = r() * H, len = 160 + r() * 500, x = ((r() * 2600 - u * 2600 * (0.6 + r())) % 2600 + 2600) % 2600 - 400; ctx.fillStyle = `rgba(220,230,255,${a * (0.3 + r() * 0.7)})`; ctx.fillRect(x, y, len, 2 + r() * 4); } }
function v_orbit(ctx, u, d) { shotOrbit(ctx, u, 1.06 + u * 0.01); const f = Math.max(0, 1 - u / 0.4); if (f) { ctx.fillStyle = `rgba(255,250,240,${0.7 * f})`; ctx.fillRect(0, 0, W, H); }
  stampL(ctx, u, 1.2, d - 0.4, ['220 KM/S', 'falling around a black hole'], 1450, 430, '#9ad8ff', 120); }
function v_title(ctx, u, d) { shotOrbit(ctx, u + 8, 1.14 - u * 0.004); ctx.fillStyle = 'rgba(10,8,40,0.35)'; ctx.fillRect(0, 0, W, H);
  const k = prog(u, 0, 0.25), s = lerp(1.15, 1, easeOut(k)); ctx.save(); ctx.globalAlpha = Math.min(1, k * 4); ctx.translate(CX, 300); ctx.scale(s, s);
  outlined(ctx, 'What if a', 0, -120, 96); outlined(ctx, 'BLACK HOLE', 0, 30, 190, '#b8a4ff'); outlined(ctx, 'passed through our solar system?', 0, 140, 80); ctx.restore(); }

// ---------------------------------------------------------------- 2. VISITOR
function v_void(ctx, u, d) { const k = u / d, bx = lerp(1300, 900, k), by = lerp(420, 540, k); spaceL(ctx, 0.2); lensStars(ctx, bx, by, lerp(60, 150, easeInOut(k)), 1100, 21, u * 20); bhShape(ctx, bx, by, lerp(14, 34, easeInOut(k)));
  stampL(ctx, u, 3.2, d - 0.3, ['1 SUN', 'of mass'], 420, 300, '#ffd25a', 130); stampL(ctx, u, 7.4, d - 0.3, ['~6 KM', 'wide'], 420, 700, '#b8a4ff', 130); }
function v_size(ctx, u, d) { const k = u / d; bgSky(ctx, ['#7ab8f0', '#bfe0f8', '#f4e6d0']);
  // the Sun crushes down to a dot first, then we drop to a city skyline
  if (u < 3.6) { spaceL(ctx); const r = lerp(380, 3, easeIn2(prog(u, 0.4, 3.4))); sunDisc(ctx, CX, CY, r); if (u > 3.2) bhShape(ctx, CX, CY, 8); outlined(ctx, 'THE WHOLE SUN...', CX, 140, 70); return; }
  const c = prog(u, 3.6, 5); mountainsS(ctx, 820, 4, '#8ab0c8', 140); cityLayer(ctx, 0, { base: 900, seed: 77, col: '#4a5a80', win: '#ffe6a0', winP: 0.25, hMin: 120, hMax: 420, wMin: 40, wMax: 110 }); ctx.fillStyle = '#3a4a6a'; ctx.fillRect(0, 900, W, H);
  const bx = CX + 120, by = lerp(-100, 360, easeOut(c)); lensStars(ctx, bx, by, 0, 0); bhShape(ctx, bx, by, 150, 1);
  ctx.strokeStyle = '#fff'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(bx - 150, by + 200); ctx.lineTo(bx + 150, by + 200); ctx.stroke(); label(ctx, '~6 km', bx, by + 245, 40, '#fff', 'center');
  outlined(ctx, '...crushed smaller than a city', CX, 140, 70); stampL(ctx, u, 9, d - 0.3, ['NO LIGHT', 'not even light escapes'], 420, 420, '#ffd25a', 110); }
function v_birth(ctx, u, d) { spaceL(ctx); const x0 = 700, y0 = 520, k = prog(u, 2.2, 3.4);
  if (u < 2.2) { const r = 160 + 30 * Math.sin(u * 3) * prog(u, 1, 2.2); sunDisc(ctx, x0, y0, r * lerp(1, 0.7, prog(u, 1.4, 2.2))); ctx.globalCompositeOperation = 'source-atop'; ctx.globalCompositeOperation = 'source-over'; glow(ctx, x0, y0, r * 2, '255,120,90', 0.4); }
  else { const R = 1800 * easeOut(prog(u, 2.2, 7)); const g = ctx.createRadialGradient(x0, y0, R * 0.5, x0, y0, R); g.addColorStop(0, 'rgba(255,200,140,0)'); g.addColorStop(0.8, `rgba(255,170,120,${0.5 * (1 - prog(u, 3, 10))})`); g.addColorStop(1, 'rgba(255,120,200,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x0, y0, R, 0, 6.283); ctx.fill();
    glow(ctx, x0, y0, 500 * (1 - prog(u, 2.2, 4)), '255,250,230', 1);
    const bx = x0 + easeIn2(prog(u, 3.4, d)) * 1400, by = y0 + easeIn2(prog(u, 3.4, d)) * 300; ctx.strokeStyle = 'rgba(190,170,255,0.6)'; ctx.lineWidth = 4; ctx.setLineDash([10, 12]); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(bx, by); ctx.stroke(); ctx.setLineDash([]); bhShape(ctx, bx, by, 18); }
  stampL(ctx, u, 3.2, 9, ['KICKED LOOSE', 'when a giant star collapsed'], 1300, 230, '#ffb070', 100); stampL(ctx, u, 9.4, d - 0.3, ['20 KM/S', 'drifting toward us'], 1300, 230, '#9ad8ff', 110); }
function v_galaxy(ctx, u, d) { spaceL(ctx, 0.5); const k = u / d; ctx.save(); ctx.translate(CX, CY + 30); ctx.scale(1 + k * 0.12, 0.55 + k * 0.06); ctx.rotate(u * 0.03);
  const r = rng(31); for (let i = 0; i < 3800; i++) { const arm = i % 2, t = r() * 4.2, a = t * 1.25 + arm * Math.PI + (r() - 0.5) * 0.6, rr = 40 + t * 150 + (r() - 0.5) * 60; ctx.fillStyle = `rgba(${200 + r() * 55},${190 + r() * 50},${255},${0.25 + 0.5 * r()})`; ctx.fillRect(Math.cos(a) * rr, Math.sin(a) * rr, 2.5, 2.5); }
  glow(ctx, 0, 0, 260, '255,230,180', 0.8); const nb = Math.floor(160 * prog(u, 1, 6)); const r2 = rng(9); for (let i = 0; i < nb; i++) { const a = r2() * 6.283, rr = 60 + r2() * 640; ctx.fillStyle = '#000'; ctx.strokeStyle = 'rgba(200,180,255,0.9)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(Math.cos(a) * rr, Math.sin(a) * rr, 5, 0, 6.283); ctx.fill(); ctx.stroke(); }
  ctx.restore(); stampL(ctx, u, 2.2, d - 0.3, ['~100 MILLION', 'black holes in our galaxy'], CX, 150, '#b8a4ff', 120); }

// ---------------------------------------------------------------- 3. DETECT
function mapHUD(ctx, ty, title) { label(ctx, title, 80, 120, 34, '#bfe6ff'); }
function v_far(ctx, u, d) { const ty = simT('far', u, d); spaceL(ctx, 0.6); const sc = lerp(9, 7.5, u / d);
  orbitMap(ctx, { ty, center: [12, -4], scale: sc, cy: CY, orbits: [1, 5.2, 9.5, 19.2, 30.1], show: ['Sun', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'BH'], trail: 2, bigBH: 1.2, labels: ['Neptune', 'BH', 'Sun'] });
  stampL(ctx, u, 1, d - 0.3, ['50 AU', 'fifty times farther than Earth'], 1450, 430, '#b8a4ff', 100); }
function v_lens(ctx, u, d) { spaceL(ctx, 0); const k = u / d, bx = lerp(700, 1100, k), by = 520; ctx.save(); ctx.beginPath(); ctx.arc(CX, CY, 470, 0, 6.283); ctx.clip(); bgSky(ctx, ['#03051a', '#060a28', '#0a1036']); lensStars(ctx, bx, by, 90, 1300, 41, 0); ctx.restore();
  ctx.strokeStyle = 'rgba(200,230,255,0.5)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(CX, CY, 470, 0, 6.283); ctx.stroke(); ctx.beginPath(); ctx.moveTo(CX - 470, CY); ctx.lineTo(CX - 420, CY); ctx.moveTo(CX + 420, CY); ctx.lineTo(CX + 470, CY); ctx.moveTo(CX, CY - 470); ctx.lineTo(CX, CY - 420); ctx.stroke();
  // inset: brightness of one background star (a real microlensing light curve shape)
  const gx = 1480, gy = 640, gw = 360, gh = 200; ctx.fillStyle = 'rgba(10,14,50,0.8)'; roundRect(ctx, gx - 20, gy - gh - 40, gw + 40, gh + 90, 16); ctx.fill(); label(ctx, 'STAR BRIGHTNESS', gx, gy - gh - 6, 22, '#bfe6ff');
  ctx.strokeStyle = '#ffd25a'; ctx.lineWidth = 4; ctx.beginPath(); for (let i = 0; i <= 100 * Math.min(1, k * 1.3); i++) { const x = i / 100, uu = Math.hypot((x - 0.55) * 4, 0.25), A = (uu * uu + 2) / (uu * Math.sqrt(uu * uu + 4)); const y = gy - (A - 1) / 3 * gh; i ? ctx.lineTo(gx + x * gw, y) : ctx.moveTo(gx + x * gw, y); } ctx.stroke();
  stampL(ctx, u, 7, d - 0.3, ['SOMETHING', 'is bending the light'], 420, 220, '#ffd25a', 100); }
function v_drift(ctx, u, d) { const ty = simT('drift', u, d); spaceL(ctx, 0.5); const P = orbitMap(ctx, { ty, center: 'Sun', scale: 15, cx: 780, orbits: [5.2, 9.5, 19.2, 30.1], show: ['Sun', 'Jupiter', 'Saturn', 'Uranus', 'Neptune'], trail: 4, labels: ['Uranus', 'Neptune'] });
  const b = tpos('BH', ty), [bx, by] = P(b[0], b[1]); if (u > 6) { const a = prog(u, 6, 8); ctx.strokeStyle = `rgba(255,200,120,${a})`; ctx.lineWidth = 3; ctx.setLineDash([12, 10]); ctx.beginPath(); for (const n of ['Uranus', 'Neptune', 'Saturn']) { const p = tpos(n, ty), [x, y] = P(p[0], p[1]); ctx.moveTo(x, y); ctx.lineTo(bx, by); } ctx.stroke(); ctx.setLineDash([]); bhShape(ctx, bx, by, 12, a); }
  stampL(ctx, u, 2, 9, ['OFF COURSE', 'planets slip from their predicted paths'], 1460, 430, '#ffb070', 96); stampL(ctx, u, 10, d - 0.3, ['MASS: 1 SUN', 'heading our way'], 1460, 430, '#b8a4ff', 110); }
function v_helpless(ctx, u, d) { bgSky(ctx, ['#0e1236', '#1a2050', '#202860']); const k = u / d;
  // mission-control wall: one huge screen with the incoming path
  ctx.fillStyle = '#0a0e2a'; roundRect(ctx, 260, 90, 1400, 640, 20); ctx.fill(); ctx.save(); ctx.beginPath(); roundRect(ctx, 280, 110, 1360, 600, 14); ctx.clip(); bgSky(ctx, ['#081030', '#0c1640', '#0c1640']);
  orbitMap(ctx, { ty: simT('helpless', u, d), center: 'Sun', scale: 10, cx: 760, cy: 420, orbits: [5.2, 9.5, 19.2, 30.1], show: ['Sun', 'Neptune', 'Uranus', 'Saturn', 'Jupiter', 'BH'], trail: 6, labels: ['BH'] });
  const p0 = tpos('BH', simT('helpless', u, d)); ctx.strokeStyle = 'rgba(255,120,120,0.7)'; ctx.lineWidth = 3; ctx.setLineDash([14, 10]); ctx.beginPath(); ctx.moveTo(760 + p0[0] * 10, 420 - p0[1] * 10); ctx.lineTo(760, 420); ctx.stroke(); ctx.setLineDash([]); label(ctx, 'IMPACT? NO. A CLOSE PASS', 1000, 180, 30, '#ffb0a0'); ctx.restore();
  for (let i = 0; i < 9; i++) person2(ctx, 200 + i * 200 + (i % 2) * 40, 1080 - (i % 2) * 20, 300 + (i % 3) * 30, { seed: i + 2, t: u });
  ctx.fillStyle = '#141a3a'; ctx.fillRect(0, 1040, W, 40); stampL(ctx, u, 3, d - 0.3, ['UNSTOPPABLE', 'nothing we build could nudge it'], CX, 860, '#ffd25a', 110); }
function v_ready(ctx, u, d) { // cross-section: city above, new tunnels and a seed vault below, being dug as we watch
  bgSky(ctx, ['#86c0ee', '#bfe2f6', '#f6e8d6']); cityLayer(ctx, 0, { base: 470, seed: 15, col: '#5a6a90', win: '#ffe6a0', winP: 0.2, hMin: 90, hMax: 300, wMin: 40, wMax: 100 });
  const g = ctx.createLinearGradient(0, 470, 0, H); g.addColorStop(0, '#8a6a4a'); g.addColorStop(1, '#4a3428'); ctx.fillStyle = g; ctx.fillRect(0, 470, W, H); const k = easeInOut(prog(u, 0.5, d - 1));
  ctx.fillStyle = '#2a1e1a'; for (let i = 0; i < 4; i++) { const y = 600 + i * 110, w = 1500 * Math.min(1, k * 1.4 - i * 0.15); if (w > 0) { roundRect(ctx, 200, y, w, 60, 28); ctx.fill(); for (let j = 0; j < w / 90; j++) glow(ctx, 230 + j * 90, y + 30, 26, '255,220,150', 0.7); } }
  ctx.fillStyle = '#d8d0c0'; roundRect(ctx, 1500, 380, 240, 90, 10); ctx.fill(); label(ctx, 'SEED VAULT', 1620, 440, 28, '#2a2a4a', 'center');
  for (let i = 0; i < 6; i++) person2(ctx, 300 + i * 260 + Math.sin(u + i) * 20, 470, 120, { seed: i + 5, t: u });
  stampL(ctx, u, 1, d - 0.3, ['10 YEARS', 'to get ready'], 420, 230, '#ffd25a', 120); }

// ---------------------------------------------------------------- 4. APPROACH
function v_neptune(ctx, u, d) { const ty = simT('neptune', u, d); spaceL(ctx, 0.5); orbitMap(ctx, { ty, center: 'Sun', scale: 15, cx: 900, orbits: [5.2, 9.5, 19.2, 30.1], show: ['Sun', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'BH'], trail: 3, labels: ['Neptune', 'BH'] });
  ctx.save(); globeTint(ctx, 1600, 760, 150, '#4a6af0', '#2a3aa0', u); ctx.restore(); label(ctx, 'NEPTUNE', 1600, 960, 30, '#bfe6ff', 'center'); stampL(ctx, u, 1, d - 0.3, ['30 AU', 'crossing Neptune\'s orbit'], 1500, 430, '#b8a4ff', 96); }
function globeTint(ctx, x, y, r, c1, c2, u, bands = true) { const g = ctx.createRadialGradient(x - r * 0.4, y - r * 0.4, r * 0.1, x, y, r); g.addColorStop(0, c1); g.addColorStop(1, c2); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill();
  if (bands) { ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.clip(); ctx.globalAlpha = 0.18; for (let i = -4; i <= 4; i++) { ctx.fillStyle = i % 2 ? '#ffffff' : '#000033'; ctx.fillRect(x - r, y + i * r * 0.22 + Math.sin(u + i) * 4, 2 * r, r * 0.1); } ctx.restore(); }
  const sh = ctx.createRadialGradient(x - r * 0.5, y - r * 0.5, r * 0.6, x, y, r * 1.1); sh.addColorStop(0, 'rgba(0,0,20,0)'); sh.addColorStop(1, 'rgba(0,0,20,0.6)'); ctx.fillStyle = sh; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.283); ctx.fill(); }
function v_saturn(ctx, u, d) { const k = u / d; spaceL(ctx, 0.2); lensStars(ctx, lerp(1500, 1300, k), 300, 70, 900, 51, u * 30); const x = lerp(700, 760, k), y = 640, r = 260;
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.35); ctx.strokeStyle = 'rgba(240,220,170,0.55)'; for (let i = 0; i < 6; i++) { ctx.lineWidth = 14 - i; ctx.beginPath(); ctx.ellipse(0, 0, r * (1.5 + i * 0.12), r * (0.35 + i * 0.03), 0, Math.PI, 2 * Math.PI); ctx.stroke(); } ctx.restore();
  globeTint(ctx, x, y, r, '#f6e2b0', '#b08a50', u); ctx.save(); ctx.translate(x, y); ctx.rotate(-0.35); ctx.strokeStyle = 'rgba(250,230,180,0.7)'; for (let i = 0; i < 6; i++) { ctx.lineWidth = 14 - i; ctx.beginPath(); ctx.ellipse(0, 0, r * (1.5 + i * 0.12), r * (0.35 + i * 0.03), 0, 0, Math.PI); ctx.stroke(); } ctx.restore();
  stampL(ctx, u, 1.5, d - 0.3, ['18 MONTHS', 'still nothing to see'], 1460, 820, '#ffd25a', 100); }
function v_jupiter(ctx, u, d) { const ty = simT('jupiter', u, d); spaceL(ctx, 0.5); const sc = 95, P = orbitMap(ctx, { ty, center: 'Sun', scale: sc, cx: 820, cy: CY + 40, orbits: [1, 1.52, 5.2], show: ['Sun', 'Earth', 'Mars', 'Jupiter', 'BH'], trail: 0.3, labels: ['Jupiter', 'BH', 'Earth'] });
  const b = tpos('BH', ty), s0 = tpos('Sun', ty), r = rng(61); // belt rocks: each gets a kick ~ 2GM/(b v) from the hole's pass (impulse picture)
  for (let i = 0; i < 1400; i++) { const a0 = r() * 6.283, a = 2.2 + r() * 1.1, w = 2 * Math.PI / Math.pow(a, 1.5), th = a0 + w * ty, x = s0[0] + a * Math.cos(th), y = s0[1] + a * Math.sin(th);
    const dx = x - b[0], dy = y - b[1], dd = Math.hypot(dx, dy), kick = Math.min(0.9, 0.08 / (dd * dd + 0.02)); const [px, py] = P(x - dx / dd * kick, y - dy / dd * kick); ctx.fillStyle = kick > 0.1 ? 'rgba(255,190,120,0.95)' : 'rgba(190,180,170,0.7)'; ctx.fillRect(px, py, 2.5, 2.5); }
  stampL(ctx, u, 1.5, d - 0.3, ['8 MONTHS', 'through the asteroid belt'], 1500, 430, '#ffb070', 100); }
function v_normal(ctx, u, d) { const k = u / d; bgSky(ctx, ['#1a2a6a', '#5a4a8a', '#f0a070']); starsL(ctx, 0.7 * (1 - k * 0.2), 260, 4); mountainsS(ctx, 760, 6, '#3a3a6a', 120);
  sea(ctx, u, 780, ['#4a5a9a', '#2a2a5a']); ctx.fillStyle = '#e8c890'; ctx.beginPath(); ctx.moveTo(0, 900); ctx.quadraticCurveTo(CX, 840, W, 900); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
  for (let i = 0; i < 7; i++) person2(ctx, 260 + i * 220, 960 + (i % 2) * 20, 170 + (i % 3) * 20, { seed: i + 11, t: u }); palm(ctx, 1750, 930, 420, Math.sin(u * 0.7) * 10); palm(ctx, 140, 940, 360, Math.sin(u * 0.6 + 1) * 10);
  if (u > 9) { const a = prog(u, 9, 10.5); ctx.strokeStyle = `rgba(255,220,150,${a})`; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(1180, 260, 50 + 6 * Math.sin(u * 2), 0, 6.283); ctx.stroke(); label(ctx, "IT'S RIGHT THERE", 1260, 270, 30, '#ffd8a0'); }
  stampL(ctx, u, 1, 8.5, ['10 WEEKS', 'and the sky looks normal'], CX, 200, '#ffd25a', 110); }

// ---------------------------------------------------------------- 5. FLYBY
function v_inward(ctx, u, d) { const ty = simT('inward', u, d); spaceL(ctx, 0.5); orbitMap(ctx, { ty, center: 'Sun', scale: 300, cx: 820, orbits: [0.39, 0.72, 1, 1.52], show: ['Sun', 'Mercury', 'Venus', 'Earth', 'Mars', 'BH'], trail: 0.25, labels: ['Earth', 'BH', 'Sun'] });
  stampL(ctx, u, 2, 7.5, ['TUG OF WAR', 'two suns of gravity'], 1500, 430, '#b8a4ff', 96); stampL(ctx, u, 8, d - 0.3, ['SUNLIGHT ×2', 'our orbit bends inward'], 1500, 430, '#ffd25a', 104); }
function v_heat(ctx, u, d) { const k = u / d; bgSky(ctx, ['#f8d080', '#fbe0a0', '#fff0c8']); sunDisc(ctx, 1500, 220, 140 + 10 * Math.sin(u)); const y = 760;
  ctx.save(); ctx.globalAlpha = 0.9; cityLayer(ctx, 0, { base: y, seed: 41, col: '#c88a5a', win: '#fff2c0', winP: 0.1, hMin: 140, hMax: 460, wMin: 50, wMax: 130 }); ctx.restore(); ctx.fillStyle = '#b89060'; ctx.fillRect(0, y, W, H);
  ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 3; for (let i = 0; i < 12; i++) { ctx.beginPath(); for (let x = 0; x < W; x += 20) { const yy = 650 + i * 12 + Math.sin(x * 0.02 + u * 3 + i) * 5; x ? ctx.lineTo(x, yy) : ctx.moveTo(x, yy); } ctx.stroke(); }
  for (let i = 0; i < 6; i++) person2(ctx, 300 + i * 260, 1000, 230, { seed: i + 21, t: u * 0.6 }); // thermometer
  const tx = 200, ty = 280, lvl = lerp(0.55, 0.95, easeInOut(k)); ctx.fillStyle = '#fff'; roundRect(ctx, tx - 26, ty - 200, 52, 400, 26); ctx.fill(); ctx.fillStyle = '#f07050'; roundRect(ctx, tx - 14, ty + 190 - 380 * lvl, 28, 380 * lvl, 14); ctx.fill(); ctx.beginPath(); ctx.arc(tx, ty + 210, 46, 0, 6.283); ctx.fill();
  stampL(ctx, u, 1.2, d - 0.3, ['HEATWAVE', 'like nothing in history'], CX, 200, '#ff9a50', 120); }
function v_pass(ctx, u, d) { const ty = simT('pass', u, d); spaceL(ctx, 0.5); const P = orbitMap(ctx, { ty, center: 'Sun', scale: 330, cx: 860, orbits: [0.39, 0.72, 1], show: ['Sun', 'Mercury', 'Venus', 'Earth', 'BH'], trail: 0.08, labels: ['BH', 'Earth', 'Sun'], bigBH: 1.4 });
  const s0 = tpos('Sun', ty), s1 = tpos('Sun', ty - 0.02), [x, y] = P(s0[0], s0[1]); if (u > 7) { const a = prog(u, 7, 8); ctx.strokeStyle = `rgba(255,210,120,${a})`; ctx.lineWidth = 6; const vx = s0[0] - s1[0], vy = s0[1] - s1[1], vl = Math.hypot(vx, vy) || 1; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + vx / vl * 180, y - vy / vl * 180); ctx.stroke(); }
  stampL(ctx, u, 1.5, 7, ['65 KM/S', 'closer than Earth\'s orbit'], 1520, 430, '#b8a4ff', 110); stampL(ctx, u, 8.5, d - 0.3, ['SUN SHOVED', '17 km/s off course'], 1520, 430, '#ffd25a', 110); }
function v_unravel(ctx, u, d) { const k = easeInOut(Math.min(1, u / (d - 2))), ty = lerp(SIMT.unravel[0], SIMT.unravel[1], k * k); spaceL(ctx, 0.5); const sc = lerp(160, 9, Math.pow(k, 0.5));
  orbitMap(ctx, { ty, center: 'Sun', scale: sc, cx: CX, show: ['Sun', 'Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'BH'], trail: Math.max(0.2, ty * 0.6), labels: ['Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Earth', 'BH'] });
  stampL(ctx, u, 9, 16, ['6 PLANETS', 'flung into interstellar space'], 1480, 430, '#ffb070', 100); stampL(ctx, u, 17, d - 0.3, ['SUN KEEPS', 'only Mercury'], 1500, 430, '#ffd25a', 104); }
const RUNS = "EEECEEKKKEEEEEEEKKKKKKKEEEECCECEKEEEEEEEEKKKKKCCEECCCECKKEEEEEEEEKKKKKCCECCCCCKKKEEEEEKKKKKKKKCCCC"; // filled below from the scan (E ejected, K kept, C captured)
function v_runs(ctx, u, d) { bgSky(ctx, ['#0a0e30', '#121848', '#1a2058']); const n = Math.floor(96 * Math.min(1, prog(u, 0.5, 9)));
  for (let i = 0; i < 96; i++) { const col = i % 16, row = Math.floor(i / 16), x = 240 + col * 92, y = 210 + row * 92, o = RUNS[i]; if (i >= n) { ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.lineWidth = 2; ctx.strokeRect(x - 34, y - 34, 68, 68); continue; }
    const hl = (o === 'E' && u > 10 && u < 16) || (o === 'K' && u > 16 && u < 22) || (o === 'C' && u > 22); ctx.globalAlpha = hl || u < 10 ? 1 : 0.3;
    ctx.fillStyle = o === 'E' ? '#4aa0ff' : o === 'K' ? '#ffd25a' : '#b8a4ff'; roundRect(ctx, x - 34, y - 34, 68, 68, 12); ctx.fill(); ctx.fillStyle = '#0a0e30'; ctx.font = `900 34px ${FONT}`; ctx.textAlign = 'center'; ctx.fillText(o === 'E' ? '→' : o === 'K' ? '☉' : '●', x, y + 12); ctx.globalAlpha = 1; }
  label(ctx, '96 SIMULATED FLYBYS', CX, 120, 50, '#fff', 'center');
  const leg = [['FLUNG INTO SPACE', '~46%', '#4aa0ff', 10], ['KEPT, WILD ORBIT', '~33%', '#ffd25a', 16], ['TAKEN BY THE BLACK HOLE', '~21%', '#b8a4ff', 22]];
  leg.forEach(([t, p, c, at], i) => { if (u > at) { const x = 300 + i * 520; outlined(ctx, p, x, 900, 90, c, 'left'); label(ctx, t, x, 950, 28, '#fff'); } }); }
function v_taken(ctx, u, d) { const ty = simT('taken', u, d); spaceL(ctx, 0.5); orbitMap(ctx, { ty, center: 'BH', scale: 260, cx: 1100, orbits: [], show: ['Sun', 'Earth', 'BH', 'Venus', 'Mercury'], trail: 0.12, labels: ['Earth', 'BH', 'Sun'], bigBH: 1.6 });
  stampL(ctx, u, 1.5, d - 0.3, ['TAKEN', 'Earth is pulled away from the Sun'], 460, 220, '#b8a4ff', 130); }

// ---------------------------------------------------------------- 6. STOLEN
function v_fade(ctx, u, d) { const k = u / d; spaceL(ctx, 0.8); sunDisc(ctx, 1500, 300, lerp(60, 34, k), lerp(1, 0.6, k)); globe(ctx, 600, 680, 420, { lon0: 20 + u * 4, lat0: 15, t: u, clouds: 0.5, lights: true, sun: [0.7, -0.4, 0.55] });
  ctx.fillStyle = `rgba(5,8,30,${0.25 * k})`; ctx.fillRect(0, 0, W, H); stampL(ctx, u, 1, d - 0.3, ['SUNLIGHT 27%', '2× farther from the Sun'], 1450, 620, '#ffd25a', 100); }
function v_plunge(ctx, u, d) { const k = u / d, [sx, sy] = shakeOffset(u, 2, d, 6 + 10 * k); ctx.save(); ctx.translate(sx, sy); spaceL(ctx, 0.3); ctx.globalAlpha = 0.3 + 0.6 * k; streaksH(ctx, u * (1 + k * 3), 60, 9, 0.7); ctx.globalAlpha = 1;
  const bx = lerp(1700, 1250, easeIn2(k)), by = 460; lensStars(ctx, bx, by, lerp(30, 140, easeIn2(k)), 600, 71, u * 200 * k); bhShape(ctx, bx, by, lerp(8, 30, easeIn2(k)));
  globe(ctx, 560, 600, 360, { lon0: u * 10, lat0: 10, t: u, clouds: 0.5, lights: true, sun: [0.6, -0.3, 0.7] }); ctx.restore();
  const v = Math.round(lerp(60, 220, easeIn2(k))); ctx.fillStyle = 'rgba(10,10,40,0.7)'; roundRect(ctx, 1380, 820, 440, 160, 18); ctx.fill(); label(ctx, 'SPEED', 1410, 870, 26, '#bfe6ff'); outlined(ctx, `${v} KM/S`, 1790, 950, 70, '#fff', 'right');
  stampL(ctx, u, 6, d - 0.3, ['FASTEST EVER', 'faster than any spacecraft'], CX, 200, '#9ad8ff', 100); }
function v_ring(ctx, u, d) { const k = u / d; bgSky(ctx, ['#060a26', '#0e1640', '#1a2050']); lensStars(ctx, 1150, 330, 26, 1500, 81, u * 6); bhShape(ctx, 1150, 330, 3); mountainsS(ctx, 900, 9, '#121838', 140); ctx.fillStyle = '#0e1430'; ctx.fillRect(0, 900, W, H);
  for (let i = 0; i < 3; i++) person2(ctx, 520 + i * 90, 930, 150, { seed: 40 + i, t: u });
  if (u > 4) { const a = prog(u, 4, 5); ctx.globalAlpha = a; ctx.fillStyle = 'rgba(10,12,40,0.85)'; roundRect(ctx, 1380, 560, 440, 260, 18); ctx.fill(); moonFx(ctx, 1500, 690, 70, {}); ctx.strokeStyle = '#d8ccff'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(1700, 690, 17, 0, 6.283); ctx.stroke(); label(ctx, 'FULL MOON', 1500, 800, 22, '#fff', 'center'); label(ctx, 'THE RING', 1700, 800, 22, '#d8ccff', 'center'); ctx.globalAlpha = 1; }
  stampL(ctx, u, 1, d - 0.3, ['5 MILLION KM', 'and you can barely see it'], 560, 200, '#b8a4ff', 100); }
function v_tides(ctx, u, d) { const k = u / d, [sx, sy] = shakeOffset(u, 4, d, 10); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#3a3a7a', '#7a6a9a', '#c8a0a0']); const base = 820;
  cityLayer(ctx, 0, { base, seed: 52, col: '#4a4a70', win: '#ffe0a0', winP: 0.3, hMin: 160, hMax: 520, wMin: 50, wMax: 120 }); ctx.fillStyle = '#3a3a5a'; ctx.fillRect(0, base, W, H);
  const h = 650 * easeInOut(prog(u, 3, 9)); sea(ctx, u, base + 40 - h * 0.2, ['#3a7ab0', '#1a4a80']); waveWall(ctx, u, lerp(W + 200, 300, easeInOut(prog(u, 3, 10))), base + 60, h, 4, '#2a80b8'); ctx.restore();
  stampL(ctx, u, 1, 7, ['10,000×', 'the Moon\'s tidal pull'], 460, 200, '#9ad8ff', 120); stampL(ctx, u, 7.5, d - 0.3, ['~100s OF METERS', 'tides over the coastlines'], 560, 200, '#ffd25a', 88); }
function v_quake(ctx, u, d) { const [sx, sy] = shakeOffset(u, 0.3, d, 18); ctx.save(); ctx.translate(sx, sy); bgSky(ctx, ['#4a2a4a', '#9a5a5a', '#e8a070']); mountainsS(ctx, 700, 13, '#5a3a4a', 220);
  plume(ctx, u * 1.5, 1450, 520, { height: 600, width: 300, seed: 9, col: [90, 70, 80], light: [255, 170, 110], count: 40, alpha: 0.6, drift: 0.5 }); glow(ctx, 1450, 520, 140, '255,160,80', 0.8);
  ctx.fillStyle = '#6a4a4a'; ctx.fillRect(0, 760, W, H); const r = rng(5); ctx.strokeStyle = '#ffb060'; ctx.lineWidth = 6; for (let i = 0; i < 6; i++) { let x = r() * W, y = 780; ctx.beginPath(); ctx.moveTo(x, y); const L = 8 * prog(u, i * 0.6, i * 0.6 + 2); for (let j = 0; j < L; j++) { x += (r() - 0.5) * 140; y += 40; ctx.lineTo(x, y); } ctx.stroke(); }
  cityLayer(ctx, 0, { base: 770, seed: 63, col: '#3a2a3a', win: '#ffd0a0', winP: 0.2, hMin: 80, hMax: 260, wMin: 40, wMax: 90, x0: 0, x1: 1100 }); ctx.restore();
  stampL(ctx, u, 1, d - 0.3, ['THE GROUND FLEXES', 'quakes and eruptions everywhere'], 800, 330, '#ffb070', 90); }
function v_moon(ctx, u, d) { const k = u / d; spaceL(ctx, 0.6); const sep = easeInOut(prog(u, 2, d - 1)); const ex = lerp(860, 600, sep), ey = 560, mx = lerp(1080, 1600, sep), my = lerp(450, 260, sep);
  ctx.strokeStyle = 'rgba(200,200,220,0.3)'; ctx.lineWidth = 2; ctx.setLineDash([8, 10]); ctx.beginPath(); ctx.ellipse(ex, ey, 230 * (1 - sep * 0.5), 120 * (1 - sep * 0.5), 0, 0, 6.283); ctx.stroke(); ctx.setLineDash([]);
  globe(ctx, ex, ey, 190, { lon0: u * 8, lat0: 15, t: u, clouds: 0.5, lights: true, sun: [0.5, -0.4, 0.7] }); moonFx(ctx, mx, my, 60, {});
  stampL(ctx, u, 3, 10, ['THE MOON', 'ripped away'], 1450, 820, '#d8d8e8', 110); stampL(ctx, u, 10.5, d - 0.3, ['4.5 BILLION YEARS', 'together, then apart'], 1400, 820, '#ffd25a', 90); }

// ---------------------------------------------------------------- 7. DARK
function v_loop(ctx, u, d) { const ty = simT('loop', u, d); spaceL(ctx, 0.5); orbitMap(ctx, { ty, center: 'BH', scale: 520, cx: 1000, cy: CY + 60, show: ['BH', 'Earth', 'Moon'], trail: 0.3, labels: ['Earth', 'Moon', 'BH'], bigBH: 1.8, step: 0.3 / 70 });
  stampL(ctx, u, 2, d - 0.3, ['1 YEAR = 112 DAYS', 'one loop around the black hole'], 460, 200, '#b8a4ff', 90); }
function v_star(ctx, u, d) { const k = u / d; bgSky(ctx, [mixHex('#6a8ac0', '#060a26', k), mixHex('#a0b8d8', '#0e1640', k), mixHex('#d8d0c8', '#1a2050', k)]); starsL(ctx, k, 500, 6); const r = lerp(60, 3, Math.pow(k, 0.4)); sunDisc(ctx, 1400, 300, r, lerp(1, 0.8, k));
  mountainsS(ctx, 820, 21, mixHex('#5a6a8a', '#0e1230', k), 200); ctx.fillStyle = mixHex('#e8eef4', '#1a2040', k); ctx.fillRect(0, 820, W, H);
  stampL(ctx, u, 1, 8, ['SUNLIGHT 2%', 'one year after the flyby'], 500, 220, '#ffd25a', 100); stampL(ctx, u, 8.5, d - 0.3, ['JUST A STAR', 'after ten years'], 500, 220, '#fff2c0', 110); }
function v_freeze(ctx, u, d) { const k = u / d; bgSky(ctx, ['#060a26', '#101a44', '#1a2856']); starsL(ctx, 1, 400, 8); cityLayer(ctx, 0, { base: 820, seed: 71, col: '#3a4a6a', win: '#a0c0ff', winP: 0.08, hMin: 140, hMax: 480, wMin: 50, wMax: 130 });
  ctx.fillStyle = '#dfe8f4'; ctx.fillRect(0, 820, W, H); const r = rng(3); ctx.fillStyle = 'rgba(240,246,255,0.8)'; for (let i = 0; i < 300; i++) { const x = (r() * W + u * 30) % W, y = (r() * H + u * (60 + r() * 60)) % H; ctx.fillRect(x, y, 3, 3); }
  const T = Math.round(lerp(15, -70, easeInOut(prog(u, 0.5, d - 1)))); ctx.fillStyle = 'rgba(10,14,50,0.75)'; roundRect(ctx, 1460, 120, 380, 150, 18); ctx.fill(); label(ctx, 'AVERAGE TEMP', 1490, 170, 24, '#bfe6ff'); outlined(ctx, `${T} °C`, 1810, 245, 72, T < 0 ? '#9ad8ff' : '#fff', 'right'); }
function v_ice(ctx, u, d) { const k = u / d; bgSky(ctx, ['#060a26', '#0e1640', '#1a2050']); starsL(ctx, 1, 260, 2); const top = 300, ice = lerp(10, 140, easeInOut(k));
  const g = ctx.createLinearGradient(0, top, 0, H); g.addColorStop(0, '#2a5a8a'); g.addColorStop(1, '#0a1a3a'); ctx.fillStyle = g; ctx.fillRect(0, top, W, H); ctx.fillStyle = '#e4eef8'; ctx.fillRect(0, top - 20, W, ice + 20);
  ctx.fillStyle = 'rgba(255,255,255,0.4)'; for (let i = 0; i < 40; i++) ctx.fillRect(i * 50, top + ice - 6, 30, 3);
  for (let i = 0; i < 3; i++) { const x = 400 + i * 560; ctx.fillStyle = '#3a2a3a'; ctx.beginPath(); ctx.moveTo(x - 80, H); ctx.lineTo(x - 20, 900); ctx.lineTo(x + 20, 900); ctx.lineTo(x + 80, H); ctx.fill(); plume(ctx, u + i, x, 900, { height: 300, width: 80, seed: 20 + i, col: [60, 60, 90], light: [255, 170, 110], count: 30, alpha: 0.5, drift: 0.1 }); glow(ctx, x, 900, 80, '255,160,90', 0.6); }
  label(ctx, 'ICE', 120, top + ice / 2 + 10, 34, '#2a3a6a'); label(ctx, 'LIQUID OCEAN', 120, 620, 34, '#bfe6ff'); label(ctx, "EARTH'S INNER HEAT", 1500, 860, 28, '#ffc090', 'center');
  stampL(ctx, u, 6, d - 0.3, ['STILL LIQUID', 'under a blanket of ice'], CX, 160, '#9ad8ff', 90); }
function v_toll(ctx, u, d) { const k = u / d; bgSky(ctx, ['#0a0e30', '#141c48', '#1c2658']); starsL(ctx, 0.8, 300, 12); ctx.fillStyle = '#b8c4d8'; ctx.fillRect(0, 760, W, H);
  const r = rng(17); for (let i = 0; i < 26; i++) { const x = r() * W, y = 760 + r() * 30; ctx.strokeStyle = '#6a7088'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (r() - 0.5) * 60, y - 90 - r() * 60); ctx.stroke(); }
  massCrowd(ctx, u, { y0: 840, y1: 1080, n: 120, seed: 4 }); stampL(ctx, u, 1.5, d - 0.3, ['~8 BILLION', 'most could not survive'], CX, 220, '#ffd25a', 120); }
function v_shelter(ctx, u, d) { const k = u / d; ctx.fillStyle = '#1a1420'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#e4ecf6'; ctx.fillRect(0, 0, W, 160); starsL(ctx, 0.3, 40, 1);
  ctx.fillStyle = '#3a2c2a'; ctx.fillRect(0, 160, W, H); for (let i = 0; i < 3; i++) { const y = 260 + i * 240; ctx.fillStyle = '#2a3a2a'; roundRect(ctx, 120, y, 1100, 180, 20); ctx.fill(); for (let j = 0; j < 10; j++) { glow(ctx, 180 + j * 110, y + 30, 50, '255,120,220', 0.6); ctx.fillStyle = '#4ac06a'; for (let s = 0; s < 4; s++) ctx.fillRect(160 + j * 110 + s * 18, y + 120 - (20 + 30 * Math.abs(Math.sin(j + s))), 10, 20 + 30 * Math.abs(Math.sin(j + s))); } ctx.fillStyle = '#2a2a3a'; ctx.fillRect(120, y + 140, 1100, 40); }
  for (let i = 0; i < 4; i++) person2(ctx, 260 + i * 260, 260 + 180 + (i % 3) * 240, 120, { seed: 60 + i, t: u });
  // deep-sea vent inset
  ctx.fillStyle = '#081830'; roundRect(ctx, 1320, 320, 520, 560, 24); ctx.fill(); ctx.fillStyle = '#2a2026'; ctx.beginPath(); ctx.moveTo(1460, 880); ctx.lineTo(1560, 560); ctx.lineTo(1620, 560); ctx.lineTo(1720, 880); ctx.fill(); plume(ctx, u, 1590, 560, { height: 260, width: 90, seed: 3, col: [40, 40, 60], light: [200, 160, 140], count: 30, alpha: 0.5, drift: 0.1 });
  for (let i = 0; i < 12; i++) { const x = 1400 + i * 32, h = 60 + 40 * Math.sin(i * 1.7); ctx.strokeStyle = '#f0f0f0'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x, 870); ctx.quadraticCurveTo(x + Math.sin(u + i) * 10, 870 - h / 2, x, 870 - h); ctx.stroke(); ctx.fillStyle = '#e8402a'; ctx.beginPath(); ctx.arc(x, 870 - h, 8, 0, 6.283); ctx.fill(); }
  label(ctx, 'DEEP-SEA VENT LIFE', 1580, 370, 26, '#bfe6ff', 'center'); stampL(ctx, u, 1.5, d - 0.3, ['UNDERGROUND', 'geothermal and nuclear power'], 670, 120, '#ffd25a', 80); }

// ---------------------------------------------------------------- 8. END
function v_air(ctx, u, d) { bgSky(ctx, ['#02040f', '#060a24', '#0a1030']); starsL(ctx, 1.2, 800, 14); mountainsS(ctx, 800, 31, '#1a2040', 260); ctx.fillStyle = '#d8e0f0'; ctx.fillRect(0, 800, W, H);
  const r = rng(8); ctx.fillStyle = 'rgba(230,240,255,0.9)'; for (let i = 0; i < 500; i++) { const x = (r() * W + Math.sin(u + i) * 20) % W, y = (r() * H + u * (40 + r() * 40)) % H; ctx.fillRect(x, y, 4, 4); }
  stampL(ctx, u, 1, d - 0.3, ['THE AIR FREEZES', 'nitrogen snow, below −210 °C'], CX, 220, '#9ad8ff', 100); }
function v_family(ctx, u, d) { const k = u / d, ty = lerp(10, 18, k); spaceL(ctx, 0.6); orbitMap(ctx, { ty, center: [0, 0], scale: lerp(7, 4, k), cx: CX, cy: CY, show: ['Sun', 'Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'BH'], trail: 6, labels: ['Sun', 'Jupiter', 'Saturn', 'Neptune', 'Earth', 'BH', 'Venus', 'Mars', 'Uranus'] });
  stampL(ctx, u, 1, 8, ['SCATTERED', 'across the galaxy'], 420, 200, '#ffb070', 100); stampL(ctx, u, 9, d - 0.3, ['A DARK PLANET', 'circling a dark star'], 420, 200, '#b8a4ff', 100); }
function v_last(ctx, u, d) { shotOrbit(ctx, u * 0.5 + 2, lerp(1.25, 1.06, easeInOut(Math.min(1, u / d)))); ctx.fillStyle = 'rgba(10,8,40,0.3)'; ctx.fillRect(0, 0, W, H);
  if (u > d - 5) { const a = prog(u, d - 5, d - 4); ctx.globalAlpha = a; outlined(ctx, 'WHAT IF, THOUGH?', CX, 160, 100, '#ffffff'); ctx.globalAlpha = 1; } }
