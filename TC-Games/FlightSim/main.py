import sys
def _fatal(e):
 try:
  sys.print_exception(e)
 except Exception:
  pass
 try:
  import time
  import engine_main
  import engine_draw
  msg = type(e).__name__ + ': ' + str(e)
  engine_draw.clear(0)
  engine_draw.text(None, 'FLIGHT SIM ERROR', 63488, 4, 4, 0, 0, 1.0)
  y = 20
  for i in range(0, min(len(msg), 20 * 9), 20):
   engine_draw.text(None, msg[i:i + 20], 65535, 4, y, 0, 0, 1.0)
   y += 10
  engine_draw.text(None, 'Copy ALL 4 files', 31727, 4, 106, 0, 0, 1.0)
  engine_draw.text(None, 'then reboot', 31727, 4, 116, 0, 0, 1.0)
  engine_draw.update()
  while True:
   time.sleep_ms(500)
 except Exception:
  pass
for _p in ('/Games/FlightSim', ''):
 if _p not in sys.path:
  sys.path.append(_p)
try:
 import gc
 import time
 import math
 import fs_sys as hw
 import fs_sys as G
 import fs_sys as UI
 import fs_scene as S
 import fs_scene as W
 import fs_air as AIR
 from fs_sys import A, B, CAM_LAG, CHASE_D, CHASE_H, DOWN, FAR_D, FAR_H, FPS, INVERT_PITCH
 from fs_sys import KT, LB, LEFT, LOD_MIN, MENU, PLATEAU, RB, RIGHT, RWY_HL, RWY_HW
 from fs_sys import START_ON_RUNWAY, START_VIEW, UP, make_view
 from fs_air import draw_plane, PLANES, FM, Boom
 _v = (getattr(hw, 'SYS_VERSION', None), getattr(S, 'SCENE_VERSION', None), getattr(AIR, 'AIR_VERSION', None))
 if _v != ('8.0', '8.0', '8.0'):
  raise Exception('old files - recopy all')
except Exception as _e:
 _fatal(_e)
 raise
sin = math.sin
cos = math.cos
VIEWS = ('CHASE', 'COCKPIT', 'FAR')
try:
 _DIR = __file__.rsplit('/', 1)[0]
except Exception:
 _DIR = '/Games/FlightSim'
BEST_FILE = _DIR + '/best.txt'
def load_best():
 try:
  with open(BEST_FILE) as f:
   return int(f.read())
 except Exception:
  return 0
def save_best(n):
 try:
  with open(BEST_FILE, 'w') as f:
   f.write(str(n))
 except Exception:
  pass
def stars(x, y, n):
 for i in range(5):
  c = hw.GOLD if i < n else hw.DGREY
  hw.rect(c, x + i * 8, y, 6, 5, False, 1.0)
def title(best, sel, air):
 hw.wait_release(hw.A, hw.MENU)
 S.update_palette(0.0)
 fc = 0
 t = 0.0
 pl = hw.LEFT.is_pressed
 pr = hw.RIGHT.is_pressed
 pu = hw.UP.is_pressed
 pd = hw.DOWN.is_pressed
 while True:
  t0 = time.ticks_ms()
  hw.poll()
  if hw.A.is_pressed:
   break
  if hw.MENU.is_pressed or hw.B.is_pressed:
   UI.help_screen()
   pl = pr = pu = pd = True
  l = hw.LEFT.is_pressed
  r = hw.RIGHT.is_pressed
  u = hw.UP.is_pressed
  d = hw.DOWN.is_pressed
  if l and (not pl):
   sel = (sel - 1) % len(PLANES)
  if r and (not pr):
   sel = (sel + 1) % len(PLANES)
  if u and (not pu) or (d and (not pd)):
   air = not air
  pl = l
  pr = r
  pu = u
  pd = d
  sp = PLANES[sel]
  fc += 1
  t += 0.05
  a = t * 0.45
  rad = 21 * sp.size
  hgt = 6.0 * sp.size
  cx = sin(a) * rad
  cz = cos(a) * rad
  tf = make_view(cx, hgt, cz, a + 3.14159, -0.22, 0.0)
  S.draw(tf, cx, hgt, cz, 0.0, cos(-0.22), sin(-0.22))
  G.reset_lines()
  W.draw_grid(tf, cx, cz, 3)
  draw_plane(tf, sp, 0.0, 2.0, 0.0, 0.0, 0.0, 0.25 * sin(t * 1.5), 0.75, fc, True)
  hw.rect(hw.BLACK, 0, 0, 128, 33, False, 0.5)
  hw.textc('FLIGHT SIM', 2, hw.CYAN)
  hw.textc('< ' + sp.name + ' >', 13, hw.GOLD)
  hw.textc(sp.desc, 23, hw.GREY)
  hw.rect(hw.BLACK, 0, 82, 128, 46, False, 0.55)
  hw.text('SPEED', 4, 84, hw.WHITE)
  stars(60, 85, sp.rate[0])
  hw.text('AGILE', 4, 93, hw.WHITE)
  stars(60, 94, sp.rate[1])
  hw.text('EASY', 4, 102, hw.WHITE)
  stars(60, 103, sp.rate[2])
  hw.text('START ' + ('AIR' if air else 'RUNWAY'), 4, 111, hw.GREEN)
  hw.text('A:FLY MENU:HELP', 4, 120, hw.GREY)
  hw.text(hw.MODE, 104, 120, hw.DGREY)
  if best:
   hw.text('%d' % best, 92 if best < 10000 else 86, 111, hw.GOLD)
  hw.present()
  hw.pace(t0)
 hw.wait_release(hw.A)
 return (sel, air)
def fly(sp, runway):
 UP = hw.UP
 DOWN = hw.DOWN
 LEFT = hw.LEFT
 RIGHT = hw.RIGHT
 A = hw.A
 B = hw.B
 LB = hw.LB
 RB = hw.RB
 MENU = hw.MENU
 gf = W.ground
 gc.collect()
 f = FM(sp, runway, gf)
 fc = 0
 view = START_VIEW
 toast_msg = ''
 toast_t = 0
 lod = 1.0
 tg = 0.0
 score = 0
 dist = 0.0
 landings = 0
 cam_h = f.h
 cpf = -0.2
 crf = 0.0
 dts = 1.0 / FPS
 boom = None
 crash_why = ''
 cam = None
 terr = 0
 terr_t = 0
 parked = 0.0
 S.update_palette(0.0)
 W.regen_now(f.x, f.z)
 W.new_ring(f.x, f.z, f.h, sp.vc)
 if runway:
  toast_msg = 'HOLD A  ROTATE %d KT' % int(sp.vr * KT)
  toast_t = 70
 hw.poll()
 prev_lb = LB.is_pressed
 prev_rb = RB.is_pressed
 prev_mn = MENU.is_pressed
 last = time.ticks_ms()
 memerr = 0
 gc.collect()
 while True:
  try:
   t0 = time.ticks_ms()
   raw = time.ticks_diff(t0, last) / 1000
   last = t0
   dt = 0.1 if raw > 0.1 else raw
   dts += (dt - dts) * 0.25
   fc += 1
   if raw > 1.2 / FPS:
    lod = lod - 0.04 if lod > LOD_MIN + 0.04 else LOD_MIN
   elif raw < 1.1 / FPS and lod < 1.0:
    lod += 0.01
   hw.poll()
   if boom is not None:
    boom.update(dt)
    tg += dt
    if hw.A.is_pressed and boom.t > 1.6 or boom.t > boom.dur:
     return (crash_why, score, (tg, dist, landings))
    cx, cy, cz, chd, cpt = cam
    sh = boom.shake() * 0.03
    jx = (sin(fc * 2.9) + sin(fc * 5.3)) * sh
    jy = (sin(fc * 3.7) + sin(fc * 6.1)) * sh
    tfH = make_view(cx, cy - PLATEAU, cz, chd + jx, cpt + jy, jx)
    tf = make_view(cx, cy, cz, chd + jx, cpt + jy, jx)
    up = (-sin(jx) * cos(cpt + jy), cos(jx) * cos(cpt + jy), sin(cpt + jy))
    G.reset_lines()
    S.draw(tf, cx, cy, cz, up[0], up[1], up[2])
    W.draw_world(tf, tfH, cx, cz, chd, fc, 1.0 / (lod * lod), 1.5, lod)
    boom.draw(tf, fc)
    fl = boom.flash()
    if fl > 0:
     hw.rect(hw.WHITE, 0, 0, 128, 128, False, fl)
    UI.crash_banner(crash_why, boom.t, fc)
    hw.fx_update()
    hw.present()
    hw.pace(t0)
    continue
   tg += dt
   lb = LB.is_pressed
   rb = RB.is_pressed
   mn = MENU.is_pressed
   if mn and (not prev_mn):
    if not UI.pause():
     return ('RETIRED', score, (tg, dist, landings))
    prev_mn = False
    prev_lb = LB.is_pressed
    prev_rb = RB.is_pressed
    last = time.ticks_ms()
    continue
   if rb and (not prev_rb):
    UI.show_map(f.x, f.z, f.h, W.ring)
    prev_rb = False
    prev_lb = LB.is_pressed
    prev_mn = MENU.is_pressed
    last = time.ticks_ms()
    continue
   if lb and (not prev_lb):
    view = (view + 1) % 3
    toast_msg = VIEWS[view]
    toast_t = 25
   prev_lb = lb
   prev_rb = rb
   prev_mn = mn
   a = A.is_pressed
   b = B.is_pressed
   pin = (1 if DOWN.is_pressed else 0) - (1 if UP.is_pressed else 0)
   if INVERT_PITCH:
    pin = -pin
   rin = (1 if RIGHT.is_pressed else 0) - (1 if LEFT.is_pressed else 0)
   dthr = (1 if a else 0) - (1 if b else 0)
   brake = b and f.on_ground and (f.thr < 0.02)
   W.update(f.x, f.z)
   if fc % 8 == 1:
    S.update_palette(tg)
   ox = f.x
   oy = f.y
   oz = f.z
   ev = f.step(dt, pin, rin, dthr, brake, tg)
   dist += ((f.x - ox) ** 2 + (f.z - oz) ** 2) ** 0.5
   crash = None
   if ev:
    kind = ev[0]
    if kind == 'land':
     sk = ev[1]
     if f.air_t > 6.0:
      bonus = 50 + int((sp.sink_lim - sk) * 5) + (100 if ev[2] else 0)
      if bonus < 20:
       bonus = 20
      score += bonus
      toast_msg = ('SMOOTH +%d' if sk < sp.sink_lim * 0.3 else 'LANDED +%d') % bonus
      toast_t = 50
      hw.flash(hw.GREEN, 25)
     f.air_t = 0.0
     parked = 0.0
     landings += 1
    elif kind == 'bounce':
     toast_msg = 'BOUNCE!'
     toast_t = 25
    elif kind == 'liftoff':
     toast_msg = 'AIRBORNE'
     toast_t = 30
    elif kind == 'crash':
     crash = (ev[1], ev[2])
   if crash is None and W.hit(f.x, f.y, f.z):
    crash = ('COLLISION', 'ground')
   if f.on_ground and f.v < 0.8 and (f.thr < 0.05):
    parked += dt
    if parked > 2.0 and parked < 30.0:
     parked = 99.0
     score += 50
     toast_msg = 'PARKED +50'
     toast_t = 45
     hw.flash(hw.GREEN, 15)
   elif f.v > 3:
    parked = 0.0
   if crash is not None:
    crash_why = crash[0]
    hw.flash(hw.ORANGE if crash[1] == 'ground' else hw.CYAN, 40)
    boom = Boom(sp, f, crash[1], gf)
    d = 26.0 * sp.size
    bx = f.x - sin(f.h) * d
    bz = f.z - cos(f.h) * d
    by = f.y + 9.0 * sp.size
    g = gf(bx, bz)
    if by < (g if g > 0 else 0.0) + 4.0:
     by = (g if g > 0 else 0.0) + 4.0
    cam = (bx, by, bz, f.h, -0.22)
    continue
   if fc % 5 == 0:
    terr = 0
    if not f.on_ground and f.v > 20 and (f.agl < 450):
     lk = f.v * 3.0
     climb = sin(f.gam + f.gg)
     for dd in (0.4, 0.75, 1.0):
      g = gf(f.x + sin(f.h) * lk * dd, f.z + cos(f.h) * lk * dd)
      if g > 0.0 and g + 10.0 > f.y + climb * lk * dd:
       terr = 1
       break
   if f.stall or terr or (not f.on_ground and f.agl < 70 and (f.sink > sp.sink_lim)):
    hw.flash(hw.RED, 2)
   res = W.ring_step(ox, oy, oz, f.x, f.y, f.z, f.h, 0.0 if f.on_ground else dt)
   if res > 0:
    score += res
    toast_msg = 'RING +%d' % res
    toast_t = 30
    hw.flash(hw.GOLD, 10)
   G.reset_lines()
   inv = 1.0 / (lod * lod)
   p = f.p
   ap = p if p > 0 else -p
   ck = 1.1 if ap < 0.55 else 3.0
   sk = f.shake * 0.01
   jx = (sin(fc * 2.9) + sin(fc * 5.3)) * sk
   jy = (sin(fc * 3.7) + sin(fc * 6.1)) * sk
   if view == 1:
    cx = f.x
    cy = f.y + sp.ride + sp.eye * 0.55
    cz = f.z
    chd = f.h
    cpt = p + jy
    crl = f.r + jx
   else:
    k = dts * CAM_LAG
    cam_h += (f.h - cam_h) * (k if k < 1 else 1.0)
    d = (CHASE_D if view == 0 else FAR_D) * sp.size
    hh = (CHASE_H if view == 0 else FAR_H) * sp.size
    cx = f.x - sin(cam_h) * d
    cz = f.z - cos(cam_h) * d
    cy = f.y + sp.ride + hh
    if f.agl < 60.0:
     g = gf(cx, cz)
     if g < 0.0:
      g = 0.0
     if cy < g + 3.0:
      cy = g + 3.0
    chd = cam_h
    k = dts * 5.0
    kk = k if k < 1 else 1.0
    cpf += ((-0.2 if view == 0 else -0.28) + p * 0.35 - cpf) * kk
    crf += (f.r * 0.4 - crf) * kk
    cpt = cpf + jy
    crl = crf + jx
   tfH = make_view(cx, cy - PLATEAU, cz, chd, cpt, crl)
   tf = make_view(cx, cy, cz, chd, cpt, crl)
   up = (-sin(crl) * cos(cpt), cos(crl) * cos(cpt), sin(cpt))
   S.draw(tf, cx, cy, cz, up[0], up[1], up[2])
   W.draw_world(tf, tfH, cx, cz, chd, fc, inv, ck, lod)
   W.draw_ring(tf, cx, cz, fc)
   if view != 1:
    draw_plane(tf, sp, f.x, f.y, f.z, f.h, p, f.r, f.thr, fc, f.gear, f.gl)
   rd = (f.x * f.x + f.z * f.z) ** 0.5
   UI.hud(f, sp, fc, score, view == 1, abs(f.x) < RWY_HW and abs(f.z) < RWY_HL, up, f.agl, terr, rd)
   UI.ring_marker(tf, W.ring, f.x, f.y, f.z, fc)
   if toast_t > 0:
    toast_t -= 1
    UI.toast(toast_msg)
   hw.fx_update()
   hw.present()
   hw.pace(t0)
   memerr = 0
  except MemoryError:
   gc.collect()
   memerr += 1
   if memerr > 6:
    raise
   last = time.ticks_ms()
def error_screen(e):
 try:
  sys.print_exception(e)
 except Exception:
  pass
 msg = type(e).__name__ + ': ' + str(e)
 hw.fx_off()
 hw.wait_release(hw.A)
 while True:
  t0 = time.ticks_ms()
  hw.poll()
  hw.clear(hw.BLACK)
  hw.text('FLIGHT SIM ERROR', 4, 4, hw.RED)
  y = 20
  for i in range(0, min(len(msg), 20 * 9), 20):
   hw.text(msg[i:i + 20], 4, y, hw.WHITE)
   y += 10
  hw.text('A: back to menu', 4, 116, hw.GREY)
  hw.present()
  if hw.A.is_pressed:
   break
  hw.pace(t0)
 hw.wait_release(hw.A)
def main():
 best = load_best()
 sel = 0
 air = not START_ON_RUNWAY
 try:
  while True:
   try:
    sel, air = title(best, sel, air)
    reason, score, stats = fly(PLANES[sel], not air)
    if score > best:
     best = score
     save_best(best)
    UI.end_screen(reason, score, best, stats)
   except Exception as e:
    error_screen(e)
 finally:
  hw.fx_off()
main()
