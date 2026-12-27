# cut the 12 motionless frames (768-779) before the sock falls, sound (from the clean mix) included with a short crossfade
V=videos/192-washing-machine.mp4
if [ "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 $V)" = 864 ]; then ffmpeg -y -loglevel error -i $V -an -vf "select='not(between(n,768,779))',setpts=N/30/TB" -r 30 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p out/wm/cut.mp4; else ffmpeg -y -loglevel error -i $V -an -c copy out/wm/cut.mp4; fi
ffmpeg -y -loglevel error -i out/wm/mix.wav -filter_complex "[0:a]atrim=0:25.64,asetpts=PTS-STARTPTS[a];[0:a]atrim=25.96,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.08:c1=tri:c2=tri,alimiter=limit=0.72:level=0[s]" -map "[s]" out/wm/cut.wav
ffmpeg -y -loglevel error -i out/wm/cut.mp4 -i out/wm/cut.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/wm/trim.mp4 && mv out/wm/trim.mp4 $V
