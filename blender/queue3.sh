#!/bin/bash
# finish #191, then #192, then #193, using the whole machine for each (safe to start again)
cd /home/user/what-if-shorts; while pgrep -f blender/balloon_all.sh > /dev/null; do sleep 10; done
bash blender/balloon_finish.sh > out/wb/finish.log 2>&1; bash blender/washer_finish.sh > out/wm/finish.log 2>&1; bash blender/tramp_finish.sh > out/tr/finish.log 2>&1; tail -n1 out/wb/finish.log out/wm/finish.log out/tr/finish.log
