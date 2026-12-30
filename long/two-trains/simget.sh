#!/bin/bash
# main machine: fetch finished simulations.   bash long/two-trains/simget.sh 800 1600 ..
cd /home/user/what-if-shorts; U=$(git remote get-url origin)
for k in "$@"; do [ -f out/tt/$k.got ] && continue; D=/home/user/tt-in-$k; rm -rf $D; git clone -q --depth 1 --single-branch -b claude/tt-sim-$k $U $D 2>/dev/null || { echo "$k not there yet"; continue; }
 (cd $D && sha256sum -c --quiet sums && cat data.tar.* | tar xJ -C /home/user/what-if-shorts/out/tt) && touch out/tt/$k.got && echo "$k got"; rm -rf $D; done
