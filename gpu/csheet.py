import cv2,glob,numpy as np,sys      # python3 gpu/csheet.py DIR OUT COLS WIDTH [a b]
f=sorted(glob.glob(sys.argv[1]+'/*.jpg')); c,w=int(sys.argv[3]),int(sys.argv[4]); a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (0,9999); I=[]
for p in f:
    if a<=int(p[-8:-4])<b: x=cv2.resize(cv2.imread(p),(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(x,p[-8:-4],(4,16),0,.5,(0,255,255),1); I.append(x)
I+=[I[0]*0]*(-len(I)%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
