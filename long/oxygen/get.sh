#!/bin/bash
# Fetches simulations of long-form #17, waiting until they are there.   bash long/oxygen/get.sh street c_glass ..      (WAIT=0: don't wait)
cd /home/user/what-if-shorts; mkdir -p out/ox out/nb; U=$(git remote get-url origin)
for k in "$@"; do [ "$k" = - ] && continue; case $k in c_*|burj|eiffel) F=out/nb/$k;; *) F=out/ox/$k;; esac; V=$(git ls-remote $U refs/heads/claude/ox-data-$k | cut -f1)
 while [ -z "$V" ]; do [ "${WAIT:-1}" = 0 ] && { echo "$k not there yet"; continue 2; }; [ -f $F/0000.npz ] && break; sleep 30; V=$(git ls-remote $U refs/heads/claude/ox-data-$k | cut -f1); done
 [ -z "$V" ] || [ "$(cat out/ox/$k.got 2>/dev/null)" = "$V" ] && continue; D=/home/user/ox-in-$k; rm -rf $D; git clone -q --depth 1 --single-branch -b claude/ox-data-$k $U $D && (cd $D && sha256sum -c --quiet sums) && { mkdir -p $F; find $F -name '*.npz' -delete; cat $D/data.tar.* | tar x -C out; echo $V > out/ox/$k.got; echo "$k got"; }; rm -rf $D; done
