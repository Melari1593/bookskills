import numpy as np
from algorithms.segmentation import segment,overlap
def test_disk():
    y,x=np.ogrid[:128,:128]; truth=(x-64)**2+(y-64)**2<25**2
    rng=np.random.default_rng(42); a=truth.astype(float)+rng.normal(0,.05,truth.shape)
    assert overlap(segment(a)>0,truth)["dice"]>.95
def test_dark():
    a=np.ones((64,64)); a[20:40,20:40]=0
    assert overlap(segment(a,polarity="dark",sigma=0)>0,a==0)["iou"]==1
def test_constant():
    assert not segment(np.ones((32,32))).any()
def test_split():
    y,x=np.ogrid[:100,:100]; a=((x-35)**2+(y-50)**2<20**2)|((x-65)**2+(y-50)**2<20**2)
    assert segment(a.astype(float),split=True).max()>=2
