"""Illustrative apparent mass model; not proof of mineralization."""
import math
def residual_mass(m0, k, t):
    if min(m0,k,t)<0: raise ValueError("Nonnegative inputs required")
    return m0*math.exp(-k*t)
def carbon_fraction(co2_mass, initial_polymer_carbon, blank_co2=0):
    if initial_polymer_carbon<=0: raise ValueError("Positive carbon required")
    return (co2_mass-blank_co2)*12.011/44.009/initial_polymer_carbon
# Carbon fraction is attributable to polymer only with suitable source tracing.
