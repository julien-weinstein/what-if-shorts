"""A round bar between two points."""
import numpy as np; from bkit import *; from mathutils import Vector
def rod(a, b, r, m, n=8): a, b = np.array(a, float), np.array(b, float); l = float(np.linalg.norm(b - a)); o = lathe('rod', [(0, 0), (r, 0), (r, l), (0, l)], m, n); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(b - a)); o.location = a; return o
