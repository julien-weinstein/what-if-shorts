#!/bin/bash
# Extra cloud machine: renders one share of the train film and pushes the frames as it goes. Safe to run again after a stop.   bash long/train/helper.sh a|b
set -u; R=/home/user/what-if-shorts; HERE=$(cd "$(dirname "$0")/../.." && pwd); [ -e $R ] || ln -s "$HERE" $R; cd $R; n=$1; B=claude/train-frames-$n; W=/home/user/train-push; PY=/home/user/blender-env/bin/python
if ! $PY -c "import bpy, cv2, scipy, numba, OpenEXR, PIL, mujoco, skimage" 2>/dev/null; then
  command -v uv >/dev/null || pip install -q uv
  uv venv -q --clear --python 3.13 /home/user/blender-env && uv pip install -q --python $PY bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 numba==0.68.1 opencv-python-headless==5.1.0.95 OpenEXR==3.5.5 pillow==13.0.0 mujoco==4.2.0 scikit-image==0.26.0 || { echo FAILED installing; exit 1; }
  $PY -c "import bpy" || { apt-get update -qq; apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 libice6; $PY -c "import bpy" || { echo FAILED bpy; exit 1; }; }
fi; echo "python ready"
if [ ! -f out/tn/x/.ready ]; then
  mkdir -p out/tn/x; rm -rf /home/user/train-data; git clone -q --depth 1 --single-branch -b claude/train-data "$(git remote get-url origin)" /home/user/train-data || { echo FAILED data; exit 1; }
  (cd /home/user/train-data && cat data.tar.xz.* | xz -T0 -dc | tar x -C $R/out/tn && cd $R/out/tn && sha256sum -c --quiet /home/user/train-data/sums) || { echo FAILED unpack; exit 1; }
  rm -rf /home/user/train-data; touch out/tn/x/.ready
fi; echo "recordings ready"
mkdir -p out/tn/f $W; [ -d $W/.git ] || { rm -rf $W; git clone -q --depth 1 --single-branch -b $B "$(git remote get-url origin)" $W 2>/dev/null || { mkdir -p $W; git -C $W init -q -b $B; git -C $W remote add origin "$(git remote get-url origin)"; }; }
git -C $W config user.name "$(git config user.name || echo render)"; git -C $W config user.email "$(git config user.email || echo render@localhost)"; git -C $W config commit.gpgsign false; cp -n $W/*.jpg $W/*.npz out/tn/f/ 2>/dev/null
rm -f out/tn/f/*.lock out/tn/f/*.tmp.jpg out/tn/f/*.exr; F=$(cat long/train/share_$n.txt); T=$(tr ',' '\n' < long/train/share_$n.txt | wc -l)
rm -f out/tn/h*.end; for w in $(seq $(nproc)); do (for t in 1 2 3; do OUT=out/tn/f DP=1 TH=1 $PY long/train/shoot.py $F 50 3 >> out/tn/h$w.log 2>&1 && break; done; touch out/tn/h$w.end) & done
while :; do
  last=0; [ $(ls out/tn/h*.end 2>/dev/null | wc -l) = $(nproc) ] && last=1
  for j in out/tn/f/?????.jpg; do b=$(basename $j .jpg); [ -f $j ] && [ ! -f out/tn/f/$b.jpg.lock ] && [ ! -f $W/$b.jpg ] && cp $j $W/ && { [ -f out/tn/f/$b.npz ] && cp out/tn/f/$b.npz $W/; }; done
  c=$(ls $W/*.jpg 2>/dev/null | wc -l); git -C $W add -A; git -C $W commit -qm "Train frames $n: $c of $T"; git -C $W push -q origin $B 2>&1 | tail -2; echo "$(date +%H:%M) $c of $T"; [ $last = 1 ] && break; sleep 90
done; [ $c -ge $T ] && echo ALLDONE || echo "STOPPED at $c of $T: see out/tn/h1.log"
