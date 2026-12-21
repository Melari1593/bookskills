"""Classical segmentation and optional pretrained model adapters."""
import numpy as np
from skimage import filters, morphology, measure, exposure
from scipy.ndimage import distance_transform_edt
from skimage.segmentation import watershed
from skimage.feature import peak_local_max

def segment(image, polarity="bright", sigma=1, min_area=16, split=False):
    a=np.asarray(image,dtype=float)
    if a.ndim!=2 or not a.size or not np.isfinite(a).all(): raise ValueError("finite grayscale image required")
    if polarity not in ("bright","dark") or sigma<0 or min_area<1: raise ValueError("invalid parameters")
    if np.ptp(a)==0: return np.zeros(a.shape,dtype=np.int32)
    b=filters.gaussian(exposure.rescale_intensity(a,out_range=(0.,1.)),sigma)
    t=filters.threshold_otsu(b)
    m=morphology.remove_small_objects(b>t if polarity=="bright" else b<t,min_size=min_area)
    if not split: return measure.label(m)
    d=distance_transform_edt(m)
    peaks=peak_local_max(d,labels=m,min_distance=3,exclude_border=False)
    markers=np.zeros(m.shape,int)
    for i,(y,x) in enumerate(peaks,1): markers[y,x]=i
    if not len(peaks): return measure.label(m)
    # Ensure every connected component has a seed.
    cc=measure.label(m)
    for k in range(1,cc.max()+1):
        region=cc==k
        if not np.any(markers[region]):
            y,x=np.unravel_index(np.argmax(np.where(region,d,-1)),d.shape)
            markers[y,x]=markers.max()+1
    return watershed(-d,markers,mask=m)

def opencv_adaptive(image, block_size=31, c=2, dark=False):
    import cv2
    a=np.asarray(image)
    if a.ndim!=2 or a.dtype!=np.uint8: raise ValueError("uint8 grayscale required")
    if block_size<3 or block_size%2==0: raise ValueError("odd block size >=3 required")
    return cv2.adaptiveThreshold(a,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY_INV if dark else cv2.THRESH_BINARY,block_size,c)>0

def cellpose_labels(image, model, **kwargs):
    """Caller supplies a loaded compatible Cellpose model; no automatic download."""
    result=model.eval(np.asarray(image),**kwargs)
    return np.asarray(result[0] if isinstance(result,tuple) else result)

def sam_mask(image_rgb, predictor, box):
    """Caller supplies a loaded SAM v1 predictor and explicit XYXY prompt."""
    predictor.set_image(np.asarray(image_rgb))
    masks,scores,_=predictor.predict(box=np.asarray(box),multimask_output=True)
    return masks[int(np.argmax(scores))].astype(bool)

def overlap(pred,truth):
    a,b=np.asarray(pred,bool),np.asarray(truth,bool)
    if a.shape!=b.shape: raise ValueError("shape mismatch")
    i=np.count_nonzero(a&b); u=np.count_nonzero(a|b); n=a.sum()+b.sum()
    return {"dice":float(2*i/n) if n else 1.0,"iou":float(i/u) if u else 1.0}
