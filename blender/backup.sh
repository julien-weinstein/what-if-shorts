# bash blender/backup.sh NAME  -> while a render runs, finish each frame to JPEG and push it to a temporary branch every few minutes, so a lost machine costs minutes, not hours.
# After a restart: git fetch origin claude/frames-NAME, copy its *.jpg into out/NAME.j, and "touch" matching out/NAME.f/NNNN.exr so run.sh skips them; NAME.mp4 is then built from out/NAME.j.
cd /home/user/what-if-shorts; n=$1; B=claude/frames-$n; W=/home/user/frames-$n; mkdir -p out/$n.j $W; cd $W; [ -d .git ] || { git init -q -b $B; git remote add origin "$(git -C /home/user/what-if-shorts remote get-url origin)"; git config user.name "$(git -C /home/user/what-if-shorts config user.name)"; git config user.email "$(git -C /home/user/what-if-shorts config user.email)"; git config commit.gpgsign false; }
while :; do
  last=0; [ -e /home/user/what-if-shorts/out/$n.f/DONE ] && last=1
  (cd /home/user/what-if-shorts && nice -n 10 python3 blender/finish_frames.py $n)
  cp -u /home/user/what-if-shorts/out/$n.j/*.jpg . 2>/dev/null; git add -A; git commit -qm "Frames of $n so far: $(ls *.jpg 2>/dev/null | wc -l)" && git push -q origin $B 2>&1 | tail -1; date; ls *.jpg 2>/dev/null | wc -l
  [ $last = 1 ] && break; sleep 240
done
