# Schwarzschild, rs=1. Free-faller from rest far away ("rain" frame). View direction d; backward ray v0 = d + beta*rhat; x'' = -1.5 h^2 x/r^5
import numpy as np
bc=1.5*3**.5
def black(x,ang):  # ang = angle of view direction from straight down (towards centre)
    b=x**-.5; d=np.array([-np.cos(ang),np.sin(ang)]); p=np.array([x,0.]); v=d+np.array([b,0]); h=p[0]*v[1]-p[1]*v[0]; h2=h*h
    f=lambda p:-1.5*h2*p/np.dot(p,p)**2.5
    for i in range(200000):
        r=np.hypot(*p); dr=p@v
        if r<1 and dr<0: return True
        if r>60 and dr>0: return False
        dt=.004*r/max(1,np.hypot(*v)); 
        k1=f(p); vh=v+k1*dt/2; p2=p+vh*dt; v=vh+f(p2)*dt/2; p=p2
    return None
for x in (30,10,6,3,2,1.5,1.0001,.5,.1,.02):
    lo,hi=0,np.pi
    for _ in range(14):
        m=(lo+hi)/2
        if black(x,m): lo=m
        else: hi=m
    print(f"r={x:7.3f} rs  falling-camera shadow half-angle {np.degrees(lo):6.1f} deg   hovering: {np.degrees(np.arcsin(min(1,bc/x*max(0,1-1/x)**.5))) if x>1.5 else 180-np.degrees(np.arcsin(min(1,bc/x*max(0,1-1/x)**.5))):6.1f}")
c=2.998e8;rs=40e9*2953.25;D=86400
print('rs AU',rs/1.496e11,'rs/c days',rs/c/D)
for x in (1000,100,50,30,10,6,3,1.5): print(x,'rs: days to horizon %.2f'%(2/3*(x**1.5-1)*rs/c/D),'speed %.1f%%c'%(100*x**-.5),'dist %.0f AU'%(x*rs/1.496e11))
print('horizon->centre days',2/3*rs/c/D,'max',np.pi/2*rs/c/D)
print('tide 2m at horizon m/s2',c*c/rs**2*2,' 10Msun:',c*c/(29532.5)**2*2/9.81,'g')
r=(c*c*rs*2/98.1)**(1/3);print('10 g at km',r/1e3,'time left s',2/3*r**1.5/(c*rs**.5))
print('horizon circumference/jet 900km/h years',np.pi*2*rs/250/D/365.25,' light across days',2*rs/c/D,' redshift e-fold days',2*rs/c/D)
print('mean density kg/m3',40e9*1.989e30/(4/3*np.pi*rs**3))
print('voyager 17km/s across diameter yr',2*rs/17e3/D/365.25)
