"""Extrude an explicitly supplied simple polygon in physical units."""
import numpy as np
import trimesh
from shapely.geometry import Polygon
def extrude(points,height,output):
    p=Polygon(np.asarray(points,dtype=float))
    if not p.is_valid or p.area<=0 or not np.isfinite(height) or height<=0: raise ValueError("invalid polygon or height")
    mesh=trimesh.creation.extrude_polygon(p,height,engine="earcut")
    if not mesh.is_watertight or not mesh.is_winding_consistent: raise ValueError("invalid mesh")
    mesh.export(output)
    return {"volume":float(mesh.volume),"watertight":bool(mesh.is_watertight)}
