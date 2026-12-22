# Working on "What If, Though?" shorts

Read this first. It records what the channel owner has asked for across many rounds of feedback.

## Current engine: `cine/` (photoreal, from #167 on)
- New shorts are Python files in `shorts3d/NAME.py`, rendered by a native ray tracer (`cine/cine.ispc`, ISPC) with real NASA-derived Earth/Moon maps, scattering atmospheres, volumetric ejecta and fire, displaced rocks, ray-marched cities/oceans/mountains, and a black hole traced along real light paths. Fresh container: `bash cine/setup.sh` first.
- A short is `SHOTS = [(name, seconds, fn, [[time, 'sfx', gain, seconds], ...])]` with `fn(s, u, d)` filling a `Shot` (camera, bodies, heat, vols, rocks, text). Helpers are in `cine/kit3d.py`. Copy the pattern of `shorts3d/twin-earth.py`.
- Stills: `python3 cine/cine.py shorts3d/NAME.py stills f.12/.8` -> `out/preview/NAME-sheet.jpg` (`SC=1 SPP=3` for full quality). Full: `python3 cine/cine.py shorts3d/NAME.py render` -> `videos/NAME.mp4` (run in the background).
- Sound is `cine/score.py` (stereo, synthesised). `riser` and `suck` END on their cue time.
- Body types: 0 Earth, 1 Moon, 2 Neptune, 3 haze world, 4 Sun, 5 Jupiter, 6 Saturn (with real rings and shadows), 7 Mars, 8 Mercury (also stands in for Pluto), 9 Uranus, 10 Venus, 11 red supergiant. Up to 10 bodies per shot. Ground scenes: `ice=1` makes the terrain icy. Helpers: `needle`, `beam`, `boomline`, `tint`, `chain` in `kit3d.py`.
- ISPC notes: `ex()`/`pw()` are the overflow-safe exp/pow (raw `exp` breaks under fast-math); `build.sh` splits `float a = .., b = ..;` declarations.
- **Narrated long-form (16:9):** `long/NAME/script.md` -> `python3 long/tts_long.py long/NAME` (Brad's voice, costs ElevenLabs credits) -> a scene file such as `long/ton-618/fell-into-ton-618.py` using `cine/narrated.py` (timeline, subtitles, ducked stereo mix). Prefix commands with `WH=1920x1080`.
- **Black holes:** when "you" are falling, use the free-falling camera (`bhRain=1`). A falling observer sees the hole ~84 deg wide at the horizon and the sky squeezed into a ring near the centre; the "sky shrinks to a dot" view is only for someone hovering. Nothing may visibly change at the horizon.
- The older canvas engine below still works for cartoon-style or map-heavy shorts.

## Workflow (older canvas engine)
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
- **Pacing (current format, from #90 on):** ~3 s per scene with short punchy captions; ~28–32 s total, no outro card, and the last shot flows back into the first so the short loops. (Channel stats showed ~60% swiping away; older 50–75 s shorts are the previous format.) Topic focus: planet-scale space/physics premises ("X hits Earth", Moon, gravity), which are the channel's top performers.
- **No formula (owner feedback on the Mercury short: "same exact formula... where's the action? I want my Michael Bay").** Don't fall back on the Blip hook → size comparison → stat cards → toll card → slow globe template. Build each short like a disaster movie: cold open on the most spectacular moment, a running device (countdown HUD, timeline clock, live-news ticker), fast cuts (~2.5–4 s, short punchy captions), POV shots (cockpit, ISS window, street, drone), camera moves (push-ins, pull-backs, shake, slow-motion via `tm`), and numbers *stamped over the action* rather than on separate stat cards. See `shorts/mercury-hits-earth.js` (v2) for the pattern. Change the structure from short to short.
- **Always open with the "What if …?" title** (owner: "where was the what if opening scene?"), but **over the action on frame 1**: the first frame is already the most spectacular shot (camera moving, boom on frame 0) with the question fully visible instantly (no fade or slide-in; key word huge and coloured). No Blip card at the start. See `hookTitle` in `shorts/jupiter-hits-earth.js`. No narration (owner declined).
- **Variety:** every scene needs a different perspective or setting (cockpit POV, microscope, thermal view, cross-section, aerial, ground level, maps only sparingly). Avoid repeating the same close-up explosion. The owner loves "Michael Bay" action.
- **Tone:** cartoony but not childish. Faceless figures (`person2`), bright palettes (avoid black and red), and Blip the mascot only in the opening.
- **Politics:** stick to facts and hedge them. If the owner asks for a lean, keep every claim documented. Use caricature figures, never likenesses.
- **History counterfactuals:** a persistent "✓ REAL HISTORY" / "⚠ WHAT IF" badge and a red frame during the counterfactual. **Real history gets one ~3 s beat at most** (owner on the WWII video: "everyone knows what happened"; put extra real numbers inside what-if scenes as comparisons). **No Y-shaped "history splits here" diagram** (owner: "very ugly and unnecessary"): show the fork happening on screen instead, e.g. a sepia newsreel that rips open to reveal the colour what-if world, with the badge flipping at the moment of the rip (see `vTearW` in `shorts/ww2-2026-tech.js`). Vary the fork device from short to short.
- **Safety:** never strobe (keep pulses under 2 Hz with low contrast, and label them). Show no Nazi insignia and give no weapon how-to. Keep pathogen material at outbreak level only.
- **Sound:** cinematic only (impact, boom, rumble, roar, swell, air, heart, drawback, kick). Avoid tonal bleeps and the clicky `crumble`/`quake` effects. The master is limited to prevent crackle.
