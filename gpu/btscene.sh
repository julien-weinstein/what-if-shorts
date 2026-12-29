# one driving stage: bash gpu/btscene.sh TAG frames cam [PCT SPP] ; SIM=1 runs the simulation first (kept on the shared disk)
cd "$(dirname "$0")/.."; t=$1; F=$2; cam=$3; P=${4:-50}; S=${5:-16}
case $t in      # town k speed seconds y0 x0 reach cell radius top substeps
  b1) A="suburb 3 0 0 0 0 0 0 0 0 0";;
  h4) A="suburb 4 25 7 -95 15 1.1 3.5 230 90 3";;
  h12) A="hood 12 42 8 -190 18 3.0 7 520 220 3";;
  fl) A="flats 22 55 8 -270 27 5.0 11 700 380 2";;
  pw) A="power 62 85 11 -520 0 13.5 20 1500 760 2";;
  mg) A="mega 300 170 12 -1500 40 64 60 4300 3300 1";;
  st) A="stadium 38 72 9 -480 0 8.5 16 1100 640 2";;
  dt) A="downtown 125 125 11 -1500 40 27 34 2600 1700 2";;
esac; set -- $A
MOVE=${MOVE:-}
SIMC="python gpu/drive.py \$D/s $2 $3 $4 .0333333 $5 $6 && TOWN=$1 REACH=$7 TOP=${10} SUB=${11} FT=.0333333 python gpu/landing.py \$D/s \$D/L $8 $9"
[ -n "$SIM" ] && pre="rm -rf \$D; ($SIMC) 2>&1 | grep '^[tbk]\|rror:\|Error' | cut -c1-150;" || pre=""
timeout 5000 python3 gpu/gpu.py run "export GPU=1; D=/w/v/bt/$t; O=/w/$t$cam; rm -rf \$O; $pre TOWN=$1 KT=$2 python gpu/landview.py \$D/L \$D/s \$O/$cam $F $P $S $cam 2>&1 | grep 'drawn\|rror' | tail -5; mkdir -p /w/o/$t; mv \$O/$cam /w/o/$t/${OUTN:-$cam}; du -sh \$D" --put 'gpu/*.py',blender/bkit.py --get "o/$t/${OUTN:-$cam}/*.jpg" --out out/bt --limit ${LIM:-2400}
