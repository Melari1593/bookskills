import numpy as np
from algorithms.morphometry import measure
from algorithms.motion import dominant_frequency
from algorithms.image_to_cad import extrude

def test_area():
    m=np.zeros((100,100),bool); m[20:40,30:50]=True
    r=measure(m,0.5)
    assert r["area"]==100 and r["components"]==1
    assert abs(r["area_fraction"]-.04)<1e-9

def test_frequency():
    t=np.arange(600)/120
    assert abs(dominant_frequency(np.sin(2*np.pi*8*t),120)["frequency_hz"]-8)<.21

def test_extrusion(tmp_path):
    r=extrude([(0,0),(10,0),(10,5),(0,5)],2,tmp_path/"test.stl")
    assert r["watertight"] and abs(r["volume"]-100)<1e-6
