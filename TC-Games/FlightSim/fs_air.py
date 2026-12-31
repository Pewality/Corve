import math
import random
import fs_sys as hw
from fs_sys import line3, clip_line, pen, dot3, CX, CY
from fs_sys import FOCAL, GRAV, RWY_HL, RWY_HW, TURB
AIR_VERSION = '8.0'
sin = math.sin
cos = math.cos
rgb = hw.rgb
LG = rgb(205, 212, 226)
A0 = -0.04
def build(cent, sym, edges, gear, flames=(), prop=None):
 names = {}
 V = []
 for k in cent:
  names[k] = len(V)
  V.append(cent[k])
 for k in sym:
  p = sym[k]
  names[k + 'L'] = len(V)
  V.append((-p[0], p[1], p[2]))
  names[k + 'R'] = len(V)
  V.append(p)
 def pairs(a, b):
  sa = a[-1] == '*'
  sb = b[-1] == '*'
  if sa and sb:
   return ((names[a[:-1] + 'L'], names[b[:-1] + 'L']), (names[a[:-1] + 'R'], names[b[:-1] + 'R']))
  if sa:
   return ((names[a[:-1] + 'L'], names[b]), (names[a[:-1] + 'R'], names[b]))
  if sb:
   return ((names[a], names[b[:-1] + 'L']), (names[a], names[b[:-1] + 'R']))
  return ((names[a], names[b]),)
 E = []
 for e in edges:
  ol = e[3] if len(e) > 3 else 0
  for pa, pb in pairs(e[0], e[1]):
   E.append((pa, pb, e[2], ol))
 GR = []
 ride = 0.0
 for a, b in gear:
  for pa, pb in pairs(a, b):
   GR.append((pa, pb))
   if -V[pb][1] > ride:
    ride = -V[pb][1]
 FL = []
 for n in flames:
  if n[-1] == '*':
   FL.append(names[n[:-1] + 'L'])
   FL.append(names[n[:-1] + 'R'])
  else:
   FL.append(names[n])
 pr = None
 if prop:
  pr = (names[prop[0]], prop[1])
 return (V, E, GR, FL, pr, ride)
class Spec:
 pass
def make(name, desc, kind, vs, vc, vmax, climb_deg, nzmax, amax, tau_a, tau_r, rmax, steer, brake, sink, size, pal, rate, model, rough, boom, ld):
 s = Spec()
 s.name = name
 s.desc = desc
 s.jet = kind == 'jet'
 s.vs = float(vs)
 s.vc = float(vc)
 s.nzmax = nzmax
 s.amax = amax
 s.tau_a = tau_a * 0.75
 s.tau_r = tau_r
 s.rmax = rmax
 s.steer = steer
 s.brake = brake
 s.sink_lim = sink
 s.size = size
 s.pal = pal
 s.rate = rate
 s.rough = rough
 s.boom = boom
 s.vr = vs * 1.15
 s.vland = vs * 1.65 + 8
 s.vthr = vmax * (2.4 if s.jet else 1.35)
 vmd = vs * 1.3
 s.k0 = GRAV / (2.0 * ld * vmd * vmd)
 s.k1 = s.k0 * vmd ** 4
 vcl = vs * 1.45
 f2 = max(0.03, 1.0 - vcl / s.vthr)
 gs = GRAV * math.sin(climb_deg * 0.017453)
 s.tmax = (s.k0 * vcl * vcl + s.k1 / (vcl * vcl) + gs) / f2
 v = vcl
 while v < s.vthr * 0.98:
  if s.tmax * (1.0 - v / s.vthr) < s.k0 * v * v + s.k1 / (v * v):
   break
  v += 0.5
 s.vmax = v
 s.vne = v * 1.3
 s.V, s.E, s.GR, s.FL, s.prop, s.ride = model
 s.eye = 1.8 * size + 0.4
 ni = ti = li = ri = fi = 0
 for i in range(len(s.V)):
  x, y, z = s.V[i]
  if z > s.V[ni][2]:
   ni = i
  if z < s.V[ti][2]:
   ti = i
  if x < s.V[li][0]:
   li = i
  if x > s.V[ri][0]:
   ri = i
  if y > s.V[fi][1]:
   fi = i
 s.sh = (ni, li, ti, ri)
 s.lights = (li, ri, fi)
 return s
TRAINER = build({'nose': (0, 0.0, 4.6), 'cowl': (0, 0.9, 3.5), 'wind': (0, 1.5, 1.7), 'roof': (0, 1.7, -0.9), 'back': (0, 1.1, -3.5), 'tailT': (0, 0.9, -6.4), 'tailB': (0, 0.1, -6.4), 'belly': (0, -0.8, 1.2), 'belly2': (0, -0.5, -2.8), 'finTop': (0, 3.2, -6.5), 'finRoot': (0, 1.0, -4.4), 'ngT': (0, -0.6, 3.0), 'ngW': (0, -1.6, 3.2)}, {'fusA': (0.9, 0.4, 1.9), 'fusB': (0.55, 0.5, -3.0), 'wR': (0.9, 1.6, 1.1), 'wRT': (0.9, 1.6, -1.0), 'wT': (5.6, 1.6, 0.6), 'wTT': (5.6, 1.6, -1.0), 'sB': (0.9, -0.1, 0.5), 'sT': (3.2, 1.6, 0.1), 'tR': (0.3, 0.8, -4.6), 'tT': (2.6, 0.8, -5.9), 'tTT': (2.6, 0.8, -6.6), 'tRT': (0.3, 0.8, -6.4), 'gT': (0.8, -0.5, 0.8), 'gW': (1.5, -1.6, 0.9)}, [('nose', 'cowl', 0, 1), ('cowl', 'wind', 3, 1), ('wind', 'roof', 3, 1), ('roof', 'back', 0, 1), ('back', 'tailT', 0, 1), ('tailB', 'belly2', 0, 1), ('belly2', 'belly', 0, 1), ('belly', 'nose', 0, 1), ('wind', 'fusA*', 3), ('fusA*', 'belly', 0), ('fusA*', 'fusB*', 0), ('wR*', 'wT*', 1, 1), ('wT*', 'wTT*', 2, 1), ('wTT*', 'wRT*', 1, 1), ('sB*', 'sT*', 0), ('tR*', 'tT*', 1), ('tTT*', 'tRT*', 1), ('finRoot', 'finTop', 2, 1), ('finTop', 'tailT', 2, 1)], [('gT*', 'gW*'), ('ngT', 'ngW')], (), ('nose', 1.8))
BIPLANE = build({'nose': (0, 0.1, 3.6), 'cowl': (0, 0.9, 2.8), 'cock': (0, 1.3, 0.4), 'back': (0, 1.0, -2.4), 'tailT': (0, 0.6, -4.6), 'tailB': (0, 0.1, -4.6), 'belly': (0, -0.8, 1.0), 'belly2': (0, -0.4, -2.6), 'finTop': (0, 2.4, -4.8), 'finRoot': (0, 1.0, -2.8), 'skT': (0, 0.1, -4.2), 'skW': (0, -0.8, -4.5)}, {'fusA': (0.6, 0.4, 1.2), 'fusB': (0.4, 0.5, -2.6), 'uR': (0.5, 2.2, 1.0), 'uRT': (0.5, 2.2, -0.6), 'uT': (4.4, 2.2, 0.8), 'uTT': (4.4, 2.2, -0.7), 'lR': (0.6, -0.1, 1.0), 'lRT': (0.6, -0.1, -0.6), 'lT': (4.0, -0.1, 0.7), 'lTT': (4.0, -0.1, -0.6), 'stT': (4.0, 2.2, 0.1), 'stB': (3.8, -0.1, 0.1), 'cabT': (0.4, 2.2, 0.2), 'cabB': (0.4, 0.9, 0.2), 'tR': (0.3, 0.5, -3.8), 'tT': (2.2, 0.5, -4.4), 'tTT': (2.2, 0.5, -5.0), 'tRT': (0.3, 0.5, -4.8), 'gT': (0.7, -0.6, 1.2), 'gW': (1.0, -1.6, 1.5)}, [('nose', 'cowl', 0, 1), ('cowl', 'cock', 3, 1), ('cock', 'back', 0, 1), ('back', 'tailT', 0, 1), ('tailB', 'belly2', 0, 1), ('belly2', 'belly', 0, 1), ('belly', 'nose', 0, 1), ('fusA*', 'belly', 0), ('fusA*', 'fusB*', 0), ('uR*', 'uT*', 1, 1), ('uTT*', 'uRT*', 1, 1), ('lR*', 'lT*', 1, 1), ('lTT*', 'lRT*', 1, 1), ('stT*', 'stB*', 2), ('tR*', 'tT*', 1), ('tTT*', 'tRT*', 1), ('finRoot', 'finTop', 2, 1), ('finTop', 'tailT', 2, 1)], [('gT*', 'gW*'), ('skT', 'skW')], (), ('nose', 1.7))
JET = build({'nose': (0, 0.0, 6.6), 'nose2': (0, 0.5, 5.2), 'wind': (0, 1.1, 3.8), 'roof': (0, 1.3, 0.5), 'back': (0, 1.2, -3.5), 'tailT': (0, 0.8, -6.6), 'tailB': (0, 0.0, -6.6), 'belly': (0, -0.9, 2.6), 'belly2': (0, -0.8, -3.6), 'finRoot': (0, 1.2, -4.6), 'finTop': (0, 3.9, -7.4), 'ngT': (0, -0.7, 3.4), 'ngW': (0, -1.8, 3.5)}, {'fusA': (1.0, 0.2, 3.0), 'fusB': (0.7, 0.4, -3.5), 'wR': (1.0, -0.4, 1.6), 'wRT': (1.0, -0.4, -1.4), 'wT': (5.6, 0.1, -2.4), 'wTT': (5.6, 0.1, -3.6), 'eF': (1.7, 0.9, -3.2), 'eB': (1.7, 0.9, -6.3), 'sR': (0.2, 3.9, -6.9), 'sT': (2.5, 3.9, -7.6), 'sTT': (2.5, 3.9, -8.1), 'sRT': (0.2, 3.9, -8.0), 'gT': (0.8, -0.7, 0.8), 'gW': (1.1, -1.8, 0.6)}, [('nose', 'nose2', 0, 1), ('nose2', 'wind', 3, 1), ('wind', 'roof', 3, 1), ('roof', 'back', 0, 1), ('back', 'tailT', 0, 1), ('tailB', 'belly2', 0, 1), ('belly2', 'belly', 0, 1), ('belly', 'nose', 0, 1), ('wind', 'fusA*', 3), ('fusA*', 'belly', 0), ('fusA*', 'fusB*', 0), ('wR*', 'wT*', 1, 1), ('wT*', 'wTT*', 2, 1), ('wTT*', 'wRT*', 1, 1), ('fusB*', 'eF*', 0), ('eF*', 'eB*', 2, 1), ('finRoot', 'finTop', 2, 1), ('finTop', 'tailT', 2, 1), ('sR*', 'sT*', 1), ('sTT*', 'sRT*', 1)], [('gT*', 'gW*'), ('ngT', 'ngW')], ('eB*',))
AIRLINER = build({'nose': (0, 0.0, 10.5), 'nose2': (0, 1.0, 8.8), 'wind': (0, 1.9, 7.2), 'roof': (0, 2.5, 3.0), 'back': (0, 2.3, -6.5), 'tailT': (0, 1.8, -12.0), 'tailB': (0, 0.2, -12.0), 'belly': (0, -1.9, 5.5), 'belly2': (0, -1.4, -8.0), 'finRoot': (0, 2.3, -8.0), 'finTop': (0, 8.8, -12.6), 'ngT': (0, -1.5, 7.0), 'ngW': (0, -3.0, 7.3)}, {'fusA': (2.0, 0.4, 6.5), 'fusB': (1.5, 0.5, -7.0), 'wR': (1.9, -0.9, 2.6), 'wRT': (1.9, -0.9, -2.2), 'wT': (12.0, 0.9, -5.0), 'wTT': (12.0, 0.9, -6.6), 'eF': (4.6, -2.2, -0.4), 'eB': (4.6, -2.2, -3.6), 'pyl': (4.6, -0.5, -1.5), 'tR': (1.0, 1.6, -9.6), 'tT': (6.0, 2.3, -12.4), 'tTT': (6.0, 2.3, -13.4), 'tRT': (1.0, 1.6, -12.0), 'gT': (2.2, -1.5, -0.5), 'gW': (2.4, -3.0, -0.3)}, [('nose', 'nose2', 0, 1), ('nose2', 'wind', 3, 1), ('wind', 'roof', 3, 1), ('roof', 'back', 0, 1), ('back', 'tailT', 0, 1), ('tailB', 'belly2', 0, 1), ('belly2', 'belly', 0, 1), ('belly', 'nose', 0, 1), ('wind', 'fusA*', 3), ('fusA*', 'belly', 0), ('fusA*', 'fusB*', 0), ('wR*', 'wT*', 1, 1), ('wT*', 'wTT*', 2, 1), ('wTT*', 'wRT*', 1, 1), ('pyl*', 'eF*', 0), ('eF*', 'eB*', 2, 1), ('tR*', 'tT*', 1), ('tTT*', 'tRT*', 1), ('finRoot', 'finTop', 2, 1), ('finTop', 'tailT', 2, 1)], [('gT*', 'gW*'), ('ngT', 'ngW')], ('eB*',))
FIGHTER = build({'nose': (0, 0.1, 6.2), 'nose2': (0, 0.4, 4.2), 'canF': (0, 1.0, 2.6), 'canB': (0, 1.5, 0.4), 'back': (0, 1.0, -2.6), 'tailT': (0, 0.5, -5.2), 'tailB': (0, -0.2, -5.2), 'belly': (0, -0.8, 1.4), 'belly2': (0, -0.6, -3.8), 'ngT': (0, -0.7, 3.4), 'ngW': (0, -1.5, 3.5)}, {'fusA': (0.8, 0.2, 2.4), 'fusB': (0.8, 0.3, -2.5), 'wR': (0.8, 0.0, 2.2), 'wT': (4.6, -0.1, -2.8), 'wTT': (4.6, -0.1, -3.5), 'wRT': (0.8, 0.0, -3.6), 'sR': (0.8, 0.0, -3.8), 'sT': (3.0, -0.2, -5.6), 'sTT': (3.0, -0.2, -6.0), 'sRT': (0.8, 0.0, -5.2), 'fR': (1.0, 0.9, -3.2), 'fT': (1.5, 3.0, -5.0), 'fTT': (1.0, 0.9, -5.0), 'iA': (0.9, -0.3, 2.4), 'iB': (0.9, -0.6, 1.0), 'gT': (0.7, -0.5, -0.5), 'gW': (0.9, -1.5, -0.4)}, [('nose', 'nose2', 0, 1), ('nose2', 'canF', 3, 1), ('canF', 'canB', 3, 1), ('canB', 'back', 0, 1), ('back', 'tailT', 0, 1), ('tailB', 'belly2', 0, 1), ('belly2', 'belly', 0, 1), ('belly', 'nose', 0, 1), ('canF', 'fusA*', 3), ('fusA*', 'belly', 0), ('fusA*', 'fusB*', 0), ('wR*', 'wT*', 1, 1), ('wT*', 'wTT*', 2, 1), ('wTT*', 'wRT*', 1, 1), ('sR*', 'sT*', 1), ('sTT*', 'sRT*', 1), ('fR*', 'fT*', 2, 1), ('fT*', 'fTT*', 2, 1), ('fTT*', 'fR*', 2)], [('gT*', 'gW*'), ('ngT', 'ngW')], ('tailB',))
PLANES = (make('TRAINER', 'Friendly 2-seater', 'prop', 32, 62, 80, 16, 4.4, 0.3, 0.18, 0.35, 1.1, 0.7, 4.0, 11, 1.0, (hw.WHITE, LG, hw.RED, hw.CYAN), (2, 3, 5), TRAINER, 90, (15, ((0.0, 1.0),), 1.0, 1.0, 3.5), 10), make('BIPLANE', 'Slow stunt flyer', 'prop', 26, 50, 62, 18, 6.0, 0.32, 0.12, 0.2, 1.2, 0.8, 3.5, 10, 0.9, (hw.RED, hw.YELLOW, hw.WHITE, hw.CYAN), (1, 5, 4), BIPLANE, 80, (11, ((0.0, 0.8),), 0.7, 1.5, 3.0), 7), make('JET', 'Fast business jet', 'jet', 50, 120, 150, 26, 5.0, 0.26, 0.22, 0.4, 1.05, 0.6, 6.0, 9, 1.1, (hw.WHITE, LG, rgb(70, 130, 255), hw.CYAN), (4, 3, 3), JET, 62, (24, ((0.0, 1.0), (0.7, 0.7)), 1.3, 1.0, 4.2), 12), make('AIRLINER', 'Heavy. Plan ahead!', 'jet', 54, 105, 125, 24, 3.0, 0.24, 0.5, 0.8, 0.75, 0.5, 5.5, 7, 1.9, (hw.WHITE, LG, rgb(70, 110, 220), hw.CYAN), (3, 1, 2), AIRLINER, 58, (42, ((0.0, 1.0), (0.6, 0.8), (1.4, 0.7)), 2.2, 0.7, 5.5), 14), make('FIGHTER', 'Fast and twitchy', 'jet', 58, 130, 160, 34, 9.0, 0.33, 0.1, 0.12, 1.3, 0.7, 7.0, 10, 1.15, (rgb(175, 185, 200), rgb(130, 142, 165), hw.ORANGE, hw.CYAN), (5, 5, 1), FIGHTER, 62, (26, ((0.0, 1.1), (0.35, 0.6), (1.0, 0.5)), 1.4, 1.5, 4.0), 8))
def _clamp(x, lo, hi):
 return lo if x < lo else hi if x > hi else x
class FM:
 def __init__(self, sp, runway, gf):
  self.sp = sp
  self.gf = gf
  self.h = 0.0
  self.gam = 0.0
  self.r = 0.0
  self.pc = 0.0
  self.rc = 0.0
  self.stall = False
  self.over = False
  self.nz = 1.0
  self.shake = 0.0
  self.sink = 0.0
  self.gg = 0.0
  self.flaps = False
  self.gear = True
  self.air_t = 0.0
  self.wd = 1.0
  self.event = None
  self.brakes = False
  self.agl = 0.0
  self.bounces = 0
  self.sa = 0.0
  self.rwy = True
  self.x = 0.0
  if runway:
   self.z = -RWY_HL + 40.0
   self.y = self._gl(0.0, self.z)
   self.v = 0.0
   self.thr = 0.0
   self.on_ground = True
   self.al = 0.0
  else:
   self.z = -650.0
   self.y = self._gl(0.0, self.z) + 80.0
   self.v = sp.vc
   self.thr = 0.55
   self.on_ground = False
   self.al = self.trim(sp.vc, 0.0, 0.0)
  self.p = self.gam + self.al
  self.gl = self._gl(self.x, self.z)
 def _gl(self, x, z):
  g = self.gf(x, z)
  return g if g > 0.0 else 0.0
 def trim(self, v, gam, r, vse=None):
  sp = self.sp
  if vse is None:
   vse = sp.vs
  cr = cos(r)
  fl = 1.0 / (0.75 * sp.nzmax)
  if fl < 0.22:
   fl = 0.22
  if cr < fl:
   cr = fl
  a = A0 + (sp.amax - A0) * (vse / v) ** 2 * cos(gam) / cr
  if a > sp.amax * 0.92:
   a = sp.amax * 0.92
  m = 1.65 - v / vse
  if m > 0:
   a -= sp.amax * 0.9 * m
  return a
 def step(self, dt, pin, rin, dthr, brake, tg):
  t = self.thr + dthr * 0.5 * dt
  self.thr = 0.0 if t < 0 else 1.0 if t > 1 else t
  self.brakes = brake
  self.event = None
  n = 1 + int(dt / 0.034)
  d = dt / n
  for q in range(n):
   last = q == n - 1
   if self.on_ground:
    self._ground(d, pin, rin, brake, last)
   else:
    self._air(d, pin, rin, tg, last)
   if self.event and self.event[0] in ('crash', 'liftoff'):
    break
  self.p = self.gam + self.gg + self.al
  return self.event
 def thrust(self, v):
  sp = self.sp
  f = 1.0 - v / sp.vthr
  if f < 0.03:
   f = 0.03
  return sp.tmax * self.thr * f
 def _ease(self, pin, rin, d):
  if pin != 0 and self.pc * pin <= 0.0:
   self.pc = pin * 0.5
  k = d * 10.0
  self.pc += (pin - self.pc) * (k if k < 1 else 1.0)
  k = d * 6.0
  self.rc += (rin - self.rc) * (k if k < 1 else 1.0)
 def _air(self, d, pin, rin, tg, last):
  sp = self.sp
  v = self.v if self.v > 6.0 else 6.0
  self._ease(pin, rin, d)
  self.air_t += d
  self.flaps = v < sp.vs * 1.65
  agl = self.y - self.gl
  self.agl = agl
  self.gear = agl < 35.0
  vse = sp.vs * (0.87 if self.flaps else 1.0)
  vr2 = (vse / v) ** 2
  gam = self.gam
  r = self.r
  a_tr = self.trim(v, gam, r, vse)
  a_g = A0 + (sp.amax - A0) * sp.nzmax * vr2
  a_hi = sp.amax * 0.97
  if a_g < a_hi:
   a_hi = a_g
  if a_hi < a_tr + 0.01:
   a_hi = a_tr + 0.01
  pc = self.pc
  if pc > 0:
   tgt = a_tr + pc ** 0.75 * (a_hi - a_tr)
  else:
   tgt = a_tr + pc * (a_tr + 0.1)
  k = d / sp.tau_a
  self.al += (tgt - self.al) * (k if k < 1 else 1.0)
  al = self.al
  if al <= sp.amax:
   cl = (al - A0) / (sp.amax - A0)
  else:
   cl = 1.0 - (al - sp.amax) * 5.0
   if cl < 0.35:
    cl = 0.35
  nz = (v / vse) ** 2 * cl
  span = 22.0 * (0.5 + 0.5 * sp.size)
  if 0.0 <= agl < span:
   q = 1.0 - agl / span
   nz *= 1.0 + 0.15 * q * q
  tb = 0.0
  if TURB > 0:
   amp = TURB * (1.0 if agl < 160 else 0.55) * (1.5 - sp.size * 0.35)
   g1 = sin(tg * 1.7) + sin(tg * 2.9 + 1.3) + sin(tg * 5.3 + 0.4) * 0.5
   g2 = sin(tg * 1.3 + 2.0) + sin(tg * 3.7) * 0.7
   self.gg += (GRAV * 0.3 * amp * g1 / v - self.gg * 0.35) * d
   tb = 0.035 * amp * g2
  self.stall = al > sp.amax
  if self.stall:
   self.wd = 1.0 if sin(tg * 0.37) > 0 else -1.0
  rt = self.rc * sp.rmax + tb
  if self.stall:
   rt += self.wd * 0.55
  k = d / sp.tau_r
  r += (rt - r) * (k if k < 1 else 1.0)
  self.r = r
  if nz > sp.nzmax:
   nz = sp.nzmax
  elif nz < -2.0:
   nz = -2.0
  self.nz = nz
  cg = cos(gam)
  gdot = GRAV * (nz * cos(r) - cg) / v
  hdot = GRAV * nz * sin(r) / (v * (cg if cg > 0.3 else 0.3))
  gam += gdot * d
  gam = _clamp(gam, -1.25, 1.25)
  self.gam = gam
  self.h += hdot * d
  drag = sp.k0 * v * v + sp.k1 * nz * nz / (v * v)
  if self.flaps:
   drag += sp.k0 * v * v * 0.35
  if self.gear:
   drag += sp.k0 * v * v * 0.15
  if self.thr < 0.1:
   drag += sp.k0 * v * v * 1.5
  vdot = self.thrust(v) - drag - GRAV * sin(gam)
  if v > sp.vne:
   vdot -= (v - sp.vne) * 1.5
   self.over = True
  else:
   self.over = v > sp.vne * 0.93
  self.v += vdot * d
  if self.v < 4.0:
   self.v = 4.0
  v = self.v
  gt = gam + self.gg
  cgm = cos(gt)
  self.x += sin(self.h) * cgm * v * d
  self.z += cos(self.h) * cgm * v * d
  self.y += sin(gt) * v * d
  if self.y > 1800.0:
   self.y = 1800.0
  self.sink = -sin(gt) * v
  sh = 0.0
  if self.stall:
   sh = 0.8
  elif al > sp.amax * 0.85:
   sh = 0.35
  sh += abs(tb) * 6.0
  self.shake = sh
  if not last:
   return
  g = self.gf(self.x, self.z)
  gl = g if g > 0.0 else 0.0
  self.gl = gl
  if self.y > gl:
   return
  if g <= 0.0:
   self.y = 0.0
   self.event = ('crash', 'WATER', 'water')
   return
  e = 7.0
  dgx = (self._gl(self.x + e, self.z) - self._gl(self.x - e, self.z)) / (2 * e)
  dgz = (self._gl(self.x, self.z + e) - self._gl(self.x, self.z - e)) / (2 * e)
  sl = (dgx * dgx + dgz * dgz) ** 0.5
  sa = dgx * sin(self.h) + dgz * cos(self.h)
  sk = -v * sin(gt) + v * cgm * sa
  prel = gt + al - sa
  rwy = abs(self.x) < RWY_HW + 2 and abs(self.z) < RWY_HL + 10
  self.y = gl
  if sl > 0.32:
   self.event = ('crash', 'STEEP TERRAIN', 'ground')
  elif sk > sp.sink_lim:
   self.event = ('crash', 'HARD LANDING', 'ground')
  elif abs(r) > 0.3:
   self.event = ('crash', 'WING STRIKE', 'ground')
  elif prel < -0.12:
   self.event = ('crash', 'NOSE FIRST', 'ground')
  elif prel > 0.42:
   self.event = ('crash', 'TAIL STRIKE', 'ground')
  elif v > sp.vland:
   self.event = ('crash', 'TOO FAST', 'ground')
  elif not rwy and v > sp.rough:
   self.event = ('crash', 'GEAR COLLAPSE', 'ground')
  elif sk > sp.sink_lim * 0.45 and self.bounces < 2:
   self.bounces += 1
   self.gam = 0.35 * sk / v
   self.gg = 0.0
   self.al *= 0.5
   self.y = gl + 0.05
   self.event = ('bounce', sk)
  else:
   self.on_ground = True
   self.sa = _clamp(sa, -0.35, 0.35)
   self.event = ('land', sk if sk > 0 else 0.0, rwy)
   self.gam = 0.0
   self.gg = 0.0
   self.r = 0.0
   self.bounces = 0
   self.thr = self.thr if self.thr < 0.3 else 0.3
   self.flaps = False
 def _ground(self, d, pin, rin, brake, last):
  sp = self.sp
  v = self.v
  self._ease(pin, rin, d)
  self.flaps = False
  self.gear = True
  self.stall = False
  self.agl = 0.0
  rwy = abs(self.x) < RWY_HW + 3 and abs(self.z) < RWY_HL + 30
  self.rwy = rwy
  a = self.thrust(v) - sp.k0 * v * v - (0.3 if rwy else 1.6) - GRAV * self.sa
  if brake:
   a -= sp.brake
  v += a * d
  if v < 0.0:
   v = 0.0
  self.v = v
  self.shake = (0.12 if rwy else 0.45) * (v / sp.vr if v < sp.vr else 1.0)
  st = v / 14.0
  if st > 1.0:
   st = 1.0
  if v > 40:
   st *= 40.0 / v
  self.h += self.rc * sp.steer * d * st
  pc = self.pc
  tgt = 0.0
  if v > 0.85 * sp.vr and pc > 0:
   tgt = pc * sp.amax * 0.55
  k = d / sp.tau_a
  self.al += (tgt - self.al) * (k if k < 1 else 1.0)
  al = self.al
  cl = (al - A0) / (sp.amax - A0)
  self.r = 0.0
  step = v * d
  self.x += sin(self.h) * step
  self.z += cos(self.h) * step
  self.sink = 0.0
  if not last:
   return
  g = self.gf(self.x, self.z)
  if g <= 0.0 and v > 0.5:
   self.y = 0.0
   self.event = ('crash', 'WATER', 'water')
   return
  gl = g if g > 0.0 else 0.0
  if step > 0.05:
   s = (gl - self.y) / step
   self.sa = _clamp(s, -0.35, 0.35)
   if s > 0.35 and v > 12.0:
    self.y = gl
    self.event = ('crash', 'TERRAIN', 'ground')
    return
  self.y = gl
  self.gl = gl
  if not rwy and v > sp.rough:
   self.event = ('crash', 'GEAR COLLAPSE', 'ground')
   return
  if (v / sp.vs) ** 2 * cl >= 1.0 and al > 0.03:
   self.on_ground = False
   self.gam = 0.02
   self.y = gl + 0.05
   self.air_t = 0.0
   self.bounces = 0
   self.event = ('liftoff', 0.0)
_dl = hw.line
_rect = hw.rect
SHADOW = hw.rgb(4, 12, 6)
PROP = hw.rgb(210, 218, 232)
GEARC = hw.rgb(95, 100, 115)
def _seg(c, x0, y0, x1, y1):
 if 0 <= x0 < 127.5 and 0 <= x1 < 127.5 and (0 <= y0 < 127.5) and (0 <= y1 < 127.5):
  _dl(c, x0, y0, x1, y1, 1.0)
  return
 k = clip_line(x0, y0, x1, y1)
 if k:
  _dl(c, k[0], k[1], k[2], k[3], 1.0)
def draw_plane(tf, sp, px, py, pz, h, p, r, thr, fc, gear, gl=0.0):
 ch, sh = (cos(h), sin(h))
 cp, spp = (cos(p), sin(p))
 cr, sr = (cos(r), sin(r))
 cy = py + sp.ride
 r00 = cr * ch + sr * spp * sh
 r01 = sr * ch - cr * spp * sh
 r02 = cp * sh
 r10 = -sr * cp
 r11 = cr * cp
 r12 = spp
 r20 = -cr * sh + sr * spp * ch
 r21 = -sr * sh - cr * spp * ch
 r22 = cp * ch
 cpx, cpy, cpz, m00, m01, m02, m10, m11, m12, m20, m21, m22 = hw.view
 a00 = m00 * r00 + m01 * r10 + m02 * r20
 a01 = m00 * r01 + m01 * r11 + m02 * r21
 a02 = m00 * r02 + m01 * r12 + m02 * r22
 a10 = m10 * r00 + m11 * r10 + m12 * r20
 a11 = m10 * r01 + m11 * r11 + m12 * r21
 a12 = m10 * r02 + m11 * r12 + m12 * r22
 a20 = m20 * r00 + m21 * r10 + m22 * r20
 a21 = m20 * r01 + m21 * r11 + m22 * r21
 a22 = m20 * r02 + m21 * r12 + m22 * r22
 ex = px - cpx
 ey = cy - cpy
 ez = pz - cpz
 b0 = m00 * ex + m01 * ey + m02 * ez
 b1 = m10 * ex + m11 * ey + m12 * ez
 b2 = m20 * ex + m21 * ey + m22 * ez
 V = sp.V
 P = []
 for lx, ly, lz in V:
  z = a20 * lx + a21 * ly + a22 * lz + b2
  if z < 0.5:
   z = 0.5
  k = FOCAL / z
  P.append((CX + (a00 * lx + a01 * ly + a02 * lz + b0) * k, CY - (a10 * lx + a11 * ly + a12 * lz + b1) * k))
 if 1.5 < py - gl < 70:
  pen(SHADOW)
  gy = gl + 0.3
  sq = []
  for i in sp.sh:
   lx, ly, lz = V[i]
   sq.append(tf(px + r00 * lx + r01 * ly + r02 * lz, gy, pz + r20 * lx + r21 * ly + r22 * lz))
  for i in range(4):
   line3(sq[i], sq[i + 1 & 3])
 pal = sp.pal
 E = sp.E
 dl = hw.line
 for a_, b_, ci, ol in E:
  x0, y0 = P[a_]
  x1, y1 = P[b_]
  if 0 <= x0 < 127.5 and 0 <= x1 < 127.5 and (0 <= y0 < 127.5) and (0 <= y1 < 127.5):
   dl(pal[ci], x0, y0, x1, y1, 1.0)
  else:
   _seg(pal[ci], x0, y0, x1, y1)
 if gear:
  for a_, b_ in sp.GR:
   _seg(GEARC, P[a_][0], P[a_][1], P[b_][0], P[b_][1])
   x, y = P[b_]
   if 1 < x < 126 and 1 < y < 126:
    _rect(hw.BLACK, int(x) - 1, int(y) - 1, 3, 3, False, 1.0)
 if sp.prop is not None and thr > 0.03:
  hi, rad = sp.prop
  hx, hy, hz = V[hi]
  cz_ = a20 * hx + a21 * hy + a22 * hz + b2
  if cz_ > 1.0:
   kk = FOCAL / cz_
   sx, sy = P[hi]
   hw.fcircle(PROP, sx, sy, rad * kk, 0.22 + 0.2 * thr)
 if thr > 0.12 and sp.FL:
  ln = (0.8 + thr * (3.0 if fc & 1 else 3.8)) * sp.size
  for i in sp.FL:
   lx, ly, lz = V[i]
   lz -= ln
   z = a20 * lx + a21 * ly + a22 * lz + b2
   if z < 0.5:
    z = 0.5
   k = FOCAL / z
   exx = CX + (a00 * lx + a01 * ly + a02 * lz + b0) * k
   eyy = CY - (a10 * lx + a11 * ly + a12 * lz + b1) * k
   _seg(hw.ORANGE, P[i][0], P[i][1], exx, eyy)
   if thr > 0.6:
    _seg(hw.YELLOW, P[i][0], P[i][1], (P[i][0] + exx) * 0.5, (P[i][1] + eyy) * 0.5)
 li, ri, fi = sp.lights
 for i, colr in ((li, hw.RED), (ri, hw.GREEN)):
  x, y = P[i]
  if 1 < x < 126 and 1 < y < 126:
   _rect(colr, int(x) - 1, int(y) - 1, 2, 2, False, 1.0)
CHAR = hw.rgb(46, 42, 50)
FIRE_O = hw.rgb(255, 70, 20)
FIRE_M = hw.rgb(255, 150, 30)
FIRE_C = hw.rgb(255, 235, 120)
SPLASH_W = hw.rgb(235, 245, 255)
SPLASH_B = hw.rgb(90, 160, 235)
_exp = math.exp
class Boom:
 def __init__(self, sp, f, kind, gf):
  self.sp = sp
  self.gf = gf
  self.water = kind == 'water'
  self.t = 0.0
  self.fc = 0
  R, blasts, smoke, spread, burn = sp.boom
  self.R = R
  self.blasts = blasts
  self.smoke = smoke
  self.burn = burn
  self.dur = burn + 1.6
  rnd = random.random
  ch, sh = (cos(f.h), sin(f.h))
  gam = f.gam + f.gg
  cp, spp = (cos(f.p), sin(f.p))
  cr, sr = (cos(f.r), sin(f.r))
  cy = f.y + sp.ride
  def xf(lx, ly, lz):
   x1 = lx * cr + ly * sr
   y2 = -lx * sr + ly * cr
   dy = y2 * cp + lz * spp
   z1 = -y2 * spp + lz * cp
   return (f.x + x1 * ch + z1 * sh, cy + dy, f.z - x1 * sh + z1 * ch)
  pts = [xf(q[0], q[1], q[2]) for q in sp.V]
  self.cx = f.x
  self.cz = f.z
  g = gf(f.x, f.z)
  self.gy = g if g > 0.0 else 0.0
  self.cy = (f.y if f.y > self.gy else self.gy) + sp.ride * 0.7
  vx = sh * cos(gam) * f.v * 0.45
  vy = sin(gam) * f.v * 0.3
  vz = ch * cos(gam) * f.v * 0.45
  self.ang = rnd() * 6.28
  n = len(sp.E)
  self.n = n
  self.PX = [0.0] * n
  self.PY = [0.0] * n
  self.PZ = [0.0] * n
  self.HX = [0.0] * n
  self.HY = [0.0] * n
  self.HZ = [0.0] * n
  self.VX = [0.0] * n
  self.VY = [0.0] * n
  self.VZ = [0.0] * n
  self.WY = [0.0] * n
  self.GH = [self.gy] * n
  self.CI = [0] * n
  self.CT = [0.0] * n
  self.alive = [True] * n
  for i in range(n):
   a_, b_, ci, ol = sp.E[i]
   pa = pts[a_]
   pb = pts[b_]
   mx = (pa[0] + pb[0]) * 0.5
   my = (pa[1] + pb[1]) * 0.5
   mz = (pa[2] + pb[2]) * 0.5
   self.PX[i] = mx
   self.PY[i] = my
   self.PZ[i] = mz
   self.HX[i] = (pb[0] - pa[0]) * 0.5
   self.HY[i] = (pb[1] - pa[1]) * 0.5
   self.HZ[i] = (pb[2] - pa[2]) * 0.5
   dx = mx - f.x
   dz = mz - f.z
   dd = (dx * dx + dz * dz) ** 0.5 + 0.5
   s = (5.0 + 17.0 * rnd()) * spread
   self.VX[i] = vx + dx / dd * s
   self.VZ[i] = vz + dz / dd * s
   self.VY[i] = vy + (7.0 + 15.0 * rnd()) * spread
   self.WY[i] = (rnd() - 0.5) * 9.0
   self.CI[i] = ci
   self.CT[i] = 0.7 + rnd() * 1.8
  ns = 22
  self.SPX = [self.cx] * ns
  self.SPY = [self.cy] * ns
  self.SPZ = [self.cz] * ns
  self.SVX = [0.0] * ns
  self.SVY = [0.0] * ns
  self.SVZ = [0.0] * ns
  for i in range(ns):
   a2 = rnd() * 6.28
   s = 10.0 + 28.0 * rnd()
   self.SVX[i] = cos(a2) * s * (0.6 + 0.4 * rnd()) + vx * 0.4
   self.SVZ[i] = sin(a2) * s * (0.6 + 0.4 * rnd()) + vz * 0.4
   self.SVY[i] = 10.0 + 34.0 * rnd()
 def update(self, dt):
  self.t += dt
  self.fc += 1
  t = self.t
  gf = self.gf
  g9 = GRAV * 0.85 * dt
  for i in range(self.n):
   if not self.alive[i]:
    continue
   if self.PY[i] < self.GH[i] + 0.5 and self.VY[i] <= 0.0:
    if self.GH[i] <= 0.0:
     self.PY[i] -= 1.6 * dt
     if self.PY[i] < -5.0:
      self.alive[i] = False
    continue
   self.VY[i] -= g9
   self.PX[i] += self.VX[i] * dt
   self.PY[i] += self.VY[i] * dt
   self.PZ[i] += self.VZ[i] * dt
   a1 = self.WY[i] * dt
   c1 = cos(a1)
   s1 = sin(a1)
   hx = self.HX[i]
   hz = self.HZ[i]
   self.HX[i] = hx * c1 - hz * s1
   self.HZ[i] = hx * s1 + hz * c1
   if i + self.fc & 3 == 0:
    gg = gf(self.PX[i], self.PZ[i])
    self.GH[i] = gg if gg > 0.0 else 0.0
   if self.PY[i] < self.GH[i] + 0.3:
    self.PY[i] = self.GH[i] + 0.3
    if self.GH[i] <= 0.0:
     self.VY[i] = 0.0
     self.VX[i] *= 0.25
     self.VZ[i] *= 0.25
    else:
     self.VY[i] = -self.VY[i] * 0.28
     self.VX[i] *= 0.55
     self.VZ[i] *= 0.55
     self.WY[i] *= 0.5
  for i in range(len(self.SPX)):
   self.SVY[i] -= GRAV * dt
   self.SPX[i] += self.SVX[i] * dt
   self.SPY[i] += self.SVY[i] * dt
   self.SPZ[i] += self.SVZ[i] * dt
 def shake(self):
  s = 1.3 - self.t * 1.1
  return s if s > 0 else 0.0
 def flash(self):
  a = 0.85 - self.t * 6.0
  return a if a > 0 else 0.0
 def draw(self, tf, fc):
  t = self.t
  gy = self.gy
  cx = self.cx
  cz = self.cz
  if t < 0.9:
   rad = (30.0 + self.R * 3.0) * (t / 0.9)
   pen(SPLASH_B if self.water else FIRE_C if t < 0.4 else FIRE_M)
   q = None
   first = None
   for i in range(14):
    a_ = i * 0.4488
    p = tf(cx + cos(a_) * rad, gy + 0.4, cz + sin(a_) * rad)
    if q is not None:
     line3(q, p)
    else:
     first = p
    q = p
   line3(q, first)
  pal = self.sp.pal
  for i in range(self.n):
   if not self.alive[i]:
    continue
   if self.water or t > self.CT[i]:
    pen(CHAR if not self.water else SPLASH_W)
   else:
    pen(pal[self.CI[i]])
   px = self.PX[i]
   py = self.PY[i]
   pz = self.PZ[i]
   hx = self.HX[i]
   hy = self.HY[i]
   hz = self.HZ[i]
   line3(tf(px - hx, py - hy, pz - hz), tf(px + hx, py + hy, pz + hz))
   if not self.water and i % 3 == 0 and (t < 2.6):
    pen(FIRE_M if fc + i & 1 else FIRE_C)
    dot3(tf(px, py, pz))
  if t < 1.7:
   pen(SPLASH_W if self.water else FIRE_C if t < 0.9 else FIRE_M)
   for i in range(len(self.SPX)):
    if self.SPY[i] > gy:
     dot3(tf(self.SPX[i], self.SPY[i], self.SPZ[i]))
  if not self.water:
   nsm = 4 + int(3 * self.smoke)
   if nsm > 10:
    nsm = 10
   for j in range(nsm):
    ts = 0.35 + j * 0.3
    if t <= ts:
     continue
    age = t - ts
    if age > 6.0:
     continue
    by = gy + 2.0 + age * (10.0 + j % 3 * 3.0)
    p = tf(cx + (j % 5 - 2) * 2.5 + age * 3.0, by, cz + (j * 3 % 5 - 2) * 2.5)
    if p[2] < 4.0:
     continue
    k = FOCAL / p[2]
    rad = (5.0 + age * 4.5) * self.smoke ** 0.5 * k
    if rad > 50:
     rad = 50
    lum = 52 + int(age * 11)
    hw.fcircle(hw.rgb(lum, lum, lum + 4), CX + p[0] * k, CY - p[1] * k, rad, 0.5 * (1.0 - age / 6.0) + 0.05)
  for bi in range(len(self.blasts)):
   t0, sc = self.blasts[bi]
   tau = t - t0
   if tau < 0 or tau > 1.7:
    continue
   fade = 1.0 - tau / 1.7
   rr = self.R * sc * (1.0 - _exp(-3.4 * tau)) * (1.0 + 0.12 * tau)
   if self.water:
    rr *= 0.8
   ox = cos(self.ang + bi * 2.3) * self.R * 0.35 * (1 if bi else 0)
   oz = sin(self.ang + bi * 2.3) * self.R * 0.35 * (1 if bi else 0)
   by = self.cy + 6.0 * tau * sc
   p = tf(cx + ox, by, cz + oz)
   if p[2] < 2.0:
    continue
   k = FOCAL / p[2]
   sx = CX + p[0] * k
   sy = CY - p[1] * k
   rad = rr * k
   if rad > 64:
    rad = 64
   if rad < 1:
    continue
   if self.water:
    hw.fcircle(SPLASH_B, sx, sy, rad, 0.35 * fade + 0.1)
    hw.fcircle(SPLASH_W, sx, sy - rad * 0.1, rad * 0.7, 0.55 * fade + 0.1)
    continue
   hw.fcircle(FIRE_O, sx, sy, rad, 0.45 * fade + 0.1)
   for pj in range(3):
    a_ = pj * 2.1 + bi + self.ang
    hw.fcircle(FIRE_O, sx + cos(a_) * rad * 0.7, sy + sin(a_) * rad * 0.55, rad * 0.55, 0.35 * fade + 0.05)
   hw.fcircle(FIRE_M, sx, sy + rad * 0.05, rad * 0.72, 0.65 * fade + 0.1)
   if tau < 1.0:
    hw.fcircle(FIRE_C if tau > 0.2 else hw.WHITE, sx, sy, rad * 0.42, 0.9 * (1.0 - tau))
  if self.water:
   return
