# What If the Wind Kept Doubling?  (long-form #10, 16:9, narrated)

Owner: "The video ideas sound good" (Dec 28, 2026). One wind, doubled eleven times. PACING RULES and the sound and destruction feedback in CLAUDE.md apply.
WORKED OUT. Pressure of the wind q = 1/2 x 1.2 kg/m3 x v^2. Air stopped by a wall heats by v^2 / (2 x 1005 J/kg K); above ~2,000 K real air splits into atoms and stays cooler than that (equilibrium air, `hot()` in gpu/wind.py).
 km/h   m/s    q            stopped air
 50     14     0.12 kPa     +0
 100    28     0.47 kPa     +0       a full storm starts at 89-102 km/h (Beaufort 10)
 200    56     1.9 kPa      +2       category 3 hurricane is 178-208 km/h
 400    111    7.6 kPa      +6       EF5 tornado: over 322; strongest measured about 500 (Oklahoma, 1999: 484 +/- 32 km/h by radar)
 800    222    30 kPa       +25      airliner cruising speed is about 900
 1,600  444    121 kPa      +98      1.3 x the speed of sound (1,225 km/h); stopped air 113 C
 3,200  889    0.48 MPa     410 C    wood catches fire by itself at about 250-300 C
 6,400  1,780  1.9 MPa      ~1,450 C (real air)   steel melts at about 1,450-1,500 C
 12,800 3,560  7.7 MPa      ~4,000 C             nothing solid survives this: tungsten melts at 3,422 C
 25,600 7,110  31 MPa       ~8,000-9,000 C       surface of the Sun: 5,500 C. Low orbit: 28,000 km/h
 51,200 14,200              faster than escape velocity (40,270 km/h): the air leaves Earth
SIMULATED, never scripted: gas flow (gpu/wind.py) and breaking parts (gpu/build.py) push each other. Change the words, not the physics.
 Records: strongest gust ever measured by an instrument on the ground 408 km/h (Barrow Island, Australia, 1996, Cyclone Olivia); tornado winds by radar about 484 (Oklahoma, 1999).
TEST RUNS (Dec 28): house 100: holds. 200: loses windows, door, chimney, stands. 400: torn apart. Skyscraper 800: glass gone in a second, falls over about 8 s. Towers 1,600: torn apart. Eiffel 3,200: broken up in about 1.5 s, gone in 4. Pyramid 6,400: loses only its tip in 14 s, so it is the first thing that survives; 12,800 comes straight after with the same pyramid.

FINAL. Every line at most two short sentences.
## film
[cold] This is wind. Just... quite a lot of it.
[title] What if the wind kept doubling?
[w50] Fifty kilometres an hour. Annoying.
[w100] A hundred. That's a full storm. There go the windows.
[w200] Two hundred. A major hurricane. There goes the fence. And the trees. The house is still standing.
[w400] Four hundred. About as strong as the strongest gust ever measured on the ground.
[street] And that's the whole street.
[w800] Eight hundred. We need bigger buildings.
[glass] First the glass. Then everything else.
[w1600] Sixteen hundred. Faster than sound. You'd never hear it coming.
[w3200] Thirty-two hundred. Air slamming into the tower heats up to four hundred degrees.
[iron] Seven thousand pieces of iron. Gone in four seconds.
[w6400] Sixty-four hundred. Now the air is so hot, it glows.
[pyr] So does anything survive this? Six million tonnes of pyramid.
[tip] It lost the tip. That's it.
[w12800] Fine. Double it.
[peel] Now the wind is eating it. One block at a time.
[w25600] Twenty-five thousand six hundred. That air is hotter than the surface of the Sun.
[orbit] It goes all the way round the Earth in ninety-four minutes.
[w51200] One last time. Fifty-one thousand. That's faster than escape velocity.
[leave] Which means the wind leaves. And it takes the sky with it.
[end] Good news, though. No more wind.
