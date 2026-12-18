// thumbnail composition (rendered as a single still, 1920x1080 -> 1280x720)
const SHORT = { title: 'thumb', duration: 1, fps: 30, sfx: [], music: null };
function render(ctx, t) { ctx.setTransform(1, 0, 0, 1, 0, 0); spaceL(ctx, 0.4); const bx = 560, by = 560; lensStars(ctx, bx, by, 230, 1400, 11, 0); bhShape(ctx, bx, by, 90);
  ctx.save(); ctx.globalAlpha = 0.5; streaksH(ctx, 3, 30, 3, 0.5); ctx.restore();
  globe(ctx, 1450, 640, 420, { lon0: 20, lat0: 10, t: 0, clouds: 0.5, lights: true, sun: [-0.7, -0.3, 0.6] });
  const g = ctx.createRadialGradient(1050, 640, 0, 1050, 640, 300); g.addColorStop(0, 'rgba(150,220,255,0.55)'); g.addColorStop(1, 'rgba(150,220,255,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(1080, 640, 120, 380, 0, 0, 6.283); ctx.fill();
  post(ctx, { bloom: 0.35, contrast: 1.08, saturate: 1.2, vignette: 0.3 });
  ctx.save(); ctx.translate(560, 170); ctx.rotate(-0.04); outlined(ctx, 'A BLACK HOLE', 0, 0, 150, '#b8a4ff'); outlined(ctx, 'TOOK EARTH', 0, 150, 150, '#ffffff'); ctx.restore();
  ctx.save(); ctx.translate(560, 960); outlined(ctx, '220 KM/S', 0, 0, 110, '#ffd25a'); ctx.restore(); }
