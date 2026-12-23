"""Numbers behind shorts #175-178."""
import math
G=6.674e-11; Ms=1.989e30; Rs=6.957e8; L=3.828e26; AU=1.496e11; yr=3.156e7; UE=2.24e32; Mj=1.898e27; Rj=6.9911e7; Msa=5.683e26; Rsa=5.8232e7
print('--- 175 Sun hits Sun'); v=math.sqrt(2*G*2*Ms/(2*Rs)); E=.5*(Ms/2)*v*v
print(f'contact speed {v/1e3:.0f} km/s, energy {E:.2e} J = {E/L/yr/1e6:.1f} million years of sunlight; 1 AU to contact {2/3*AU**1.5/math.sqrt(4*G*Ms)/86400:.1f} days; one diameter at that speed {2*Rs/v/60:.0f} min')
f=(6.371e6/AU)**2/4
for vg in (2e5,4e5): print(f'gas: 5% of 2 Suns at {vg/1e3:.0f} km/s puts {.05*2*Ms*f*.5*vg**2:.1e} J on Earth (boil all oceans ~3.6e27 J); travel {AU/vg/86400:.1f} d')
a=2/3; print(f'Earth orbit after the central mass doubles: closest {2*a-1:.2f} AU, reached after {.5*a**1.5/math.sqrt(2)*365:.0f} days; light there with a 10x star: {10/(2*a-1)**2:.0f}x')
print('--- 176 teaspoon'); rho=1.4*Ms/(4/3*math.pi*1.2e4**3); m=rho*5e-6; N=m/1.675e-27
print(f'mean density {rho:.2e}, 5 ml = {m:.2e} kg, x humanity (4e11 kg) {m/4e11:.1f}')
for e in (15,25,35): En=N*e*1.602e-13; print(f'{e} MeV per neutron: {En:.1e} J = {En/4.184e15:.1e} Mt, /Chicxulub(4e23) {En/4e23:.0f}, /boil oceans {En/3.64e27:.2f}, /unbind {En/UE:.1e}, speed {math.sqrt(2*e/939.6)*3e5:.0f} km/s')
print('--- 177 Jupiter star, 80 Mj, 5e-4 Lsun (like TRAPPIST-1)')
for n,r,P in (('Io',4.218e8,1.769),('Europa',6.711e8,3.551),('Ganymede',1.0704e9,7.155),('Callisto',1.8827e9,16.69)):
    k=80; a=k/(2*k-1); fl=5e-4/(r/AU)**2; print(f'{n}: closest {(2*a-1)*r/1e3:.0f} km (Jupiter radius 71,492), falls {.5*P*24*a**1.5/math.sqrt(k)*60:.0f} min; sunlight x{fl:.0f} = {278.6*fl**.25-273:.0f} C')
v=math.sqrt(2*G*80*Mj*(1/Rj-1/4.218e8)); print(f'Io hits at {v/1e3:.0f} km/s, {.5*8.93e22*v*v:.1e} J = {.5*8.93e22*v*v/UE:.0f}x Earth binding')
mu=80*Mj/(80*Mj+Ms); e=.049; print(f'Holman-Wiegert 1999: stable inside {(.464-.38*mu-.631*e+.586*mu*e+.15*e*e)*5.2:.2f} AU, outside {(1.6+5.1*e-2.22*e*e+4.12*mu-4.27*e*mu-5.09*mu*mu)*5.2:.1f} AU; belt 2.1-3.3, Saturn 9.58, Earth 1, Mars 1.52')
m_=18.4+5*math.log10(4.2*AU/3.0857e16/10); print(f'from Earth: magnitude {m_:.1f}; x Venus(-4.6) {10**(.4*(-4.6-m_)):.0f}; of full Moon {10**(.4*(-12.7-m_)):.2f}')
print('--- 178 Saturn hits Jupiter'); v=math.sqrt(2*G*(Mj+Msa)/(Rj+Rsa)); E=.5*Mj*Msa/(Mj+Msa)*v*v
print(f'{v/1e3:.1f} km/s, {E:.2e} J = {E/UE:.0f}x Earth binding = {E/L/yr:.0f} years of sunlight; merged {1+Msa/Mj:.2f} Jupiters; Roche {2.44*71492*(1.326/.687)**(1/3):.0f} km from centre; rings 273,000 km = {273000/12742:.0f} Earths')
r=1.4e8
for T in (6000,10000): Lm=4*math.pi*r*r*5.67e-8*T**4; print(f'fireball 2 Rj at {T} K: {Lm/L:.3f} Suns, from 4.2 AU {Lm/L/4.2**2/2.5e-6:.0f} full Moons')
