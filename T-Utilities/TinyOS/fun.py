# Tiny OS Creative and fun: Paint, Timer, Dice, Piano - loaded on demand by core.py

PT = "PELBFX"
class Paint(W):
    t = "Paint"; cw = 65; ch = 30; tool = dn = 0; st = cu = lp = None
    def __init__(s):
        s.cv = bytearray(b"\xff" * 224)
        s.fb = FB(s.cv, 56, 30, VL)
    def sp(s, x, y, v):
        if 0 <= x < 56 and 0 <= y < 30:
            i = x + (y >> 3) * 56
            if v: s.cv[i] &= 255 - (1 << (y & 7))
            else: s.cv[i] |= 1 << (y & 7)
    def gt(s, x, y): return 0 if s.cv[x + (y >> 3) * 56] >> (y & 7) & 1 else 1
    def line(s, a, b):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        return [(a[0] + (b[0] - a[0]) * k // n, a[1] + (b[1] - a[1]) * k // n) for k in range(n + 1)]
    def box(s, a, b):
        l = min(a[0], b[0]); r = max(a[0], b[0]); t = min(a[1], b[1]); u = max(a[1], b[1])
        return [(i, t) for i in range(l, r + 1)] + [(i, u) for i in range(l, r + 1)] + [(l, j) for j in range(t, u + 1)] + [(r, j) for j in range(t, u + 1)]
    def fill(s, x, y, v):
        if not (0 <= x < 56 and 0 <= y < 30) or s.gt(x, y) == v: return
        c0 = s.gt(x, y); q = [y * 56 + x]
        while q:
            p = q.pop(); X = p % 56; Y = p // 56
            if s.gt(X, Y) == c0:
                s.sp(X, Y, v)
                if X > 0: q.append(p - 1)
                if X < 55: q.append(p + 1)
                if Y > 0: q.append(p - 56)
                if Y < 29: q.append(p + 56)
    def draw(s, x, y):
        for i, t in enumerate(PT):
            se = i == s.tool; hv = hov(x, y + i * 5, 8, 5)
            if se or hv: R(x, y + i * 5, 8, 5)
            tx(t, x + 2, y + i * 5, 0 if (se or hv) else 1)
        R(x + 8, y, 1, 30)
        T.blit(s.fb, x + 9, y, -1)
        if s.dn and PT[s.tool] in "LB" and s.cu:
            for X, Y in (s.line if PT[s.tool] == "L" else s.box)(s.st, s.cu):
                if 0 <= X < 56 and 0 <= Y < 30: px(x + 9 + X, y + Y, 1 if s.dn == 1 else 0)
    def click(s, x, y, b):
        if x < 8:
            if y // 5 < 6:
                if PT[y // 5] == "X": s.cv[:] = b"\xff" * 224
                else: s.tool = y // 5
        elif x >= 9:
            if PT[s.tool] == "F": s.fill(x - 9, y, 1 if b == 1 else 0)
            else:
                s.dn = b; s.st = s.cu = (x - 9, y); s.lp = None
    def tick(s, g):
        if not s.dn: return
        s.dr = 1
        cx = M.x - s.w.x - 10; cy = M.y - s.w.y - 9; t = PT[s.tool]
        if bA.pressed() if s.dn == 1 else bB.pressed():
            if t in "PE":
                for X, Y in s.line(s.lp or (cx, cy), (cx, cy)):
                    if t == "P": s.sp(X, Y, 1 if s.dn == 1 else 0)
                    else:
                        for i in (-1, 0, 1):
                            for j in (-1, 0, 1): s.sp(X + i, Y + j, 0)
                s.lp = (cx, cy)
            else: s.cu = (cx, cy)
        else:
            if t in "LB":
                for X, Y in (s.line if t == "L" else s.box)(s.st, s.cu): s.sp(X, Y, 1 if s.dn == 1 else 0)
            s.dn = 0; s.lp = None

class Timer(W):
    t = "Timer"; cw = 44; ch = 30; e = on = t0 = n = la = 0
    def now(s): return s.e + (time.ticks_diff(time.ticks_ms(), s.t0) if s.on else 0)
    def tick(s, g):
        if s.on: s.dr = 1
    def draw(s, x, y):
        e = s.now()
        tx2("%02d:%02d" % (e // 60000, e // 1000 % 60), x + 2, y)
        tx(".%02d" % (e // 10 % 100), x + 30, y + 11)
        btn(x, y + 17, 21, 8, "Stop" if s.on else "Go"); btn(x + 22, y + 17, 22, 8, "Lap" if s.on else "Clr")
        if s.n: tx("L%d %d.%02d" % (s.n, s.la // 1000, s.la // 10 % 100), x + 1, y + 25)
    def click(s, x, y, b):
        if not 17 <= y < 25: return
        if x < 22:
            if s.on: s.e = s.now()
            else: s.t0 = time.ticks_ms()
            s.on ^= 1
        elif s.on:
            s.la = s.now(); s.n += 1
        else: s.e = s.n = 0

PIP = ((), (4,), (0, 8), (0, 4, 8), (0, 2, 6, 8), (0, 2, 4, 6, 8), (0, 2, 3, 5, 6, 8))
class Dice(W):
    t = "Dice"; cw = 54; ch = 30; n = 2; a = 0; r = [1, 1, 1]
    def tick(s, g):
        if s.a:
            s.dr = 1
            s.a -= 1
            s.r = [random.randint(1, 6) for _ in range(3)]
            if s.a % 3 == 0: beep(300 + s.a * 30, 12)
    def draw(s, x, y):
        for i in range(s.n):
            bx = x + (54 - (18 * s.n - 1)) // 2 + i * 18
            R(bx, y, 17, 17, 0)
            for p in PIP[s.r[i]]: R(bx + 2 + p % 3 * 5, y + 2 + p // 3 * 5, 3, 3)
        t = "Sum %d" % sum(s.r[:s.n])
        tx(t, x + (54 - tw(t)) // 2, y + 22)
        btn(x, y + 20, 9, 8, "-"); btn(x + 45, y + 20, 9, 8, "+")
    def click(s, x, y, b):
        if y >= 20 and x < 10: s.n = max(1, s.n - 1)
        elif y >= 20 and x >= 44: s.n = min(3, s.n + 1)
        else: s.a = 12

WF = (262, 294, 330, 349, 392, 440, 494, 523, 587)
BK = (0, 1, 3, 4, 5, 7)
BF = (277, 311, 370, 415, 466, 554)
class Piano(W):
    t = "Piano"; cw = 63; ch = 30; k = n = 0
    def tick(s, g):
        if s.n:
            s.n -= 1
            s.dr = 1
    def draw(s, x, y):
        for i in range(9):
            R(x + i * 7, y, 8 if i < 8 else 7, 30, 0)
            if s.n and s.k == i: R(x + i * 7 + 1, y + 1, 6, 28)
        for j, i in enumerate(BK):
            R(x + i * 7 + 5, y, 4, 17)
            if s.n and s.k == 10 + j: R(x + i * 7 + 6, y + 1, 2, 15, 1, 0)
    def click(s, x, y, b):
        if y < 17:
            for j, i in enumerate(BK):
                if i * 7 + 5 <= x < i * 7 + 9:
                    s.k = 10 + j; s.n = 6
                    return beep(BF[j], 150)
        if x // 7 < 9:
            s.k = x // 7; s.n = 6
            beep(WF[s.k], 150)
