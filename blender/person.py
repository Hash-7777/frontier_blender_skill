# Made by Seif Hashish.
"""A person who walks and looks, not a camera on rails. Plain numbers, works inside and outside Blender.
  w = Walk(places=[(seconds, x, y, height of the eyes)], looks=[(seconds, yaw, pitch, roll)], lenses=[(seconds, millimeters)], shocks=[(seconds, how hard)])
  w.eye(t) place;  w.gaze(t) yaw, pitch, roll in degrees;  w.body(t) where the chest points;  w.lens(t);  w.STEPS every footfall in seconds (for the sound);  w.speed(t);  w.arc(t) meters walked
  face_to(root, head, (.08, 0, .06), eye, way, near=.2)          somebody looks straight into the lens: body, neck and head turned together, in every picture
Yaw 0 looks along +Y, 90 to -X, -90 to +X. Heights: 1.62 standing, 1.13 sitting, .34 on the floor. Leave a mark wherever he stops: the curves never slide past one."""
import numpy as np
def pchip(K):
    K = np.array(K, 'f8'); x, Y = K[:, 0], K[:, 1:]; h = np.diff(x)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); a, b = d[:-1], d[1:]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(divide='ignore', invalid='ignore'): m[1:-1] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
    def f(t):
        t = np.clip(np.asarray(t, 'f8'), x[0], x[-1]); i = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 2); H = (x[i + 1] - x[i])[..., None]; u = ((t - x[i]) / (x[i + 1] - x[i]))[..., None]
        return Y[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * H * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * H * u * u * (u - 1)
    return f
def soft(A, s): q = np.exp(-.5 * (np.arange(-4 * s, 4 * s + 1) / s) ** 2); return np.stack([np.convolve(np.pad(A[:, k], 4 * s, 'edge'), q / q.sum(), 'valid') for k in range(A.shape[1])], 1)
class Walk:
    def __init__(w, places, looks, lenses=((0, 24), (1, 24)), shocks=(), end=None, rate=240, shake=1.0):
        w.end = end or max(places[-1][0], looks[-1][0]); w.rate = rate; tt = w.tt = np.arange(int(w.end * rate) + 1) / rate; B = soft(pchip(places)(tt), 14); Y = soft(pchip(looks)(tt), 9); w._l = pchip(lenses)
        V = np.gradient(B[:, :2], 1 / rate, axis=0); v = w.v = np.hypot(V[:, 0], V[:, 1]); w.ARC = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(B[:, :2], axis=0).T))]); up = np.clip((B[:, 2] - .9) / .5, 0, 1); stepl = .62 + .17 * v; go = np.clip((v - .15) / .5, 0, 1) * up; ph = np.cumsum(v / stepl) / rate
        w.STEPS = [tt[i] for i in np.nonzero(np.diff(np.floor(ph)))[0] if go[i] > .35]; amp = go * (.012 + .0135 * v); wob = lambda k, a: a * shake * (np.sin(tt * 1.7 + k) * .5 + np.sin(tt * 3.3 + 2.1 * k) * .3 + np.sin(tt * 7.1 + 3.7 * k) * .13 + np.sin(tt * 11.9 + 5 * k) * .07)
        sh = sum((np.where(tt >= a, g * np.sin((tt - a) * 2 * np.pi * 9) * np.exp(-np.maximum(tt - a, 0) * 7), 0) for a, g in shocks), np.zeros(len(tt))); nv = np.clip(v / 4, 0, 1); bob = -amp * np.abs(np.sin(np.pi * ph)) + amp * .6; side = np.sin(np.pi * ph) * go * (.010 + .006 * v); yr = np.radians(Y[:, 0])
        E = w.EYE = B.copy(); E[:, 2] += bob + wob(1, .006) + .006 * np.sin(tt * 2.0) + sh * .012; E[:, 0] += np.cos(yr) * side + wob(2, .007); E[:, 1] += np.sin(yr) * side + wob(3, .007)
        G = w.GAZ = Y.copy(); G[:, 0] += wob(4, .7) + np.sin(np.pi * ph + .6) * go * (.3 + .55 * nv * 2); G[:, 1] += wob(5, .6) + np.cos(2 * np.pi * ph) * go * (.25 + 1.3 * nv) + sh * 1.6; G[:, 2] += wob(6, .5) + np.sin(np.pi * ph) * go * (.35 + 1.7 * nv) + sh * .9; w.BODY = soft(Y[:, :1], 40)[:, 0]
    def _at(w, A, t): return np.array([np.interp(t, w.tt, A[:, k]) for k in range(A.shape[1])]) if A.ndim == 2 else float(np.interp(t, w.tt, A))
    def eye(w, t): return w._at(w.EYE, t)
    def gaze(w, t): return w._at(w.GAZ, t)
    def body(w, t): return w._at(w.BODY, t)
    def speed(w, t): return w._at(w.v, t)
    def arc(w, t): return w._at(w.ARC, t)
    def lens(w, t): return float(w._l(np.array([t]))[0, 0])
    @staticmethod
    def ahead(yaw, pitch=0): y, p = np.radians(yaw), np.radians(pitch); return np.array([-np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)])


def through(w, fps=24, first=0.0, sensor=36):
    """Inside Blender: a lens that sees what this person sees. Frame 1 is the second 'first'. Returns the camera; w.STEPS and w.eye go to the sound."""
    import bpy, math
    from mathutils import Euler
    s = bpy.context.scene; d = bpy.data.cameras.new('eyes'); c = bpy.data.objects.new('eyes', d); s.collection.objects.link(c); s.camera = c; d.sensor_width = sensor; d.clip_start = .01; c.rotation_mode = 'QUATERNION'; last = None
    for f in range(s.frame_start - 1, s.frame_end + 2):
        t = first + (f - 1) / fps; y, p, r = w.gaze(t); q = Euler((math.radians(90 + p), math.radians(r), math.radians(y)), 'XYZ').to_quaternion()
        if last and last.dot(q) < 0: q.negate()
        last = q.copy(); c.location = w.eye(t); c.rotation_quaternion = q; d.lens = w.lens(t); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f); d.keyframe_insert('lens', frame=f)
    return c
def face_to(root, head, face, eye, way, near=.25, lean=0.0, roll=0.0, keep=None):
    """root: the empty that carries the body, which looks along its own +X; head: the empty at the neck, a child of root; face: the middle of the face seen from the neck, in meters. eye: the lens, way: where it looks.
    near: meters from lens to face; with a 20 mm lens .20 fills the picture. lean: degrees the body bends forward. keep(neck) gives back a neck that stays inside the room; the face goes on looking at the lens from there.
    Call it for every picture, then turn the eyeballs to the same `eye`. Returns the middle of the face: put its lamp beside that."""
    import math
    from mathutils import Matrix, Vector
    e, k = Vector(tuple(eye)), root.scale.x; m = Vector(face) * k; P = e + Vector(tuple(way)).normalized() * near
    for _ in range(5):
        d = (e - P).normalized(); a = math.atan2(d.y, d.x); H = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-math.asin(d.z), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X'); neck = P - H @ m
        if keep: neck = Vector(tuple(keep(neck)))
        P = neck + H @ m
    B = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(math.radians(lean), 3, 'Y'); root.rotation_mode = head.rotation_mode = 'XYZ'; root.rotation_euler = B.to_euler('XYZ'); head.rotation_euler = (B.inverted() @ H).to_euler('XYZ'); root.location = neck - B @ (head.location * k); return P
