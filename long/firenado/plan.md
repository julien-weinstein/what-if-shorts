# Long-form #11: What If a Tornado Caught Fire? (F1 -> F12) and Short #198: the cargo ship
Numbers: `python3 gpu/big_calc.py`. Owner's brief (Dec 28, 2026): the tornado itself grows, not just the fire; ends as an F12 fire tornado vortexing an entire city into it. Ship so fast it causes a tsunami. Bigger and crazier.

## Tornado: one continuous rampage, no resets. Fujita's original scale runs to F12 = Mach 1.
| Stage | Wind | Funnel | Where | Payoff |
|---|---|---|---|---|
| cold open | F12 | 10+ km | city | 4 s of the ending, then title |
| F1 | 118 km/h | 50 m | farm | barn roof, hay bales, fence go up |
| F3 | 254 | 200 m | gas station | tanks blow, fire climbs the funnel, night lit orange |
| F5 | 420 | 600 m | freight yard | tank cars off the rails, circling, exploding in the air |
| F7 | 613 | 1.5 km | refinery | storage tanks pop one after another, burning tower |
| F9 | 828 | 4 km | suburbs + stadium | whole streets lifted, stadium peeled |
| F11 | 1,064 | 8 km | downtown edge | towers stripped, then snapped and lifted |
| F12 | 1,189 | wider than the city | whole city | skyline torn loose, spirals up into the burning vortex; from orbit, a burning eye |
Pacing rules in CLAUDE.md: first event within 15 s of the title, gaps never over 15 s and shrinking, one or two short lines per stage, 3-5 min.

## Ship: 400 m, 200,000 t, 10x faster each time (Short, ~28 s)
20 km/h pier -> 100 bridge -> 1,000 skips over the waterfront, first big wave -> 10,000 hull crushed by the water itself (above ~3,000 km/h water pressure beats steel), harbour blasted open -> 100,000 = 18 Mt of TNT: glowing air, harbour emptied to the seabed, wave ~490 m tall at 2 km goes over the skyline.

## Build order
1. `gpu/nado.py`: air as a vortex (Rankine core, inflow at the ground, updraft) checked against wind-field formula; pushes `build.py` parts and carries fuel, fire and dust.
2. Fire in the funnel: burning gas carried by the same flow (`firesim.py` rules), glow lights the scene.
3. `gpu/shipsim.py`: ship of ribs and plates (`build.py`), sea from `foam.py`; tsunami as a large-scale water run (still-water, dam-break checks first).
4. Test sheets, tiny full-length versions, flicker map, then full renders. Long-form first in the queue for the cards.

## State (Dec 28, 2026)
`gpu/nado.py` (wind check, simulations; ~15 s each on the card), `nsets.py` (places), `funnel.py` (look of the funnel), `nview.py` (drawing), `blender/firesim.py ball` (open-air fireball, kept on the volume as /w/v/nd/ball), `nrun.sh` (simulate), `nlook.sh TAG "SCENE frames cam .."` (test sheet).
Lessons: the storm must pass about 1.35 funnel radii behind the target and the camera stand 3+ radii in front, or everything is orange fog; scenes over 60 m of funnel are drawn scaled down (Blender draws tiles in kilometre-sized smoke); cars only fly with suction vortices (small whirls inside the big one).
To do: suburb/stadium (F9), downtown (F11), whole city (F12), shot list, narration, sound, thumbnail; then the ship.
