#!/bin/bash
# after microwave.sh: fire, captions, sound -> videos/190-microwave.mp4 (16 pieces, 4 at a time; finished pieces are kept: delete out/mw/p*.mp4 to redo them)
cd /home/user/what-if-shorts; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
seq 0 15 | xargs -P 4 -I{} sh -c '[ -e out/mw/p{}.ok ] || { python3 blender/microwave_post.py part {} 16 && touch out/mw/p{}.ok; }'
python3 blender/microwave_post.py sound; for k in $(seq 0 15); do echo "file 'p$k.mp4'"; done > out/mw/list.txt
ffmpeg -y -loglevel error -f concat -i out/mw/list.txt -i out/mw/mix.wav -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart videos/190-microwave.mp4
touch out/mw/FIN
