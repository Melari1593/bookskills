"""Calibrated 2D mask measurements; no inference of volumetric porosity."""
import numpy as np
from scipy.ndimage import distance_transform_edt, convolve
from skimage.morphology import skeletonize
from skimage.measure import label, regionprops

def measure(mask, pixel_size=1.0):
    m=np.asarray(mask,dtype=bool)
    if m.ndim!=2 or not m.size or not np.isfinite(pixel_size) or pixel_size<=0: raise ValueError("invalid mask or scale")
    s=skeletonize(m)
    n=convolve(s.astype(int),np.ones((3,3),int),mode="constant")-s
    d=2*distance_transform_edt(np.pad(m,1))[1:-1,1:-1][s]*pixel_size
    return {"area_fraction":float(m.mean()),"area":float(m.sum()*pixel_size**2),"components":int(label(m).max()),"mean_local_diameter":float(d.mean()) if d.size else None,"junction_clusters":int(label(s & (n>=3)).max()),"endpoint_pixels":int((s & (n==1)).sum())}
