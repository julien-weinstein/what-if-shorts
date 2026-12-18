import numpy as np, sys, json
from scipy.integrate import solve_ivp
G=4*np.pi**2; KMS=1/4.74047  # km/s -> AU/yr
# name, mass(Msun), a(AU)
PL=[('Mercury',1.66e-7,0.387),('Venus',2.45e-6,0.723),('Earth',3.003e-6,1.0),('Mars',3.23e-7,1.524),('Jupiter',9.55e-4,5.203),('Saturn',2.86e-4,9.537),('Uranus',4.37e-5,19.19),('Neptune',5.15e-5,30.07)]
MOON=3.69e-8; aM=0.00257
def setup(b, vkms, inc, phase0, seed=1, start=50.0, tca=12.0):
    _g=np.random.default_rng(seed); r=_g.random
    names=['Sun','BH']; m=[1.0,1.0]; pos=[np.zeros(3),None]; vel=[np.zeros(3),None]
    for n,mm,a in PL:
        th=r()*2*np.pi if n!='Earth' else phase0; v=np.sqrt(G/a)
        names.append(n); m.append(mm); pos.append(a*np.array([np.cos(th),np.sin(th),0])); vel.append(v*np.array([-np.sin(th),np.cos(th),0]))
    e=names.index('Earth'); vm=np.sqrt(G*(3.003e-6+MOON)/aM)
    names.append('Moon'); m.append(MOON); pos.append(pos[e]+np.array([aM,0,0])); vel.append(vel[e]+np.array([0,vm,0]))
    # BH straight-line aim: at time tca it would be at Earth's (unperturbed) position + b offset
    v=vkms*KMS; w=2*np.pi; th=phase0+w*tca; pE=np.array([np.cos(th),np.sin(th),0])
    d=np.array([np.cos(inc),0.3,np.sin(inc)]); d/=np.linalg.norm(d)
    off=np.cross(d,[0,0,1.0]); off/=np.linalg.norm(off)
    target=pE+b*off
    pos[1]=target-d*v*tca; vel[1]=d*v
    return names,np.array(m),np.array(pos),np.array(vel)
def run(names,m,pos,vel,T,n_out=2000):
    N=len(m)
    import time; T0=time.time()
    def f(t,y):
        if time.time()-T0>40: raise TimeoutError(t)
        p=y[:3*N].reshape(N,3); dp=p[None,:,:]-p[:,None,:]; r3=(np.sum(dp**2,-1)+1e-10)**1.5; np.fill_diagonal(r3,np.inf)
        a=G*np.sum(dp*(m[None,:,None]/r3[:,:,None]),1); return np.concatenate([y[3*N:],a.ravel()])
    y0=np.concatenate([pos.ravel(),vel.ravel()]); ts=np.linspace(0,T,n_out)
    s=solve_ivp(f,(0,T),y0,method='DOP853',rtol=1e-10,atol=1e-12,t_eval=ts)
    return s.t, s.y[:3*N].T.reshape(-1,N,3), s.y[3*N:].T.reshape(-1,N,3)
def bound(names,m,P,V,i,j):
    dr=P[i]-P[j]; dv=V[i]-V[j]; E=0.5*dv@dv-G*(m[i]+m[j])/np.linalg.norm(dr)
    if E>=0: return None
    a=-G*(m[i]+m[j])/(2*E); h=np.cross(dr,dv); e=np.sqrt(max(0,1-(h@h)/(G*(m[i]+m[j])*a))); return a,e
if __name__=='__main__':
    b,vk,inc,ph=map(float,sys.argv[1:5])
    names,m,pos,vel=setup(b,vk,inc,ph)
    t,P,V=run(names,m,pos,vel,30.0,3000)
    iE,iB,iS,iM=names.index('Earth'),1,0,names.index('Moon')
    dEB=np.linalg.norm(P[:,iE]-P[:,iB],axis=1); k=dEB.argmin()
    print(f"b={b} v={vk} inc={inc} ph={ph}: min Earth-BH {dEB[k]:.4f} AU at t={t[k]:.2f}; min Sun-BH {np.linalg.norm(P[:,iS]-P[:,iB],axis=1).min():.3f}")
    for n in ['Earth','Moon','Mars','Venus','Mercury','Jupiter']:
        i=names.index(n); print(' ',n,'Sun:',bound(names,m,P[-1],V[-1],i,iS),'BH:',bound(names,m,P[-1],V[-1],i,iB), 'EarthMoon' if n=='Moon' else '', bound(names,m,P[-1],V[-1],iM,iE) if n=='Moon' else '')
