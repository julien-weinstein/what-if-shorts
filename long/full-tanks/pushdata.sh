#!/bin/bash
# main machine: puts one stage's packed simulation on its own temporary branch for the helpers.   bash long/big-jet/pushdata.sh k5 | base
cd /home/user/what-if-shorts; e=$1; U=$(git remote get-url origin); D=/home/user/kk-out-$e; rm -rf $D; mkdir -p $D
if [ $e = base ]; then tar c -C out mw/earth4k.jpg mw/cloud4k.png mw/europe.png jj/map.png | split -b 90m - $D/data.tar.; else tar c -C out/jj/pk $e.tar.xz | split -b 90m - $D/data.tar.; fi
cd $D; sha256sum data.tar.* > sums; git init -q -b claude/kk-data-$e; git config commit.gpgsign false; git add -A; git commit -qm "Temporary render data: $e"; git push -qf $U claude/kk-data-$e && echo "$e pushed"; cd ..; rm -rf $D
