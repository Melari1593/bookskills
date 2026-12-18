"""Analytical baseline models, SI units; not clinically validated."""
import math
import argparse

def diffusion_rms(D,t):
    if D<0 or t<0: raise ValueError('D and t must be nonnegative')
    return math.sqrt(2*D*t) # one dimension

def nernst(cin,cout,z,T=310.15):
    if min(cin,cout,T)<=0 or z==0: raise ValueError('Invalid parameters')
    return 8.314462618*T/(z*96485.33212)*math.log(cout/cin)

def kelvin_voigt(stress,E,eta,t):
    if min(E,eta)<=0 or t<0: raise ValueError('Invalid parameters')
    return stress/E*(-math.expm1(-E*t/eta))

def poiseuille(r,dp,eta,L):
    if min(r,eta,L)<=0: raise ValueError('Invalid parameters')
    return math.pi*r**4*dp/(8*eta*L)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['diffusion','nernst','creep','flow','test'])
    p.add_argument('values',nargs='*',type=float)
    a=p.parse_args()
    if a.mode=='test':
        assert diffusion_rms(0,1)==0
        assert nernst(1,1,1)==0
        assert kelvin_voigt(10,100,20,0)==0
        assert math.isclose(poiseuille(2,1,1,1)/poiseuille(1,1,1,1),16)
        print('4 sanity checks passed')
    else:
        print({'diffusion':diffusion_rms,'nernst':nernst,'creep':kelvin_voigt,'flow':poiseuille}[a.mode](*a.values))
