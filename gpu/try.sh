# compare settings side by side on the GPU: bash gpu/try.sh THING h SECONDS FRAMES "ENV A" ["ENV B" ..] -> out/sh/k.jpg
cd "$(dirname "$0")/.."; n=$1 h=$2 T=$3 F=$4; shift 4; P=gpu/crush.py,gpu/things.py,gpu/shred.py,gpu/rigs.py,gpu/shview.py,gpu/sheet.py,blender/bkit.py; i=0; rm -f out/sh/k?.jpg
for e in "$@"; do i=$((i+1)); (timeout ${LIM:-116} python3 gpu/gpu.py run "export GPU=1 $e; rm -rf /w/v/sh/$n$i /w/k$i; timeout ${SL:-75} python gpu/shred.py $n $h $T /w/v/sh/$n$i 2>&1 | grep '^[0-9dnTAV]\|Error'; python gpu/shview.py /w/v/sh/$n$i /w/k$i $F ${PCT:-45} 24 ${CAMN:-a} 2>&1 | grep Error; python gpu/sheet.py k$i k$i.jpg 8 300" --put $P --get k$i.jpg --out out/sh --limit 900 > out/k$i.log 2>&1) & done; wait 2>/dev/null
for q in $(seq 1 $i); do echo "== $q"; cut -c1-150 out/k$q.log | grep -v "WARN\|^job\|^ *$"; done; python3 -c "
import cv2,numpy as np,glob; cv2.imwrite('out/sh/k.jpg',np.vstack([cv2.imread(f) for f in sorted(glob.glob('out/sh/k?.jpg'))]))"
