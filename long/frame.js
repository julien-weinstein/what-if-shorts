// ================================================================ long-form frame: sequencing, HUD, subtitles, chapter cards
// Needs from the video: TL (from build.py), SIMT/simT, CHAPTER, SFX, and v_<scene>(ctx, u, d) functions.
const _sfx = []; for (const s of TL.scenes) for (const [lt, n] of (SFX[s.name] || [])) if (lt < s.dur) _sfx.push([+(s.start + lt).toFixed(2), n]);
const SHORT = { title: typeof VTITLE !== 'undefined' ? VTITLE : 'What if a black hole passed through our solar system?', duration: TL.total, fps: 30, motionSamples: 1, sfx: _sfx, music: null };
const _FN = {}; for (const s of TL.scenes) _FN[s.name] = (typeof window !== 'undefined' && window['v_' + s.name]) || eval('v_' + s.name);
function sceneAt(t) { let i = 0; while (i + 1 < TL.scenes.length && t >= TL.scenes[i + 1].start) i++; return TL.scenes[i]; }
function fmtClock(ty) { const s = ty < 0 ? '−' : '+', a = Math.abs(ty); if (a >= 1) { const y = Math.floor(a), m = Math.floor((a - y) * 12); return `T ${s} ${y} YR${y > 1 ? 'S' : ''}${m ? ' ' + m + ' MO' : ''}`; } return `T ${s} ${Math.round(a * 365.25)} DAYS`; }
function hudL(ctx, t) { const s = sceneAt(t), ty = simT(s.name, t - s.start, s.dur); if (ty === null) return;
  const lines = [];
  if (ty < 0.02) lines.push(['BLACK HOLE ↔ SUN', `${tdist('BH', 'Sun', ty).toFixed(ty > -0.5 ? 2 : 1)} AU`]);
  const dS = tdist('Earth', 'Sun', ty), light = 100 / (dS * dS); lines.push(['SUNLIGHT ON EARTH', `${light >= 10 ? Math.round(light) : light.toFixed(light >= 1 ? 1 : 2)}%`]);
  if (ty > 0.1) lines.push(['EARTH ↔ BLACK HOLE', `${tdist('Earth', 'BH', ty) < 0.1 ? (tdist('Earth', 'BH', ty) * 149.6).toFixed(1) + ' M KM' : tdist('Earth', 'BH', ty).toFixed(2) + ' AU'}`]);
  const x = W - 520, y = 40, h = 76 + lines.length * 44; ctx.save(); ctx.fillStyle = 'rgba(8,10,40,0.62)'; roundRect(ctx, x, y, 480, h, 18); ctx.fill();
  ctx.font = `900 46px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = ty < 0 ? '#ffd25a' : '#b8a4ff'; ctx.fillText(fmtClock(ty), x + 24, y + 58);
  lines.forEach(([a, b], i) => { ctx.font = `800 22px ${FONT}`; ctx.fillStyle = '#bfe6ff'; ctx.textAlign = 'left'; ctx.fillText(a, x + 24, y + 104 + i * 44); ctx.font = `900 30px ${FONT}`; ctx.fillStyle = '#fff'; ctx.textAlign = 'right'; ctx.fillText(b, x + 456, y + 106 + i * 44); });
  ctx.restore(); }
function subsL(ctx, t) { const p = TL.phrases.find(q => t >= q[0] - 0.05 && t <= q[1] + 0.35); if (!p) return;
  ctx.save(); ctx.font = `800 44px ${FONT}`; ctx.textAlign = 'center'; const w = ctx.measureText(p[2]).width + 56; ctx.fillStyle = 'rgba(8,8,30,0.66)'; roundRect(ctx, CX - w / 2, H - 132, w, 70, 16); ctx.fill(); ctx.fillStyle = '#fff'; ctx.fillText(p[2], CX, H - 82); ctx.restore(); }
function chapterCard(ctx, t) { const s = TL.scenes.find(q => q.first && t >= q.start && t < q.start + 4.2); if (!s || !CHAPTER[s.chapter]) return; const u = t - s.start, a = Math.min(1, u / 0.4) * (1 - prog(u, 3.6, 4.2)), n = Object.keys(CHAPTER).indexOf(s.chapter) + 1;
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = 'rgba(8,10,40,0.7)'; roundRect(ctx, 60, 40, 640, 110, 16); ctx.fill(); ctx.fillStyle = '#ffd25a'; ctx.fillRect(60, 40, 10, 110); ctx.font = `800 24px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = '#bfe6ff'; ctx.fillText(`CHAPTER ${n}`, 96, 82); ctx.font = `900 40px ${FONT}`; ctx.fillStyle = '#fff'; ctx.fillText(CHAPTER[s.chapter], 96, 128); ctx.restore(); }
function render(ctx, t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  xfade(ctx, t, TL.scenes.map(s => [s.start, (c, tt) => _FN[s.name](c, Math.max(0, tt - s.start), s.dur)]), 0.6);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
  post(ctx, { bloom: 0.3, contrast: 1.05, saturate: 1.12, vignette: 0.22 });
  (typeof HUD === 'function' ? HUD : hudL)(ctx, t); chapterCard(ctx, t); subsL(ctx, t);
  ctx.font = `800 24px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.textAlign = 'left'; ctx.fillText('WHAT IF, THOUGH?', 60, H - 40);
}
