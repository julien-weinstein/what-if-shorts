import numpy as np,glob,os,sys;sys.path.insert(0,'/home/user/what-if-shorts/cine');os.chdir('/home/user/what-if-shorts')
for f in sorted(glob.glob('out/nf/j_*.npz')):
    z=np.load(f,allow_pickle=True);k=[q for q in z.files if q not in('X','Q','names','fps') and not q.startswith(('com','vel'))]
    print(os.path.basename(f)[:-4],'T',round(len(z['X'])/120,1),{q:(np.round(z[q],2).tolist()) for q in k if z[q].dtype!=object})
from narrated import timeline
TL=timeline('long/any-height',pad=.42,ch_pad=.75,tail=2.6)
print({n:round(b,1) for n,a,b in TL['scenes']},TL['total'])
g=np.load('out/nf/j_go.npz',allow_pickle=True);c=g['com_m_']
for z in (20,100,180,205,210,215,225,230,233,234): i=np.argmax(c[:,2]>z);print(z,i/120,c[i].round(1))
