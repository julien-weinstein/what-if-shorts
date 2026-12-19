// thumbnail composition (rendered as a single still, 1920x1080 -> 1280x720)
const SHORT = { title: 'thumb', duration: 1, fps: 30, sfx: [], music: null };
function render(ctx, t) { ctx.setTransform(1, 0, 0, 1, 0, 0); spaceL(ctx, 0.5);
  spinGlobe(ctx, 1380, 600, 470, 15, 32, { k: 1, hl: true, sun: SUNV, night: 0.3 });
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.25, vignette: 0.3 });
  ctx.save(); ctx.translate(560, 220); ctx.rotate(-0.04); outlined(ctx, 'EARTH', 0, 0, 170, '#ffffff'); outlined(ctx, 'STOPPED', 0, 170, 170, '#ffd25a'); ctx.restore();
  ctx.save(); ctx.translate(560, 820); outlined(ctx, 'EUROPE: 2 KM', 0, 0, 92, '#9ad8ff'); outlined(ctx, 'UNDERWATER', 0, 100, 92, '#9ad8ff'); ctx.restore(); }
