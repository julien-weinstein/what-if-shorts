#!/bin/bash
# Extra cloud machine for the whale short (needs the Blender environment that long/train/helper.sh sets up).   bash blender/whale_helper.sh d|e
set -u; cd /home/user/what-if-shorts; n=$1; B=claude/whale-frames-$n; W=/home/user/whale-push-$n; PY=/home/user/blender-env/bin/python; U=$(git remote get-url origin)
if [ ! -f out/wh/.ready ]; then rm -rf /home/user/whale-data; git clone -q --depth 1 --single-branch -b claude/whale-data "$U" /home/user/whale-data && mkdir -p out/wh && cat /home/user/whale-data/data.tar.xz.* | xz -T0 -dc | tar x -C out/wh && (cd out/wh && sha256sum -c --quiet /home/user/whale-data/sums) && touch out/wh/.ready || { echo FAILED data; exit 1; }; rm -rf /home/user/whale-data; fi
F=$(cat blender/whale_share_$n.txt); T=$(tr ',' '\n' < blender/whale_share_$n.txt | wc -l); O=out/wh/f-$n; mkdir -p $O; rm -f $O/*.lock $O/*.tmp.jpg
[ -d $W/.git ] || { git clone -q --depth 1 --single-branch -b $B "$U" $W 2>/dev/null || { mkdir -p $W; git -C $W init -q -b $B; git -C $W remote add origin "$U"; }; }; cp -n $W/*.jpg $O/ 2>/dev/null
git -C $W config user.name "$(git config user.name || echo render)"; git -C $W config user.email "$(git config user.email || echo render@localhost)"; git -C $W config commit.gpgsign false
rm -f out/wh/e$n*.end; for w in $(seq $(nproc)); do (for t in 1 2 3; do OUT=$O TH=1 $PY blender/whale.py $F 60 8 >> out/wh/h$n$w.log 2>&1 && break; done; touch out/wh/e$n$w.end) & done
while :; do
  last=0; [ $(ls out/wh/e$n*.end 2>/dev/null | wc -l) = $(nproc) ] && last=1
  for j in $O/????.jpg; do [ -f "$j" ] && [ ! -f $W/$(basename $j) ] && cp $j $W/; done; c=$(ls $W/*.jpg 2>/dev/null | wc -l); git -C $W add -A; git -C $W commit -qm "Whale frames $n: $c of $T"; git -C $W push -q origin $B 2>&1 | tail -2; echo "$(date +%H:%M) $c of $T"; [ $last = 1 ] && break; sleep 60
done; [ $c -ge $T ] && echo ALLDONE || echo "STOPPED at $c of $T: see out/wh/h${n}1.log"
