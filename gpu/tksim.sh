# simulate one stage on the rented card, kept on the shared disk: bash gpu/tksim.sh TAG
cd "$(dirname "$0")/.."; t=$1
case $t in      # town | k (truck) or size m (rock) | speed m/s (truck) or slope height m (rock) | seconds y0 x0 | reach cell radius top substeps
  h4) A="suburb 4 25 9 -95 15 1.1 3.5 230 90 3";;  h12) A="hood 12 42 11 -190 18 3.0 7 520 220 3";;  fl) A="flats 22 55 10 -270 27 5.0 11 700 380 2";;  st) A="stadium 38 72 12 -480 0 8.5 16 1100 640 2";;
  pw) A="power 62 85 13 -520 0 13.5 20 1500 760 2";;  dt) A="downtown 125 125 15 -1500 40 27 34 2600 1700 2";;  mg) A="mega 300 170 16 -1500 40 64 60 4300 3300 1";;
  r2) A="suburb 14 40 6 -80 21 1.5 3.5 230 90 3";;  r3) A="hood 60 130 7 -190 21 6.6 8 520 240 3";;  r4) A="stadium 150 260 10 -460 0 16.5 17 1100 700 2";;  r5) A="downtown 360 500 11 -950 40 40 34 2600 1500 2";;  r6) A="mega 900 1500 16 -1200 40 99 60 4300 3300 1";;
esac; set -- $A; PG=drive; [ ${t:0:1} = r ] && PG=boulder
S="python gpu/$PG.py \$D/s $2 $3 $4 .0333333 $5 $6 && TOWN=$1 REACH=$7 TOP=${10} SUB=${11} FT=.0333333 python gpu/landing.py \$D/s \$D/L $8 $9"
[ $t = r1 ] && S="V0=9 Z0=6 Y0=-6 SOFT=.4 python gpu/rockcar.py \$D 3.4 .066 7"
[ $t = land ] && t=g4 && S="NF=480 FT=.0333333 VY=70 python gpu/bigtruck.py \$D/s 880 16 .075 && PRET=9 VY=70 FT=.0333333 python gpu/landing.py \$D/s \$D/L 36 5500"
timeout 5000 python3 gpu/gpu.py run "export GPU=1; D=/w/v/bt/$t$SUF; rm -rf \$D; ($S) 2>&1 | grep '^[tbkn0-9]\|rror' | cut -c1-190; du -sh \$D" --put 'gpu/*.py',blender/bkit.py --limit ${LIM:-2400}
