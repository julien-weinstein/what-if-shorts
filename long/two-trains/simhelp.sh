#!/bin/bash
# Extra cloud machine: runs one list of simulations and pushes the results.   bash long/two-trains/simhelp.sh 1|2|3|4      Safe to run again after a stop.
set -u; R=/home/user/what-if-shorts; HERE=$(cd "$(dirname "$0")/../.." && pwd); [ -e $R ] || ln -s "$HERE" $R; cd $R; n=$1; U=$(git remote get-url origin); mkdir -p out/tt/map
python3 -c "import numba, scipy, warp, matplotlib" 2>/dev/null || pip install -q numba scipy warp-lang matplotlib numpy || { echo FAILED installing; exit 1; }
map() { [ -f out/tt/map/$1_b.npz ] || { python3 -c "import rasterio, pyarrow, pyproj, shapely" 2>/dev/null || pip install -q rasterio pyarrow pyproj shapely pillow; python3 gpu/t2map.py $1 && python3 gpu/t2bld.py $1 $2; } || { echo FAILED map $1; exit 1; }; }
case $n in
 1) J="800|NC=22 python3 gpu/trains.py 800 1.75 .38 out/tt/800;3200|NC=22 python3 gpu/trains.py 3200 .42 .38 out/tt/3200";;
 2) J="1600|NC=22 python3 gpu/trains.py 1600 .9 .38 out/tt/1600";;
 3) map nyc 5000; map cle 6000; J="n79|python3 gpu/t2city.py nyc 79 n79 270 14;c18|python3 gpu/t2city.py cle 18 c18 240 14";;
 4) map chi 4500; map cle 6000; J="h32|python3 gpu/t2city.py chi 32 h32 270 14;c5|python3 gpu/t2city.py cle 6 c5 200 16";;
 5) map orw 5000; J="orw|LEAD=900 BOX=800 TOP=200 TD=5 python3 gpu/t2city.py orw 29 orw 240 7;boom|python3 gpu/t2boom.py .85 130";;
 7) J="boom2|python3 gpu/t2boom.py 1.05 130 boom2;gas3200|bash long/two-trains/simget.sh 3200; python3 gpu/t2gas.py 3200;gas1600|bash long/two-trains/simget.sh 1600; python3 gpu/t2gas.py 1600";;
 6) map cle 6000; J="sub|LEAD=560 BOX=560 TOP=170 TD=2.5 python3 gpu/t2city.py sub 18.5 sub 230 5";;
esac
IFS=';'; for j in $J; do k=${j%%|*}; c=${j#*|}; ( [ -f out/tt/$k.ok ] || bash -c "$c" > out/tt/$k.log 2>&1; grep -q ^DONE out/tt/$k.log && touch out/tt/$k.ok; tail -2 out/tt/$k.log ) & done; unset IFS
while [ $(jobs -r | wc -l) -gt 0 ]; do sleep 50; for l in out/tt/*.log; do echo "$l $(tail -1 $l | cut -c1-150)"; done; done; wait
IFS=';'; for j in $J; do k=${j%%|*}; [ -f out/tt/$k.ok ] || { echo "FAILED $k"; continue; }; D=/home/user/tt-out-$k; rm -rf $D; mkdir -p $D; tar c -C out/tt $k $k.log | xz -T0 -2 | split -b 90m - $D/data.tar.; unset IFS
 (cd $D; sha256sum data.tar.* > sums; git init -q -b claude/tt-sim-$k; git config user.name render; git config user.email render@localhost; git config commit.gpgsign false; git add -A; git commit -qm "Temporary simulation data: $k"; for t in 1 2 3 4; do git push -qf $U claude/tt-sim-$k && { echo "PUSHED $k"; break; }; sleep 8; done); IFS=';'; done; echo ALLDONE
