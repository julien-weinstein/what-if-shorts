# finer landing on one rented card, a few pictures: bash gpu/btgpu.sh TAG CELL FT SECONDS FRAMES PCT SPP
cd "$(dirname "$0")/.."; t=$1; n=$(python3 -c "print(round($4/$3))")
timeout 1500 python3 gpu/gpu.py run "export GPU=1 NF=$n FT=$3; D=/w/v/bt/$t; rm -rf \$D /w/$t; python gpu/bigtruck.py \$D/s 880 $4 .075 2>&1 | grep '^[0-9n]\|Error' && python gpu/landing.py \$D/s \$D/L $2 2>&1 | grep '^[tb]\|Error' && python gpu/landview.py \$D/L \$D/s /w/$t $5 $6 $7 2>&1 | grep 'drawn\|Error'; du -sh \$D" --put 'gpu/*.py',blender/bkit.py --get "$t/*.jpg" --out out/bt --limit 1200
