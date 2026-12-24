# bash blender/run.sh NAME [pct] [spp]  -> videos/NAME.mp4 (resumable: finished frames are kept)
cd /home/user/what-if-shorts; n=$1; find out/$n.f -name '*.lock' -delete 2>/dev/null; rm -f out/$n.f/*.tmp.exr
for a in 1 2; do TH=2 /home/user/blender-env/bin/python blender/bkit.py $n all ${2:-60} ${3:-7} > out/$n.r$a.log 2>&1 & done; wait; touch out/$n.f/DONE
ls out/$n.f/*.exr | wc -l; python3 blender/bpost.py $n out/$n.f videos/$n.mp4 && ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of csv=p=0 videos/$n.mp4 && ffmpeg -i videos/$n.mp4 -af astats=measure_perchannel=none -f null - 2>&1 | grep "Peak level"
ffmpeg -v error -y -i videos/$n.mp4 -vf "fps=1.5,scale=200:-1,tile=10x3" -frames:v 1 out/preview/$n-v.jpg
