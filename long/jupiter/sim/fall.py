"""Jupiter on a transfer ellipse (5.2 AU -> 1 AU) meets Earth. Integrated backwards from contact, then the Moon is added
as a test particle at many phases and run forwards to see where it goes."""
import numpy as np
from scipy.integrate import solve_ivp
G=6.674e-11; Ms=1.989e30; Mj=1.898e27; Me=5.972e24; Mm=7.35e22; Rj=7.1492e7; Re=6.371e6; AU=1.496e11; g=9.81
def acc(P,M):
    a=np.zeros_like(P)
    for i in range(len(M)):
        d=P[i]-P; r=np.sqrt((d**2).sum(1)); r[i]=1; a+=G*M[i]*d/r[:,None]**3
    return a
def rhs(M): 
    n=len(M)
    def f(t,y): P=y[:2*n].reshape(n,2); return np.r_[y[2*n:],acc(P,M).ravel()]
    return f
vE=np.sqrt(G*Ms/AU); a=(5.203+1)/2*AU; vJ=np.sqrt(G*Ms*(2/AU-1/a)); vinf=vJ-vE; rc=Rj+Re; vc=np.sqrt(vinf**2+2*G*(Mj+Me)/rc)
print(f'transfer time {np.pi*np.sqrt(a**3/(G*Ms))/3.156e7:.2f} yr, v_inf {vinf/1e3:.2f} km/s, contact speed {vc/1e3:.1f} km/s')
M=np.array([Ms,Mj,Me]); mu=Mj+Me
# contact: Jupiter arrives from behind (moving +y faster than Earth); barycentre rides Earth's orbit at a speed close to Jupiter's
c=np.array([AU,0.]); vb=np.array([0,(Mj*vJ+Me*vE)/mu]); u=np.array([0,1.])
P=np.array([[0,0],c-u*rc*Me/mu,c+u*rc*Mj/mu]); V=np.array([[0,0],vb+u*vc*Me/mu,vb-u*vc*Mj/mu])
T=120*86400.; s=solve_ivp(rhs(M),[0,-T],np.r_[P.ravel(),V.ravel()],rtol=1e-11,atol=1,dense_output=True,method='DOP853')
def rel(t): y=s.sol(-t); return y[2:4]-y[4:6], y[0:2]-y[4:6]     # Jupiter and Sun seen from Earth, t seconds before contact
ts=np.r_[np.linspace(0,6*3600,4000),np.linspace(6*3600,T,60000)[1:]]; D=np.array([np.hypot(*rel(t)[0]) for t in ts])
def when(d): return np.interp(d,D,ts)
def hms(t): return f'{t/86400:.1f} d' if t>2*86400 else f'{t/3600:.1f} h' if t>7200 else f'{t/60:.1f} min'
y=s.sol(-T); print('Earth orbit 120 d before: r =',np.hypot(*(y[4:6]-y[0:2]))/AU,'AU')
print('days  dist(Mkm) diam(deg) xMoon elong(deg) lit%  tide xMoon  equil.tide(m)')
for t in [100,60,30,20,14,10,7,5,4,3,2,1.5,1,.75,.5,.25,.125,1/24,.5/24]:
    j,sn=rel(t*86400); d=np.hypot(*j); el=np.degrees(np.arccos(j@sn/d/np.hypot(*sn))); ph=np.arccos(((-j)@(sn-j))/d/np.hypot(*(sn-j)))
    di=np.degrees(2*np.arcsin(Rj/d)); x=Mj/Mm*(3.844e8/d)**3; h=Mj/Me*(Re/d)**3*Re
    print(f'{t:7.3f} {d/1e9:8.3f} {di:8.2f} {di/.518:7.1f} {el:6.0f} {50*(1+np.cos(ph)):5.0f} {x:12.2f} {h:12.2f}')
print('--- events')
for n,d in dict(bigger_than_moon=2*Rj/np.radians(.518),tide_eq_moon=3.844e8*(Mj/Mm)**(1/3),tide_10x=3.844e8*(Mj/Mm/10)**(1/3),tide_100x=3.844e8*(Mj/Mm/100)**(1/3),tide_1000x=3.844e8*(Mj/Mm/1000)**(1/3),moon_unbound=3.844e8*(2*Mj/Me)**(1/3),callisto=1.883e9,ganymede=1.070e9,europa=6.71e8,io=4.217e8,moon_dist=3.844e8,roche=2.44*Rj*(1326/5514)**(1/3),contact=rc*1.0001).items(): print(f'{n:18s} {d/1e6:10.0f} thousand km  {hms(when(d))}')
print('near-side weight at contact: %.2f g, far side %.2f g'%(1-(G*Mj/Rj**2-G*Mj/rc**2)/g,1-(G*Mj/rc**2-G*Mj/(rc+Re)**2)/g), ' lift-off distance needed',(2*Mj/Me)**(1/3)*Re/1e6,'thousand km vs Jupiter radius 71')
for d in (rc,1.5e8,3.844e8): print(f'weight change near side at {d/1e6:.0f}k km: {(G*Mj/(d-Re)**2-G*Mj/d**2)/g*100:.2f}%')
E=.5*Mj*Me/mu*vc**2; print(f'energy {E:.2e} J = {E/2.49e32:.0f}x Earth binding, {E/3.828e26/86400:.0f} days of sunlight, {E/2.1e36*100:.2f}% of Jupiter binding; Earth sinks its own diameter in {2*Re/vc:.0f} s; mass {Mj/Me:.1f} -> {Mj/Me+1:.1f} Earths')
# Moon
out={}; tr=[]
T0=40*86400; y0=s.sol(-T0); 
for k in range(72):
    th=k*np.pi/36; vm=np.sqrt(G*Me/3.844e8); pm=y0[4:6]+3.844e8*np.array([np.cos(th),np.sin(th)]); vv=y0[10:12]+vm*np.array([-np.sin(th),np.cos(th)])
    f=rhs(np.array([Ms,Mj,Me,0.])); q=solve_ivp(f,[0,T0+20*86400],np.r_[y0[:6],pm,y0[6:],vv],rtol=1e-9,atol=10,method='DOP853',events=[e1:=(lambda t,y:np.hypot(*(y[6:8]-y[4:6]))-Re*1.27),e2:=(lambda t,y:np.hypot(*(y[6:8]-y[2:4]))-Rj*1.02),e3:=(lambda t,y:np.hypot(*(y[4:6]-y[2:4]))-rc)],max_step=20000,dense_output=True) if 0 else None
    # simple event loop
    def ev(i,j,R):
        h=lambda t,y:np.hypot(*(y[2*i:2*i+2]-y[2*j:2*j+2]))-R
        h.terminal=True; return h
    q=solve_ivp(f,[0,T0+3600],np.r_[y0[:6],pm,y0[6:],vv],rtol=1e-10,atol=10,method='DOP853',events=[ev(3,2,Re+1.737e6),ev(3,1,Rj+1.737e6),ev(2,1,rc)])
    w=[i for i in range(3) if len(q.t_events[i])]; yy=q.y[:,-1]; de=np.hypot(*(yy[6:8]-yy[4:6])); 
    if w==[2]:
        r=np.hypot(*(yy[6:8]-yy[2:4])); v2=((yy[14:16]-yy[10:12])**2).sum(); e=v2/2-G*Mj/r; res='bound to Jupiter' if e<0 else 'flung away'
    else: res={0:'hits Earth',1:'hits Jupiter'}.get(w[0] if w else 9,'none')
    out[res]=out.get(res,0)+1
print('Moon, 72 phases:',out)
