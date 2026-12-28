# Tiny OS Mouse games: Mines, Slide, XO, Life - loaded on demand by core.py

class Mines(W):
    t = "Mines"; cw = 66; ch = 30
    def __init__(s): s.r()
    def r(s): s.m = set(); s.v = set(); s.f = set(); s.st = 0
    def title(s): return "Boom!" if s.st == 3 else ("Won!" if s.st == 2 else "%d Mines" % (9 - len(s.f)))
    def ns(s, i):
        c = i % 11; r = i // 11
        return [j * 11 + k for j in range(max(0, r - 1), min(5, r + 2)) for k in range(max(0, c - 1), min(11, c + 2)) if j * 11 + k != i]
    def click(s, x, y, b):
        if s.st > 1: return s.r()
        if x >= 66 or y >= 30: return
        i = y // 6 * 11 + x // 6
        if b == 2:
            if i in s.f: s.f.discard(i)
            elif i not in s.v: s.f.add(i)
            return
        if i in s.f or i in s.v: return
        if s.st == 0:
            while len(s.m) < 9:
                j = random.randrange(55)
                if j != i: s.m.add(j)
            s.st = 1
        if i in s.m:
            s.st = 3
            beep(150, 300)
            return
        q = [i]
        while q:
            j = q.pop()
            if j in s.v: continue
            s.v.add(j)
            if not [k for k in s.ns(j) if k in s.m]: q += [k for k in s.ns(j) if k not in s.v and k not in s.f]
        beep(600, 15)
        if len(s.v) == 46:
            s.st = 2
            beep(1200, 200)
    def draw(s, x, y):
        for i in range(55):
            cx = x + i % 11 * 6; cy = y + i // 11 * 6
            if i in s.v:
                n = len([k for k in s.ns(i) if k in s.m])
                if n: tx(n, cx + 1, cy)
            elif s.st == 3 and i in s.m: tx("*", cx + 1, cy)
            else:
                R(cx, cy, 5, 5)
                if i in s.f: tx("F", cx + 1, cy, 0)

class Slide(W):
    t = "Slide"; cw = 56; ch = 30
    def __init__(s): s.mix()
    def nb(s, e): return [j for j, ok in ((e - 1, e % 4 > 0), (e + 1, e % 4 < 3), (e - 4, e > 3), (e + 4, e < 12)) if ok]
    def mix(s):
        s.b = list(range(1, 16)) + [0]; e = 15
        for _ in range(160):
            n = s.nb(e); j = n[random.randrange(len(n))]
            s.b[e], s.b[j] = s.b[j], s.b[e]; e = j
        s.mv = s.dn = 0
    def draw(s, x, y):
        for i, v in enumerate(s.b):
            if v:
                cx = x + 1 + i % 4 * 8; cy = y + 1 + i // 4 * 7
                R(cx, cy, 9, 8, 0)
                tx(v, cx + (9 - tw(v)) // 2, cy + 1)
        btn(x + 36, y + 1, 12, 8, "Mix")
        tx("Moves", x + 35, y + 13); tx(s.mv, x + 35, y + 20)
    def click(s, x, y, b):
        if 36 <= x < 48 and 1 <= y < 9: return s.mix()
        if s.dn or not (1 <= x < 33 and 1 <= y < 29): return
        i = (y - 1) // 7 * 4 + (x - 1) // 8; e = s.b.index(0)
        if i in s.nb(e):
            s.b[e] = s.b[i]; s.b[i] = 0; s.mv += 1
            beep(600, 8)
            if s.b == list(range(1, 16)) + [0]:
                s.dn = 1
                toast("Solved in %d" % s.mv)

LN = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))
class XO(W):
    t = "XO"; cw = 48; ch = 30
    def __init__(s):
        s.s = [0, 0, 0]
        s.r()
    def r(s): s.b = [0] * 9; s.o = 0
    def title(s): return ("XO", "Win!", "Lost", "Draw")[s.o]
    def chk(s):
        for a, c, e in LN:
            if s.b[a] and s.b[a] == s.b[c] == s.b[e]: return s.b[a]
        return 3 if 0 not in s.b else 0
    def ai(s):
        for p in (2, 1):
            for ln in LN:
                t = [s.b[i] for i in ln]
                if t.count(p) == 2 and t.count(0) == 1: return ln[t.index(0)]
        for i in (4, 0, 2, 6, 8, 1, 3, 5, 7):
            if s.b[i] == 0: return i
    def click(s, x, y, b):
        if s.o: return s.r()
        if x >= 29 or y >= 29: return
        i = y // 10 * 3 + x // 10
        if s.b[i]: return
        s.b[i] = 1
        beep(600, 15)
        r = s.chk()
        if not r:
            s.b[s.ai()] = 2
            r = s.chk()
        if r:
            s.o = r; s.s[r - 1] += 1
            beep(1000 if r == 1 else 200, 150)
    def draw(s, x, y):
        R(x + 9, y, 1, 29); R(x + 19, y, 1, 29); R(x, y + 9, 29, 1); R(x, y + 19, 29, 1)
        for i, v in enumerate(s.b):
            if v:
                a = x + i % 3 * 10 + 2; b = y + i // 3 * 10 + 2
                if v == 1:
                    for k in range(5):
                        px(a + k, b + k); px(a + 4 - k, b + k)
                else: R(a, b, 5, 5, 0)
        for k, lb in enumerate("WLT"): tx("%s %d" % (lb, s.s[k]), x + 32, y + k * 7)

class Life(W):
    t = "Life"; cw = 66; ch = 30; run = n = 0
    def __init__(s): s.rnd()
    def rnd(s): s.a = set(i for i in range(33 * 11) if random.randrange(4) == 0)
    def step(s):
        c = {}
        for i in s.a:
            x = i % 33; y = i // 33
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx or dy:
                        j = (y + dy) % 11 * 33 + (x + dx) % 33
                        c[j] = c.get(j, 0) + 1
        s.a = set(j for j, v in c.items() if v == 3 or (v == 2 and j in s.a))
    def tick(s, g):
        s.n += 1
        if s.run:
            s.dr = 1
            if s.n % 4 == 0: s.step()
    def click(s, x, y, b):
        if y < 7:
            for k, bx in enumerate((1, 14, 31, 45)):
                if bx - 1 <= x < bx + (16 if k == 1 else 12):
                    if k == 0: s.run ^= 1
                    elif k == 1: s.step()
                    elif k == 2: s.rnd()
                    else: s.a = set()
        elif x // 2 < 33 and (y - 7) // 2 < 11:
            i = (y - 7) // 2 * 33 + x // 2
            if i in s.a: s.a.discard(i)
            else: s.a.add(i)
    def draw(s, x, y):
        for lb, bx, w in (("STOP" if s.run else "RUN", 1, 15 if s.run else 11), ("STEP", 14, 15), ("RND", 31, 11), ("CLR", 45, 11)):
            h = hov(x + bx - 1, y, w + 2, 6)
            if h: R(x + bx - 1, y, w + 2, 6)
            tx(lb, x + bx, y, 0 if h else 1)
        R(x, y + 6, 66, 1)
        for i in s.a: R(x + i % 33 * 2, y + 7 + i // 33 * 2, 2, 2)
