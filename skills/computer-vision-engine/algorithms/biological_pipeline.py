import argparse,json
from pathlib import Path
import numpy as np
from skimage.io import imread
from skimage.color import rgb2gray
from algorithms.segmentation import segment
from algorithms.morphometry import measure

def run(image,output,pixel_size=None,unit="um",polarity="bright",sigma=1,min_area=16,split=False):
    a=imread(image)
    if a.ndim==3 and a.shape[-1] in (3,4): a=rgb2gray(a[...,:3])
    if a.ndim!=2: raise ValueError("single 2D image required")
    labels=segment(a,polarity,sigma,min_area,split)
    out=Path(output); out.mkdir(parents=True,exist_ok=True)
    np.save(out/"labels.npy",labels)
    result={"input":{"path":str(image),"pixel_size":pixel_size,"unit":unit if pixel_size is not None else "px"},"method":{"name":"otsu-watershed" if split else "otsu","polarity":polarity,"sigma":sigma,"min_area_px":min_area},"measurements":measure(labels>0,1.0 if pixel_size is None else pixel_size),"instance_count":int(np.unique(labels[labels>0]).size),"limitations":["2D projected area only; no volumetric porosity","Skeleton junctions and diameter are estimates","Segmentation requires independent validation"],"artifacts":["labels.npy"]}
    # Match the existing result schema.
    units={"area_fraction":"1","area":result["input"]["unit"]+"^2","mean_local_diameter":result["input"]["unit"]}
    result["measurements"]=[{"name":k,"value":v,"unit":units.get(k,"count"),"uncertainty":None} for k,v in result["measurements"].items()]
    (out/"result.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("image"); p.add_argument("output"); p.add_argument("--pixel-size",type=float); p.add_argument("--unit",default="um"); p.add_argument("--polarity",choices=["bright","dark"],default="bright"); p.add_argument("--sigma",type=float,default=1); p.add_argument("--min-area",type=int,default=16); p.add_argument("--split",action="store_true")
    print(json.dumps(run(**vars(p.parse_args())),indent=2))
