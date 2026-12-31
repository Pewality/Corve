import math
import random
import fs_sys as hw
import fs_sys as G
from fs_sys import line3, dot3, pen, clip_line
from fs_sys import CACHE_R, CELL, CLEAR_X, CLEAR_Z0, CLEAR_Z1, CORN, DAY_LENGTH, DRAW_R2, FOCAL
from fs_sys import GRID, HOUSE_D2, K_HOUSE, K_LAT, K_MID, K_SKY, LINE_BUDGET, MID_D2, NEAR_D2
from fs_sys import PLATEAU, REGION, RESEED, RING_AGL_MAX, RING_AGL_MIN, RING_DIST, RING_R
from fs_sys import RWY_HL, RWY_HW
SCENE_VERSION = '8.0'
sin = math.sin
cos = math.cos
CX = G.CX
CY = G.CY
NIGHT_Z = (3, 5, 22)
DAY_Z = (30, 95, 225)
NIGHT_H = (18, 18, 55)
DAY_H = (150, 205, 255)
DUSK = (255, 130, 50)
NIGHT_G = (6, 16, 12)
DAY_G = (28, 96, 40)
NIGHT_L = (20, 62, 38)
DAY_L = (75, 170, 85)
SUN_X = sin(0.9)
SUN_Z = cos(0.9)
zen_c = 0
gnd = 0
grid_c = 0
hor_c = 0
sun_c = 0
star_c = 0
bands = [0] * 6
TERR_BASE = ((40, 110, 220), (60, 172, 72), (46, 140, 56), (96, 152, 62), (142, 132, 72), (152, 116, 82), (142, 138, 138), (192, 198, 208), (246, 249, 255))
TCOL = [0] * 9
GND_T = [0, 0, 0]
WAT_T = [0, 0, 0]
wetf = 0.0
TCOLF = [0] * 9
night = 0.0
sun_e = 0.6
STARS = []
_s = 12345
for _i in range(30):
 _s = _s * 25173 + 13849 & 65535
 _az = _s / 65536 * 6.2832
 _s = _s * 25173 + 13849 & 65535
 _el = 0.08 + _s / 65536 * 1.4
 STARS.append((sin(_az) * cos(_el), sin(_el), cos(_az) * cos(_el)))
def _l(a, b, t):
 return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t))
def update_palette(t):
 global zen_c, gnd, grid_c, hor_c, sun_c, star_c, night, sun_e
 e = sin(6.2832 * (t / DAY_LENGTH + 0.15)) * 0.75
 sun_e = e
 k = (e + 0.1) / 0.35
 k = 0.0 if k < 0 else 1.0 if k > 1 else k
 night = 1.0 - k
 zen = _l(NIGHT_Z, DAY_Z, k)
 hz = _l(NIGHT_H, DAY_H, k)
 dusk = 1.0 - abs(e) / 0.22
 if dusk > 0:
  hz = _l(hz, DUSK, dusk * 0.8)
  zen = _l(zen, (70, 40, 120), dusk * 0.45)
 zen_c = hw.rgb(zen[0], zen[1], zen[2])
 for i in range(6):
  c = _l(hz, zen, (i / 5) ** 0.8)
  bands[i] = hw.rgb(c[0], c[1], c[2])
 g = _l(NIGHT_G, DAY_G, k)
 gnd = hw.rgb(g[0], g[1], g[2])
 GND_T[0] = g[0]
 GND_T[1] = g[1]
 GND_T[2] = g[2]
 wb = TERR_BASE[0]
 wd = 0.2 + 0.6 * k
 WAT_T[0] = int(wb[0] * wd)
 WAT_T[1] = int(wb[1] * wd)
 WAT_T[2] = int(wb[2] * wd + 14)
 gl = _l(NIGHT_L, DAY_L, k)
 grid_c = hw.rgb(gl[0], gl[1], gl[2])
 hl = _l(hz, (255, 255, 255), 0.25)
 hor_c = hw.rgb(hl[0], hl[1], hl[2])
 sc = _l((255, 250, 215), (255, 120, 40), 1.0 - min(1.0, max(0.0, e / 0.5)))
 sun_c = hw.rgb(sc[0], sc[1], sc[2])
 sv = int(255 * min(1.0, max(0.0, (night - 0.3) * 1.5)))
 star_c = hw.rgb(sv, sv, sv)
 dim = 0.26 + 0.74 * k
 for i in range(9):
  b = TERR_BASE[i]
  r_ = int(b[0] * dim)
  g_ = int(b[1] * dim)
  b_ = int(b[2] * dim + (1.0 - dim) * 38)
  TCOL[i] = hw.rgb(r_, g_, b_)
  TCOLF[i] = hw.rgb(int(r_ + (hz[0] - r_) * 0.45), int(g_ + (hz[1] - g_) * 0.45), int(b_ + (hz[2] - b_) * 0.45))
def _ground(hy, s):
 c = gnd
 if wetf > 0.04:
  w_ = wetf
  c = hw.rgb(int(GND_T[0] + (WAT_T[0] - GND_T[0]) * w_), int(GND_T[1] + (WAT_T[1] - GND_T[1]) * w_), int(GND_T[2] + (WAT_T[2] - GND_T[2]) * w_))
 if -0.0005 < s < 0.0005:
  s = 0.0005
 ya = hy - s * CX
 yb = hy + s * (127 - CX)
 if ya < yb:
  top = ya
  bot = yb
 else:
  top = yb
  bot = ya
 full = int(bot) + 1
 if full < 0:
  full = 0
 if full < 128:
  hw.rect(c, 0, full, 128, 128 - full, False, 1.0)
 y = int(top)
 if y < 0:
  y = 0
 end = full if full < 128 else 128
 while y < end:
  rh = 3 if y < 126 else 1
  xe = CX + (y + 1 - hy) / s
  if s > 0:
   w = int(xe)
   if w > 128:
    w = 128
   if w > 0:
    hw.rect(c, 0, y, w, rh, False, 1.0)
  else:
   x0 = int(xe)
   if x0 < 0:
    x0 = 0
   if x0 < 128:
    hw.rect(c, x0, y, 128 - x0, rh, False, 1.0)
  y += 3
 cl = G.clip_line(0.0, ya, 127.0, yb)
 if cl:
  hw.line(hor_c, cl[0], cl[1], cl[2], cl[3], 1.0)
def draw(tf, cx, cy, cz, upx, upy, upz):
 s = upx / upy
 hy = CY + FOCAL * upz / upy
 hw.clear(zen_c)
 for i in range(6):
  a = int(hy - (i + 1) * 12)
  b = int(hy - i * 12) + 1
  if b <= 0:
   break
  if a < 0:
   a = 0
  if b > 128:
   b = 128
  if b > a:
   hw.rect(bands[i], 0, a, 128, b - a, False, 1.0)
 if night > 0.3:
  for dx, dy, dz in STARS:
   x, y, z = tf(cx + dx * 400, cy + dy * 400, cz + dz * 400)
   if z > 1.0:
    k = FOCAL / z
    sx = int(CX + x * k)
    sy = int(CY - y * k)
    if 0 <= sx < 128 and 0 <= sy < 128:
     hw.pixel(star_c, sx, sy, 1.0)
 if sun_e > -0.12:
  ce = cos(sun_e)
  x, y, z = tf(cx + SUN_X * ce * 1000, cy + sin(sun_e) * 1000, cz + SUN_Z * ce * 1000)
  if z > 1.0:
   k = FOCAL / z
   sx = int(CX + x * k)
   sy = int(CY - y * k)
   if -12 < sx < 140 and -12 < sy < 140:
    hw.fcircle(sun_c, sx, sy, 11, 0.25)
    hw.fcircle(sun_c, sx, sy, 6, 1.0)
 if sun_e < 0.05:
  me = -sun_e
  ce = cos(me)
  x, y, z = tf(cx - SUN_X * ce * 1000, cy + sin(me) * 1000, cz - SUN_Z * ce * 1000)
  if z > 1.0:
   k = FOCAL / z
   sx = int(CX + x * k)
   sy = int(CY - y * k)
   if -12 < sx < 140 and -12 < sy < 140:
    hw.fcircle(hw.rgb(215, 220, 235), sx, sy, 4, 1.0)
 _ground(hy, s)
update_palette(0.0)
rgb = hw.rgb
H0 = PLATEAU
C_SKY = (rgb(90, 210, 255), rgb(255, 165, 70), rgb(205, 135, 255))
C_MID = (rgb(120, 170, 235), rgb(235, 150, 120), rgb(150, 225, 160))
C_WIN = rgb(255, 225, 120)
C_WHITE = 65535
C_RED = rgb(255, 70, 60)
C_BEIGE = rgb(235, 200, 140)
C_ROOF = rgb(230, 80, 60)
C_ROAD = rgb(110, 110, 125)
C_RWY = rgb(215, 220, 230)
C_RWYC = rgb(255, 225, 60)
C_LIGHT = rgb(120, 255, 160)
C_GOLD = hw.GOLD
C_ORANGE = hw.ORANGE
objs = []
roads = []
cache_x = 1000000000.0
cache_z = 1000000000.0
_gen = None
ring = None
RP = []
for _i in range(8):
 _a = _i * 6.2832 / 8
 RP.append((cos(_a), sin(_a)))
def _lat(i, j):
 n = i * 1619 + j * 31337 + 77 & 65535
 n = n * 12345 + 6789 & 65535
 n ^= n >> 6
 n = n * 9301 + 49297 & 65535
 return n * 1.5259e-05
def _vn(x, z):
 i = int(x // 1)
 j = int(z // 1)
 fx = x - i
 fz = z - j
 sx = fx * fx * (3 - 2 * fx)
 sz = fz * fz * (3 - 2 * fz)
 a = _lat(i, j)
 b = _lat(i + 1, j)
 c = _lat(i, j + 1)
 d = _lat(i + 1, j + 1)
 return a + (b - a) * sx + (c - a) * sz + (a - b - c + d) * sx * sz
def raw(x, z):
 e1 = _vn(x * 0.0009 + 3.1, z * 0.0009 + 8.7)
 e2 = _vn(x * 0.0026, z * 0.0026 + 41.0)
 e3 = _vn(x * 0.007 + 17.0, z * 0.007 + 5.0)
 h = 30.0 * e2 + 12.0 * e3 + 6.0
 m = (e1 - 0.3) * 4.5
 if m > 0:
  if m > 1:
   m = 1.0
  er = _vn(x * 0.0042 + 60.0, z * 0.0042 + 90.0)
  h += m * m * (er * er * 380.0 + e3 * 50.0)
 if e1 < 0.16:
  h -= (0.16 - e1) * 420.0
 return h
_spc = {}
def _sp(rx, rz):
 k = (rx, rz)
 if k in _spc:
  return _spc[k]
 r = None
 hs = hsh(rx, rz)
 kk = hs % 10
 if kk <= 4:
  cx = rx * REGION + 100 + (hs >> 4) % (REGION - 200)
  cz = rz * REGION + 100 + (hs >> 12) % (REGION - 200)
  rh = raw(cx, cz)
  if cx * cx + cz * cz >= 560 * 560 and (not (abs(cx) < CLEAR_X + 120 and CLEAR_Z0 < cz < CLEAR_Z1)) and (12.0 < rh < 120.0):
   r = (0 if kk < 2 else 1, cx, cz, hs)
 if len(_spc) > 40:
  _spc.clear()
 _spc[k] = r
 return r
def _flat(x, z):
 w = 0.0
 ax = x if x > 0 else -x
 if ax < 380 and CLEAR_Z0 - 150 < z < CLEAR_Z1 + 150:
  wx = 1.0 if ax < CLEAR_X else (380.0 - ax) / (380.0 - CLEAR_X)
  if z < CLEAR_Z0:
   wz = (z - (CLEAR_Z0 - 150)) / 150.0
  elif z > CLEAR_Z1:
   wz = (CLEAR_Z1 + 150 - z) / 150.0
  else:
   wz = 1.0
  w = wx * wz
 rx0 = int(x // REGION)
 rz0 = int(z // REGION)
 for rx in (rx0 - 1, rx0, rx0 + 1):
  if rx == rx0 - 1 and x - rx0 * REGION > 260:
   continue
  if rx == rx0 + 1 and (rx0 + 1) * REGION - x > 260:
   continue
  for rz in (rz0 - 1, rz0, rz0 + 1):
   if rz == rz0 - 1 and z - rz0 * REGION > 260:
    continue
   if rz == rz0 + 1 and (rz0 + 1) * REGION - z > 260:
    continue
   s = _sp(rx, rz)
   if s is not None:
    dx = x - s[1]
    dz = z - s[2]
    d = (dx * dx + dz * dz) ** 0.5
    if d < 230:
     ws = 1.0 if d < 100 else (230.0 - d) / 130.0
     if ws > w:
      w = ws
 return w * w * (3.0 - 2.0 * w)
def ground(x, z):
 h = raw(x, z)
 w = _flat(x, z)
 if w > 0:
  h += (H0 - h) * w
 return h
T_S = [50, 170]
T_N = (3, 3)
T_W = (7, 7)
_B_S = (T_S[1], T_S[1] * 2, T_S[1] * 4)
_B_lv = [0]
T_Su = [0, 0]
T_H = ([0.0] * (T_W[0] * T_W[0]), [0.0] * (T_W[1] * T_W[1]))
T_CI = ([0] * (T_W[0] * T_W[0]), [0] * (T_W[1] * T_W[1]))
T_org = [None, None]
T_wet = [0.0]
_SX = [0.0] * (T_W[0] * T_W[0] if T_W[0] > T_W[1] else T_W[1] * T_W[1])
_SY = list(_SX)
_SZ = list(_SX)
_FL = [0] * len(_SX)
_CF = [0.0] * 12
_CS = list(_CF)
_CX0 = list(_CF)
_CY0 = list(_CF)
_CZ0 = list(_CF)
_RF = list(_CF)
_RS = list(_CF)
_RX0 = list(_CF)
_RY0 = list(_CF)
_RZ0 = list(_CF)
def _refresh(t, i0, j0):
 S = T_S[t]
 n = T_N[t]
 W = T_W[t]
 H = T_H[t]
 CI = T_CI[t]
 o = T_org[t]
 di = 0
 dj = 0
 reuse = False
 if o is not None and T_Su[t] == S:
  di = i0 - o[0]
  dj = j0 - o[1]
  reuse = -2 < di < 2 and -2 < dj < 2
 if reuse:
  oH = H[:]
  oC = CI[:]
 k = 0
 for jj in range(W):
  gj = j0 + jj - n
  for ii in range(W):
   gi = i0 + ii - n
   if reuse:
    oi = ii + di
    oj = jj + dj
    if 0 <= oi < W and 0 <= oj < W:
     q = oj * W + oi
     H[k] = oH[q]
     CI[k] = oC[q]
     k += 1
     continue
   hh = ground(gi * S, gj * S)
   H[k] = hh
   CI[k] = 0 if hh <= 0.0 else 8 if hh > 330.0 else 1 + int(hh * 0.0222)
   k += 1
 T_org[t] = (i0, j0)
 T_Su[t] = S
 if t == 0:
  wc = 0
  for v_ in H:
   if v_ <= 0.0:
    wc += 1
  T_wet[0] = wc / len(H)
def prime_terrain(x, z):
 for t in (0, 1):
  _refresh(t, int(x // T_S[t]), int(z // T_S[t]))
def _seg(a, b, FL, SX, SY, SZ, col):
 fa = FL[a]
 fb = FL[b]
 if fa == 1 and fb == 1:
  x0 = SX[a]
  y0 = SY[a]
  x1 = SX[b]
  y1 = SY[b]
  if 0 <= x0 < 127.5 and 0 <= x1 < 127.5 and (0 <= y0 < 127.5) and (0 <= y1 < 127.5):
   hw.line(col, x0, y0, x1, y1, 1.0)
   return 1
  if x0 < 0 and x1 < 0 or (x0 > 127 and x1 > 127) or (y0 < 0 and y1 < 0) or (y0 > 127 and y1 > 127):
   return 0
  c = clip_line(x0, y0, x1, y1)
  if c:
   hw.line(col, c[0], c[1], c[2], c[3], 1.0)
   return 1
  return 0
 za = SZ[a]
 zb = SZ[b]
 if fa == 1:
  pa = ((SX[a] - 64) * za / FOCAL, (62 - SY[a]) * za / FOCAL, za)
 else:
  pa = (SX[a], SY[a], za)
 if fb == 1:
  pb = ((SX[b] - 64) * zb / FOCAL, (62 - SY[b]) * zb / FOCAL, zb)
 else:
  pb = (SX[b], SY[b], zb)
 pen(col)
 n0 = G.nlines
 line3(pa, pb)
 return G.nlines - n0
def draw_terrain(cx, cz, h, ck, lod):
 global wetf
 px, py, pz, m00, m01, m02, m10, m11, m12, m20, m21, m22 = G.view
 wetf += (T_wet[0] - wetf) * 0.12
 fx = sin(h)
 fz = cos(h)
 FL = _FL
 SX = _SX
 SY = _SY
 SZ = _SZ
 dl = hw.line
 cnt = 0
 SA = T_S[0]
 a_i = int(cx // SA)
 a_j = int(cz // SA)
 aN = T_N[0] * SA
 lv = _B_lv[0]
 if lv == 0 and py > 230:
  lv = 1
 elif lv == 1:
  if py > 520:
   lv = 2
  elif py < 170:
   lv = 0
 elif lv == 2 and py < 440:
  lv = 1
 if lv != _B_lv[0]:
  _B_lv[0] = lv
  T_S[1] = _B_S[lv]
  T_org[1] = None
 across_x = abs(fz) >= abs(fx)
 for t in (1, 0):
  dr = across_x or t == 0
  dd = not across_x or t == 0
  S = T_S[t]
  n = T_N[t]
  W = T_W[t]
  i0 = int(cx // S)
  j0 = int(cz // S)
  o = T_org[t]
  if o is None or o[0] != i0 or o[1] != j0:
   _refresh(t, i0, j0)
  ne = n if lod > 0.75 or n <= 3 else n - 1 if lod > 0.6 or n <= 4 else n - 2
  H = T_H[t]
  CI = T_CI[t]
  cols = TCOL if t == 0 else TCOLF
  lim = S * 1.3
  for q in range(2 * ne + 1):
   wx = (i0 + q - ne) * S
   dx = wx - cx
   ddx = wx - px
   _CF[q] = dx * fx
   _CS[q] = dx * fz
   _CX0[q] = m00 * ddx
   _CY0[q] = m10 * ddx
   _CZ0[q] = m20 * ddx
   wz = (j0 + q - ne) * S
   dz = wz - cz
   ddz = wz - pz
   _RF[q] = dz * fz
   _RS[q] = dz * fx
   _RX0[q] = m02 * ddz
   _RY0[q] = m12 * ddz
   _RZ0[q] = m22 * ddz
  for r in range(2 * ne + 1):
   base = (r - ne + n) * W + n - ne
   rf = _RF[r]
   rs = _RS[r]
   rx = _RX0[r]
   ry = _RY0[r]
   rz = _RZ0[r]
   for q in range(2 * ne + 1):
    k = base + q
    f = _CF[q] + rf
    sd = _CS[q] - rs
    if sd < 0:
     sd = -sd
    if f < -lim or sd > (f + lim) * ck + lim:
     FL[k] = 0
     continue
    hh = H[k]
    if hh < 0.0:
     hh = 0.0
    ddy = hh - py
    z = _CZ0[q] + m21 * ddy + rz
    if z >= 1.0:
     kf = FOCAL / z
     SX[k] = 64 + (_CX0[q] + m01 * ddy + rx) * kf
     SY[k] = 62 - (_CY0[q] + m11 * ddy + ry) * kf
     SZ[k] = z
     FL[k] = 1
    else:
     SX[k] = _CX0[q] + m01 * ddy + rx
     SY[k] = _CY0[q] + m11 * ddy + ry
     SZ[k] = z
     FL[k] = 2
  if t == 1:
   insx = [abs((i0 + q) * S - a_i * SA) <= aN for q in range(-ne, ne + 1)]
   insz = [abs((j0 + q) * S - a_j * SA) <= aN for q in range(-ne, ne + 1)]
  for jj in range(-ne, ne + 1):
   base = (jj + n) * W + n
   if t == 1:
    zin = insz[jj + ne]
    zin2 = jj < ne and insz[jj + ne + 1]
   for ii in range(-ne, ne + 1):
    k = base + ii
    fk = FL[k]
    if fk == 0:
     continue
    c = cols[CI[k]]
    if ii < ne and dr:
     k2 = k + 1
     f2 = FL[k2]
     if f2 != 0 and (not (t == 1 and zin and insx[ii + ne] and insx[ii + ne + 1])):
      if fk == 1 and f2 == 1:
       x0 = SX[k]
       y0 = SY[k]
       x1 = SX[k2]
       y1 = SY[k2]
       if 0 <= x0 < 127.5 and 0 <= x1 < 127.5 and (0 <= y0 < 127.5) and (0 <= y1 < 127.5):
        dl(c, x0, y0, x1, y1, 1.0)
        cnt += 1
       elif x0 < 0 and x1 < 0 or (x0 > 127 and x1 > 127) or (y0 < 0 and y1 < 0) or (y0 > 127 and y1 > 127):
        pass
       else:
        cnt += _seg(k, k2, FL, SX, SY, SZ, c)
      else:
       cnt += _seg(k, k2, FL, SX, SY, SZ, c)
    if jj < ne and dd:
     k2 = k + W
     f2 = FL[k2]
     if f2 != 0 and (not (t == 1 and zin and zin2 and insx[ii + ne])):
      if fk == 1 and f2 == 1:
       x0 = SX[k]
       y0 = SY[k]
       x1 = SX[k2]
       y1 = SY[k2]
       if 0 <= x0 < 127.5 and 0 <= x1 < 127.5 and (0 <= y0 < 127.5) and (0 <= y1 < 127.5):
        dl(c, x0, y0, x1, y1, 1.0)
        cnt += 1
       elif x0 < 0 and x1 < 0 or (x0 > 127 and x1 > 127) or (y0 < 0 and y1 < 0) or (y0 > 127 and y1 > 127):
        pass
       else:
        cnt += _seg(k, k2, FL, SX, SY, SZ, c)
      else:
       cnt += _seg(k, k2, FL, SX, SY, SZ, c)
 G.nlines += cnt
def hsh(a, b):
 n = (a * 73856093 ^ b * 19349663) & 1073741823
 n ^= n >> 13
 n = n * 1274126177 & 1073741823
 n ^= n >> 16
 return n
def find_settlements(x0, x1, z0, z1):
 out = []
 for rx in range(int(x0 // REGION), int(x1 // REGION) + 1):
  for rz in range(int(z0 // REGION), int(z1 // REGION) + 1):
   s = _sp(rx, rz)
   if s is not None:
    out.append(s)
 return out
def build_settlement(kind, cx, cz, hs, o, rd):
 s = hs & 65535 or 1
 if kind == 0:
  for i in range(4):
   for j in range(3):
    s = s * 25173 + 13849 & 65535
    if s % 10 > 6:
     continue
    s = s * 25173 + 13849 & 65535
    c = abs(i - 1.5) + abs(j - 1)
    hh = 24 + s % 36 + int((3 - c) * 14)
    w = 6 + (s >> 4) % 5
    o.append((K_SKY if hh >= 62 else K_MID, cx + (i - 1.5) * 32, cz + (j - 1) * 32, w, hh, s, H0))
  rd.append((cx, cz - 60, cx, cz + 60))
  rd.append((cx - 70, cz + 16, cx + 70, cz + 16))
 else:
  for i in range(3):
   for j in range(3):
    s = s * 25173 + 13849 & 65535
    if s % 10 > 6:
     continue
    s = s * 25173 + 13849 & 65535
    o.append((K_HOUSE, cx + (i - 1) * 24 + s % 7 - 3, cz + (j - 1) * 24 + (s >> 4) % 7 - 3, 4 + s % 3, 5 + (s >> 3) % 4, s, H0))
  rd.append((cx - 12, cz - 40, cx - 12, cz + 40))
  rd.append((cx - 40, cz + 12, cx + 40, cz + 12))
def regen_gen(px, pz):
 global objs, roads, cache_x, cache_z
 no = []
 nr = []
 R = CACHE_R
 sets = find_settlements(px - R - 120, px + R + 120, pz - R - 120, pz + R + 120)
 for kind, cx, cz, hs in sets:
  build_settlement(kind, cx, cz, hs, no, nr)
  yield
 if px * px + pz * pz < 1500 * 1500:
  no.append((K_MID, 62, -130, 16, 10, 11, H0))
  no.append((K_MID, 62, -80, 14, 9, 22, H0))
  no.append((K_MID, -46, 40, 4, 26, 33, H0))
  no.append((K_HOUSE, -46, 70, 6, 6, 44, H0))
  no.append((K_HOUSE, 58, 90, 6, 6, 55, H0))
  nr.append((22, -130, 22, 90))
 for cx in range(int((px - R) // CELL), int((px + R) // CELL) + 1):
  for cz in range(int((pz - R) // CELL), int((pz + R) // CELL) + 1):
   hs = hsh(cx + 5000, cz + 9000)
   if hs % 9 != 2:
    continue
   ox = cx * CELL + 20 + (hs >> 3) % 80
   oz = cz * CELL + 20 + (hs >> 7) % 80
   if abs(ox) < CLEAR_X and CLEAR_Z0 < oz < CLEAR_Z1:
    continue
   near = False
   for st in sets:
    if abs(ox - st[1]) < 140 and abs(oz - st[2]) < 140:
     near = True
     break
   if near:
    continue
   gy = ground(ox, oz)
   if gy < 14.0 or gy > 260.0:
    continue
   no.append((K_LAT, ox, oz, 5 + (hs >> 5) % 3, 55 + (hs >> 9) % 45, hs, gy))
  yield
 no.sort(key=lambda o: (o[1] - px) ** 2 + (o[2] - pz) ** 2)
 objs = no
 roads = nr
 cache_x = px
 cache_z = pz
def regen_now(px, pz):
 for _ in regen_gen(px, pz):
  pass
 prime_terrain(px, pz)
def update(px, pz):
 global _gen
 if _gen is None:
  if abs(px - cache_x) > RESEED or abs(pz - cache_z) > RESEED:
   _gen = regen_gen(px, pz)
 if _gen is not None:
  try:
   next(_gen)
  except StopIteration:
   _gen = None
def hit(px, py, pz):
 for k, x, z, w, hh, s, gy in objs:
  dx = abs(px - x)
  dz = abs(pz - z)
  if dx > w + 2 or dz > w + 2:
   continue
  a = py - gy
  if k == K_LAT:
   f = a / hh
   if f < 1.15 and max(dx, dz) < w * (1 - 0.75 * min(f, 1)) + 1.5:
    return True
  elif a < hh:
   return True
 return False
def new_ring(px, pz, h, vc=70.0):
 global ring
 a = h + (random.random() - 0.5) * 1.6
 d = RING_DIST * (0.8 + 0.5 * random.random()) * (vc / 70.0) ** 0.6
 rx = px + sin(a) * d
 rz = pz + cos(a) * d
 g = ground(rx, rz)
 if g < 0.0:
  g = 0.0
 y = g + RING_AGL_MIN + random.random() * (RING_AGL_MAX - RING_AGL_MIN)
 ring = [rx, y, rz, a + (random.random() - 0.5) * 1.0, 18.0 + d / (0.45 * vc), RING_R + vc * 0.1, vc]
def ring_step(ox, oy, oz, nx, ny, nz, h, dt):
 r = ring
 if r is None:
  new_ring(nx, nz, h)
  return 0
 r[4] -= dt
 dx0 = ox - r[0]
 dz0 = oz - r[2]
 dx1 = nx - r[0]
 dz1 = nz - r[2]
 sa = sin(r[3])
 ca = cos(r[3])
 d0 = dx0 * sa + dz0 * ca
 d1 = dx1 * sa + dz1 * ca
 if d0 * d1 <= 0 and d0 != d1:
  t = d0 / (d0 - d1)
  ix = dx0 + (dx1 - dx0) * t
  iz = dz0 + (dz1 - dz0) * t
  iy = oy + (ny - oy) * t - r[1]
  lat = ix * ca - iz * sa
  rr = r[5] + 2
  if lat * lat + iy * iy < rr * rr:
   pts = 100 + 3 * int(r[4] if r[4] > 0 else 0)
   new_ring(nx, nz, h, r[6])
   return pts
 if r[4] <= 0 or dx1 * dx1 + dz1 * dz1 > 1200 * 1200:
  new_ring(nx, nz, h, r[6])
  return -1
 return 0
def draw_ring(tf, px, pz, fc):
 r = ring
 if r is None:
  return
 x, y, z, a, tl, RR, _vc = r
 dx = x - px
 dz = z - pz
 if dx * dx + dz * dz > 650 * 650:
  return
 ca = cos(a) * RR
 sa = sin(a) * RR
 if tl < 8 and fc >> 2 & 1:
  pen(C_RED)
 else:
  pen(C_WHITE if fc >> 3 & 1 else C_GOLD)
 pts = [tf(x + ca * c, y + RR * s, z - sa * c) for c, s in RP]
 for i in range(8):
  line3(pts[i], pts[i + 1 & 7])
def box(tf, x, z, w, y0, y1, ground_, rings, wc, rc):
 a = tf(x - w, y1, z - w)
 b = tf(x + w, y1, z - w)
 c = tf(x + w, y1, z + w)
 d = tf(x - w, y1, z + w)
 e = tf(x - w, y0, z - w)
 f = tf(x + w, y0, z - w)
 g = tf(x + w, y0, z + w)
 i = tf(x - w, y0, z + w)
 pen(wc)
 line3(a, b)
 line3(b, c)
 line3(c, d)
 line3(d, a)
 line3(a, e)
 line3(b, f)
 line3(c, g)
 line3(d, i)
 if ground_:
  line3(e, f)
  line3(f, g)
  line3(g, i)
  line3(i, e)
 if rings:
  pen(rc)
  for n in range(1, rings + 1):
   y = y0 + (y1 - y0) * n / (rings + 1)
   p0 = tf(x - w, y, z - w)
   p1 = tf(x + w, y, z - w)
   p2 = tf(x + w, y, z + w)
   p3 = tf(x - w, y, z + w)
   line3(p0, p1)
   line3(p1, p2)
   line3(p2, p3)
   line3(p3, p0)
 return (a, b, c, d)
def skyscraper(tf, x, z, w, hh, d2, fc, s):
 wc = C_SKY[s % 3]
 h1 = hh * 0.72
 if d2 > MID_D2:
  pen(wc)
  line3(tf(x - w, 0, z - w), tf(x - w, h1, z - w))
  line3(tf(x + w, 0, z + w), tf(x + w, h1, z + w))
  line3(tf(x, h1, z), tf(x, hh * 1.1, z))
  return
 near = d2 < NEAR_D2
 box(tf, x, z, w, 0, h1, near, 3 if near else 0, wc, C_WIN)
 box(tf, x, z, w * 0.6, h1, hh, True, 1 if near else 0, wc, C_WIN)
 top = tf(x, hh * 1.2, z)
 pen(C_WHITE)
 line3(tf(x, hh, z), top)
 if fc >> 2 & 1:
  pen(C_RED)
  dot3(top)
def midrise(tf, x, z, w, hh, d2, s):
 wc = C_MID[s % 3]
 if d2 > MID_D2:
  pen(wc)
  line3(tf(x, 0, z), tf(x, hh, z))
  return
 near = d2 < NEAR_D2
 box(tf, x, z, w, 0, hh, near, 2 if near else 0, wc, C_WIN)
def house(tf, x, z, w, hh, d2):
 if d2 > HOUSE_D2:
  pen(C_BEIGE)
  dot3(tf(x, hh + w * 0.6, z))
  return
 top = box(tf, x, z, w, 0, hh, d2 < NEAR_D2, 0, C_BEIGE, C_BEIGE)
 apex = tf(x, hh + w * 0.8, z)
 pen(C_ROOF)
 for c in top:
  line3(c, apex)
def lattice(tf, x, z, w, hh, d2, fc):
 wt = w * 0.25
 top = tf(x, hh * 1.15, z)
 if d2 > MID_D2:
  pen(C_RED)
  for sx, sz in CORN:
   line3(tf(x + sx * w, 0, z + sz * w), tf(x + sx * wt, hh, z + sz * wt))
 else:
  rings = []
  for f in (0.0, 0.5, 1.0):
   ww = w + (wt - w) * f
   y = hh * f
   rings.append([tf(x + sx * ww, y, z + sz * ww) for sx, sz in CORN])
  pen(C_WHITE)
  for ring_ in rings:
   for i in range(4):
    line3(ring_[i], ring_[i + 1 & 3])
  pen(C_RED)
  for i in range(4):
   line3(rings[0][i], rings[2][i])
  if d2 < NEAR_D2:
   for sec in (0, 1):
    lo = rings[sec]
    up = rings[sec + 1]
    for i in range(4):
     j = i + 1 & 3
     line3(lo[i], up[j])
     line3(lo[j], up[i])
 pen(C_WHITE)
 line3(tf(x, hh, z), top)
 if fc >> 2 & 1:
  pen(C_RED)
  dot3(top)
def draw_grid(tf, px, pz, gn):
 pen(grid_c)
 gx = int(px // GRID) * GRID
 gz = int(pz // GRID) * GRID
 ext = (gn + 1) * GRID
 for i in range(-gn, gn + 1):
  x = gx + i * GRID
  line3(tf(x, 0, gz - ext), tf(x, 0, gz + ext))
  z = gz + i * GRID
  line3(tf(gx - ext, 0, z), tf(gx + ext, 0, z))
def draw_world(tf, tfH, px, pz, h, fc, inv, ck, lod):
 draw_terrain(px, pz, h, ck, lod)
 fx = sin(h)
 fz = cos(h)
 if px * px + pz * pz < 1000 * 1000:
  hl = RWY_HL
  hwid = RWY_HW
  pen(C_RWY)
  line3(tfH(-hwid, 0, -hl), tfH(hwid, 0, -hl))
  line3(tfH(hwid, 0, -hl), tfH(hwid, 0, hl))
  line3(tfH(hwid, 0, hl), tfH(-hwid, 0, hl))
  line3(tfH(-hwid, 0, hl), tfH(-hwid, 0, -hl))
  for xx in (-5, 5):
   line3(tfH(xx, 0, -hl + 6), tfH(xx, 0, -hl + 22))
   line3(tfH(xx, 0, hl - 22), tfH(xx, 0, hl - 6))
  pen(C_RWYC)
  for z in range(-hl + 80, hl - 79, 80):
   line3(tfH(0, 0, z), tfH(0, 0, z + 30))
  pen(C_WHITE)
  line3(tfH(-22, 0, -250), tfH(-22, 9, -250))
  pen(C_ORANGE)
  line3(tfH(-22, 9, -250), tfH(-14, 8, -250 + 3 * (fc >> 4 & 1)))
  line3(tfH(-22, 7, -250), tfH(-14, 7.5, -250 + 3 * (fc >> 4 & 1)))
  if night > 0.3:
   pen(C_LIGHT)
   for z in range(-hl, hl + 1, 40):
    dot3(tfH(-hwid - 1, 0, z))
    dot3(tfH(hwid + 1, 0, z))
 pen(C_ROAD)
 for x0, z0, x1, z1 in roads:
  mx = (x0 + x1) * 0.5 - px
  mz = (z0 + z1) * 0.5 - pz
  if (mx * mx + mz * mz) * inv < 330 * 330 and mx * fx + mz * fz > -60:
   line3(tfH(x0, 0, z0), tfH(x1, 0, z1))
 budget = LINE_BUDGET
 for k, x, z, w, hh, s, gy in objs:
  if G.nlines > budget:
   break
  dx = x - px
  dz = z - pz
  d2 = (dx * dx + dz * dz) * inv
  if d2 > DRAW_R2:
   continue
  f = dx * fx + dz * fz
  side = dx * fz - dz * fx
  if side < 0:
   side = -side
  if side > f * ck + w * 2 + 8:
   continue
  if k == K_LAT:
   lattice(lambda a, b, c, _g=gy: tf(a, b + _g, c), x, z, w, hh, d2, fc)
  elif k == K_SKY:
   skyscraper(tfH, x, z, w, hh, d2, fc, s)
  elif k == K_MID:
   midrise(tfH, x, z, w, hh, d2, s)
  else:
   house(tfH, x, z, w, hh, d2)
