# TriDrive - drive a fast car over a 3D triangle landscape (Thumby, black and white)
# A gas  B brake/reverse  L/R steer  UP nitro  DOWN drift  A+B menu
# One file, kept compact so the Thumby can compile it in its memory.
import micropython
import thumby, math, random, gc
from array import array
from time import ticks_ms, ticks_diff
try:
  import machine
  machine.freq(200000000)
except Exception:
  pass
D = thumby.display
GRAY = 0
D.setFPS(40)
def font(big):
  try:
    if big: D.setFont("/lib/font5x7.bin", 5, 7, 1)
    else: D.setFont("/lib/font3x5.bin", 3, 5, 1)
  except Exception:
    pass
font(0)
BUF = D.display.buffer
SHD = bytearray(360)
def bufs():
  pass
bA = thumby.buttonA; bB = thumby.buttonB; bU = thumby.buttonU
bD = thumby.buttonD; bL = thumby.buttonL; bR = thumby.buttonR
sin = math.sin; cos = math.cos; sqrt = math.sqrt
atan2 = math.atan2; floor = math.floor; PI = math.pi
CS = 32.0
HM = 280
HS = HM / 256
WORLD = 2048.0
H = bytearray(4096)
SH = bytearray(4096)
OPTS = (("CAM", ("CHASE", "FAR", "HOOD")),
    ("LOOK", ("SHADE", "WIRE")), ("GRAV", ("EARTH", "MOON", "MARS", "HEAVY")),
    ("VIEW", ("NEAR", "MID", "FAR")), ("SPEED", ("FAST", "TURBO")))
SET = [9, 0, 0, 0, 1, 0]
SPDS = ((85, 30, 13), (140, 40, 28))
GRAVS = (9.8, 1.62, 3.7, 19.6)
RADS = (3, 4, 6)
def gen(seed):
  D.fill(0); font(0); D.drawText("BUILDING LAND", 10, 17, 1); D.update()
  random.seed(seed)
  gc.collect()
  for k in range(4096): H[k] = 0; SH[k] = 0
  for L, amp, ridge in ((4, 0.55, 0), (8, 0.6, 1), (16, 0.55, 0), (32, 0.22, 0)):
    lat = bytearray(random.getrandbits(8) for _ in range(L * L))
    st = 64 // L
    w = [(k / st) * (k / st) * (3 - 2 * k / st) for k in range(st)]
    for i in range(64):
      a = (i // st) * L; a1 = ((i // st + 1) % L) * L; ti = w[i % st]
      for j in range(64):
        b = j // st; b1 = (b + 1) % L; tj = w[j % st]
        v0 = lat[a + b] + (lat[a1 + b] - lat[a + b]) * ti
        v = v0 + (lat[a + b1] + (lat[a1 + b1] - lat[a + b1]) * ti - v0) * tj
        if ridge: v = 255 - abs(2 * v - 255)
        k = i * 64 + j
        a2 = (H[k] << 8) + SH[k] + int(v * amp * 100)
        H[k] = a2 >> 8; SH[k] = a2 & 255
    del lat
  lo = 65535; hi = 0
  for k in range(4096):
    a2 = (H[k] << 8) + SH[k]
    lo = min(lo, a2); hi = max(hi, a2)
  sc = 1.0 / (hi - lo)
  for k in range(4096):
    t = ((H[k] << 8) + SH[k] - lo) * sc
    H[k] = int(107 * t * (0.45 + 0.55 * t))
  erode(16)
  make_peaks()
  make_ramps()
  lx, ly, lz = 0.667, 0.538, 0.516
  for i in range(64):
    i1 = ((i + 1) & 63) << 6; i0 = i << 6
    for j in range(64):
      j1 = (j + 1) & 63
      h00 = H[i0 + j]; h10 = H[i1 + j]; h01 = H[i0 + j1]; h11 = H[i1 + j1]
      s = 0
      cv = (H[(i0 - 64) & 4095 | j] + H[i1 + j] + H[i0 + ((j - 1) & 63)] + H[i0 + j1]) - 4 * h00
      for n, (gx, gy) in enumerate((((h10 - h00) * HS / CS, (h11 - h10) * HS / CS),
                     ((h11 - h01) * HS / CS, (h01 - h00) * HS / CS))):
        d = (lz - gx * lx - gy * ly) / sqrt(gx * gx + gy * gy + 1)
        lv = 1 if d < 0.3 else 2 if d < 0.45 else 3 if d < 0.54 else 4 if d < 0.7 else 5
        r = random.getrandbits(3)
        if r == 0 and lv > 1: lv -= 1
        elif r == 1 and lv < 5: lv += 1
        if cv > 24 and lv > 1: lv -= 1
        elif cv < -24 and lv < 5: lv += 1
        if h00 + h11 + (h01 if n else h10) > 420: lv = 6
        s |= lv << (3 * n)
      SH[i0 + j] = s
  for rp in RAMPS:
    i, j, dx, dy = rp[6], rp[7], rp[3], rp[4]
    xs = [i + dx * k - dy * m for k in (0, 2) for m in (-1, 1)]
    ys = [j + dy * k + dx * m for k in (0, 2) for m in (-1, 1)]
    for ci in range(min(xs), max(xs)):
      for cj in range(min(ys), max(ys)):
        SH[((ci & 63) << 6) | (cj & 63)] = 63
  gc.collect()
def erode(talus):
  for k in range(4096):
    h = H[k]
    for n in (((k + 64) & 4095), (k & 4032) | ((k + 1) & 63)):
      d = h - H[n]
      if d > talus:
        m = (d - talus) >> 1; h -= m; H[n] += m
      elif d < -talus:
        m = (-d - talus) >> 1; h += m; H[n] -= m
    H[k] = h
PEAKS = []
def make_peaks():
  del PEAKS[:]
  tries = 0
  while len(PEAKS) < 8 and tries < 300:
    tries += 1
    i = random.getrandbits(6); j = random.getrandbits(6); ok = True
    for p in PEAKS:
      if abs(((p[0] - i + 32) & 63) - 32) < 12 and abs(((p[1] - j + 32) & 63) - 32) < 12:
        ok = False; break
    if not ok: continue
    rr = 3 + random.getrandbits(2); nr = 3 + random.getrandbits(1) * 2
    ph = random.random() * 6.3; base = H[(i << 6) | j]
    top = min(255, base + 55 + random.getrandbits(5))
    for di in range(-rr, rr + 1):
      for dj in range(-rr, rr + 1):
        d = sqrt(di * di + dj * dj)
        if d >= rr: continue
        f = 1.0 if d == 0 else (1 - d / rr) ** 1.1 * (1 - 0.35 * d / rr * (0.5 - 0.5 * cos(nr * atan2(di, dj) + ph)))
        k = (((i + di) & 63) << 6) | ((j + dj) & 63)
        H[k] = max(H[k], int(base + (top - base) * f))
    PEAKS.append((i, j))
RAMPS = []
def make_ramps():
  del RAMPS[:]
  rise = int(20 / HS); flat = int(14 / HS); tries = 0
  while len(RAMPS) < 22 and tries < 1500:
    tries += 1
    i = random.getrandbits(6); j = random.getrandbits(6)
    dx, dy = ((1, 0), (-1, 0), (0, 1), (0, -1))[random.getrandbits(2)]
    ok = True
    for rp in RAMPS:
      if abs(((rp[6] - i + 32) & 63) - 32) < 7 and abs(((rp[7] - j + 32) & 63) - 32) < 7:
        ok = False; break
    if not ok: continue
    vs = [(((i + dx * k - dy * m) & 63) << 6) | ((j + dy * k + dx * m) & 63)
       for k in range(5) for m in (-1, 0, 1)]
    hs = [H[v] for v in vs]
    base = min(hs)
    if max(hs) - base > flat or base + rise > 255: continue
    for n in range(15):
      k = n // 3
      H[vs[n]] = base + (rise // 2 if k == 1 else rise if k == 2 else 0)
    lx = (i + 2 * dx) * CS; ly = (j + 2 * dy) * CS
    RAMPS.append([(lx + dx * 45) % WORLD, (ly + dy * 45) % WORLD,
           (base + rise) * HS + 12.0, dx, dy, 0.0, i, j])
NEARR = []
def update_near(dt):
  lst = []
  for r in RAMPS:
    if r[5] > 0: r[5] -= dt
    dx = wrapd(r[0] - C.x); dy = wrapd(r[1] - C.y)
    d = dx * dx + dy * dy
    if d < 90000: lst.append((d, r))
  lst.sort(key=lambda e: e[0])
  NEARR.clear()
  for e in lst[:3]: NEARR.append(e[1])
def setbas(x, y, z, a, b, c):
  B = BAS
  B[0] = int((x - CAMX) * 16); B[1] = int((y - CAMY) * 16); B[2] = int((z - CAMZ) * 16)
  for k in range(3): B[3 + k] = int(a[k]); B[6 + k] = int(b[k]); B[9 + k] = int(c[k])
def rings():
  for r in NEARR:
    if r[5] > 0: continue
    dx = wrapd(r[0] - C.x); dy = wrapd(r[1] - C.y); dz = r[2] - C.z - 0.8
    if dx * dx + dy * dy + dz * dz < 49:
      r[5] = 15.0; STATS[1] += 100; say("RING +100"); continue
    setbas(C.x + dx, C.y + dy, r[2], (r[4] * 1024, -r[3] * 1024, 0), UP, (r[3] * 1024, r[4] * 1024, 0))
    pmodel(26, 20, MB + 26)
    lines(MB + 26, 20, 1)
def ground(x, y):
  fx = x / CS; fy = y / CS
  i = int(floor(fx)); j = int(floor(fy)); u = fx - i; v = fy - j
  i0 = (i & 63) << 6; i1 = ((i + 1) & 63) << 6; j0 = j & 63; j1 = (j + 1) & 63
  h00 = H[i0 + j0]; h10 = H[i1 + j0]; h01 = H[i0 + j1]; h11 = H[i1 + j1]
  if u > v: gx = h10 - h00; gy = h11 - h10
  else: gx = h11 - h01; gy = h01 - h00
  return (h00 + gx * u + gy * v) * HS, gx * HS / CS, gy * HS / CS
NEAR = 0.5
FOC = 44.0
PAT = b'\x00\x00\x00\x00\x01\x00\x10\x00\x11\x00\x44\x00\x11\x44\x11\x44\x55\x22\xaa\x88\x55\xaa\x55\xaa\x77\xdd\x77\xdd\x33\x33\x33\x33'
PATS = bytes(32)
HZT = b'\x01\x02\x03\x04\x04\x04\x06\x07'
YB = bytearray(72)
EF = bytearray(1)
TOP = array('H', range(72)); BOT = array('H', range(72))
NV = 660; MB = 600
SXA = array('H', range(NV)); SYA = array('H', range(NV)); ZF = bytearray(NV)
CXA = array('H', range(NV)); CYA = array('H', range(NV)); CZA = array('H', range(NV))
RZ = array('H', range(2048))
for _k in range(2048): RZ[_k] = int(FOC * 4096 / max(_k, 8))
CAMI = array('i', range(15)); BAS = array('i', range(12))
OFF = bytearray(0); NOFF = 0; R = 9; W = 20
CAMX = CAMY = CAMZ = 0.0; SYW = 0.0; CYW = 1.0; SP = 0.0; CP = 1.0
CYH = 20.0; YAW = 0.0
CLV = bytearray(4)
OUTL = bytearray(2)
NQ = array('H', range(80))
FYA = array('h', range(24)); FLV = bytearray(24)
def build_off(r):
  global OFF, NOFF, R, W
  lst = sorted((di * di + dj * dj, di, dj) for di in range(-r, r + 1) for dj in range(-r, r + 1)
        if di * di + dj * dj <= r * r + r)
  NOFF = len(lst); R = r; W = 2 * r + 2
  OFF = bytearray(4 * NOFF)
  for k in range(NOFF):
    d, di, dj = lst[k]; dd = sqrt(d)
    lim = 128 if dd < 1.8 else int((42 + math.degrees(math.asin(min(1.0, 1.2 / dd)))) * 256 / 360)
    OFF[4 * k:4 * k + 4] = bytes((di + 128, dj + 128, int(atan2(di, dj) * 128 / PI) & 255, min(128, lim)))
  del lst
  gc.collect()
def set_cam(x, y, z, yaw, pitch):
  global CAMX, CAMY, CAMZ, SYW, CYW, SP, CP, YAW
  CAMX = x; CAMY = y; CAMZ = z; YAW = yaw
  SYW = sin(yaw); CYW = cos(yaw); SP = sin(pitch); CP = cos(pitch)
  ci = int(floor(x / CS)); cj = int(floor(y / CS))
  for k, v in enumerate((ci, cj, R, W, (x - ci * CS) * 16, (y - cj * CS) * 16, SYW * 1024, CYW * 1024,
             SP * 1024, CP * 1024, CYH, z * 16, HM, CS * 16, CP * 65536 / FOC)):
    CAMI[k] = int(v)
@micropython.viper
def vproj(px: int, py: int, pz: int, k: int):
  cp = ptr32(CAMI); rz = ptr16(RZ)
  s = cp[6]; c = cp[7]; sp = cp[8]; cq = cp[9]
  xr = (px * c - py * s) >> 10
  zz = (px * s + py * c) >> 10
  Z = (zz * cq - pz * sp) >> 10
  Y = (pz * cq + zz * sp) >> 10
  ptr16(CXA)[k] = xr + 32768; ptr16(CYA)[k] = Y + 32768; ptr16(CZA)[k] = Z + 32768
  f = 0
  if Z < 8:
    f = 1; Z = 8
  if Z > 2047:
    if Z > 16383: Z = 16383
    q = int(rz[Z >> 3]) >> 3
  else:
    q = int(rz[Z])
  X = 36 + ((xr * q) >> 12)
  V = cp[10] - ((Y * q) >> 12)
  if X < -1000: X = -1000
  if X > 1000: X = 1000
  if V < -1000: V = -1000
  if V > 1000: V = 1000
  ptr16(SXA)[k] = X + 2048; ptr16(SYA)[k] = V + 2048; ptr8(ZF)[k] = f
@micropython.viper
def project():
  cp = ptr32(CAMI); h = ptr8(H); yb = ptr8(YB)
  ci = cp[0]; cj = cp[1]; r = cp[2]; w = cp[3]; fu = cp[4]; fv = cp[5]; cz = cp[11]; hm = cp[12]; cu = cp[13]
  x = 0
  while x < 72:
    yb[x] = 40; x += 1
  a = 0
  while a < w:
    gi = ((ci - r + a) & 63) << 6
    b = 0
    while b < w:
      vproj((a - r) * cu - fu, (b - r) * cu - fv, ((int(h[gi | ((cj - r + b) & 63)]) * hm) >> 4) - cz, a * w + b)
      b += 1
    a += 1
@micropython.viper
def pmodel(m0: int, n: int, base: int):
  md = ptr8(MODEL); bs = ptr32(BAS)
  k = 0
  while k < n:
    i = (m0 + k) * 3
    X = int(md[i]) - 128; Y = int(md[i + 1]) - 128; Z = int(md[i + 2]) - 128
    vproj(bs[0] + ((bs[3] * X + bs[6] * Y + bs[9] * Z) >> 10),
       bs[1] + ((bs[4] * X + bs[7] * Y + bs[10] * Z) >> 10),
       bs[2] + ((bs[5] * X + bs[8] * Y + bs[11] * Z) >> 10), base + k)
    k += 1
@micropython.viper
def edge(x0: int, y0: int, x1: int, y1: int):
  tp = ptr16(TOP); bt = ptr16(BOT); yb = ptr8(YB); buf = ptr8(BUF); sd = ptr8(SHD)
  md = int(ptr8(EF)[0])
  if x0 > x1:
    t = x0; x0 = x1; x1 = t
    t = y0; y0 = y1; y1 = t
  if x1 < 0 or x0 > 71: return
  dx = x1 - x0
  dy = y1 - y0; uy = 1
  if dy < 0:
    dy = 0 - dy; uy = 0 - 1
  err = dx - dy; c = dx
  if dy > dx: c = dy
  while c >= 0:
    if x0 > 71: break
    if x0 >= 0:
      if md < 2:
        v = y0 + 1024
        if v < int(tp[x0]): tp[x0] = v
        if v > int(bt[x0]): bt[x0] = v
      if md and y0 >= 0 and y0 < 40:
        if md == 2 or y0 < int(yb[x0]):
          i = (y0 >> 3) * 72 + x0; m = 1 << (y0 & 7)
          buf[i] = int(buf[i]) | m; sd[i] = int(sd[i]) & (m ^ 0xFF)
    e2 = err + err
    if e2 > 0 - dy:
      err -= dy; x0 += 1
    if e2 < dx:
      err += dx; y0 += uy
    c -= 1
@micropython.viper
def fill(xa: int, xb: int, le: int):
  buf = ptr8(BUF); sd = ptr8(SHD); yb = ptr8(YB); pt = ptr8(PAT); ps = ptr8(PATS); tp = ptr16(TOP); bt = ptr16(BOT)
  lv = le & 28; uy = le & 0x1000; ter = le & 0x9000
  x = xa
  while x <= xb:
    a = int(tp[x]) - 1024; b = int(bt[x]) - 1024
    c = 39
    if uy: c = int(yb[x]) - 1
    if b > c: b = c
    if a < 0: a = 0
    if a <= b:
      q = int(pt[lv | (x & 3)]); r = int(ps[lv | (x & 3)])
      i = (a >> 3) * 72 + x; j = (b >> 3) * 72 + x
      m = (0xFF << (a & 7)) & 0xFF
      while i <= j:
        if i == j: m = m & (0xFF >> (7 - (b & 7)))
        o = int(buf[i])
        if ter:
          buf[i] = o | (q & m); sd[i] = int(sd[i]) | (r & m & (o ^ 0xFF))
        else:
          buf[i] = (o & (m ^ 0xFF)) | (q & m); sd[i] = (int(sd[i]) & (m ^ 0xFF)) | (r & m)
        i += 72; m = 0xFF
      if ter and a < int(yb[x]): yb[x] = a
    x += 1
@micropython.viper
def tri(ia: int, ib: int, ic: int, le: int):
  sx = ptr16(SXA); sy = ptr16(SYA); zf = ptr8(ZF); tp = ptr16(TOP); bt = ptr16(BOT)
  if int(zf[ia]) | int(zf[ib]) | int(zf[ic]): return
  x0 = int(sx[ia]) - 2048; y0 = int(sy[ia]) - 2048
  x1 = int(sx[ib]) - 2048; y1 = int(sy[ib]) - 2048
  x2 = int(sx[ic]) - 2048; y2 = int(sy[ic]) - 2048
  if (le & 0x2000) == 0:
    if (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0) > 0: return
  xa = x0; xb = x0; ya = y0; yz = y0
  if x1 < xa: xa = x1
  if x2 < xa: xa = x2
  if x1 > xb: xb = x1
  if x2 > xb: xb = x2
  if xb < 0 or xa > 71: return
  if xa < 0: xa = 0
  if xb > 71: xb = 71
  x = xa
  while x <= xb:
    tp[x] = 0xFFFF; bt[x] = 0; x += 1
  if y1 < ya: ya = y1
  if y2 < ya: ya = y2
  if y1 > yz: yz = y1
  if y2 > yz: yz = y2
  ef = ptr8(EF); ef[0] = 0
  if (le & 0x300) and yz - ya > 4: ef[0] = 1
  edge(x0, y0, x1, y1); edge(x1, y1, x2, y2); edge(x2, y2, x0, y0)
  fill(xa, xb, le)
@micropython.viper
def cells(ya: int, far: int, wire: int, n: int):
  off = ptr8(OFF); sh = ptr8(SH); cp = ptr32(CAMI); yb = ptr8(YB); buf = ptr8(BUF); sd = ptr8(SHD)
  hzt = ptr8(HZT)
  ci = cp[0]; cj = cp[1]; r = cp[2]; w = cp[3]; fu = cp[4]; fv = cp[5]; cu = cp[13]
  hz = int(ptr8(OUTL)[1])
  k = 0; m = n * 4
  while k < m:
    d = (int(off[k + 2]) - ya) & 255; lm = int(off[k + 3])
    di = int(off[k]) - 128; dj = int(off[k + 1]) - 128
    k += 4
    if d > lm and d < 256 - lm: continue
    s = int(sh[(((ci + di) & 63) << 6) | ((cj + dj) & 63)])
    la = s & 7; lb = (s >> 3) & 7
    if wire:
      la = 0; lb = 0
    ed = 0x1300; dd = di * di + dj * dj
    if dd >= far:
      ed = 0x1000
      if la == 0: la = 1
      if lb == 0: lb = 1
    if dd >= hz:
      la = int(hzt[la]); lb = int(hzt[lb])
    i0 = (di + r) * w + dj + r
    if fu - di * cu > fv - dj * cu:
      tri(i0, i0 + w, i0 + w + 1, ed | (la << 2))
      tri(i0, i0 + w + 1, i0 + 1, ed | (lb << 2))
    else:
      tri(i0, i0 + w + 1, i0 + 1, ed | (lb << 2))
      tri(i0, i0 + w, i0 + w + 1, ed | (la << 2))
  x = 0
  while x < 72:
    y = int(yb[x])
    if y < 40:
      i = (y >> 3) * 72 + x; m = 1 << (y & 7)
      buf[i] = int(buf[i]) | m; sd[i] = int(sd[i]) & (m ^ 0xFF)
    x += 1
@micropython.viper
def lines(base: int, n: int, which: int):
  sx = ptr16(SXA); sy = ptr16(SYA); zf = ptr8(ZF); el = ptr8(CAREB)
  if which: el = ptr8(RINGE)
  ptr8(EF)[0] = 2; k = 0
  while k < n * 2:
    ia = base + int(el[k]); ib = base + int(el[k + 1]); k += 2
    if (int(zf[ia]) | int(zf[ib])) & 1: continue
    edge(int(sx[ia]) - 2048, int(sy[ia]) - 2048, int(sx[ib]) - 2048, int(sy[ib]) - 2048)
@micropython.viper
def clip1(a: int, b: int, c: int, lv: int):
  qx = ptr16(CXA); qy = ptr16(CYA); qz = ptr16(CZA); sx = ptr16(SXA); sy = ptr16(SYA)
  rz = ptr16(RZ); cl = ptr8(CLV); cyh = ptr32(CAMI)[10]
  n = 0; k = 0
  while k < 3:
    p = a; q = b
    if k == 1:
      p = b; q = c
    if k == 2:
      p = c; q = a
    k += 1
    pz = int(qz[p]) - 32768; qq = int(qz[q]) - 32768
    if pz >= 8:
      sx[650 + n] = sx[p]; sy[650 + n] = sy[p]; cl[n] = 1; n += 1
    if ((pz - 8) ^ (qq - 8)) < 0:
      dz = qq - pz; nu = 8 - pz
      if dz < 0:
        dz = 0 - dz; nu = 0 - nu
      if dz > 16383: dz = 16383
      if dz > 2047: r = int(rz[dz >> 3]) >> 3
      else: r = int(rz[dz])
      t = (nu * r * 1490) >> 16
      if t > 4096: t = 4096
      if t < 0: t = 0
      px = int(qx[p]) - 32768; py = int(qy[p]) - 32768
      X = 36 + (((px + (((int(qx[q]) - 32768 - px) * t) >> 12)) * 11) >> 1)
      V = cyh - (((py + (((int(qy[q]) - 32768 - py) * t) >> 12)) * 11) >> 1)
      if X < -999: X = -999
      if X > 999: X = 999
      if V < -999: V = -999
      if V > 999: V = 999
      sx[650 + n] = X + 2048; sy[650 + n] = V + 2048; cl[n] = 0; n += 1
  if n < 3: return
  zf = ptr8(ZF); ol = int(ptr8(OUTL)[0]); ptr8(EF)[0] = 1
  k = 0; j = n - 1
  while k < n:
    zf[650 + k] = 0
    if ol and (int(cl[j]) | int(cl[k])):
      edge(int(sx[650 + j]) - 2048, int(sy[650 + j]) - 2048, int(sx[650 + k]) - 2048, int(sy[650 + k]) - 2048)
    j = k; k += 1
  k = 1
  while k < n - 1:
    tri(650, 650 + k, 651 + k, 0xA000 | (lv << 2)); k += 1
@micropython.viper
def nearscan(wire: int) -> int:
  off = ptr8(OFF); sh = ptr8(SH); cp = ptr32(CAMI); zf = ptr8(ZF); nq = ptr16(NQ)
  qx = ptr16(CXA); qy = ptr16(CYA); qz = ptr16(CZA)
  ci = cp[0]; cj = cp[1]; r = cp[2]; w = cp[3]; m = 40 - cp[10]
  cnt = 0; k = 0
  while k < 36:
    di = int(off[k]) - 128; dj = int(off[k + 1]) - 128; k += 4
    i0 = (di + r) * w + dj + r; i1 = i0 + w
    s = 0
    if wire == 0: s = int(sh[(((ci + di) & 63) << 6) | ((cj + dj) & 63)])
    t = 0
    while t < 2:
      a = i0; b = i1; c = i1 + 1; lv = s & 7
      if t == 1:
        b = i1 + 1; c = i0 + 1; lv = (s >> 3) & 7
      t += 1
      fa = int(zf[a]); fb = int(zf[b]); fc = int(zf[c])
      if (fa | fb | fc) == 0 or (fa & fb & fc) != 0: continue
      xa = int(qx[a]) - 32768; xb = int(qx[b]) - 32768; xc = int(qx[c]) - 32768
      za = int(qz[a]) - 32768; zb = int(qz[b]) - 32768; zc = int(qz[c]) - 32768
      ya = int(qy[a]) - 32768; yb = int(qy[b]) - 32768; yc = int(qy[c]) - 32768
      if 44 * xa + 36 * za < 0 and 44 * xb + 36 * zb < 0 and 44 * xc + 36 * zc < 0: continue
      if 36 * za - 44 * xa < 0 and 36 * zb - 44 * xb < 0 and 36 * zc - 44 * xc < 0: continue
      if 44 * ya + m * za < 0 and 44 * yb + m * zb < 0 and 44 * yc + m * zc < 0: continue
      if cnt < 20:
        nq[cnt * 4] = a; nq[cnt * 4 + 1] = b; nq[cnt * 4 + 2] = c; nq[cnt * 4 + 3] = lv
        cnt += 1
  return cnt
@micropython.viper
def farscan(x: int, d0: int) -> int:
  cp = ptr32(CAMI); h = ptr8(H); sh = ptr8(SH); rz = ptr16(RZ); yb = ptr8(YB)
  fy = ptr16(FYA); fl = ptr8(FLV)
  top = int(yb[x])
  if int(yb[x + 1]) > top: top = int(yb[x + 1])
  if top <= 0: return 0
  ci = cp[0]; cj = cp[1]; fu = cp[4]; fv = cp[5]; s = cp[6]; c = cp[7]; sp = cp[8]; cq = cp[9]
  cyh = cp[10]; cz = cp[11]; hm = cp[12]
  kx = ((x + x - 71) * cp[14]) >> 1
  rx = s * 4 + ((kx * c) >> 14); ry = c * 4 - ((kx * s) >> 14)
  zz = d0; st = 512; occ = 8; n = 0; z1 = d0 + 2048
  while zz < 12000:
    zc = zz
    X = fu + ((zz * rx) >> 12); Y = fv + ((zz * ry) >> 12)
    gi = ci + (X >> 9); gj = cj + (Y >> 9); ax = X & 511; ay = Y & 511
    i0 = (gi & 63) << 6; i1 = ((gi + 1) & 63) << 6; j0 = gj & 63; j1 = (gj + 1) & 63
    hA = int(h[i0 | j0]) * (512 - ax) + int(h[i1 | j0]) * ax
    hB = int(h[i0 | j1]) * (512 - ax) + int(h[i1 | j1]) * ax
    pz = ((((hA * (512 - ay) + hB * ay) >> 14) * hm) >> 8) - cz
    Z = (zz * cq - pz * sp) >> 10
    zz += st
    if zz >= z1: st = 1024
    if zz >= 7500: st = 2048
    if Z < 64: continue
    if Z > 2047:
      if Z > 16383: Z = 16383
      q = int(rz[Z >> 3]) >> 3
    else:
      q = int(rz[Z])
    y = cyh - ((((pz * cq + zc * sp) >> 10) * q) >> 12)
    if y < top:
      lv = int(sh[i0 | j0]) & 7
      if lv == 0: lv = 1
      if lv == 7: lv = 5
      if zc > 7000: lv = (lv + 4) >> 1
      fy[n] = y + 1024; fl[n] = lv | occ; n += 1; top = y; occ = 0
      if top <= 0 or n >= 24: break
    else:
      occ = 8
  return n
@micropython.viper
def farfill(x: int, n: int):
  yb = ptr8(YB); buf = ptr8(BUF); sd = ptr8(SHD); pt = ptr8(PAT); ps = ptr8(PATS); fy = ptr16(FYA); fl = ptr8(FLV)
  top = int(yb[x]); t0 = top; k = 0
  while k < n:
    y = int(fy[k]) - 1024; lv = int(fl[k]); k += 1
    if y >= top: continue
    e = ((lv & 7) << 2) | (x & 3); mb = int(pt[e]); ms = int(ps[e]); yy = y
    if yy < 0: yy = 0
    while yy < top:
      i = (yy >> 3) * 72 + x; m = 1 << (yy & 7)
      buf[i] = int(buf[i]) | (mb & m); sd[i] = int(sd[i]) | (ms & m)
      yy += 1
    if (lv & 8) and y >= 0:
      i = (y >> 3) * 72 + x; m = 1 << (y & 7)
      buf[i] = int(buf[i]) | m; sd[i] = int(sd[i]) & (m ^ 0xFF)
    top = y
  if top < 0: top = 0
  if top < t0:
    i = (top >> 3) * 72 + x; m = 1 << (top & 7)
    buf[i] = int(buf[i]) | m; sd[i] = int(sd[i]) & (m ^ 0xFF)
  yb[x] = top
@micropython.viper
def farland(d0: int):
  x = 0
  while x < 72:
    n = farscan(x, d0)
    if n:
      farfill(x, n); farfill(x + 1, n)
    x += 2
DIG = b'\x1f\x11\x1f\x12\x1f\x10\x1d\x15\x17\x15\x15\x1f\x07\x04\x1f\x17\x15\x1d\x1f\x15\x1d\x01\x01\x1f\x1f\x15\x1f\x17\x15\x1f'
@micropython.viper
def num(t, n: int, x0: int, y0: int):
  tb = ptr8(t); dg = ptr8(DIG); buf = ptr8(BUF); sd = ptr8(SHD)
  w = n * 4 + 1; c = 0
  while c < w:
    x = x0 - 1 + c; col = 0; k = (c - 1) >> 2; r = (c - 1) & 3
    if c > 0 and r < 3: col = int(dg[(int(tb[k]) - 48) * 3 + r]) << 1
    if x >= 0 and x < 72:
      j = 0
      while j < 7:
        y = y0 - 1 + j
        if y >= 0 and y < 40:
          i = (y >> 3) * 72 + x; b = 1 << (y & 7)
          if (col >> j) & 1: buf[i] = int(buf[i]) | b
          else: buf[i] = int(buf[i]) & (b ^ 0xFF)
          sd[i] = int(sd[i]) & (b ^ 0xFF)
        j += 1
    c += 1
def terrain(wire):
  ol = 1
  OUTL[0] = ol; OUTL[1] = 255 if ol else 10
  project()
  n = nearscan(wire) * 4
  for k in range(0, n, 4): clip1(NQ[k], NQ[k + 1], NQ[k + 2], NQ[k + 3])
  cells(int(YAW * 128 / PI) & 255, 17 if ol else 0, wire, NOFF)
  farland((R - 2) * 512)
def w2s(x, y, z):
  dx = x - CAMX; dy = y - CAMY
  if dx > 1024: dx -= WORLD
  elif dx < -1024: dx += WORLD
  if dy > 1024: dy -= WORLD
  elif dy < -1024: dy += WORLD
  dz = z - CAMZ
  xr = dx * CYW - dy * SYW; zf = dx * SYW + dy * CYW
  zz = zf * CP - dz * SP; yy = dz * CP + zf * SP
  if zz < NEAR: return None
  iz = FOC / zz
  return (36 + xr * iz, CYH - yy * iz)
random.seed(7)
SA = bytearray(random.getrandbits(8) for _ in range(7))
SE = bytearray(2 + random.getrandbits(5) for _ in range(7))
@micropython.viper
def stars(ya: int, yo: int):
  sa = ptr8(SA); se = ptr8(SE); yb = ptr8(YB); buf = ptr8(BUF); sd = ptr8(SHD); k = 0
  while k < 7:
    d = ((int(sa[k]) - ya + 128) & 255) - 128
    x = 36 + ((d * 277) >> 8); y = yo - int(se[k]); k += 1
    if x >= 0 and x < 72 and y >= 0:
      if y < int(yb[x]):
        i = (y >> 3) * 72 + x; m = 1 << (y & 7)
        buf[i] = int(buf[i]) | m; sd[i] = int(sd[i]) & (m ^ 0xFF)
def sky(yaw, pitch):
  tp = math.tan(pitch)
  stars(int(yaw * 128 / PI) & 255, int(CYH - FOC * tp))
  d = (2.2 - yaw + PI) % (2 * PI) - PI
  if -0.9 < d < 0.9:
    x = int(36 + FOC * d); y = int(CYH - FOC * (0.42 + tp))
    if not (2 <= x < 70 and y + 3 < YB[x]): return
    D.drawFilledRectangle(x - 1, y - 2, 3, 5, 1); D.drawFilledRectangle(x - 2, y - 1, 5, 3, 1)
    D.drawFilledRectangle(x, y - 2, 3, 4, 0)
MODEL = bytearray(b'\x71\x85\x5f\x8f\x85\x5f\x8f\x85\xa1\x71\x85\xa1\x71\x8f\x5f\x8f\x8f\x5f\x8f\x8c\xa1\x71\x8c\xa1\x74\x96\x6d\x8c\x96\x6d\x8c\x96\x83\x74\x96\x83\x71\x94\x5e\x8f\x94\x5e\x70\x81\x65\x70\x81\x72\x90\x81\x65\x90\x81\x72\x70\x81\x8e\x70\x81\x9b\x90\x81\x8e\x90\x81\x9b\x70\x80\x5f\x90\x80\x5f\x90\x80\xa1\x70\x80\xa1')
RINGE = bytearray()
for _r in (6.0, 5.0):
  for _k in range(10): MODEL.extend(bytes((int(_r * cos(_k * PI / 5) * 16) + 128, int(_r * sin(_k * PI / 5) * 16) + 128, 128)))
for _k in range(10): RINGE.extend(bytes((_k, (_k + 1) % 10, 10 + _k, 10 + (_k + 1) % 10)))
CAREB = b'\x00\x01\x01\x02\x02\x03\x03\x00\x04\x05\x05\x06\x06\x07\x07\x04\x00\x04\x01\x05\x02\x06\x03\x07\x08\x09\x09\x0a\x0a\x0b\x0b\x08\x04\x08\x05\x09\x07\x0b\x06\x0a\x0c\x0d\x0c\x04\x0d\x05\x0e\x0f\x10\x11\x12\x13\x14\x15'
FACEB = b'\x00\x01\x05\x00\x05\x04\x04\x05\x06\x04\x06\x07\x00\x04\x07\x00\x07\x03\x01\x02\x06\x01\x06\x05\x03\x07\x06\x03\x06\x02\x04\x05\x09\x04\x09\x08\x08\x09\x0a\x08\x0a\x0b\x07\x0b\x0a\x07\x0a\x06\x04\x08\x0b\x04\x0b\x07\x05\x06\x0a\x05\x0a\x09'
FACEL = bytes(20)
NCARE = 27; NFACE = 20; UP = (0, 0, 1024); F_NC = 0x2000; F_ST = 0x4000
@micropython.viper
def faces(n: int):
  fb = ptr8(FACEB); fl = ptr8(FACEL); k = 0; f = 0
  while f < n:
    tri(600 + int(fb[k]), 600 + int(fb[k + 1]), 600 + int(fb[k + 2]), 0x6000 | (int(fl[f]) << 2))
    k += 3; f += 1
class Car: pass
C = Car()
PART = []
def respawn(x=None, y=None):
  if x is None:
    best = None
    for _ in range(40):
      x = random.random() * WORLD; y = random.random() * WORLD
      h, gx, gy = ground(x, y)
      sc = h + 30 * (gx * gx + gy * gy)
      if best is None or sc < best[0]: best = (sc, x, y)
    x, y = best[1], best[2]
  C.x = x; C.y = y; C.z = C.gh = ground(x, y)[0]
  C.vx = C.vy = C.vz = C.air = C.spin = C.ux = C.uy = C.vf = C.vs = C.shake = C.sus = C.susv = C.load = C.yr = C.str = C.ax = 0.0
  C.hd = C.camyaw = random.random() * 2 * PI
  C.gr = True; C.nos = C.uz = 1.0; C.camz = C.z + 3
MSG = ["", 0.0]
def say(t, dur=1.2):
  MSG[0] = t; MSG[1] = dur
def dust(x, y, z, n, sp):
  for _ in range(n):
    if len(PART) > 7: PART.pop(0)
    r = random.random
    PART.append([x, y, z, (r() - 0.5) * sp, (r() - 0.5) * sp, r() * sp * 0.5, 0.6 + r() * 0.4])
def clamp(v, a):
  return a if v > a else -a if v < -a else v
def tyre(x):
  x *= 10
  return x / sqrt(1 + x * x)
def physics(dt, gas, brk, left, right, nos, drift):
  g = GRAVS[SET[3]]
  st = (1 if right else 0) - (1 if left else 0)
  if C.gr:
    h, gx, gy = ground(C.x, C.y)
    inv = 1 / sqrt(gx * gx + gy * gy + 1); nx = -gx * inv; ny = -gy * inv; nz = inv
    f0x = sin(C.hd); f0y = cos(C.hd)
    d = f0x * nx + f0y * ny
    fx = f0x - d * nx; fy = f0y - d * ny; fz = -d * nz
    l = 1 / sqrt(fx * fx + fy * fy + fz * fz); fx *= l; fy *= l; fz *= l
    sx = fy * nz - fz * ny; sy = fz * nx - fx * nz; sz = fx * ny - fy * nx
    vf = C.vx * fx + C.vy * fy + C.vz * fz
    vs = C.vx * sx + C.vy * sy + C.vz * sz
    N = max(0.0, g * nz + C.load)
    G = 2.0 * N + 0.5
    vm, eng, na = SPDS[SET[5]]
    a = 0.0
    if gas: a = eng * max(0.0, 1 - vf / vm) if vf > 0 else eng
    if brk: a = -36.0 if vf > 1 else -10.0 if vf > -14 else 0.0
    if drift and vf > 1: a -= 4.0
    a = clamp(a, G)
    lat = sqrt(1.0 - 0.4 * min(1.0, abs(a) / G) ** 2)
    C.ax += (a - C.ax) * min(1.0, 8 * dt)
    Nf = max(0.0, N * 0.55 - C.ax * 0.06); Nr = N - Nf
    if nos and C.nos > 0:
      a += na; C.nos = max(0.0, C.nos - dt * 0.35)
    a -= g * fz + 0.0012 * vf * abs(vf) + (0.3 + 0.01 * abs(vf)) * (1 if vf > 0 else -1) * nz
    if not gas and not brk: a -= vf * 0.2
    vf += a * dt
    C.str += (st * 0.5 / (1 + abs(vf) / 25) - C.str) * min(1.0, 10 * dt)
    if vf > 5:
      u = max(vf, 160 * dt)
      Ff = -2.0 * Nf * lat * tyre((vs + C.yr * 1.3) / u - C.str)
      Fr = -2.0 * Nr * lat * (0.4 if drift else 1) * tyre((vs - C.yr * 1.3) / u)
      vs += (Ff + Fr - g * sz) * dt
      C.yr += (Ff - Fr) * 0.8 * dt
    else:
      vs += (clamp(-vs * 12, G) - g * sz) * dt
      C.yr = vf * C.str / 2.6
    C.hd += C.yr * dt
    C.vx = fx * vf + sx * vs; C.vy = fy * vf + sy * vs; C.vz = fz * vf + sz * vs
    C.vf = vf; C.vs = vs
    k = min(1.0, 12 * dt); tx = nx; ty = ny; tz = nz; sr = 0.0
    if (abs(vs) > 5 or (drift and abs(vf) > 8)) and random.random() < 0.5:
      dust(C.x - f0x * 2, C.y - f0y * 2, C.z + 0.2, 1, 3)
  else:
    C.vz -= g * dt
    v2 = C.vx * C.vx + C.vy * C.vy + C.vz * C.vz
    dr = 1 - 0.0012 * sqrt(v2) * dt
    C.vx *= dr; C.vy *= dr; C.vz *= dr
    C.yr = clamp(C.yr + st * 6 * dt, 6) * (1 - 0.3 * dt)
    C.hd += C.yr * dt; C.spin += C.yr * dt
    C.air += dt
    q = C.vz / v2 if v2 > 25 else 0.0
    k = min(1.0, 2.5 * dt); tx = -q * C.vx; ty = -q * C.vy; tz = 1 - q * C.vz; sr = 0.25
    if nos and C.nos > 0:
      na = SPDS[SET[5]][2] * 0.5
      C.vx += sin(C.hd) * na * dt; C.vy += cos(C.hd) * na * dt; C.nos -= dt * 0.35
  C.ux += (tx - C.ux) * k; C.uy += (ty - C.uy) * k; C.uz += (tz - C.uz) * k
  C.susv += (-70 * (C.sus - sr) - 10 * C.susv) * dt; C.sus += C.susv * dt
  if not nos: C.nos = min(1.0, C.nos + dt * 0.25)
  C.x = (C.x + C.vx * dt) % WORLD; C.y = (C.y + C.vy * dt) % WORLD; C.z += C.vz * dt
  h, gx, gy = ground(C.x, C.y)
  C.gh = h
  inv = 1 / sqrt(gx * gx + gy * gy + 1); nx = -gx * inv; ny = -gy * inv; nz = inv
  vn = C.vx * nx + C.vy * ny + C.vz * nz
  C.load *= max(0.0, 1 - 8 * dt)
  if C.z <= h:
    if not C.gr:
      land(-vn); C.susv += vn * 0.12
    C.z = h
    if vn < 0 or C.gr:
      C.vx -= vn * nx; C.vy -= vn * ny; C.vz -= vn * nz
      if C.gr and vn < 0:
        C.load = min(30.0, C.load - vn / max(dt, 0.005) * 0.5); C.susv += vn * 0.08
    C.gr = True
  elif C.gr:
    if C.z - h > 0.12 or vn > 4.0:
      C.gr = False; C.air = 0.0; C.spin = 0.0
    else:
      C.z = h; C.vx -= vn * nx; C.vy -= vn * ny; C.vz -= vn * nz
      C.load = max(-0.8 * g, C.load - vn / max(dt, 0.005) * 0.5)
  C.sus = max(-0.45, min(0.35, C.sus))
def land(imp):
  loss = 1 - min(0.35, imp * 0.012)
  C.vx *= loss; C.vy *= loss; C.vz *= loss
  C.shake = min(5.0, imp * 0.25)
  if imp > 6: dust(C.x, C.y, C.z + 0.3, 5, 6)
  turns = int((abs(C.spin) + 0.6) / (2 * PI))
  t = str(360 * turns) + " " if turns else ""
  if C.air > 0.7: t += "AIR %.1f" % C.air
  pts = int(C.air * C.air * 25) + turns * 100 if (turns or C.air > 0.7) else 0
  if pts: say(t + " +" + str(pts)); STATS[1] += pts
  elif imp > 22: say("HARD LANDING", 0.8)
  STATS[0] = max(STATS[0], C.air)
STATS = [0.0, 0]
def wrapd(a):
  return (a + 1024) % WORLD - 1024
def camera(dt):
  global CYH
  tgt = C.hd if C.gr or C.vx * C.vx + C.vy * C.vy < 9 else atan2(C.vx, C.vy)
  C.camyaw += ((tgt - C.camyaw + PI) % (2 * PI) - PI) * min(1.0, 5 * dt)
  CYH = 20.0
  if C.shake > 0.05:
    CYH += (random.random() - 0.5) * C.shake; C.shake *= max(0.0, 1 - 6 * dt)
  if SET[1] == 2:
    fx = sin(C.hd); fy = cos(C.hd)
    fz = -(fx * C.ux + fy * C.uy) / max(0.3, C.uz)
    set_cam(C.x + fx * 0.4, C.y + fy * 0.4, C.z + 1.3, C.hd, 0.08 - math.atan(fz))
    return
  dist, hh = ((7.0, 2.6), (13.0, 5.5))[SET[1]]
  dist += min(3.0, sqrt(C.vx * C.vx + C.vy * C.vy) * 0.02)
  cy = C.camyaw
  cx = C.x - sin(cy) * dist; cyy = C.y - cos(cy) * dist
  C.camz += (C.z + hh - C.camz) * min(1.0, 9 * dt)
  gz = ground(cx, cyy)[0] + 1.2
  if C.camz < gz: C.camz = gz
  set_cam(cx, cyy, C.camz, cy, max(0.08, atan2(C.camz - C.z - 0.8, dist) - 0.19))
def draw_car(nos_on):
  ux, uy, uz = C.ux, C.uy, C.uz
  l = 1 / sqrt(ux * ux + uy * uy + uz * uz); ux *= l; uy *= l; uz *= l
  f0x = sin(C.hd); f0y = cos(C.hd)
  d = f0x * ux + f0y * uy
  fx = f0x - d * ux; fy = f0y - d * uy; fz = -d * uz
  l = 1024 / sqrt(fx * fx + fy * fy + fz * fz); fx *= l; fy *= l; fz *= l
  ux *= 1024; uy *= 1024; uz *= 1024
  setbas(C.x, C.y, C.gh + 0.05, (f0y * 1024, -f0x * 1024, 0), UP, (f0x * 1024, f0y * 1024, 0))
  pmodel(22, 4, MB + 22)
  tri(MB + 22, MB + 23, MB + 24, F_NC | F_ST); tri(MB + 22, MB + 24, MB + 25, F_NC | F_ST)
  setbas(C.x, C.y, C.z + C.sus * uz / 1024,
     ((fy * uz - fz * uy) / 1024, (fz * ux - fx * uz) / 1024, (fx * uy - fy * ux) / 1024), (ux, uy, uz), (fx, fy, fz))
  pmodel(0, 22, MB)
  faces(NFACE)
  lines(MB, NCARE, 0)
  if nos_on and ZF[MB] == 0 and ZF[MB + 1] == 0:
    for k in (MB, MB + 1):
      x = SXA[k] - 2048; y = SYA[k] - 2048
      D.drawLine(x, y, x + (x - 36) // 10, y + 2 + int(random.random() * 3), 1)
def draw_parts(dt):
  g = GRAVS[SET[3]]
  for p in PART[:]:
    p[6] -= dt
    if p[6] <= 0: PART.remove(p); continue
    p[0] += p[3] * dt; p[1] += p[4] * dt; p[2] += p[5] * dt; p[5] -= g * 0.3 * dt
    s = w2s(p[0], p[1], p[2])
    if s and 0 <= s[0] < 71 and 0 <= s[1] < 40:
      D.drawFilledRectangle(int(s[0]), int(s[1]), 2 if p[6] > 0.4 else 1, 1, 1)
def number(v, x, y):
  t = str(v).encode(); num(t, len(t), x - len(t) * 2 if x == 36 else x, y)
def hud(fps, nos_on):
  spd = sqrt(C.vx * C.vx + C.vy * C.vy + C.vz * C.vz) * 3.6
  number(int(spd), 1, 1)
  D.drawRectangle(56, 1, 15, 4, 1)
  D.drawFilledRectangle(56, 1, int(15 * C.nos), 4, 1)
  if spd > 180 or nos_on:
    for _ in range(3):
      a = random.random() * 2 * PI; c = cos(a); s = sin(a)
      D.drawLine(int(36 + c * 30), int(20 + s * 18), int(36 + c * 40), int(20 + s * 24), 1)
  number(STATS[1], 36, 1)
  if MSG[1] > 0:
    t = MSG[0]; x = 36 - len(t) * 2; y = 33 if SET[1] == 2 else 12
    D.drawFilledRectangle(x - 1, y - 1, len(t) * 4 + 1, 7, 0); D.drawText(t, x, y, 1)
  number(fps, 1, 34)
def btns():
  return (bA.pressed(), bB.pressed(), bU.pressed(), bD.pressed(), bL.pressed(), bR.pressed())
def wait_release():
  while bA.pressed() or bB.pressed(): D.update()
def menu():
  wait_release()
  items = ["RESUME"] + [o[0] for o in OPTS] + ["NEW WORLD", "RESPAWN", "QUIT"]
  sel = 0; top = 0; old = SET[4]; act = None
  pv = btns(); aused = False
  while act is None:
    D.fill(0)
    D.drawText("PAUSED", 1, 0, 1); D.drawText("A+B:BACK", 39, 0, 1); D.drawLine(0, 6, 71, 6, 1)
    top = min(sel, max(top, sel - 4))
    for k in range(top, min(top + 5, len(items))):
      y = 8 + (k - top) * 6; t = items[k]
      if 1 <= k <= len(OPTS): t += " " + OPTS[k - 1][1][SET[k]]
      if k == sel: D.drawFilledRectangle(0, y - 1, 72, 7, 1)
      D.drawText(t, 2, y, int(k != sel))
    D.update()
    cur = btns(); a, b, u, dn, l, r = cur
    if a and b:
      if not (pv[0] and pv[1]): act = "RESUME"
      aused = True
    else:
      if u and not pv[2]: sel = (sel - 1) % len(items)
      if dn and not pv[3]: sel = (sel + 1) % len(items)
      dirn = 1 if r and not pv[5] else -1 if l and not pv[4] else 0
      if pv[0] and not a:
        if not aused: dirn = 2
        aused = False
      if dirn:
        if 1 <= sel <= len(OPTS):
          SET[sel] = (SET[sel] + (-1 if dirn < 0 else 1)) % len(OPTS[sel - 1][1])
        elif dirn > 0: act = items[sel]
    pv = cur
  wait_release()
  if act == "QUIT": thumby.reset()
  if act == "NEW WORLD": gen(ticks_ms())
  if act in ("NEW WORLD", "RESPAWN"): respawn()
  if SET[4] != old: build_off(RADS[SET[4]])
def title():
  a = 0.0; t0 = ticks_ms()
  while not bA.pressed():
    t = ticks_ms(); a += ticks_diff(t, t0) / 4000; t0 = t
    cx = 256 - sin(a) * 70; cy = 256 - cos(a) * 70
    set_cam(cx, cy, ground(cx, cy)[0] + 22, a, 0.3)
    D.fill(0); bufs(); terrain(0); sky(a, 0.3)
    D.drawFilledRectangle(10, 9, 52, 21, 0); D.drawRectangle(10, 9, 52, 21, 1)
    font(1); D.drawText("TRI", 13, 12, 1); D.drawText("DRIVE", 32, 12, 1); font(0)
    if (t // 500) % 2: D.drawText("A: DRIVE", 21, 22, 1)
    D.update()
  while bA.pressed(): D.update()
def main():
  gen(random.getrandbits(16))
  build_off(RADS[SET[4]])
  respawn(); title(); respawn()
  t0 = ticks_ms(); fps = 0; fc = 0; ft = t0; nt = 1.0
  while True:
    t = ticks_ms(); dt = min(0.1, ticks_diff(t, t0) / 1000); t0 = t
    if bA.pressed() and bB.pressed():
      menu(); t0 = ticks_ms(); continue
    gas = bA.pressed(); brk = bB.pressed(); nos = bU.pressed() and C.nos > 0
    n = min(2, 1 + int(sqrt(C.vx * C.vx + C.vy * C.vy) * dt / 7.0))
    for _ in range(n):
      physics(dt / n, gas, brk, bL.pressed(), bR.pressed(), nos, bD.pressed())
    MSG[1] -= dt
    camera(dt)
    D.fill(0); bufs()
    terrain(SET[2])
    sky(C.camyaw if SET[1] != 2 else C.hd, math.asin(max(-1, min(1, SP))))
    nt += dt
    if nt > 0.4: update_near(nt); nt = 0.0
    rings()
    draw_parts(dt)
    if SET[1] != 2: draw_car(nos)
    else:
      D.drawLine(14, 39, 24, 35, 1); D.drawLine(24, 35, 48, 35, 1); D.drawLine(48, 35, 58, 39, 1)
      D.drawFilledRectangle(15, 36, 43, 4, 0)
    hud(fps, nos)
    D.update()
    fc += 1
    if ticks_diff(t, ft) >= 1000: fps = fc; fc = 0; ft = t
main()
