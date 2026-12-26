# Short: "What if you had a microwave that kept getting BIGGER?" (owner's idea, Dec 25, 2026; go-ahead for early work Dec 26; Moon last)
Status: finished and sent Dec 26, 2026. As made: grape .5 m, 20,000 popcorn 1 m (replaced the turkey: 38 minutes of nothing is dull), car 8.5 m, rocket 150 m, Moon 7,700 km; the table below is the first plan. `microwave_sim.py corn|car|rocket` -> `microwave.py` (sets; shots in `microwave_film.py`) via `microwave.sh` (~95 min, resumable) -> `microwave_post.py still|sound|part`.
~35 s, 1080x1920. Same oven, same plate, same "ding!"; each oven visibly dwarfs the last (last oven sits beside the new one for scale).
| Round | Oven | What really happens | Joke card |
|---|---|---|---|
| 1 grape | 33 cm wide | two touching grape halves trap the waves; sodium and potassium in the skin glow as plasma (Khattak et al., PNAS 2019) | "do not eat" |
| 2 turkey | 1 m | 6 kg, 5 -> 75 C at 1 kW, 65 % absorbed: ~38 min | "38 minutes. Still cold in the middle." |
| 3 car | 7 m | metal reflects the waves, sparks at edges and gaps (field crowds at points, air breaks down) | "you left the spoon in" |
| 4 rocket | 90 m | kerosene is a poor absorber (only indirect sources: confirm loss of kerosene and liquid oxygen before saying it), so nothing, nothing... then a spark | "..." then boom |
| 5 Moon | 4,600 km | Moon soil does melt in a normal 2.45 GHz oven, >1200 C (Taylor & Meek, via NASA conference paper) | "6 minutes on high*" / "*high = the whole Sun" |
Moon number: 7.342e22 kg x (1,100-1,250 J/kg/K x 1,200-1,350 K + 4.0-4.2e5 J/kg melting) = 1.3-1.6e29 J; Sun 3.828e26 W -> 5.5-6.7 min. Assumes every watt is absorbed.
To check: tyre rubber heating; original Taylor & Meek paper. To simulate: car sparks along real edges, rocket burst (reuse doublecrash fragments), melting Moon in cine (`melt`).
Safety: don't show how to defeat a real oven's door switch; add "please don't try this".
