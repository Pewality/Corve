# Tiny OS arcade (full-screen games): Snake, Pong, Break, Flap, Tetris - loaded on demand by core.py

DR = ((0, -1), (0, 1), (-1, 0), (1, 0))
def ov(*o):  # centered message plus a reminder of how to leave
    pop(0, 0, 72, 40, *o)
    tx("B=exit", 0, 34)
def sc_(n):  # score tag in the corner
    t = str(n)
    R(0, 0, tw(t) + 2, 6, 1, 0)
    tx(t, 1, 0)

class Snake(W):
    t = "Snake"; full = 2
    def __init__(s):
        s.hs = gi("hs1", 0)
        s.r()
    def r(s): s.b = [(12, 6), (11, 6), (10, 6)]; s.d = s.nd = (1, 0); s.f = (18, 6); s.sc = s.n = s.ov = s.go = 0
    def tick(s, g):
        l, e = g
        if s.ov:
            if e[4]: s.r()
            return
        if not s.go:
            if not any(l): return
            s.go = 1
        for i, v in enumerate(DR):
            if l[i] and v != (-s.d[0], -s.d[1]): s.nd = v
        s.n += 1
        if s.n >= max(2, 5 - s.sc // 3):
            s.n = 0; s.d = s.nd; h = (s.b[0][0] + s.d[0], s.b[0][1] + s.d[1])
            if not (0 <= h[0] < 24 and 0 <= h[1] < 13) or h in s.b:
                s.ov = 1
                beep(200, 300)
                if s.sc > s.hs:
                    s.hs = s.sc
                    si("hs1", s.sc)
                return
            s.b.insert(0, h)
            if h == s.f:
                s.sc += 1
                beep(900, 30)
                while s.f in s.b: s.f = (random.randrange(24), random.randrange(13))
            else: s.b.pop()
    def drawf(s):
        for p in s.b: R(p[0] * 3, p[1] * 3, 2, 2)
        R(s.f[0] * 3, s.f[1] * 3, 3, 3, 0)
        sc_(s.sc)
        if s.ov: ov( "Game Over (best %d)" % s.hs, "Game Over")
        elif not s.go: ov( "D-pad to start")

class Pong(W):
    t = "Pong"; full = 2
    def __init__(s):
        s.p = s.a = s.ov = 0; s.py = s.ay = 15.0
        s.r()
    def r(s): s.bx = 35.0; s.by = 19.0; s.vx = 1.2 if random.randrange(2) else -1.2; s.vy = random.randrange(-8, 9) / 10
    def tick(s, g):
        l, e = g
        if s.ov:
            if e[4]:
                s.p = s.a = s.ov = 0
                s.r()
            return
        s.py = max(0, min(31, s.py + (l[1] - l[0]) * 2.5))
        c = s.ay + 4.5
        s.ay = max(0, min(31, s.ay + (1.2 if s.by > c + 1 else (-1.2 if s.by < c - 1 else 0))))
        s.bx += s.vx; s.by += s.vy
        if s.by < 0 or s.by > 38:
            s.vy = -s.vy; s.by = max(0, min(38, s.by))
            beep(300, 15)
        if s.vx < 0 and s.bx <= 4 and s.py - 2 < s.by < s.py + 9:
            s.vx = min(3, -s.vx * 1.06); s.vy = (s.by - s.py - 4.5) * .3
            beep(500, 20)
        elif s.vx > 0 and s.bx >= 66 and s.ay - 2 < s.by < s.ay + 9:
            s.vx = -min(3, s.vx * 1.06); s.vy = (s.by - s.ay - 4.5) * .3
            beep(500, 20)
        if s.bx < 0 or s.bx > 70:
            if s.bx < 0: s.a += 1
            else: s.p += 1
            s.r()
            beep(150, 100)
            if s.p >= 7 or s.a >= 7: s.ov = 1
    def drawf(s):
        for i in range(0, 40, 4): R(35, i, 1, 2)
        R(2, int(s.py), 2, 9); R(68, int(s.ay), 2, 9)
        t = "%d  %d" % (s.p, s.a)
        R(36 - tw(t) // 2 - 2, 0, tw(t) + 4, 6, 1, 0)
        tx(t, 36 - tw(t) // 2, 0)
        if s.ov: ov( "You win!" if s.p > s.a else "You lose")
        else: R(int(s.bx), int(s.by), 2, 2)

class Break(W):
    t = "Break"; full = 2
    def __init__(s):
        s.hs = gi("hs3", 0)
        s.r()
    def r(s): s.sc = s.ov = 0; s.lv = 3; s.sp = 1.4; s.px = 29.0; s.nw()
    def nw(s): s.br = set(range(36)); s.rb()
    def rb(s): s.go = 0; s.vx = .9 if random.randrange(2) else -.9; s.vy = -s.sp; s.bx = s.px + 6; s.by = 33.0
    def tick(s, g):
        l, e = g
        if s.ov:
            if e[4]: s.r()
            return
        s.px = max(0, min(58, s.px + (l[3] - l[2]) * 3))
        if not s.go:
            s.bx = s.px + 6
            if e[4]: s.go = 1
            return
        s.bx += s.vx; s.by += s.vy
        if s.bx < 0: s.bx = 0; s.vx = abs(s.vx)
        if s.bx > 70: s.bx = 70; s.vx = -abs(s.vx)
        if s.by < 0: s.by = 0; s.vy = abs(s.vy)
        r = (int(s.by + 1) - 8) // 4; c = int(s.bx + 1) // 8
        if 0 <= r < 4 and c < 9 and r * 9 + c in s.br and (int(s.by + 1) - 8) % 4 < 3 and int(s.bx + 1) % 8 < 7:
            s.br.discard(r * 9 + c); s.vy = -s.vy; s.sc += 1
            beep(800, 15)
            if not s.br:
                s.sp = min(2.4, s.sp * 1.1)
                s.nw()
                return
        if s.vy > 0 and 33 <= s.by < 36 and s.px - 2 <= s.bx <= s.px + 14:
            s.vy = -abs(s.vy); s.vx = max(-2.2, min(2.2, (s.bx - s.px - 6) * .25))
            beep(500, 15)
        if s.by > 38:
            s.lv -= 1
            beep(200, 200)
            if s.lv <= 0:
                s.ov = 1
                if s.sc > s.hs:
                    s.hs = s.sc
                    si("hs3", s.sc)
            else: s.rb()
    def drawf(s):
        for i in s.br: R(i % 9 * 8, 8 + i // 9 * 4, 7, 3)
        R(int(s.px), 36, 14, 2)
        sc_(s.sc)
        for i in range(s.lv): R(69 - i * 4, 1, 3, 3)
        if s.ov: ov( "Game Over (best %d)" % s.hs, "Game Over")
        else:
            R(int(s.bx), int(s.by), 2, 2)
            if not s.go: ov( "A to launch")

class Flap(W):
    t = "Flap"; full = 2
    def __init__(s):
        s.hs = gi("hs2", 0)
        s.r()
    def r(s): s.y = 18.0; s.v = 0.0; s.P = [[72, 13]]; s.sc = s.go = s.ov = 0
    def tick(s, g):
        e = g[1]
        if s.ov:
            if e[4]: s.r()
            return
        if e[4]:
            s.go = 1; s.v = -1.9
            beep(700, 20)
        if not s.go: return
        s.v += .17; s.y += s.v
        if s.y < 0: s.y = 0; s.v = 0
        for p in s.P: p[0] -= 1
        if s.P[-1][0] < 42: s.P.append([72, max(3, min(23, s.P[-1][1] + random.randint(-9, 9)))])
        if s.P[0][0] < -6: s.P.pop(0)
        dead = s.y > 36
        for p in s.P:
            if p[0] == 8:
                s.sc += 1
                beep(1000, 30)
            if p[0] < 18 and p[0] + 6 > 14 and (s.y < p[1] or s.y + 4 > p[1] + 14): dead = 1
        if dead:
            s.ov = 1
            beep(200, 300)
            if s.sc > s.hs:
                s.hs = s.sc
                si("hs2", s.sc)
    def drawf(s):
        for p in s.P:
            for b, h in ((0, p[1]), (p[1] + 14, 26 - p[1])):
                R(p[0], b, 6, h); R(p[0] + 1, b + 1, 4, h - 2, 1, 0)
        R(14, int(s.y), 4, 4, 0)
        sc_(s.sc)
        if s.ov: ov( "Game Over (best %d)" % s.hs, "Game Over")
        elif not s.go: ov( "A to flap")

PS = (((0, 0), (1, 0), (2, 0), (3, 0)), ((0, 0), (1, 0), (0, 1), (1, 1)), ((1, 0), (0, 1), (1, 1), (2, 1)), ((0, 0), (1, 0), (2, 0), (2, 1)),
      ((0, 0), (1, 0), (2, 0), (0, 1)), ((1, 0), (2, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (1, 1), (2, 1)))
class Tetris(W):  # L/R move, U rotates, D drops faster, A drops all the way
    t = "Tetris"; full = 2
    def __init__(s):
        s.hs = gi("hs4", 0)
        s.r()
    def r(s):
        s.b = [[0] * 10 for _ in range(13)]
        s.sc = s.ln = s.n = s.ov = 0; s.h = 90; s.nx = random.randrange(7)
        s.spawn()
    def spawn(s):
        s.p = list(PS[s.nx]); s.nx = random.randrange(7); s.x = 3; s.y = 0
        if not s.ok(s.p, s.x, s.y):
            s.ov = 1
            beep(200, 300)
            if s.sc > s.hs:
                s.hs = s.sc
                si("hs4", s.sc)
    def ok(s, p, x, y):
        for a, b in p:
            X = x + a; Y = y + b
            if X < 0 or X > 9 or Y > 12 or (Y >= 0 and s.b[Y][X]): return 0
        return 1
    def rot(s):
        q = [(-b, a) for a, b in s.p]; mx = min(a for a, b in q); my = min(b for a, b in q)
        q = [(a - mx, b - my) for a, b in q]
        for dx in (0, -1, 1, -2, 2):
            if s.ok(q, s.x + dx, s.y):
                s.p = q; s.x += dx
                return
    def lock(s):
        for a, b in s.p: s.b[s.y + b][s.x + a] = 1
        nb = [r for r in s.b if 0 in r]; n = 13 - len(nb)
        s.b = [[0] * 10 for _ in range(n)] + nb
        if n:
            s.ln += n; s.sc += (0, 10, 30, 60, 100)[n] * (1 + s.ln // 10)
            beep(900, 60)
        else: beep(300, 20)
        s.spawn()
    def tick(s, g):
        l, e = g
        if s.ov:
            if e[4]: s.r()
            return
        if s.h: s.h -= 1
        if e[2] and s.ok(s.p, s.x - 1, s.y): s.x -= 1
        if e[3] and s.ok(s.p, s.x + 1, s.y): s.x += 1
        if e[0]: s.rot()
        if e[4]:
            while s.ok(s.p, s.x, s.y + 1): s.y += 1
            s.lock()
            return
        s.n += 1
        if s.n >= (2 if l[1] else max(3, 16 - s.ln // 3)):
            s.n = 0
            if s.ok(s.p, s.x, s.y + 1): s.y += 1
            else: s.lock()
    def drawf(s):
        R(0, 0, 1, 40); R(31, 0, 1, 40)
        for y in range(13):
            for x in range(10):
                if s.b[y][x]: R(1 + x * 3, y * 3, 2, 2)
        if not s.ov:
            for a, b in s.p: R(1 + (s.x + a) * 3, (s.y + b) * 3, 2, 2)
        tx("B=exit" if s.h else "Next", 35, 0)
        for a, b in PS[s.nx]: R(38 + a * 3, 8 + b * 3, 2, 2)
        tx("Score", 35, 16); tx(s.sc, 35, 22); tx("Lines", 35, 28); tx(s.ln, 35, 34)
        if s.ov: ov("Game Over (best %d)" % s.hs, "Game Over")
