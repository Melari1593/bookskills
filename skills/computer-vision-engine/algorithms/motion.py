"""Frequency estimation from an already tracked, uniformly sampled coordinate."""
import numpy as np
def dominant_frequency(x,fps):
    x=np.asarray(x,dtype=float)
    if x.ndim!=1 or len(x)<8 or not np.isfinite(x).all() or not np.isfinite(fps) or fps<=0: raise ValueError("invalid signal")
    y=(x-x.mean())*np.hanning(len(x))
    p=np.abs(np.fft.rfft(y)); p[0]=0
    if np.max(p)<1e-12: raise ValueError("no measurable motion")
    f=np.fft.rfftfreq(len(x),1/fps)
    return {"frequency_hz":float(f[np.argmax(p)]),"bin_width_hz":float(fps/len(x))}
