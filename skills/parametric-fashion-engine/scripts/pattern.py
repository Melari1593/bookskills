"""Prototype: two identical rectangular gathered skirt panels. Units: mm internally."""
import argparse, json, math
from pathlib import Path

def geometry(hip, waist, length, ease=8, gather=1.5, seam=1, casing=4, hem=3):
    vals=[hip,waist,length,ease,gather,seam,casing,hem]
    if not all(math.isfinite(v) for v in vals) or min(hip,waist,length,seam,casing,hem)<=0 or ease<0 or gather<1:
        raise ValueError("Invalid dimensions")
    circumference=(hip+ease)*gather
    if circumference<=max(hip,waist): raise ValueError("Insufficient opening")
    return dict(width=(circumference/2+2*seam)*10,height=(length+casing+hem)*10,seam=seam*10,casing=casing*10,hem=hem*10,quantity=2,waist_cm=waist,hip_cm=hip,finished_length_cm=length)

def export(g,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    w,h,s,c,b=[g[k] for k in ("width","height","seam","casing","hem")]
    W,H=w+40,h+100
    lines=[(20+s,20,20+s,20+h),(20+w-s,20,20+w-s,20+h),(20,20+c,20+w,20+c),(20,20+h-b,20+w,20+h-b)]
    rect=[(20,20,20+w,20),(20+w,20,20+w,20+h),(20+w,20+h,20,20+h),(20,20+h,20,20)]
    square=[(20,h+35,70,h+35),(70,h+35,70,h+85),(70,h+85,20,h+85),(20,h+85,20,h+35)]
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">']
    for group,dash in [(rect+square,""),(lines,' stroke-dasharray="4 2"')]:
        for x,y,u,v in group: svg.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="black" stroke-width="0.4"{dash}/>')
    svg.append(f'<text x="25" y="{c+30}" font-size="5">CUT 2 | grain parallel to sides</text><text x="75" y="{h+60}" font-size="5">50 mm test square</text></svg>')
    (out/"pattern.svg").write_text("\n".join(svg))
    d=["0","SECTION","2","HEADER","9","$INSUNITS","70","4","0","ENDSEC","0","SECTION","2","ENTITIES"]
    for group,layer in [(rect,"CUT"),(lines,"FOLD_SEAM"),(square,"TEST")]:
        for x,y,u,v in group: d+=["0","LINE","8",layer,"10",str(x),"20",str(H-y),"30","0","11",str(u),"21",str(H-v),"31","0"]
    d+=["0","ENDSEC","0","EOF"]; (out/"pattern.dxf").write_text("\n".join(d)+"\n")
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    p=canvas.Canvas(str(out/"pattern.pdf"),pagesize=(W*mm,H*mm))
    for group,dash in [(rect+square,False),(lines,True)]:
        p.setDash(4*mm,2*mm) if dash else p.setDash()
        for x,y,u,v in group: p.line(x*mm,(H-y)*mm,u*mm,(H-v)*mm)
    p.drawString(25*mm,(H-c-30)*mm,"CUT 2 | grain parallel to sides")
    p.drawString(75*mm,(H-h-60)*mm,"50 mm test square"); p.save()
    (out/"measurements.json").write_text(json.dumps(g,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("hip","waist","length"): p.add_argument("--"+k,type=float,required=True)
    for k,v in dict(ease=8,gather=1.5,seam=1,casing=4,hem=3).items(): p.add_argument("--"+k,type=float,default=v)
    p.add_argument("--out",default="output"); a=vars(p.parse_args()); out=a.pop("out"); export(geometry(**a),out)
