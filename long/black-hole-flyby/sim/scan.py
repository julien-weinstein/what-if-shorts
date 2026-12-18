import numpy as np, sys
from sim import *
def setup2(q, vkms, inc, node, phase0, seed=1, R0=60.0):
    names,m,pos,vel=setup(1,20,0,phase0,seed)  # planets
    mu=G*2.0; v=vkms*KMS; a=-mu/v**2; e=1+q*v**2/mu; p=a*(1-e**2)
    f=-np.arccos((p/R0-1)/e); r=p/(1+e*np.cos(f)); h=np.sqrt(mu*p)
    rr=np.array([r*np.cos(f),r*np.sin(f),0]); vv=np.array([-(mu/h)*np.sin(f),(mu/h)*(e+np.cos(f)),0])
    def Rz(t): c,s=np.cos(t),np.sin(t); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
    def Rx(t): c,s=np.cos(t),np.sin(t); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
    M=Rz(node)@Rx(inc); pos[1]=M@rr; vel[1]=M@vv
    return names,m,pos,vel
def outcome(q,vk,inc,node,ph,T=30.0):
    names,m,pos,vel=setup2(q,vk,inc,node,ph)
    t,P,V=run(names,m,pos,vel,T,6000)
    iE=names.index('Earth'); iM=names.index('Moon')
    d=np.linalg.norm(P[:,iE]-P[:,1],axis=1); k=d.argmin()
    ds=np.linalg.norm(P[:,0]-P[:,1],axis=1)
    return dict(dmin=d[k],tE=t[k],tS=t[ds.argmin()],qS=ds.min(),sun=bound(names,m,P[-1],V[-1],iE,0),bh=bound(names,m,P[-1],V[-1],iE,1),moonE=bound(names,m,P[-1],V[-1],iM,iE)), (names,m,t,P,V)
if __name__=='__main__':
    q,vk,inc,node=map(float,sys.argv[1:5])
    for ph in np.linspace(0,2*np.pi,24,endpoint=False):
        try: o,_=outcome(q,vk,inc,node,ph)
        except TimeoutError as e: print('timeout',ph,e,flush=True); continue
        print(f"q={q} inc={inc} node={node} ph={ph:.3f} dmin={o['dmin']:.4f} tE={o['tE']:.2f} tS={o['tS']:.2f} sun={o['sun'] and tuple(round(x,3) for x in o['sun'])} bh={o['bh'] and tuple(round(x,3) for x in o['bh'])} moonE={'yes' if o['moonE'] else 'NO'}", flush=True)
