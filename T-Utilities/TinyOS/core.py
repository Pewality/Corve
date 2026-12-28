# Tiny OS core: hardware, tiny font, drawing into off-screen buffers, app loader. (loaded by TinyOS.py)
import thumby, time, random, gc, os, machine, framebuf
d = thumby.display
d.setFPS(30)
S = thumby.saveData
try: S.setName("TinyOS")
except: pass
bA, bB, bU, bD, bL, bR = thumby.buttonA, thumby.buttonB, thumby.buttonU, thumby.buttonD, thumby.buttonL, thumby.buttonR
DBG = 0
jp = lambda b: b.justPressed()
H = {}
def rp(b):  # press with auto-repeat
    if b.justPressed():
        H[b] = 0
        return 1
    if b.pressed():
        H[b] = H.get(b, 0) + 1
        return 1 if H[b] > 8 and H[b] % 3 == 0 else 0
    return 0
def gi(k, v): return S.getItem(k) if S.hasItem(k) else v
def si(k, v):
    S.setItem(k, v)
    S.save()
class M: x = 36; y = 20; fps = 0; snd = gi("snd", 1); bri = gi("bri", 2); pat = gi("pat", 0); spd = gi("spd", 1); sav = gi("sav", 1)
BR = (5, 40, 80, 127)
def sv():
    for k in ("snd", "bri", "pat", "spd", "sav"): S.setItem(k, getattr(M, k))
    S.save()
FS = None; TP = ""; TT = 0; FORCE = 1
def beep(f=800, t=40):
    if M.snd: thumby.audio.play(f, t)
def toast(s):
    global TP, TT
    TP = s; TT = 50

# ---- drawing. Everything draws into a framebuffer T (the screen scene SF, or one window's own buffer).
# ---- logical color 1 = ink (black), 0 = paper (white) ----
FB = framebuf.FrameBuffer; VL = framebuf.MONO_VLSB
SC = bytearray(360); SF = FB(SC, 72, 40, VL)
T = SF; TW = 72; TH = 40; HX = HY = 0; HC = 1
def tgt(f, w=72, h=40, x=0, y=0, c=1):  # choose the drawing target (and the cursor offset used for hover tests)
    global T, TW, TH, HX, HY, HC
    T = f; TW = w; TH = h; HX = x; HY = y; HC = c
HB = 0
try:
    d.blit(bytearray(1), 0, 0, 1, 1, -1, 0, 0)
    HB = 1
except: pass
def present():  # copy the finished scene to the screen
    if HB: d.blit(SC, 0, 0, 72, 40, -1, 0, 0)
    else:
        for x in range(72):
            for y in range(40): d.setPixel(x, y, SC[x + (y >> 3) * 72] >> (y & 7) & 1)
    d.update()
FC = ' !?.,:;-_+=*/\\()[]{}<>\'"#$%&@^~|`0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
FG = '000000222020712020000020000024020200020240007000000007027200070700052500112440442110122210422240644460311130326230623260124210421240220000550000575750362360512450252530757430250000036000222220420000755570262270717470717170557110747170747570711220757570757170257550656560344430655560746470746440345530557550722270111520556550444470577550655550255520656440255630656550342160722220555570555520557750552550552220712470063530446560034430113530037430346440035316446550202220101152445650622230057750065550025520065644035311064440036160272210055570055520055750052250055316071470'
GG = {}
def gl(ch, c):  # tiny 3x5 font glyph (a ready-made framebuffer), cached
    k = (ch, c); f = GG.get(k)
    if f is None:
        i = FC.find(ch)
        if i < 0: i = 2
        s = FG[i * 6:i * 6 + 6]; b = bytearray(3)
        for r in range(6):
            v = int(s[r])
            for j in range(3):
                if v >> (2 - j) & 1: b[j] |= 1 << r
        if c: b = bytearray((~z) & 63 for z in b)
        f = GG[k] = FB(b, 3, 6, VL)
    return f
def tx(s, x, y, c=1):
    k = 1 if c else 0
    for ch in str(s):
        if -4 < x < TW and -7 < y < TH: T.blit(gl(ch, c), x, y, k)
        x += 4
    return x
def tw(s): return len(str(s)) * 4 - 1
def R(x, y, w, h, f=1, c=1):
    if w > 0 and h > 0:
        if f: T.fill_rect(x, y, w, h, 1 - c)
        else: T.rect(x, y, w, h, 1 - c)
def px(x, y, c=1): T.pixel(x, y, 1 - c)
def BL(b, x, y, w, h, k): T.blit(FB(b, w, h, VL), x, y, k)
IC = {}
def ic(b, x, y, c=1, n=8):  # 8-wide icon from row bytes
    k = (b, c, n); f = IC.get(k)
    if f is None:
        z = bytearray(8)
        for r in range(n):
            for i in range(8):
                if b[r] >> (7 - i) & 1: z[i] |= 1 << r
        if c: z = bytearray((~v) & 255 for v in z)
        f = IC[k] = FB(z, 8, n, VL)
    T.blit(f, x, y, 1 if c else 0)
def tx2(s, x, y):  # double-size text
    for ch in s:
        g = FG[FC.find(ch) * 6:][:5]
        for r in range(5):
            for i in range(3):
                if int(g[r]) >> (2 - i) & 1: R(x + i * 2, y + r * 2, 2, 2)
        x += 8
def hov(x, y, w, h): return HC and not FS and x <= M.x - HX < x + w and y <= M.y - HY < y + h
def btn(x, y, w, h, s, on=0):
    hv = hov(x, y, w, h) or on
    R(x, y, w, h, 1, 1 if hv else 0)
    if not hv:
        R(x, y, w, h, 0)
        for a, b in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)): px(a, b, 0)
    tx(s, x + (w - tw(s)) // 2, y + (h - 5) // 2, 0 if hv else 1)
def sbar(x, y, h, pos, n, vis):
    R(x, y, 3, h, 1, 0); R(x, y, 3, h, 0)
    if n > vis:
        th = max(3, (h - 2) * vis // n)
        R(x, y + 1 + (h - 2 - th) * pos // (n - vis), 3, th)
def pop(x, y, w, h, *o):  # centered message box; first text that fits
    s = o[-1]
    for z in o:
        if tw(z) + 6 <= w:
            s = z
            break
    n = tw(s); x += (w - n) // 2; y += (h - 9) // 2
    R(x - 3, y, n + 6, 9, 1, 0); R(x - 3, y, n + 6, 9, 0); tx(s, x, y + 2)
PAT = ((0xAA, 0x55) * 4, (0x88, 0, 0x22, 0) * 2, (0x80, 0, 0, 0, 8, 0, 0, 0), (0x88, 0x44, 0x22, 0x11) * 2,
       (0xFF, 0) * 4, (0xFF, 0x80, 0x80, 0x80, 0xFF, 8, 8, 8), (0xF0,) * 4 + (0x0F,) * 4, (0xFF,) * 8)
BG = BGF = None
def mkbg():
    global BG, BGF
    t = PAT[M.pat % 8]; BG = bytearray(360)
    for x in range(72):
        for k in range(8):
            if t[k] >> (7 - x % 8) & 1:
                for q in range(5): BG[q * 72 + x] |= 1 << k
    BGF = FB(BG, 72, 40, VL)
CB = (0x80, 0xC0, 0xE0, 0xF0, 0xF8, 0xE0, 0xB0, 0x30)
CF = [(i, r) for r in range(8) for i in range(5) if CB[r] >> (7 - i) & 1]
CM = [p for p in set((i + a, r + b) for i, r in CF for a in (-1, 0, 1) for b in (-1, 0, 1)) if p not in CF]
def mkcur():  # the mouse arrow as two ready-made bitmaps: a white outline and a black fill
    a = bytearray(14); b = bytearray(14)
    for i, r in CM: a[i + 1 + ((r + 1) >> 3) * 7] |= 1 << ((r + 1) & 7)
    for i, r in CF: b[i + 1 + ((r + 1) >> 3) * 7] |= 1 << ((r + 1) & 7)
    return FB(a, 7, 10, VL), FB(bytearray((~z) & 255 for z in b), 7, 10, VL)
CK = mkcur()
def dcur():
    SF.blit(CK[0], M.x - 1, M.y - 1, 0)
    SF.blit(CK[1], M.x - 1, M.y - 1, 1)
class W:  # app base class. full=2: full-screen game. grab=1: click the window to type full-screen. dr=1: please redraw me
    t = "?"; cw = 60; ch = 30; grab = 0; full = 0; dr = 0
    def title(s): return s.t
    def tick(s, g): pass
    def draw(s, x, y): pass
    def drawf(s): pass
    def click(s, x, y, b): pass
    def rel(s): pass
    def end(s): s.rel()

# ---- shared text helpers ----
def wrap(t, cols, wd=0):
    o = []
    for p in t.split("\n"):
        if wd:
            l = ""
            for w in p.split(" "):
                while len(w) > cols:
                    if l:
                        o.append(l)
                        l = ""
                    o.append(w[:cols])
                    w = w[cols:]
                if len(l) + len(w) + (1 if l else 0) > cols:
                    o.append(l)
                    l = w
                else: l = (l + " " + w) if l else w
            o.append(l)
        else:
            while len(p) > cols:
                o.append(p[:cols])
                p = p[cols:]
            o.append(p)
    return o
def say(t):  # full-screen message (also used for errors); A continues
    global FORCE
    L = wrap(t, 18, 1)[:5]
    while 1:
        tgt(SF)
        R(0, 0, 72, 40, 1, 0)
        for i, l in enumerate(L): tx(l, 0, i * 6)
        tx("A = continue", 0, 34)
        present()
        if jp(bA): break
    FORCE = 1

# ---- app catalog: name, folder (A/G/S), 8x8 icon, and the file the app lives in. Apps load on first use ----
def hx(h): return bytes([int(h[i:i + 2], 16) for i in range(0, 16, 2)])
CAT = {}
for e in ("Calc A 7e427e5a7e5a7e00 office;Cal A 24ff81ad81ad81ff office;Disk S 70ff81818181ff00 office;"
          "Panel S 007e10007e04007e office;Note A 7c465e425a427e00 write;Term A ff81a191a18581ff write;"
          "Todo A be00be00be00be00 write;Find A 3844828282443a01 write;Paint A 03060c183068f0e0 fun;"
          "Timer A 3c42818d8581423c fun;Dice A 7e4a4252424a7e00 fun;Piano A ffababab818181ff fun;"
          "Snake G 7c80780404f80000 arcade;Pong G 8181819999818181 arcade;Break G ee00ee000018007e arcade;"
          "Flap G 3c7e5f7e3c180000 arcade;Tetris G 183c00666600e040 arcade;Mines G 105438ee38541000 puzzle;"
          "Slide G dbdb00dbdb00dbdb puzzle;XO G 2424ff2424ff2424 puzzle;Life G ff819189b981ff00 puzzle").split(";"):
    n, f, h, fl = e.split(" ")
    CAT[n] = (f, hx(h), fl + ".py")
LF = set()
def LA(n):  # load the file an app lives in (once), return its class
    f = CAT[n][2]
    if f not in LF:
        gc.collect()
        with open(BASE + "/" + f) as h: src = h.read()
        gc.collect()
        exec(src, K)
        LF.add(f)
    return K[n]
def has(f):
    try:
        os.stat(BASE + "/" + f)
        return 1
    except: return 0
def check():  # one-click self test: is every file present and valid? how much memory is free? how fast are we?
    bad = []; fl = ("core.py", "shell.py") + tuple(sorted(set(v[2] for v in CAT.values())))
    for f in fl:
        try:
            with open(BASE + "/" + f) as h: src = h.read()
            gc.collect()
            compile(src, f, "exec")
        except Exception as e: bad.append("%s %s %s" % (f, type(e).__name__, str(e)[:14]))
        src = None
    gc.collect()
    say(("\n".join(bad[:3]) if bad else "All %d files OK" % len(fl)) + "\n%dK RAM free\n%d fps" % (gc.mem_free() // 1024, M.fps))
