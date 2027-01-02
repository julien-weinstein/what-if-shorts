#!/bin/bash
# Fetches the simulations of long-form #20, waiting until they are there.   bash long/saber/get.sh tower street iamap c_star ..
cd /home/user/what-if-shorts; mkdir -p out/sb/h; U=$(git remote get-url origin)
for k in "$@"; do [ "$k" = - ] && continue; [ -f out/sb/h/$k.got ] && continue
 until D=/home/user/sb-in-$k; rm -rf $D; git clone -q --depth 1 --single-branch -b claude/sb-data-$k $U $D 2>/dev/null && (cd $D && sha256sum -c --quiet sums); do sleep 30; done
 cat $D/data.tar.* | tar x -C out; touch out/sb/h/$k.got; echo "$k got"; rm -rf $D; done
