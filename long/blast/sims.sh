#!/bin/bash
# Makes the simulations a place needs, if they are not there yet.   bash long/blast/sims.sh par giz ..
cd /home/user/what-if-shorts; PY=/home/user/blender-env/bin/python; mkdir -p out/nb
run() { n=$1; shift; [ -f out/nb/$n.ok ] && return; for t in 1 2 3; do env "$@" > out/nb/$n.log 2>&1 && grep -q DONE out/nb/$n.log && touch out/nb/$n.ok && break; done; [ -f out/nb/$n.ok ] && echo "sim $n ready" || echo "FAILED sim $n: $(tail -2 out/nb/$n.log | cut -c1-300)"; }
W=/home/user/nb-push/logs; [ -d /home/user/nb-push ] && { mkdir -p $W; for f in out/nb/*.log; do grep -v "cycles\|render  " $f | tail -25 | cut -c1-400 > $W/$(basename $f).txt; done; }      # the main machine can read what went wrong
for p in "$@"; do case $p in
 par) run eiffel $PY gpu/nbsim.py eiffel eiffel 330 6 & run c_par SLOW=4 LEAD=800 BOX=1300 $PY gpu/nbcity.py par 354 c_par 400 16 & wait;;
 giz) run pyramid PYN=30 $PY gpu/nbsim.py pyramid pyramid 260 1.25 & run c_giz SLOW=3 LEAD=1000 BOX=1500 $PY gpu/nbcity.py giz 354 c_giz 400 18 & wait;;
 dxb) run burj $PY gpu/nbsim.py burj burj 330 3 & run c_dxb SLOW=3 LEAD=1000 BOX=1500 $PY gpu/nbcity.py dxb 354 c_dxb 400 18 & wait;;
 chi) run c_chi SLOW=4 LEAD=1400 BOX=1500 $PY gpu/nbcity.py chi 354 c_chi 520 18;;
 per) run c_per SLOW=4 LEAD=1400 BOX=1500 $PY gpu/nbcity.py per 354 c_per 480 18;;
 lev) run lev2 SLOW=5 LEAD=520 BOX=700 $PY gpu/nbcity.py lev 354 c_lev 420 9;;
 sfo) run fixmap $PY gpu/nbfixmap.py; run bridge $PY gpu/nbsim.py bridge bridge 480 5;;
 nyc) run c_nyc SLOW=4 $PY gpu/nbcity.py nyc 1 c_nyc 3 60;;
 eve) run eve $PY gpu/nbeve.py eve 125 44;;
 jet) run jet $PY gpu/nbjet.py jet;;
esac; done
