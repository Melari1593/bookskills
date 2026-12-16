"""Experimental geometric operation, not a complete Bunka drafting algorithm."""
from math import atan2, cos, sin, hypot

def rotate_points(points, pivot, angle):
    x,y=pivot
    return [(x+cos(angle)*(a-x)-sin(angle)*(b-y),y+sin(angle)*(a-x)+cos(angle)*(b-y)) for a,b in points]

def close_dart(points, pivot, moving_leg, fixed_leg):
    x,y=pivot
    a,b=moving_leg; c,d=fixed_leg
    if min(hypot(a-x,b-y),hypot(c-x,d-y))==0:
        raise ValueError("Dart leg coincides with pivot")
    angle=atan2(d-y,c-x)-atan2(b-y,a-x)
    return rotate_points(points,pivot,angle)
