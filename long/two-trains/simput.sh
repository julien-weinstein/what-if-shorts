#!/bin/bash
# main machine: puts finished simulations (or 'base': maps, fires) on temporary branches for the helpers.   bash long/two-trains/simput.sh 50 100 base
cd /home/user/what-if-shorts; U=$(git remote get-url origin)
for k in "$@"; do D=/home/user/tt-put-$k; rm -rf $D; mkdir -p $D; W=$k; [ $k = base ] && W="map/world.jpg $(cd out/tt; ls map/*.npy map/*_b.npz map/*_r.npz | grep -v 'ohio\|region\|county.npy.x\|east\|w.npy') boom boom_old"
 tar c -C out/tt $W | nice xz -T2 -1 | split -b 90m - $D/data.tar.; (cd $D; sha256sum data.tar.* > sums; git init -q -b claude/tt-sim-$k; git config commit.gpgsign false; git config user.name "$(git -C /home/user/what-if-shorts config user.name || echo render)"; git config user.email "$(git -C /home/user/what-if-shorts config user.email || echo render@localhost)"; git add -A; git commit -qm "Temporary render data: $k"; git push -qf $U claude/tt-sim-$k && echo "$k pushed $(du -sm . | cut -f1) MB"); rm -rf $D; done
