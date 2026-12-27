# What Would It Take to Stop a Runaway Train?  (long-form #8, 16:9, narrated)

Owner: "Perfect. Make it" (Dec 27, 2026). 10,000 t, 1.5 km, 100 km/h, no brakes; bigger and sillier things on the tracks until something stops it; then the Great Pyramid.
Running gags: the speed after every try; jelly beats the Titanic. No judges. One cheat, said out loud: the train cannot break or leave the rails (a real one would derail).

SIMULATED (long/train/core.py: links that yield and snap, sheets that tear, two-way: the train loses exactly the momentum it gives; sims.py, eiffel_sim.py, net_sim.py, pyr_sim.py, pyr_mpm.py). Speed after, from 100 km/h:
 car (1.35 t) 99.97 | wooden house (35 t) 99.89 | 1,900 mattresses (47 t) 99.47 | jumbo (180 t empty) 97.2 | jelly, 50 x 10 x 5 m, 2,500 t: 69 (hand check: 80 if it sticks, 60 if it bounces perfectly) | Eiffel Tower leg 98.2, tower stays up; stands at exactly 300.0 m with no train | tower dropped on the train (two legs cut) 90.8 | 40 cars, 48 t: 99.5 when the shot ends (7.7 s), 99.4 after 12 s | an identical train, parked, brakes off: 47 after 40 s (pure momentum: 50) | Titanic 80 (Minorsky's ship-collision formula plus five 91 t boilers: 80-90) | rubber net, 90 m between towers: stops in 137 m, thrown back at 96.
 Great Pyramid, 6 Mt of loose blocks: 100 km/h: stops 48 m in (Poncelet formula: 36 m). 3,000 km/h: out of the far side at ~500. 36,000 km/h: shock simulation, energy kept to 0.1 %; whole pyramid thrown outwards at hundreds of m/s.
WORKED OUT: 1/2 x 1e7 x 27.8^2 = 3.86 GJ = 0.92 t of TNT. Hill: v^2 / 2g = 39 m for the train's middle; 1.5 km long on a 4 % slope: front goes 1.7 km, climbs 67 m, 97 s (rolling resistance 0.0015 g included). 36,000 km/h = 10 km/s: 5e14 J = 120 kt = 8 x Hiroshima (15 kt). 3,000 km/h: 3.5e12 J = 830 t TNT.
 Eiffel Tower on its side: the sides are curved, so it rests on its base and its tip with a gap of ~18 m in the middle: a 4.75 m train fits under.
KNOWN: Eiffel Tower 7,300 t of iron, 10,100 t in all. Titanic 52,310 t displacement, 269 m; boilers ~91 t. Pyramid ~2.3 million blocks, ~6 Mt. A freight train at ~55 mph needs a mile or more to stop with the brakes on (Operation Lifesaver).

## cold
[ship] This is a freight train with no brakes. And that is the Titanic.
[title] What would it actually take to stop a runaway train? We're going to put bigger and bigger things on the tracks, until something works.

## rules
[train] Here's our train. A mile long. Ten thousand tons. A hundred kilometers an hour, so about sixty miles an hour. It's carrying the energy of almost a ton of T N T. And it isn't angry. It's just heavy.
[cheat] We're giving it one cheat. It can't break, and it can't leave the rails. Everything else is real physics. Nobody's on board. Let's ruin some stuff.

## small
[car] We'll start with a car. The train was doing a hundred. Now it's doing ninety-nine point nine seven. The car is doing a lot of things.
[jam] Maybe one car isn't enough. Here's a traffic jam. Forty cars, bumper to bumper. And they're all late for work now. Ninety-nine and a half.
[house] Okay. A house. Two floors, solid wood, and a lovely kitchen. Ninety-nine point nine. The train went in through the living room and left through the other living room.
[beds] So maybe hard things are the wrong idea. Let's try soft. Nineteen hundred mattresses. This is the most comfortable crash in history. And we lost half a kilometer an hour. The train is now wearing a bed.

## jet
[jetpark] Bigger. This is a jumbo jet. A hundred and eighty tons, parked in the worst spot in the world.
[jethit] It cut a seven forty-seven in half, and it slowed down by three. Because here's the problem. It doesn't matter how big a thing is. It matters how much of it is in the way. The train only touched the middle. The rest of the plane just watched.

## jelly
[pool] So we need something heavy, with nowhere to go. Like an Olympic swimming pool full of jelly. That's Jell-O, if you're American. Two and a half thousand tons of it.
[jellyhit] Oh. Oh, that's actually working. The jelly can't get out of the way, so the train has to push all of it. And jelly is as heavy as water.
[jellyend] Sixty-nine kilometers an hour. Our best result so far is dessert.

## eiffel
[lay] Time for something serious. The Eiffel Tower. Ten thousand tons. That's exactly as heavy as our train. So we lay it across the tracks, and...
[under] It went under it. The tower has curved sides. If you lay it down, there's a gap. We did not think this through.
[stand] Fine. Stand it up, and put a leg on the tracks. And the train goes through it like a beaded curtain. The tower didn't even fall over. It's mostly air. That's why it's so good at being a tower, and so bad at being a wall.
[drop] Last try. We cut two of the legs, and drop it on the train. There we go. Sorry, Paris. Ninety-one. We dropped the Eiffel Tower on it, and the train was mildly inconvenienced.

## titanic
[shipwait] Which brings us back to this. The Titanic. Fifty-two thousand tons. Five times heavier than the train. Surely that's enough.
[shiphit] In one side. Out the other. Those big round things are the boilers. They weigh ninety tons each, and they're leaving.
[shipend] Eighty kilometers an hour. The ship is still standing, with a train-shaped hole in it. And yes. That means the Titanic is worse at this than jelly.

## two
[twowait] So we need something as heavy as the train, with all of it in the way. And luckily, we know exactly what that is. Another train.
[twohit] There it goes. Every wagon has to get hit before the next one moves, so the crash runs down the line like dominoes. The couplers are snapping. The wagons are folding up like a ruler. And this goes on for forty seconds.
[twoend] Forty-seven kilometers an hour. We finally cut the speed in half. The only problem is, now there are two trains to clean up.

## net
[netwait] Okay. New plan. Stop trying to hit it. Catch it. This is a rubber net between two towers. Basically, a giant trampoline, on its side.
[nethit] It's stretching. Fifty meters. A hundred. And the train is slowing down. Eighty. Fifty. Twenty. It's stopping. It's actually stopping.
[netback] It stopped! We did it! And now it's a slingshot. That train is going backwards, at ninety-six kilometers an hour. We have not solved the problem. We've turned it around.

## hill
[hill] So what really stops a train? This. A hill. No crash. No explosion. The rails just go up, and the train pays for every meter with speed. It climbs for a minute and a half, and then it stops. Nothing broke. Nobody lost a house.
[roll] And then it rolls back down. So if you put a hill on the other side too, congratulations. You own the world's heaviest swing.

## pyramid
[pyr] But that's not satisfying, is it? We came here to hit things. So let's end with the biggest thing humans ever stacked. The Great Pyramid. Six million tons. Six hundred trains.
[pyrhit] And that's it. It got forty-eight meters in, and stopped. After all of that, the winner is a four and a half thousand year old pile of rocks.
[faster] Unless the train is faster. This is three thousand kilometers an hour, and it comes out the other side. There's now a train tunnel through a wonder of the world.
[max] And this is thirty-six thousand. Ten kilometers every second. At that speed, rock doesn't break. It splashes. Eight times the energy of Hiroshima, all in one place.
[gone] There was a pyramid here.

## end
[real] So, what does it take? Six million tons of rock, or one gentle hill. And here's the part that's real. An actual freight train, with the brakes working, and a driver pulling them as hard as they can, still needs more than a mile to stop. It can't swerve, and it can't hurry.
[last] So if you ever see one coming, let it win. It's beaten better things than you.
