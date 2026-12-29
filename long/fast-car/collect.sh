#!/bin/bash
# Main machine: brings the helpers' frames in every 2 minutes, until every frame of the film is there.
cd /home/user/what-if-shorts; U=$(git remote get-url origin); F=${F:-out/fc/f}; mkdir -p $F; T=${T:-$(python3 -c "import sys; sys.path[:0]=['gpu']; import ffilm; print(ffilm.TOT)" | tail -1)}
while :; do
  for n in ${SH:-a b c d e f g h i j k l m n t}; do D=/home/user/ff-$n
    if [ -d $D/.git ]; then timeout 100 git -C $D pull -q --ff-only 2>/dev/null; else timeout 300 git clone -q --single-branch -b claude/fc-frames-$n $U $D 2>/dev/null; fi
    k=0; for j in $D/?????.jpg; do [ -f "$j" ] || continue; b=$(basename $j); [ -f $F/$b ] && continue; cp $j $F/c$b.tmp && mv $F/c$b.tmp $F/$b; k=$((k+1)); done
    echo "$(date +%H:%M) $n +$k total $(ls $D/?????.jpg 2>/dev/null | wc -l) of $(tail -1 long/fast-car/share_$n.txt | tr ',' '\n' | wc -l)"
  done; c=$(ls $F/?????.jpg | wc -l); echo "$(date +%H:%M) ALL $c of $T"; [ $c -ge $T ] && break; sleep 120
done; touch $F.DONE
