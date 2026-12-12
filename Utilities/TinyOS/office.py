# Tiny OS office tools: Calc, Cal (calendar), Disk (files + reader), Panel (control panel) - loaded on demand
KY = "789/*456-+1230=.()A<"
class Calc(W):  # "A" inserts your last answer. After "=", a digit starts fresh but an operator keeps going.
    t = "Calc"; cw = 40; ch = 30; e = ""; ans = "0"; fr = 0
    def draw(s, x, y):
        e = s.e[-8:]
        tx(e, x + 31 - tw(e), y)
        h = hov(x + 32, y, 8, 6)
        if h: R(x + 32, y, 8, 6)
        tx("C", x + 34, y, 0 if h else 1)
        R(x, y + 5, 40, 1)
        for i, k in enumerate(KY):
            kx = x + i % 5 * 8; ky = y + 6 + i // 5 * 6; h = hov(kx, ky, 8, 6)
            if h: R(kx, ky, 8, 6)
            tx(k, kx + 2, ky, 0 if h else 1)
    def put(s, k):
        if s.fr:
            s.fr = 0
            if k not in "+-*/": s.e = ""
        if s.e == "Err": s.e = ""
        if len(s.e) < 40: s.e += k
    def click(s, x, y, b):
        if b == 2: s.e = s.e[:-1]
        elif y < 6:
            if x >= 32: s.e = ""; s.fr = 0
        elif x < 40 and (y - 6) // 6 * 5 + x // 8 < 20:
            k = KY[(y - 6) // 6 * 5 + x // 8]
            beep(700, 10)
            if k == "<": s.e = s.e[:-1]
            elif k == "A": s.put(s.ans)
            elif k == "=":
                if s.e:
                    try:
                        if "**" in s.e: raise ValueError
                        v = eval(s.e)
                        s.e = s.ans = str(int(v)) if v == int(v) else str(round(v, 4))
                        s.fr = 1
                    except: s.e = "Err"
            else: s.put(k)

MO = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
def d2o(y, m, d):  # date -> day number (days since 1970-01-01)
    if m <= 2: y -= 1
    e = y // 400; yo = y - e * 400
    return e * 146097 + yo * 365 + yo // 4 - yo // 100 + (153 * (m - 3 if m > 2 else m + 9) + 2) // 5 + d - 1 - 719468
def o2d(z):
    z += 719468
    e = z // 146097; do = z - e * 146097
    yo = (do - do // 1460 + do // 36524 - do // 146096) // 365
    doy = do - (365 * yo + yo // 4 - yo // 100); mp = (5 * doy + 2) // 153
    m = mp + 3 if mp < 10 else mp - 9
    return yo + e * 400 + (1 if m <= 2 else 0), m, doy - (153 * mp + 2) // 5 + 1
def dim(y, m): return d2o(y + (1 if m == 12 else 0), m % 12 + 1, 1) - d2o(y, m, 1)
class Cal(W):  # full-screen calendar: big month, spaced days. D-pad: day/week. Hold A + D-pad: month/year. Let go of A alone: set the date.
    t = "Cal"; full = 2
    def __init__(s):
        t = time.localtime(); y, m, d = t[0], t[1], t[2]; sd = gi("dt", 0)
        if y < 2024 and sd:  # the clock restarts when the Thumby powers off: bring back the last date you set
            y = sd // 10000; m = sd // 100 % 100; d = sd % 100
            try: machine.RTC().datetime((y, m, d, 0, 0, 0, 0, 0))
            except: pass
        s.td = s.sel = d2o(y, m, d); s.a = s.cb = 1; s.msg = 0; s.hint = 90
    def tick(s, g):
        l, e = g
        dm = e[3] - e[2]; dy = e[1] - e[0]
        if l[4]:
            if dm or dy:
                s.cb = 1; y, m, d = o2d(s.sel); k = y * 12 + m - 1 + dm + dy * 12; y = k // 12; m = k % 12 + 1
                s.sel = d2o(y, m, min(d, dim(y, m)))
        else:
            if s.a and not s.cb:
                y, m, d = o2d(s.sel); t = time.localtime()
                try:
                    machine.RTC().datetime((y, m, d, 0, t[3], t[4], t[5], 0))
                    si("dt", y * 10000 + m * 100 + d)
                    s.td = s.sel; s.msg = 40
                except: s.msg = -40
            s.cb = 0
            s.sel += dm + dy * 7
        s.a = l[4]
        if s.msg: s.msg += -1 if s.msg > 0 else 1
        if s.hint and (dm or dy or s.msg): s.hint = 0
        if s.hint: s.hint -= 1
    def drawf(s):
        y, m, d = o2d(s.sel); f = d2o(y, m, 1); dw = (f + 4) % 7; n = dim(y, m); rows = (dw + n + 6) // 7
        top = max(0, min(rows - 4, (dw + d - 1) // 7 - 1))
        tx2("%s %d" % (MO[m - 1], y), 0, 0)
        if top > 0: tx("^", 67, 0)
        if top + 4 < rows: tx("v", 67, 5)
        for i, c in enumerate("SMTWTFS"): tx(c, i * 10 + 3, 11)
        for dd in range(1, n + 1):
            k = dw + dd - 1; r = k // 7 - top
            if 0 <= r < 4:
                yy = 17 + r * 6; cx = k % 7 * 10; se = f + dd - 1 == s.sel
                if se: R(cx, yy, 10, 6)
                tx(dd, cx + (10 - tw(dd)) // 2, yy, 0 if se else 1)
                if f + dd - 1 == s.td: R(cx + 1, yy + 5, 8, 1, 1, 0 if se else 1)
        if s.msg: pop(0, 0, 72, 40, "Date set!" if s.msg > 0 else "No clock")
        elif s.hint: pop(0, 0, 72, 40, "A: set date  B: exit", "A: set date")

RD = ("Welcome to Tiny OS!\n\nD-pad moves the mouse. A clicks. B = second click: flag in Mines, erase in Paint, backspace in Calc.\n\n"
      "Move up to the top edge for the menu: Find opens any app by typing, Cascade tidies your windows, Check Files tests the install.\n\n"
      "Window: left box closes, right box rolls it up, drag the bottom-right corner to resize.\n\n"
      "Games and Cal run full screen: D-pad plays, tap or hold B to leave. Cal: D-pad moves day/week, hold A + D-pad jumps month/year, let go of A alone to set the date.\n\n"
      "Click Note, Term or Todo to type: D-pad moves the keyboard, A presses, B leaves. Note adds capitals for you; Term's his key recalls commands.")
class Disk(W):  # file browser and text reader
    t = "Disk"; cw = 70; ch = 30; arg = v = None
    def __init__(s):
        s.p = "/"; s.top = 0
        s.ld()
    def jn(s, f): return ("" if s.p == "/" else s.p) + "/" + f
    def ld(s):
        try: n = sorted(os.listdir(s.p))
        except: n = []
        s.r = [("..", 1, 0)] if s.p != "/" else []
        for f in n:
            try:
                z = os.stat(s.jn(f))
                s.r.append((f, z[0] & 0x4000, z[6]))
            except: s.r.append((f, 0, 0))
        s.top = 0
    def title(s): return "Read" if s.v is not None else (s.p.rstrip("/").split("/")[-1] or "Disk")
    def lines(s): return wrap(s.v, max(4, (s.w.cw - 4) // 4), 1) if s.v is not None else s.r
    def draw(s, x, y):
        if s.arg:
            a = s.arg
            s.arg = None
            try:
                if a == "README": s.v = RD
                else:
                    with open(a) as h: s.v = "".join(c if 32 <= ord(c) < 127 or c == "\n" else " " for c in h.read(1500))
                s.top = 0
            except: toast("Can't read")
        L = s.lines(); Wd = s.w.cw; Ht = s.w.ch; vis = max(1, Ht // 6)
        s.top = max(0, min(s.top, len(L) - vis))
        for k in range(vis):
            i = s.top + k; yy = y + k * 6
            if i >= len(L): break
            if s.v is not None: tx(L[i], x + 1, yy)
            else:
                f, dr, z = L[i]; hv = hov(x, yy, Wd - 4, 6)
                if hv: R(x, yy, Wd - 4, 6)
                tx(f[:max(3, (Wd - 30) // 4)] + ("/" if dr and f != ".." else ""), x + 1, yy, 0 if hv else 1)
                if not dr:
                    t = "%dB" % z if z < 1024 else "%dK" % (z // 1024)
                    tx(t, x + Wd - 5 - tw(t), yy, 0 if hv else 1)
        sbar(x + Wd - 3, y, Ht, s.top, len(L), vis)
    def click(s, x, y, b):
        L = s.lines(); Wd = s.w.cw; Ht = s.w.ch; vis = max(1, Ht // 6)
        if x >= Wd - 3: s.top = max(0, min(len(L) - vis, s.top + (-vis if y < Ht // 2 else vis)))
        elif b == 2 and s.v is not None:
            s.v = None
            s.top = 0
        elif s.v is None and s.top + y // 6 < len(s.r):
            f, dr, z = s.r[s.top + y // 6]
            if f == "..": s.p = s.p[:s.p.rfind("/")] or "/"
            elif dr: s.p = s.jn(f)
            else:
                s.arg = s.jn(f)
                return
            s.ld()

SAVL = ("Off", "30s", "1m", "2m")
class Panel(W):  # control panel: desktop pattern, sound, screensaver, mouse speed, brightness
    t = "Panel"; cw = 70; ch = 30
    def __init__(s):
        s.sw = []
        for t in PAT:
            b = bytearray(7)
            for i in range(7):
                for r in range(6):
                    if t[r] >> (7 - i) & 1: b[i] |= 1 << r
            s.sw.append(FB(b, 7, 6, VL))
    def draw(s, x, y):
        for i, b in enumerate(s.sw):
            T.blit(b, x + 3 + i * 8, y + 2, -1)
            R(x + 2 + i * 8, y + 1, 9, 8, 0)
            if i == M.pat: R(x + 1 + i * 8, y, 11, 10, 0)
        R(x + 2, y + 13, 5, 5, 0)
        if M.snd: R(x + 3, y + 14, 3, 3)
        tx("Sound", x + 9, y + 13)
        btn(x + 34, y + 12, 35, 7, "Saver:" + SAVL[M.sav])
        btn(x + 2, y + 21, 31, 8, "Mouse %d" % M.spd)
        tx("Lt", x + 36, y + 23)
        for i in range(4):
            R(x + 46 + i * 6, y + 22, 5, 7, 1, 1 if i <= M.bri else 0); R(x + 46 + i * 6, y + 22, 5, 7, 0)
    def click(s, x, y, b):
        if y < 11 and x >= 2 and (x - 2) // 8 < 8:
            M.pat = (x - 2) // 8
            mkbg()
        elif 12 <= y < 19 and x < 32: M.snd ^= 1
        elif 12 <= y < 19 and x >= 34: M.sav = (M.sav + 1) % 4
        elif y >= 21 and x < 33: M.spd = M.spd % 4 + 1
        elif y >= 21 and x >= 46 and (x - 46) // 6 < 4:
            M.bri = (x - 46) // 6
            d.brightness(BR[M.bri])
        else: return
        beep(700, 10)
        sv()
