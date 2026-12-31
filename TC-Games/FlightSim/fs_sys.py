import time
import math
import engine_main
import engine
import engine_draw
import engine_io
SYS_VERSION = '8.0'
# ---- settings (safe to edit) ----
INVERT_PITCH = False   # True = Up pulls the nose up
START_VIEW = 0         # 0 = chase, 1 = cockpit, 2 = far chase
START_ON_RUNWAY = True # False = start in the air
FPS = 20               # target frame rate (the game lowers detail by itself if it can't keep up)
LED = True             # front LED: green landing, red warnings, gold rings, orange crash
TURB = 1.0             # turbulence (0 = glass smooth)
DAY_LENGTH = 240       # seconds per day/night cycle
CHASE_D = 14.0
CHASE_H = 4.0
FAR_D = 32.0
FAR_H = 10.0
CAM_LAG = 4.0
GRAV = 9.0
KT = 1.6
FT = 3.3
FOCAL = 62.0
NEAR = 1.0
TEXT_W = 6
TEXT_H = 8
LOD_MIN = 0.5
CACHE_R = 500
RESEED = 60
PLATEAU = 10.0
RWY_HL = 400
RWY_HW = 10
CLEAR_X = 230
CLEAR_Z0 = -1150
CLEAR_Z1 = 560
RING_R = 16
RING_DIST = 380
RING_AGL_MIN = 45
RING_AGL_MAX = 150
CELL = 120
GRID = 60
REGION = 600
MAP_SCALES = (8, 18, 40)
DRAW_R2 = 330 * 330
MID_D2 = 190 * 190
NEAR_D2 = 85 * 85
HOUSE_D2 = 125 * 125
LINE_BUDGET = 120
K_LAT, K_SKY, K_MID, K_HOUSE = (1, 2, 3, 4)
CORN = ((-1, -1), (1, -1), (1, 1), (-1, 1))
def rgb(r, g, b):
 return (r & 248) << 8 | (g & 252) << 3 | b >> 3
WHITE = 65535
BLACK = 0
RED = rgb(255, 70, 60)
GREEN = rgb(70, 235, 100)
YELLOW = rgb(255, 230, 70)
CYAN = rgb(90, 225, 255)
ORANGE = rgb(255, 150, 50)
GOLD = rgb(255, 205, 50)
GREY = rgb(150, 160, 175)
DGREY = rgb(60, 66, 80)
NAVY = rgb(8, 14, 40)
line = engine_draw.line
rect = engine_draw.rect
circle = engine_draw.circle
pixel = engine_draw.pixel
clear = engine_draw.clear
_update = engine_draw.update
_text = engine_draw.text
def fcircle(c, cx, cy, r, op):
 cx = int(cx)
 cy = int(cy)
 r = int(r)
 if r < 1:
  return
 st = 1 + r // 9
 y = -r
 while y <= r:
  w = int((r * r - y * y) ** 0.5)
  x0 = cx - w
  x1 = cx + w + 1
  y0 = cy + y
  y1 = y0 + st
  if x0 < 0:
   x0 = 0
  if x1 > 128:
   x1 = 128
  if y0 < 0:
   y0 = 0
  if y1 > 128:
   y1 = 128
  if x1 > x0 and y1 > y0:
   rect(c, x0, y0, x1 - x0, y1 - y0, False, op)
  y += st
def text(s, x, y, c=WHITE):
 _text(None, s, c, x, y, 0, 0, 1.0)
def textc(s, y, c=WHITE):
 _text(None, s, c, 64 - len(s) * TEXT_W // 2, y, 0, 0, 1.0)
UP = engine_io.UP
DOWN = engine_io.DOWN
LEFT = engine_io.LEFT
RIGHT = engine_io.RIGHT
A = engine_io.A
B = engine_io.B
LB = engine_io.LB
RB = engine_io.RB
MENU = engine_io.MENU
def _tick_wait():
 n = 0
 while not engine.tick():
  n += 1
  if n > 300:
   break
  time.sleep_ms(1)
def _detect_tick_presents():
 try:
  for _ in range(2):
   engine_draw.clear(BLACK)
   _update()
  engine_draw.clear(WHITE)
  _tick_wait()
  for buf in (engine_draw.front_fb_data(), engine_draw.back_fb_data()):
   if buf[12000] == 255 and buf[20001] == 255 and (buf[30000] == 255):
    return True
 except Exception:
  pass
 return False
_sole = _detect_tick_presents()
MODE = 'TICK' if _sole else 'UPD'
def present():
 if _sole:
  _tick_wait()
 else:
  _update()
def poll():
 if not _sole:
  engine.tick()
def wait_release(*btns):
 while True:
  engine.tick() if _sole else poll()
  busy = False
  for b in btns:
   if b.is_pressed:
    busy = True
  if not busy:
   return
  time.sleep_ms(20)
def pace(t0):
 w = 1000 // FPS - time.ticks_diff(time.ticks_ms(), t0)
 if w > 0:
  time.sleep_ms(w)
_lc = 0
_lt = 0
_led_ok = LED
def flash(color, frames):
 global _lc, _lt
 _lc = color
 if frames > _lt:
  _lt = frames
def fx_update():
 global _lt, _led_ok
 if _lt > 0:
  _lt -= 1
  if _led_ok:
   try:
    engine_io.indicator(_lc if _lt else None)
   except Exception:
    _led_ok = False
def fx_off():
 global _lt
 _lt = 0
 try:
  engine_io.indicator(None)
 except Exception:
  pass
sin = math.sin
cos = math.cos
_dl = line
_rect = rect
CX = 64
CY = 62
nlines = 0
view = (0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1)
col = 65535
def pen(c):
 global col
 col = c
def reset_lines():
 global nlines
 nlines = 0
def clip_line(x0, y0, x1, y1):
 dx = x1 - x0
 dy = y1 - y0
 t0 = 0.0
 t1 = 1.0
 for p, q in ((-dx, x0), (dx, 127 - x0), (-dy, y0), (dy, 127 - y0)):
  if p == 0:
   if q < 0:
    return None
  else:
   r = q / p
   if p < 0:
    if r > t1:
     return None
    if r > t0:
     t0 = r
   else:
    if r < t0:
     return None
    if r < t1:
     t1 = r
 return (x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy)
def make_view(px, py, pz, h, p, r):
 ch, sh = (cos(h), sin(h))
 cp, sp = (cos(p), sin(p))
 cr, sr = (cos(r), sin(r))
 m00 = cr * ch + sr * sp * sh
 m01 = -sr * cp
 m02 = -cr * sh + sr * sp * ch
 m10 = sr * ch - cr * sp * sh
 m11 = cr * cp
 m12 = -sr * sh - cr * sp * ch
 m20 = cp * sh
 m21 = sp
 m22 = cp * ch
 global view
 view = (px, py, pz, m00, m01, m02, m10, m11, m12, m20, m21, m22)
 def tf(x, y, z):
  dx = x - px
  dy = y - py
  dz = z - pz
  return (m00 * dx + m01 * dy + m02 * dz, m10 * dx + m11 * dy + m12 * dz, m20 * dx + m21 * dy + m22 * dz)
 return tf
def line3(a, b):
 global nlines
 ax, ay, az = a
 bx, by, bz = b
 if az < NEAR:
  if bz < NEAR:
   return
  t = (NEAR - az) / (bz - az)
  ax += (bx - ax) * t
  ay += (by - ay) * t
  az = NEAR
 elif bz < NEAR:
  t = (NEAR - bz) / (az - bz)
  bx += (ax - bx) * t
  by += (ay - by) * t
  bz = NEAR
 k0 = FOCAL / az
 k1 = FOCAL / bz
 x0 = CX + ax * k0
 y0 = CY - ay * k0
 x1 = CX + bx * k1
 y1 = CY - by * k1
 if 0 <= x0 < 127.5 and 0 <= x1 < 127.5 and (0 <= y0 < 127.5) and (0 <= y1 < 127.5):
  nlines += 1
  _dl(col, x0, y0, x1, y1, 1.0)
  return
 if x0 < 0 and x1 < 0 or (x0 > 127 and x1 > 127) or (y0 < 0 and y1 < 0) or (y0 > 127 and y1 > 127):
  return
 c = clip_line(x0, y0, x1, y1)
 if c:
  nlines += 1
  _dl(col, c[0], c[1], c[2], c[3], 1.0)
def dot3(pt):
 x, y, z = pt
 if z < NEAR:
  return
 k = FOCAL / z
 sx = int(CX + x * k)
 sy = int(CY - y * k)
 if 0 <= sx < 127 and 0 <= sy < 127:
  _rect(col, sx, sy, 2, 2, False, 1.0)
sqrt = math.sqrt
CARD = ('N', 'E', 'S', 'W')
def compass(h):
 deg = h * 57.29578 % 360
 rect(BLACK, 0, 0, 128, 11, False, 0.45)
 base = int((deg - 46) // 10) * 10
 for k in range(11):
  a = base + k * 10
  x = 64 + (a - deg) * 1.4
  if x < 2 or x > 125:
   continue
  am = a % 360
  if am % 90 == 0:
   text(CARD[am // 90], int(x) - 2, 1, RED if am == 0 else WHITE)
  elif am % 30 == 0:
   line(WHITE, x, 4, x, 9, 1.0)
  else:
   line(GREY, x, 6, x, 9, 1.0)
 line(YELLOW, 64, 9, 64, 12, 1.0)
 line(YELLOW, 62, 12, 66, 12, 1.0)
def fpm(up, f):
 upx, upy, upz = up
 m = sqrt(upx * upx + upy * upy)
 if m < 0.05:
  return
 a = f.gam + f.gg - math.asin(upz if -1 < upz < 1 else 0.999)
 if -0.9 < a < 0.9:
  d = FOCAL * math.tan(a)
  mx = CX + upx / m * d
  my = CY - upy / m * d
  if 10 < mx < 118 and 16 < my < 104:
   circle(GOLD, int(mx), int(my), 3, True, 1.0)
   line(GOLD, mx - 7, my, mx - 3, my, 1.0)
   line(GOLD, mx + 3, my, mx + 7, my, 1.0)
   line(GOLD, mx, my - 6, mx, my - 3, 1.0)
def hud(f, sp, fc, score, cockpit, on_rwy, up, agl, terr, rwy_d):
 g = f.on_ground
 compass(f.h)
 rect(BLACK, 0, 12, 50, 10, False, 0.4)
 text('SC %d' % score, 2, 13, GOLD)
 if g:
  text('RWY' if on_rwy else 'GND', 2, 24, GREEN if on_rwy else GREY)
 elif agl < 500:
  text('AGL %d' % int(agl * FT), 2, 24, CYAN)
 if rwy_d < 1500 and (not g):
  s = 'RWY %d' % int(rwy_d)
  text(s, 126 - len(s) * TEXT_W, 24, GREEN)
 rect(BLACK, 0, 116, 128, 12, False, 0.55)
 text('%dFT' % int(f.y * FT), 3, 119, CYAN)
 text('%dKT' % int(f.v * KT), 48, 119, RED if f.stall or f.over else WHITE)
 if g:
  text('--', 90, 119, GREY)
 else:
  text('%+d' % (int(-f.sink * FT * 6) * 10), 84, 119, GREEN if f.sink <= sp.sink_lim * 0.7 else RED)
 if f.nz > 1.8 or f.nz < 0.3:
  text('%.1fG' % f.nz, 100, 99, RED if f.nz > sp.nzmax * 0.8 or f.nz < 0 else WHITE)
 n = int(f.thr * 40)
 rect(DGREY, 121, 72, 5, 42, True, 1.0)
 if n > 0:
  c = GREEN if f.thr < 0.6 else YELLOW if f.thr < 0.85 else ORANGE
  rect(c, 122, 113 - n, 3, n, False, 1.0)
 if not g:
  fr = f.al / sp.amax
  fr = 0.0 if fr < 0 else 1.3 if fr > 1.3 else fr
  n = int(fr * 30)
  rect(DGREY, 2, 76, 4, 32, True, 1.0)
  if n > 0:
   rect(GREEN if fr < 0.7 else YELLOW if fr < 0.95 else RED, 3, 107 - n, 2, n, False, 1.0)
 if cockpit:
  fpm(up, f)
  line(GOLD, 58, CY, 62, CY, 1.0)
  line(GOLD, 66, CY, 70, CY, 1.0)
 msg = None
 col = RED
 if not g and agl < 14 * sp.size and (1.0 < f.sink < sp.sink_lim) and (f.v > sp.vs):
  text('FLARE', 49, 68, GREEN if fc >> 2 & 1 else WHITE)
 if terr and (not g):
  msg = 'TERRAIN'
 elif f.stall:
  msg = 'STALL'
  col = YELLOW
 elif f.over:
  msg = 'OVERSPEED'
  col = ORANGE
 elif not g and agl < 70 and (f.sink > sp.sink_lim):
  msg = 'PULL UP' if f.sink > sp.sink_lim + 8 else 'SINK'
 elif g and f.v >= sp.vr and (f.pc <= 0.05) and (f.thr > 0.5):
  msg = 'ROTATE'
  col = GREEN
 if msg and (fc >> 2 & 1 or msg == 'ROTATE'):
  w = len(msg) * TEXT_W
  rect(BLACK, 64 - w // 2 - 3, 34, w + 6, 12, False, 0.6)
  textc(msg, 36, col)
def crash_banner(reason, t, fc):
 if t < 0.7:
  return
 rect(BLACK, 8, 90, 112, 34, False, 0.6)
 textc('CRASH', 94, RED if fc >> 2 & 1 else ORANGE)
 textc(reason, 108, WHITE)
def toast(msg):
 w = len(msg) * TEXT_W + 6
 if w > 128:
  w = 128
 rect(BLACK, 64 - w // 2, 52, w, 12, False, 0.6)
 textc(msg, 54, YELLOW)
def ring_marker(tf, ring, px, py, pz, fc):
 if ring is None:
  return
 dx = ring[0] - px
 dy = ring[1] - py
 dz = ring[2] - pz
 s = 'RING %d %ds' % (int(sqrt(dx * dx + dy * dy + dz * dz)), int(ring[4]))
 rect(BLACK, 126 - len(s) * TEXT_W - 2, 12, len(s) * TEXT_W + 4, 10, False, 0.4)
 text(s, 126 - len(s) * TEXT_W, 13, GOLD if ring[4] > 8 else RED)
 x, y, z = tf(ring[0], ring[1], ring[2])
 if z > 1.0:
  k = FOCAL / z
  sx = CX + x * k
  sy = CY - y * k
  if 10 < sx < 118 and 24 < sy < 104:
   return
 ax = x
 ay = -y
 m = sqrt(ax * ax + ay * ay)
 if m < 0.01:
  ax = 0.0
  ay = -1.0
  m = 1.0
 ax /= m
 ay /= m
 bx = 64 + ax * 48
 by = 62 + ay * 42
 c = GOLD if fc >> 2 & 1 else WHITE
 tx = bx + ax * 6
 ty = by + ay * 6
 lx = bx - ax * 4 - ay * 5
 ly = by - ay * 4 + ax * 5
 rx = bx - ax * 4 + ay * 5
 ry = by - ay * 4 - ax * 5
 line(c, tx, ty, lx, ly, 1.0)
 line(c, tx, ty, rx, ry, 1.0)
 line(c, lx, ly, rx, ry, 1.0)
def _tiles(px, pz, s, W):
 out = []
 for j in range(16):
  for i in range(16):
   hgt = W.ground(px + (i * 8 + 4 - 64) * s, pz - (j * 8 + 4 - 64) * s)
   idx = 0 if hgt <= 0.0 else 1 + (int(hgt / 45) if hgt < 360 else 7)
   out.append(MAPC[idx])
 return out
def show_map(px, pz, h, ring):
 import fs_scene as W
 wait_release(RB)
 sets = W.find_settlements(px - 2700, px + 2700, pz - 2700, pz + 2700)
 nc = 99999.0
 nt = 99999.0
 for kind, cx, cz, hs in sets:
  d = sqrt((cx - px) ** 2 + (cz - pz) ** 2)
  if kind == 0:
   if d < nc:
    nc = d
  elif d < nt:
   nt = d
 sh = sin(h)
 ch = cos(h)
 zi = 1
 tiles = {}
 pu = False
 pd = False
 pr = True
 pb = B.is_pressed
 pm = MENU.is_pressed
 while True:
  t0 = time.ticks_ms()
  poll()
  u = UP.is_pressed
  d_ = DOWN.is_pressed
  rb = RB.is_pressed
  b = B.is_pressed
  mn = MENU.is_pressed
  if rb and (not pr) or (b and (not pb)) or (mn and (not pm)):
   wait_release(RB if rb and (not pr) else B if b and (not pb) else MENU)
   return
  pr = rb
  pb = b
  pm = mn
  if u and (not pu) and (zi < 2):
   zi += 1
  if d_ and (not pd) and (zi > 0):
   zi -= 1
  pu = u
  pd = d_
  s = MAP_SCALES[zi]
  if zi not in tiles:
   tiles[zi] = _tiles(px, pz, s, W)
  clear(NAVY)
  tl = tiles[zi]
  for j in range(16):
   for i in range(16):
    rect(tl[j * 16 + i], i * 8, j * 8, 8, 8, False, 1.0)
  for kind, cx, cz, hs in sets:
   mx = int(64 + (cx - px) / s)
   my = int(64 - (cz - pz) / s)
   if not (2 < mx < 125 and 14 < my < 112):
    continue
   if kind == 0:
    rect(CYAN, mx - 2, my - 2, 5, 5, False, 1.0)
   else:
    rect(ORANGE, mx - 2, my - 2, 5, 5, True, 1.0)
  c = clip_line(64 + (0 - px) / s, 64 - (-RWY_HL - pz) / s, 64 + (0 - px) / s, 64 - (RWY_HL - pz) / s)
  if c:
   line(WHITE, c[0], c[1], c[2], c[3], 1.0)
  if ring is not None:
   rx = 64 + (ring[0] - px) / s
   ry = 64 - (ring[2] - pz) / s
   if 4 < rx < 123 and 14 < ry < 112:
    line(GOLD, rx - 4, ry, rx, ry - 4, 1.0)
    line(GOLD, rx, ry - 4, rx + 4, ry, 1.0)
    line(GOLD, rx + 4, ry, rx, ry + 4, 1.0)
    line(GOLD, rx, ry + 4, rx - 4, ry, 1.0)
  tx = 64 + sh * 8
  ty = 64 - ch * 8
  lx = 64 + sin(h + 2.6) * 6
  ly = 64 - cos(h + 2.6) * 6
  rx = 64 + sin(h - 2.6) * 6
  ry = 64 - cos(h - 2.6) * 6
  line(RED, tx, ty, lx, ly, 1.0)
  line(RED, tx, ty, rx, ry, 1.0)
  line(RED, lx, ly, rx, ry, 1.0)
  rect(BLACK, 0, 0, 128, 11, False, 0.55)
  text('N', 118, 2, WHITE)
  text('MAP x%d' % s, 2, 2, WHITE)
  rect(BLACK, 0, 115, 128, 13, False, 0.55)
  text('C' + (str(int(nc)) if nc < 9999 else '-'), 2, 118, CYAN)
  tt = 'T' + (str(int(nt)) if nt < 9999 else '-')
  text(tt, 126 - TEXT_W * len(tt), 118, ORANGE)
  present()
  pace(t0)
MAPC = (rgb(24, 60, 140), rgb(36, 100, 44), rgb(28, 80, 36), rgb(60, 92, 38), rgb(88, 80, 44), rgb(92, 70, 50), rgb(90, 88, 88), rgb(130, 134, 142), rgb(210, 214, 224))
HELP = (('CONTROLS', CYAN), ('D-pad U/D  pitch', WHITE), ('D-pad L/R  bank', WHITE), ('A / B   throttle', WHITE), ('B on ground: brake', WHITE), ('LB      camera', WHITE), ('RB      map', WHITE), ('MENU    pause', WHITE), ('Rotate at ROTATE.', GOLD), ('Fly through rings,', GOLD), ('land softly: bonus!', GREEN))
def draw_help(y0):
 y = y0
 for s, c in HELP:
  if s:
   text(s, 6, y, c)
  y += TEXT_H + 1
def pause():
 wait_release(MENU)
 pb = B.is_pressed
 pm = False
 pa = A.is_pressed
 while True:
  t0 = time.ticks_ms()
  poll()
  mn = MENU.is_pressed
  b = B.is_pressed
  a = A.is_pressed
  if mn and (not pm):
   wait_release(MENU)
   return True
  if a and (not pa):
   wait_release(A)
   return True
  if b and (not pb):
   wait_release(B)
   return False
  pm = mn
  pb = b
  pa = a
  clear(NAVY)
  textc('PAUSED', 4, YELLOW)
  draw_help(15)
  textc('A resume  B quit', 118, GREY)
  present()
  pace(t0)
def help_screen():
 wait_release(MENU, A, B)
 while True:
  t0 = time.ticks_ms()
  poll()
  if MENU.is_pressed or A.is_pressed or B.is_pressed:
   break
  clear(NAVY)
  draw_help(8)
  textc('press any button', 118, GREY)
  present()
  pace(t0)
 wait_release(MENU, A, B)
def end_screen(reason, score, best, stats):
 secs, dist, lands = stats
 new = score > 0 and score >= best
 wait_release(A)
 t = 0
 while True:
  t0 = time.ticks_ms()
  poll()
  fx_update()
  clear(NAVY)
  textc(reason, 8, RED)
  textc('SCORE %d' % score, 26, GOLD)
  textc('FLIGHT %d:%02d' % (int(secs) // 60, int(secs) % 60), 42, WHITE)
  textc('DIST %.1f KM' % (dist * 0.0012), 53, WHITE)
  textc('LANDINGS %d' % lands, 64, WHITE)
  textc('BEST %d' % best, 80, GREY)
  if new:
   textc('NEW BEST!', 92, GREEN if t >> 2 & 1 else YELLOW)
  if t >> 3 & 1:
   textc('A: AGAIN', 110, WHITE)
  present()
  t += 1
  if t > 12 and A.is_pressed:
   break
  pace(t0)
 wait_release(A)
 fx_off()
