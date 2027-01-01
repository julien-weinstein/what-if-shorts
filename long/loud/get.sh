#!/bin/bash
# Fetches the simulations of long-form #18 (and four fires of #17), waiting until they are there.   bash long/loud/get.sh c_city c_roof core pool ..
cd /home/user/what-if-shorts; mkdir -p out/lz out/ox; U=$(git remote get-url origin)
for k in "$@"; do [ "$k" = - ] && continue; case $k in pool|peak|lake|seas) P=ox; F=out/ox/$k;; *) P=lz; F=out/lz/$k;; esac; [ -f out/lz/$k.got ] && continue
 until D=/home/user/lz-in-$k; rm -rf $D; git clone -q --depth 1 --single-branch -b claude/$P-data-$k $U $D 2>/dev/null && (cd $D && sha256sum -c --quiet sums); do sleep 30; done
 mkdir -p $F; cat $D/data.tar.* | tar x -C out; touch out/lz/$k.got; echo "$k got"; rm -rf $D; done
