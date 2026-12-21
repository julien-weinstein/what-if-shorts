// thumbnail composition (rendered as a single still, 1920x1080 -> 1280x720)
const SHORT = { title: 'thumb', duration: 1, fps: 30, sfx: [], music: null };
function render(ctx, t) { ctx.setTransform(1, 0, 0, 1, 0, 0); spaceL(ctx, 0.5);
  globe(ctx, 560, 1500, 900, { lon0: 10, lat0: 20, t: 0, clouds: true, lights: false, sun: [-0.4, -0.5, 0.77] });
  glow(ctx, 1380, 430, 900, '255,220,180', 0.35);
  moonB(ctx, 1380, 430, 470, { sun: [-0.5, -0.2, 0.84], crack: 1 });
  post(ctx, { bloom: 0.3, contrast: 1.08, saturate: 1.25, vignette: 0.3 });
  ctx.save(); ctx.translate(80, 200); ctx.rotate(-0.04); outlined(ctx, 'THE MOON', 0, 0, 160, '#ffffff', 'left'); outlined(ctx, 'IS FALLING', 0, 165, 160, '#ffd25a', 'left'); ctx.restore();
  ctx.save(); ctx.translate(1380, 1000); outlined(ctx, 'IMPACT: 10 KM/S', 0, 0, 84, '#9ad8ff'); ctx.restore(); }
