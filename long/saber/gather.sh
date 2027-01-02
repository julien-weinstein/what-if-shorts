#!/bin/bash
# Fetches finished frames of the helpers.   bash long/saber/gather.sh JOB[,JOB] FOLDER HELPERS..
cd /home/user/what-if-shorts; J=$1; D=$2; shift 2; mkdir -p $D out/sb/h/gin
for n in "$@"; do G=out/sb/h/gin/$n; if [ -d $G ]; then git -C $G fetch -q --depth 1 origin claude/sb-frames-$n && git -C $G reset -q --hard FETCH_HEAD; else git clone -q --depth 1 --single-branch -b claude/sb-frames-$n "$(git remote get-url origin)" $G 2>/dev/null || { echo "helper $n: nothing yet"; continue; }; fi
  for j in ${J//,/ }; do [ -d $G/$j ] && { cp -un $G/$j/*.jpg $D/ 2>/dev/null; echo "helper $n $j: $(ls $G/$j | wc -l)"; }; done; done; echo "$(ls $D | wc -l) frames in $D"
