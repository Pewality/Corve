# Tiny OS shell: windows (each cached in its own picture), desktop, menus, main loop. (loaded by TinyOS.py)
FOL = b"\x70\xff\x81\x81\x81\x81\x81\xff"; DOC = b"\x7c\x46\x5e\x42\x42\x42\x42\x7e"
DSK = b"\xfe\x82\x82\xfe\x82\xaa\x82\xfe"; APL = b"\x20\x70\xf8\xf8\x70\x50\x00\x00"
wins = []; zc = 0; DRG = RSZ = HW = None; MU = -1; BV = 0; BAD = []
FT_ = {"D": "Tiny OS", "A": "Apps", "G": "Games", "S": "Sys"}

class Fold(W):  # Finder icon window: one click opens an item. Adapts to the window size.
    def __init__(s, k):
        s.k = k; s.top = 0
        s.cw = 63; s.ch = min(30, (len(s.it()) + 2) // 3 * 14 + 2)
    def title(s): return FT_[s.k]
    def it(s):
        if s.k == "D": return [("Apps", FOL, "A"), ("Games", FOL, "G"), ("Sys", FOL, "S"), ("Read", DOC, "R")]
        return [(n, v[1], n) for n, v in sorted(CAT.items()) if v[0] == s.k]
    def dim(s):
        c = max(1, (s.w.cw - 3) // 20); v = max(1, s.w.ch // 14)
        return c, v, (len(s.it()) + c - 1) // c
    def draw(s, x, y):
        c, vr, tr = s.dim(); s.top = max(0, min(s.top, tr - vr))
        for i, (lb_, bm, ar) in enumerate(s.it()):
            r = i // c - s.top
            if 0 <= r < vr:
                cx = x + i % c * 20; cy = y + r * 14; hv = hov(cx, cy, 20, 14); w = tw(lb_); lx = cx + (20 - w) // 2
                if hv: R(cx + 5, cy, 10, 9); R(lx - 1, cy + 8, w + 2, 6)
                ic(bm, cx + 6, cy + 1, 0 if hv else 1)
                tx(lb_, lx, cy + 9, 0 if hv else 1)
        sbar(x + s.w.cw - 3, y, s.w.ch, s.top, tr, vr)
    def click(s, x, y, b):
        c, vr, tr = s.dim(); it = s.it(); i = (y // 14 + s.top) * c + x // 20
        if x >= s.w.cw - 3: s.top = max(0, min(tr - vr, s.top + (-1 if y < s.w.ch // 2 else 1)))
        elif x // 20 < c and i < len(it):
            ar = it[i][2]
            if ar == "R": launch("Disk", "README")
            elif ar in FT_: fold(ar)
            else: launch(ar)

# ---- windows: drag the title bar to move, left box closes, right box rolls up, drag the corner to resize ----
class Win:
    def __init__(s, a, n):
        s.a = a; a.w = s; s.n = n; s.z = 0; s.sh = 0; s.cw = a.cw; s.ch = a.ch; s.sz = None; k = len(wins)
        s.x = 2 + k * 5 % 15; s.y = 2 + k * 4 % 12
        s.fit()
    def fit(s):  # (re)size: a window owns a small picture of itself, redrawn only when it changes
        s.W = s.cw + 2; s.H = 9 if s.sh else s.ch + 10
        s.x = max(0, min(72 - s.W, s.x)); s.y = max(0, min(40 - s.H, s.y))
        if s.sz != (s.W, s.H):
            s.sz = (s.W, s.H); s.buf = bytearray(s.W * ((s.H + 7) // 8)); s.fb = FB(s.buf, s.W, s.H, VL)
        s.dirty = 1
def hit(x, y):
    b = None
    for w in wins:
        if w.x <= x < w.x + w.W and w.y <= y < w.y + w.H and (b is None or w.z > b.z): b = w
    return b
def foc():
    b = None
    for w in wins:
        if b is None or w.z > b.z: b = w
    return b
def focus(w):
    global zc, FORCE
    f = foc()
    if f is not w:
        if f: f.dirty = 1
        w.dirty = 1
    zc += 1; w.z = zc; FORCE = 1
def leave():  # leave a full-screen app
    global FS, FORCE
    if FS:
        FS.end()
        w = getattr(FS, "w", None)
        FS = None
        if w in wins: w.dirty = 1
    FORCE = 1
def typing(a):  # let a window app take over the screen for typing
    global FS
    FS = a
def launch(n, arg=None):
    global FS
    for w in wins:
        if w.n == n and getattr(w.a, "arg", None) == arg:
            w.sh = 0; w.fit(); focus(w)
            return
    if CAT[n][2] not in LF:
        gc.collect()
        if gc.mem_free() < 22000:
            say("Low memory (%dK free). Close a window, then try again." % (gc.mem_free() // 1024))
            return
    try:
        a = LA(n)()
        a.arg = arg
    except Exception as e:
        if DBG: raise
        if isinstance(e, OSError): m = "File missing: %s. Copy ALL TinyOS files to %s" % (CAT[n][2], BASE)
        elif isinstance(e, MemoryError): m = "Out of memory. Close some windows and try again."
        else: m = "%s: %s" % (type(e).__name__, e)
        say("Can't open %s\n%s" % (n, m))
        return
    if a.full == 2: FS = a
    elif len(wins) >= 5: toast("Close a window")
    else: opn(a, n)
def opn(a, n):
    w = Win(a, n)
    wins.append(w); focus(w); beep(900, 15)
def fold(k):
    for w in wins:
        if isinstance(w.a, Fold) and w.a.k == k:
            w.sh = 0; w.fit(); focus(w)
            return
    opn(Fold(k), None)
def close(w):
    global DRG, RSZ, HW, FORCE
    try: w.a.end()
    except Exception: pass
    wins.remove(w)
    if DRG and DRG[0] is w: DRG = None
    if RSZ is w: RSZ = None
    if HW is w: HW = None
    FORCE = 1
    gc.collect()
def paint(w, act):  # draw one window into its own picture
    a = w.a; Wd = w.W; Ht = w.H
    tgt(w.fb, Wd, Ht, w.x, w.y, 1 if w is HW else 0)
    R(0, 0, Wd, Ht, 1, 0)
    if not w.sh:
        try: a.draw(1, 9)
        except Exception:
            if DBG: raise
            BAD.append(w)
    R(0, 0, Wd, 9, 1, 0); R(0, 0, Wd, Ht, 0)
    t = a.title()[:max(1, (Wd - 24) // 4)]
    if act:
        R(2, 2, 5, 5, 0)
        for r in (2, 4, 6): R(9, r, Wd - 21, 1)
        R(8, 1, tw(t) + 3, 7, 1, 0)
        R(Wd - 9, 2, 6, 5, 1, 0); R(Wd - 9, 2, 6, 5, 0); R(Wd - 9, 2, 3, 3, 0)
    tx(t, 9 if act else 4, 2)
    R(0, 8, Wd, 1)
    if not w.sh:
        R(Wd - 7, Ht - 7, 6, 6, 1, 0); R(Wd - 7, Ht - 7, 6, 6, 0); R(Wd - 7, Ht - 7, 3, 3, 0)
    tgt(SF)

# ---- desktop disk icon ----
def dhit(): return 44 <= M.x < 72 and 1 <= M.y < 19
def ddesk():
    se = dhit() and not FS
    R(56, 1, 10, 10, 1, 1 if se else 0); ic(DSK, 57, 2, 0 if se else 1)
    R(44, 11, tw("Tiny OS") + 2, 7, 1, 1 if se else 0); tx("Tiny OS", 45, 12, 0 if se else 1)

# ---- menu bar (pull it down from the top edge) ----
MB = (("", 2, 5), ("Window", 11, 23), ("Special", 38, 27))
MI = ((("Find", "s"), ("Control Panel", "p"), ("Check Files", "f")),
      (("Cascade", "a"), ("Close", "x"), ("Close All", "X")), (("Restart", "r"), ("Shut Down", "q")))
def mgeo(i):
    w = max(tw(l) for l, c in MI[i]) + 10
    return min(MB[i][1] - 3, 71 - w), w
def dmenu():
    R(0, 0, 72, 9, 1, 0); R(0, 8, 72, 1)
    for i, (l, x0, w) in enumerate(MB):
        se = i == MU
        if se: R(x0 - 2, 0, w + 4, 8)
        if i == 0: ic(APL, x0, 1, 0 if se else 1, 6)
        else: tx(l, x0, 1, 0 if se else 1)
    if MU >= 0:
        x, w = mgeo(MU); h = len(MI[MU]) * 7 + 2
        R(x + 1, 10, w, h); R(x, 9, w, h, 1, 0); R(x, 9, w, h, 0)
        for k, (l, c) in enumerate(MI[MU]):
            yy = 10 + k * 7; hv = x < M.x < x + w - 1 and yy <= M.y < yy + 7
            if hv: R(x + 1, yy, w - 2, 7)
            tx(l, x + 4, yy + 1, 0 if hv else 1)
def cascade():
    global FORCE
    for k, w in enumerate(sorted(wins, key=lambda w: w.z)):
        w.sh = 0; w.x = 2 + k * 5 % 15; w.y = 2 + k * 4 % 12
        w.fit()
    FORCE = 1
def mact(c):
    global FORCE
    if c == "s": launch("Find")
    elif c == "p": launch("Panel")
    elif c == "f": check()
    elif c == "a": cascade()
    elif c == "x":
        if wins: close(foc())
    elif c == "X":
        for w in wins[:]: close(w)
    elif c == "r":
        wins[:] = []
        FORCE = 1
        welcome()
    else:
        for w in wins: w.a.end()
        machine.reset()
def menuclick():
    global MU
    if MU >= 0:
        x, w = mgeo(MU)
        for k, (l, c) in enumerate(MI[MU]):
            if x < M.x < x + w - 1 and 10 + k * 7 <= M.y < 17 + k * 7:
                MU = -1
                mact(c)
                return 1
    if M.y < 9:
        for i, (l, x0, w) in enumerate(MB):
            if x0 - 2 <= M.x < x0 + w + 2:
                MU = -1 if MU == i else i
                return 1
    MU = -1
    return M.y < 9

# ---- clicks ----
def click():
    global DRG, RSZ, FS
    if (BV or MU >= 0) and menuclick(): return
    x = M.x; y = M.y; w = hit(x, y)
    if w:
        act = w is foc(); focus(w)
        a = w.a; xr = x - w.x; yr = y - w.y
        if yr < 9:
            if xr < 9 and act: close(w)
            elif xr >= w.W - 10:
                w.sh ^= 1
                w.fit()
            else: DRG = (w, xr, yr)
        elif xr >= w.W - 7 and yr >= w.H - 7: RSZ = w
        elif a.grab: FS = a
        else:
            a.click(xr - 1, yr - 9, 1)
            w.dirty = 1
    elif dhit(): fold("D")
def rclick():
    global MU
    if MU >= 0: MU = -1
    else:
        w = hit(M.x, M.y)
        if w and M.y >= w.y + 9 and not w.sh:
            w.a.click(M.x - w.x - 1, M.y - w.y - 9, 2)
            w.dirty = 1
        elif not w and dhit(): fold("D")

# ---- putting the picture together: only changed windows are redrawn, the rest are copied ----
def compose():
    tgt(SF)
    SF.blit(BGF, 0, 0, -1)
    ddesk()
    f = foc()
    for w in sorted(wins, key=lambda w: w.z):
        if w.dirty:
            paint(w, w is f)
            w.dirty = 0
        SF.fill_rect(w.x + w.W, w.y + 1, 1, w.H, 0); SF.fill_rect(w.x + 1, w.y + w.H, w.W, 1, 0)
        SF.blit(w.fb, w.x, w.y, -1)
    if BV or MU >= 0: dmenu()
    if TT > 0:
        w = tw(TP)
        R(36 - w // 2 - 3, 31, w + 6, 9, 1, 0); R(36 - w // 2 - 3, 31, w + 6, 9, 0)
        tx(TP, 36 - w // 2, 33)
    dcur()
    present()
def welcome():
    global FORCE
    mkbg()
    for f in range(70):
        tgt(SF)
        SF.blit(BGF, 0, 0, -1)
        if f < 35:
            x = 29; y = 11
            R(x, y, 14, 17, 1, 0); R(x, y, 14, 17, 0); R(x + 2, y + 2, 10, 8, 0)
            for a, b in ((4, 4), (4, 5), (9, 4), (9, 5), (6, 6), (7, 6), (4, 8), (5, 9), (6, 9), (7, 9), (8, 9), (9, 8)): px(x + a, y + b)
            R(x + 3, y + 13, 8, 1); R(x + 2, y + 15, 10, 1)
        else:
            R(1, 9, 70, 24, 1, 0); R(1, 9, 70, 24, 0); R(3, 11, 66, 20, 0)
            tx("Welcome to", 36 - tw("Welcome to") // 2, 14)
            tx2("Tiny OS", 8, 21)
        if M.snd and f in (0, 8, 16, 24): beep((392, 523, 659, 784)[f // 8], 160)
        present()
    toast("Click the disk")
    FORCE = 1
idle = 0
def saver():
    global idle, FORCE
    st = [[random.randrange(-120, 121), random.randrange(-60, 61), random.randrange(8, 64)] for _ in range(30)]
    while not (bA.pressed() or bB.pressed() or bU.pressed() or bD.pressed() or bL.pressed() or bR.pressed()):
        d.fill(0)
        for s in st:
            s[2] -= 1
            if s[2] < 4: s[:] = [random.randrange(-120, 121), random.randrange(-60, 61), 64]
            x = s[0] * 24 // s[2] + 36; y = s[1] * 24 // s[2] + 20
            if 0 <= x < 72 and 0 <= y < 40: d.setPixel(x, y, 1)
        d.update()
    idle = 0; FORCE = 1
    for b in (bA, bB, bU, bD, bL, bR): b.justPressed()
def main():
    global BV, MU, FS, DRG, RSZ, TT, idle, FORCE, HW
    hc = 0; pm = (-1, -1); psig = None; lf = None; bf = 0; nf = 0; t0 = time.ticks_ms()
    while 1:
        lv = (bU.pressed(), bD.pressed(), bL.pressed(), bR.pressed(), bA.pressed())
        ed = (rp(bU), rp(bD), rp(bL), rp(bR), jp(bA))
        jb = jp(bB)
        idle = 0 if (any(lv) or jb or FS or bB.pressed()) else idle + 1
        if M.sav and idle > M.sav * 900:
            saver()
            continue
        dt = time.ticks_diff(time.ticks_ms(), t0)
        if dt >= 1000:
            M.fps = nf * 1000 // dt; nf = 0; t0 = time.ticks_ms()
        if FS:  # a full-screen app (game or typing) has the whole screen. Hold or tap B to leave.
            if FS is not lf:
                lf = FS; bf = 0
            if bB.pressed():
                if bf:
                    leave()
                    jb = 0
            else: bf = 1
        if FS:
            try:
                FS.tick((lv, ed))
                if FS:
                    tgt(SF)
                    R(0, 0, 72, 40, 1, 0)
                    FS.drawf()
                    present()
                    nf += 1
            except Exception as e:
                if DBG: raise
                FS = None; FORCE = 1
                toast(type(e).__name__)
            continue
        dx = lv[3] - lv[2]; dy = lv[1] - lv[0]
        if dx or dy:
            hc += 1
            st = M.spd + (hc > 10) + (hc > 25)
            M.x = max(0, min(71, M.x + dx * st)); M.y = max(0, min(39, M.y + dy * st))
        else: hc = 0
        if ed[4]: click()
        if lv[4]:
            if DRG:
                w = DRG[0]
                w.x = max(0, min(72 - w.W, M.x - DRG[1])); w.y = max(0, min(40 - w.H, M.y - DRG[2]))
            elif RSZ:
                w = RSZ; a = w.a
                w.cw = max(min(24, a.cw), min(a.cw, M.x - w.x - 1)); w.ch = max(min(12, a.ch), min(a.ch, M.y - w.y - 9))
                w.fit()
        else: DRG = RSZ = None
        if jb: rclick()
        BV = 1 if ((M.y <= 1 and not DRG and not RSZ) or MU >= 0) else 0
        if TT > 0: TT -= 1
        hw = hit(M.x, M.y)  # the window under the mouse gets redrawn so its hover highlights follow the cursor
        if hw is not HW:
            if HW: HW.dirty = 1
            if hw: hw.dirty = 1
            HW = hw
        elif hw and (M.x, M.y) != pm: hw.dirty = 1
        bad = []; dirty = 0
        for w in wins[:]:
            a = w.a
            try: a.tick(None)
            except Exception:
                if DBG: raise
                bad.append(w)
            if a.dr:
                w.dirty = 1; a.dr = 0
            if w.dirty: dirty = 1
        sig = (M.x, M.y, BV, MU, TT > 0)
        if FORCE or dirty or sig != psig or TT > 0 or BV or MU >= 0 or DRG or RSZ:
            compose()
            nf += 1; pm = (M.x, M.y); psig = sig; FORCE = 0
        else: time.sleep_ms(12)  # nothing changed: no drawing, no screen update
        for w in BAD + bad:
            if w in wins:
                close(w)
                toast("App crashed")
        while BAD: BAD.pop()
def err(e):  # never crash silently: show what happened, A continues
    global FS, FORCE
    FS = None
    t = "Oops: %s %s" % (type(e).__name__, e)
    while not jp(bA):
        tgt(SF)
        R(0, 0, 72, 40, 1, 0)
        for i in range(5): tx(t[i * 18:i * 18 + 18], 0, i * 6)
        tx("A = continue", 0, 34)
        present()
    FORCE = 1
def boot():
    d.brightness(BR[M.bri])
    mkbg()
    welcome()
    miss = [f for f in ("core.py", "shell.py") + tuple(sorted(set(v[2] for v in CAT.values()))) if not has(f)]
    if miss: say("Missing files: " + " ".join(miss) + "\nCopy them to " + BASE)
    while 1:
        try: main()
        except Exception as e: err(e)
