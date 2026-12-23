# bash blender/queue.sh PID NAME... : wait for PID to end, then render each NAME
tail --pid=$1 -f /dev/null; shift; for n in "$@"; do bash /home/user/what-if-shorts/blender/run.sh $n 60 7; done
