# checks on a finished Short: bash blender/qa.sh videos/X.mp4 OUTPREFIX
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of csv $1; ffmpeg -hide_banner -i $1 -af astats=measure_perchannel=none -f null - 2>&1 | grep -E "Peak level|RMS level"; ffmpeg -y -loglevel error -i $1 -vf "fps=1.4,scale=170:-1,tile=14x3" -frames:v 1 $2-sheet.jpg
python3 - $1 <<'P'
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);p=None;m=[]
while 1:
    k,f=c.read()
    if not k: break
    f=cv2.resize(f,(108,192)).astype('f4'); m.append((f.mean(), 0 if p is None else np.abs(f-p).mean())); p=f
m=np.array(m); print('frames',len(m),'dark',(m[:,0]<20).sum(),'frozen',np.flatnonzero(m[1:,1]<.02)[:9],'cuts',np.flatnonzero(m[:,1]>25)[:14], 'odd jumps', [i for i in range(2,len(m)-1) if m[i,1]>3*max(m[i-1,1],m[i+1,1],1.2)])
P
