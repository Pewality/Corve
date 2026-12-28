# Tiny OS typing apps: Note, Term (real Python), Todo, Find (smart search) - all share the full-screen keyboard - loaded on demand
KS = (("qwertyuiop", "asdfghjkl'", "zxcvbnm,.?"), ("QWERTYUIOP", "ASDFGHJKL\"", "ZXCVBNM;:!"), ("1234567890", "-+=*/()[]%", "<>{}_#&@~\\"))
class KB:  # D-pad moves the highlight, A presses. Bottom row: mode, space, (extra), del, enter
    r = c = m = 0
    def __init__(s, ex=None):
        s.bt = ((0, 12, "ab"), (12, 14, "sp"), (26, 15, ex), (41, 15, "del"), (56, 15, "ent")) if ex else ((1, 14, "ab"), (16, 27, "space"), (44, 15, "del"), (60, 11, "ent"))
        s.mp = (0, 0, 1, 1, 2, 2, 3, 3, 4, 4) if ex else (0, 0, 1, 1, 1, 1, 2, 2, 3, 3)
        s.rv = (0, 2, 4, 6, 8) if ex else (0, 2, 6, 8)
    def nav(s, e):
        n = 10 if s.r < 3 else len(s.bt)
        if e[2]: s.c = (s.c - 1) % n
        if e[3]: s.c = (s.c + 1) % n
        if e[0] or e[1]:
            nr = (s.r + e[1] - e[0]) % 4
            if s.r < 3 and nr == 3: s.c = s.mp[s.c]
            elif s.r == 3 and nr < 3: s.c = s.rv[s.c]
            s.r = nr
    def press(s):
        if s.r < 3: return KS[s.m][s.r][s.c]
        k = s.bt[s.c][2]
        if s.c == 0: s.m = (s.m + 1) % 3
        elif k == "sp" or k == "space": return " "
        elif k == "del": return "DL"
        elif k == "ent": return "NL"
        else: return "EX"
    def draw(s):
        R(0, 18, 72, 1)
        for r in range(3):
            for i, ch in enumerate(KS[s.m][r]):
                se = s.r == r and s.c == i
                if se: R(i * 7 + 1, 20 + r * 5, 7, 5)
                tx(ch.upper(), i * 7 + 2, 20 + r * 5, 0 if se else 1)
        for i, (x, w, lb) in enumerate(s.bt):
            se = s.r == 3 and s.c == i
            if se: R(x, 35, w, 5)
            if i == 0: lb = ("ab", "AB", "12")[s.m]
            tx(lb, x + (w - tw(lb)) // 2, 35, 0 if se else 1)
class Typer(W):  # click the window to type full-screen; B returns
    grab = 1
    def __init__(s, ex=None): s.kb = KB(ex)
    def tick(s, g):
        if not g: return
        s.kb.nav(g[1])
        if g[1][4]:
            k = s.kb.press()
            if k == "EX": s.xk()
            elif k:
                beep(900, 6)
                s.key(k)
    def xk(s): pass
    def cur(s, x, y):
        if time.ticks_ms() // 350 % 2: R(x, y, 3, 5)

class Note(Typer):  # auto-capitalizes after a full stop or a new line
    t = "Note"; cw = 52; ch = 30
    def __init__(s):
        Typer.__init__(s)
        s.s = gi("note", "")
    def key(s, c):
        if c == "DL": s.s = s.s[:-1]
        elif len(s.s) < 500:
            if c == "NL": s.s += "\n"
            else:
                if c.isalpha() and (not s.s or s.s[-1] == "\n" or s.s[-2:] in (". ", "! ", "? ")): c = c.upper()
                s.s += c
    def draw(s, x, y):
        for k, l in enumerate(wrap(s.s, 13)[-4:]): tx(l, x, y + k * 6)
        tx("click = type", x, y + 24)
    def drawf(s):
        o = wrap(s.s, 18)
        if len(o[-1]) >= 18: o.append("")
        o = o[-3:]
        for k, l in enumerate(o): tx(l, 0, k * 6)
        s.cur(len(o[-1]) * 4, (len(o) - 1) * 6)
        s.kb.draw()
    def rel(s): si("note", s.s)

class Term(Typer):  # a real Python prompt. The "his" key brings back earlier commands.
    t = "Term"; cw = 52; ch = 30
    def __init__(s):
        Typer.__init__(s, "his")
        s.i = ""; s.hl = []; s.hp = -1; s.o = ["Tiny OS Python", "help() for help"]
        s.ns = {"print": s.pr, "os": os, "time": time, "random": random, "gc": gc, "machine": machine, "beep": beep, "toast": toast,
                "help": lambda: s.pr("ls() cat('f') clear()\nbeep(f,ms) toast('x')"), "clear": s.clr,
                "ls": lambda p="/": s.pr(" ".join(os.listdir(p))), "cat": lambda f: s.pr(open(f).read(300))}
    def clr(s): s.o = []
    def pr(s, *a, **k): s.o = (s.o + " ".join(str(v) for v in a).split("\n"))[-30:]
    def xk(s):
        if s.hl:
            s.hp = (s.hp + 1) % len(s.hl)
            s.i = s.hl[-1 - s.hp]
    def key(s, c):
        if c == "DL": s.i = s.i[:-1]
        elif c == "NL":
            l = s.i
            s.i = ""; s.hp = -1
            s.pr("> " + l)
            if l.strip(): s.hl = (s.hl + [l])[-10:]
            try:
                try: r = eval(l, s.ns)
                except SyntaxError:
                    exec(l, s.ns)
                    r = None
                if r is not None: s.pr(repr(r))
            except Exception as e: s.pr("%s: %s" % (type(e).__name__, e))
        elif len(s.i) < 80: s.i += c
    def draw(s, x, y):
        o = wrap("\n".join(s.o), 13)[-4:]
        for k, l in enumerate(o): tx(l, x, y + k * 6)
        tx(("> " + s.i)[-13:], x, y + 24)
    def drawf(s):
        o = wrap("\n".join(s.o), 18)[-2:]
        for k, l in enumerate(o): tx(l, 0, (2 - len(o) + k) * 6)
        p = ("> " + s.i)[-17:]
        tx(p, 0, 12)
        s.cur(len(p) * 4, 12)
        s.kb.draw()
    def title(s): return "Python"

class Todo(Typer):  # click a task to tick it, B on a task removes it, "+New" types a new one
    t = "Todo"; cw = 52; ch = 30; grab = 0
    def __init__(s):
        Typer.__init__(s)
        s.top = 0; s.q = ""
        s.it = [(z[0] == "1", z[1:]) for z in gi("todo", "").split("|") if z]
    def save(s): si("todo", "|".join(("1" if d else "0") + t for d, t in s.it))
    def draw(s, x, y):
        btn(x, y, 24, 6, "+New"); btn(x + 26, y, 22, 6, "Clr")
        s.top = max(0, min(s.top, len(s.it) - 3))
        for k in range(3):
            i = s.top + k
            if i < len(s.it):
                dn, t = s.it[i]; yy = y + 7 + k * 6
                R(x, yy, 5, 5, 0)
                if dn: R(x + 1, yy + 1, 3, 3)
                tx(t[:10], x + 7, yy)
                if dn: R(x + 7, yy + 2, min(len(t), 10) * 4 - 1, 1)
        sbar(x + 49, y + 7, 23, s.top, len(s.it), 3)
    def click(s, x, y, b):
        if y < 6:
            if x < 25: typing(s)
            elif x >= 26:
                s.it = [i for i in s.it if not i[0]]
                s.save()
        elif x >= 49: s.top = max(0, min(len(s.it) - 3, s.top + (-1 if y < 18 else 1)))
        elif y >= 7 and s.top + (y - 7) // 6 < len(s.it):
            i = s.top + (y - 7) // 6
            if b == 2: s.it.pop(i)
            else: s.it[i] = (not s.it[i][0], s.it[i][1])
            s.save()
    def key(s, c):
        if c == "DL": s.q = s.q[:-1]
        elif c == "NL":
            if s.q.strip() and len(s.it) < 30:
                s.it.append((False, s.q.strip()[:14]))
                s.save()
            s.q = ""
            leave()
        elif len(s.q) < 14: s.q += c
    def drawf(s):
        tx("New to-do:", 0, 0)
        tx(s.q, 0, 8)
        s.cur(len(s.q) * 4, 8)
        s.kb.draw()

class Find(Typer):  # type a few letters, A on "ent" opens the first match, "nxt" picks the next one
    t = "Find"; full = 2; grab = 0
    def __init__(s):
        Typer.__init__(s, "nxt")
        s.q = ""; s.sel = 0
    def res(s):  # smart matching: starts-with first, then contains, then letters-in-order ("tts" finds Tetris)
        q = s.q.lower(); a = []; b = []; c = []
        for n in sorted(CAT):
            l = n.lower()
            if l.startswith(q): a.append(n)
            elif q in l: b.append(n)
            else:
                i = 0
                for ch in l:
                    if i < len(q) and ch == q[i]: i += 1
                if i == len(q): c.append(n)
        return a + b + c
    def key(s, c):
        if c == "DL":
            s.q = s.q[:-1]; s.sel = 0
        elif c == "NL":
            r = s.res()
            if r:
                n = r[s.sel % len(r)]
                leave()
                launch(n)
        elif len(s.q) < 12:
            s.q += c; s.sel = 0
    def xk(s): s.sel += 1
    def drawf(s):
        tx("Find: " + s.q, 0, 0)
        s.cur(6 * 4 + len(s.q) * 4, 0)
        r = s.res()
        if r:
            for k in range(min(2, len(r))):
                yy = 7 + k * 6
                if k == 0: R(0, yy - 1, 72, 6)
                tx(r[(s.sel + k) % len(r)], 2, yy, 0 if k == 0 else 1)
        else: tx("no match", 2, 7)
        s.kb.draw()
