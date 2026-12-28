# sheet and jumps of the wind film's frames that exist: python3 gpu/wcheck.py A B OUT.jpg STEP
import cv2, numpy as np, sys, os; import concurrent.futures as c
A,B,out,st=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); p=lambda n: f'out/wd/f/{n:05d}.jpg'; E=[n for n in range(A,B) if os.path.exists(p(n))]; I=[]
for n in E[::st]: a=cv2.resize(cv2.imread(p(n)),(284,160),interpolation=cv2.INTER_AREA); cv2.putText(a,str(n),(4,16),0,.5,(0,255,255),1); I.append(a)
I+=[I[0]*0]*(-len(I)%9); cv2.imwrite(out,np.vstack([np.hstack(I[k:k+9]) for k in range(0,len(I),9)]))
g=lambda n: cv2.resize(cv2.imread(p(n),cv2.IMREAD_REDUCED_GRAYSCALE_4),(96,54)).astype('f4')
with c.ThreadPoolExecutor(4) as e: G=np.array(list(e.map(g,E)))
d=np.abs(np.diff(G,axis=0)).mean((1,2)); m=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]); print(len(E),'frames; jumps',[(E[i+1],round(float(d[i]),1)) for i in np.nonzero((d>4)&(d>3.5*m))[0]])
