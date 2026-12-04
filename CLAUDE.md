# Working on "What If, Though?" shorts

Read this first. It records what the channel owner has asked for across many rounds of feedback.

## Workflow
- One short = one file in `shorts/NAME.js`: a `SCENES` list of `[name, seconds, [[localTime, 'sfx'], ...]]`, one `vScene(ctx, u)` function per scene (u = local time), then the shared kit appended at the end (people/scrim/mixHex helpers plus crowds, skylines, globe projection, CITIES, bigNum, bgSky). Copy the kit from an existing short such as `shorts/pennies.js`.
- Preview stills: `node engine/render.js shorts/NAME.js out/preview/X --stills 2,6,10` (make a contact sheet with PIL and look at it).
- Full render: `node engine/render.js shorts/NAME.js out/NAME && python3 engine/audio.py out/NAME && ffmpeg -i out/NAME.mp4 -c:v libx264 -crf 20 -preset slow -c:a copy -movflags +faststart videos/NAME.mp4` (run in the background).
- Check duration and audio peak (`astats`; it should be about -2 dB, with no clipping).
- **Send the finished MP4 straight into the chat** with SendUserFile. Don't send links, and don't update the `videos` branch unless asked.
- Commit the script plus the `UPLOADS.md` copy to `main` with the attribution trailer. Archive old versions in `archive/NAME-vN.js` when rebuilding.
- Scene functions get `Math.max(0, localTime)`. Guard anything that can go negative (radii, modulo) to avoid render crashes.

## Content rules
- **Accuracy first.** Real physics and biology, numbers worked out in the script header, sources noted. Never invent facts. Don't tag predictions with "(est.)" on screen (the owner says it's implied); use "~" for rough numbers, and keep one short "hypothetical" note if the premise needs it.
- **Present tense, minimal history.** The owner doesn't want history lessons in disaster shorts ("I don't care about the past"). Use past events only in the script header to justify numbers, not as on-screen beats.
- **Show, don't list.** When places are affected (flooded, buried, burned), show them on the globe or map rather than listing names. `engine/data/elev.js` (global 0.25° elevation grid, `ELEV.at(lon, lat)`) supports real flooding / sea-level maps; see `floodGlobe()` in `shorts/poles-melt.js`.
- **Show the main phenomenon from above too.** For something like a tsunami, impact or eruption, include bird's-eye or orbital views of the whole event (e.g. a wavefront crossing the ocean), not only ground-level shots.
- **Maximum destruction.** The owner rejects premises that are mostly logistics ("not enough destruction"). Favour scenarios with planet-scale physical devastation, whole cities leveled and big death tolls.
- **Human toll and destruction at scale.** Don't shy from death (death tolls as estimates), but use no gore. Balance small-scale human and species consequences with planet-scale ones.
- **Arc:** hook → escalation → strong final image. **No forced plot twists**, and no "it already happened" tags unless asked.
- **Pacing:** about 4–5 s per scene so captions can be read. Total length is about 50–65 s for disaster shorts. History counterfactuals can run ~60–75 s, almost all of it on how the world would be different (owner feedback on the 9/11 and WWII videos).
- **No formula (owner feedback on the Mercury short: "same exact formula... where's the action? I want my Michael Bay").** Don't fall back on the Blip hook → size comparison → stat cards → toll card → slow globe template. Build each short like a disaster movie: cold open on the most spectacular moment, a running device (countdown HUD, timeline clock, live-news ticker), fast cuts (~2.5–4 s, short punchy captions), POV shots (cockpit, ISS window, street, drone), camera moves (push-ins, pull-backs, shake, slow-motion via `tm`), and numbers *stamped over the action* rather than on separate stat cards. See `shorts/mercury-hits-earth.js` (v2) for the pattern. Change the structure from short to short.
- **Always open with the "What if …?" title** (owner: "where was the what if opening scene?"). The first ~2 s of every short show the question as a big caption with the key word highlighted (plus Blip), even when a cold open or countdown follows right after.
- **Variety:** every scene needs a different perspective or setting (cockpit POV, microscope, thermal view, cross-section, aerial, ground level, maps only sparingly). Avoid repeating the same close-up explosion. The owner loves "Michael Bay" action.
- **Tone:** cartoony but not childish. Faceless figures (`person2`), bright palettes (avoid black and red), and Blip the mascot only in the opening.
- **Politics:** stick to facts and hedge them. If the owner asks for a lean, keep every claim documented. Use caricature figures, never likenesses.
- **History counterfactuals:** a persistent "✓ REAL HISTORY" / "⚠ WHAT IF" badge and a red frame during the counterfactual. **Real history gets one ~3 s beat at most** (owner on the WWII video: "everyone knows what happened"; put extra real numbers inside what-if scenes as comparisons). **No Y-shaped "history splits here" diagram** (owner: "very ugly and unnecessary"): show the fork happening on screen instead, e.g. a sepia newsreel that rips open to reveal the colour what-if world, with the badge flipping at the moment of the rip (see `vTearW` in `shorts/ww2-2026-tech.js`). Vary the fork device from short to short.
- **Safety:** never strobe (keep pulses under 2 Hz with low contrast, and label them). Show no Nazi insignia and give no weapon how-to. Keep pathogen material at outbreak level only.
- **Sound:** cinematic only (impact, boom, rumble, roar, swell, air, heart, drawback, kick). Avoid tonal bleeps and the clicky `crumble`/`quake` effects. The master is limited to prevent crackle.
