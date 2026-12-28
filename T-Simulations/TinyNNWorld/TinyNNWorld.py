# TinyNN World - watch a tiny brain LEARN A TASK on the Thumby.
#
# INSTALL   ONE plain file. Copy it to  /Games/TinyNNWorld/TinyNNWorld.py
#           NOTE: this is a big program. If the Thumby shows a MemoryError when
#           it starts, the file is too large for its memory and has to be split
#           up or trimmed.
#
# A creature slides left/right along the ground. A brain with 4 eyes ->
# 4 neurons -> 3 muscles (left / stay / right) controls it. It starts out
# knowing NOTHING and learns by trial and error (reinforcement learning).
#
# TASKS     FOOD  catch the falling food (+)
#           ROCK  dodge the falling rock (#)
#           BOTH  catch the food AND dodge a rock at the same time
#
# CONTROLS  L / R      change task (the brain must adapt!)
#           U / D      speed up / slow down time
#           A          freeze the brain (stop learning, play its best)
#           B          next view: WORLD > BRAIN > STATS > GRAPH > STEER > CELLS
#           hold A+B   MENU
#           MENU key   (system button) quits
#
# MENU      TEACH IT    you drive (L/R), the brain watches and copies you
#           LAB >       EXAM         the same 20 drops for every brain: grade A-F
#                       SURGERY      cut neurons out; how few can still learn?
#                       CHALLENGES   make the world harder (see below)
#           SAVE / LOAD 3 brain slots      SOUND      NEW BRAIN      HOW TO
#
# CHALLENGES (they show as letters at the top right of the world)
#           WIND    (W)  objects drift sideways while they fall
#           FOG     (F)  the eyes are blurry
#           TINY    (T)  a much smaller creature: it has to be precise
#
# VIEWS     WORLD   the game + a mini brain (top = eyes, middle = neurons,
#                   bottom = muscles < stay >, bar = how much it wants a move)
#           BRAIN   the whole network. solid line = excites, dotted = blocks,
#                   thick = strong, X = a cut neuron
#           STATS   tries, win %, current and best streak
#           GRAPH   learning curve (dotted lines = when something changed)
#           STEER   its decision rule: x = where the object is, y = steering
#                   (up = go right, down = go left). A dot = live situation.
#           CELLS   what each hidden neuron responds to as the object moves
#
# SEE IT THINK   small signals run along the brain's strong connections (in the
#           World and BRAIN views), so you can watch a decision flow through.

import gc
import time
import thumby
from math import exp

try:
    import urandom as _r
except ImportError:
    import random as _r

d = thumby.display

# ---- tunables -------------------------------------------------------------
LR = 0.05           # learning rate (trial & error)

LR_TEACH = 0.1      # learning rate when copying you

SHAPE = 0.3         # reward for every step toward the goal

CAP = 9             # distances beyond this don't matter when dodging

GROUND = 28         # frames an object takes to fall

WMAX = 4.0          # connection strengths are capped to +-WMAX

STUCK = 250         # still below 80% after this many tries -> give it a jolt

PTS_MAX = 58        # points kept for the learning graph

NH = 4              # hidden neurons (the screen layouts assume 4)

WIND_EVERY = 3      # wind nudges objects 1 px every this many frames

FOG = 0.2           # eye noise (+-) when FOG is on
TINY_ZONE = 3       # catch / hit zone half-width when TINY is on (normally 6)

SAVE_DIRS = ("/Saves/TinyNNWorld/", "/Games/TinyNNWorld/")

TASKS = ("FOOD", "ROCK", "BOTH")
NT = len(TASKS)

def rnd():
    return _r.getrandbits(16) / 65536.0

def rb(n):
    return _r.getrandbits(n)

# --------------------------------------------------------------------------
# The brain: 4 eyes -> 4 tanh neurons -> 3 outputs (softmax = move odds)
# --------------------------------------------------------------------------
class Mind:
    def __init__(self):
        self.n = NH
        self.h = [0.0] * NH                 # neuron activity (-1..1)
        self.p = [0.333, 0.333, 0.333]      # odds of left / stay / right
        self.dead = [False] * NH            # surgery: disabled neurons
        self.wi = [[0.0] * NH for _ in range(4)]
        self.bh = [0.0] * NH
        self.wo = [[0.0] * NH for _ in range(3)]
        self.bo = [0.0, 0.0, 0.0]
        self.reset()

    def random_genome(self):
        n = self.n
        v = []
        for _ in range(4 * n):
            v.append((rnd() - 0.5) * 2.0)
        for _ in range(n):
            v.append(rnd() - 0.5)
        for _ in range(3 * n):
            v.append((rnd() - 0.5) * 2.0)
        v.extend([0.0, 0.0, 0.0])
        return v

    def reset(self):
        self.load(self.random_genome())

    def soften(self, k_out, k_in):
        for k in range(3):
            row = self.wo[k]
            for j in range(self.n):
                row[j] *= k_out
            self.bo[k] *= k_out
        for i in range(4):
            row = self.wi[i]
            for j in range(self.n):
                row[j] *= k_in

    def jolt(self):
        for mat in (self.wi, self.wo):
            for row in mat:
                for j in range(self.n):
                    row[j] = row[j] * 0.5 + (rnd() - 0.5) * 2.0
        for j in range(self.n):
            self.bh[j] = self.bh[j] * 0.5 + (rnd() - 0.5)

    def limit(self, w):
        for mat in (self.wi, self.wo):
            for row in mat:
                for j in range(self.n):
                    v = row[j]
                    if v > w:
                        row[j] = w
                    elif v < -w:
                        row[j] = -w

    def act(self, x0, x1, x2, x3):
        h = self.h
        dead = self.dead
        wi0, wi1, wi2, wi3 = self.wi
        bh = self.bh
        for j in range(self.n):
            if dead[j]:
                h[j] = 0.0
                continue
            a = wi0[j] * x0 + wi1[j] * x1 + wi2[j] * x2 + wi3[j] * x3 + bh[j]
            if a > 6.0:
                a = 6.0
            elif a < -6.0:
                a = -6.0
            e = exp(2.0 * a)
            h[j] = (e - 1.0) / (e + 1.0)
        w0, w1, w2 = self.wo
        bo = self.bo
        z0 = bo[0]
        z1 = bo[1]
        z2 = bo[2]
        for j in range(self.n):
            hj = h[j]
            z0 += w0[j] * hj
            z1 += w1[j] * hj
            z2 += w2[j] * hj
        m = z0
        if z1 > m:
            m = z1
        if z2 > m:
            m = z2
        e0 = exp(z0 - m)
        e1 = exp(z1 - m)
        e2 = exp(z2 - m)
        t = e0 + e1 + e2
        p = self.p
        p[0] = e0 / t
        p[1] = e1 / t
        p[2] = e2 / t

    def update(self, x0, x1, x2, x3, a, adv, lr):
        self.act(x0, x1, x2, x3)
        p = self.p
        h = self.h
        dead = self.dead
        d0 = adv * ((1.0 if a == 0 else 0.0) - p[0])
        d1 = adv * ((1.0 if a == 1 else 0.0) - p[1])
        d2 = adv * ((1.0 if a == 2 else 0.0) - p[2])
        wi0, wi1, wi2, wi3 = self.wi
        w0, w1, w2 = self.wo
        bh = self.bh
        for j in range(self.n):
            if dead[j]:
                continue
            hj = h[j]
            da = (d0 * w0[j] + d1 * w1[j] + d2 * w2[j]) * (1.0 - hj * hj) * lr
            w0[j] += lr * d0 * hj
            w1[j] += lr * d1 * hj
            w2[j] += lr * d2 * hj
            wi0[j] += da * x0
            wi1[j] += da * x1
            wi2[j] += da * x2
            wi3[j] += da * x3
            bh[j] += da
        bo = self.bo
        bo[0] += lr * d0
        bo[1] += lr * d1
        bo[2] += lr * d2

    def dump(self):
        v = []
        for row in self.wi:
            v.extend(row)
        v.extend(self.bh)
        for row in self.wo:
            v.extend(row)
        v.extend(self.bo)
        return v

    def load(self, v):
        n = self.n
        if len(v) != 4 * n + n + 3 * n + 3:
            return False
        k = 0
        for i in range(4):
            for j in range(n):
                self.wi[i][j] = v[k]
                k += 1
        for j in range(n):
            self.bh[j] = v[k]
            k += 1
        for i in range(3):
            for j in range(n):
                self.wo[i][j] = v[k]
                k += 1
        for i in range(3):
            self.bo[i] = v[k]
            k += 1
        return True

# --------------------------------------------------------------------------
# The simulation: one creature, falling object(s), one try at a time
# --------------------------------------------------------------------------
def near(t, p0, p1):
    """How much closer to t did we get when moving from p0 to p1 (capped)."""
    a = t - p0
    b = t - p1
    if a < 0:
        a = -a
    if b < 0:
        b = -b
    if a > CAP:
        a = CAP
    if b > CAP:
        b = CAP
    return a - b


class Sim:
    def __init__(self, mind=None):
        self.mind = mind if mind is not None else Mind()
        self.task = 0               # index into TASKS
        self.learning = True
        self.teach = False          # True: the human drives, the brain watches
        self.sound = True
        self.quiet = False          # set by the main loop at high speed
        self.wind = False           # challenge: objects drift sideways
        self.fog = False            # challenge: blurry eyes
        self.tiny = False           # challenge: a much smaller creature
        self.base = 0.0             # running average reward (the "baseline")
        self.hist = []              # last 20 tries: 1 = success
        self.since = 0              # tries since start / switch / last jolt
        self.pts = []               # graph: success % per 10 tries
        self.marks = []             # graph: where tasks were switched
        self.acc = 0
        self.accn = 0
        self.total = 0
        self.wins = 0
        self.streak = 0
        self.best = 0
        self.msg = ""
        self.msg_t = 0
        self.last_a = 1
        self.x = (0.0, 0.0, 0.0, 0.0)
        self.ok = False
        self.caught = False
        self.ended = False
        self.wdr = 0
        self.new_episode()

    # ---- bookkeeping ----
    def make_scenario(self):
        px = rb(8) % 30 + 6                 # creature x  (6..35)
        fx = rb(8) % 34 + 4                 # food x      (4..37)
        rx = rb(8) % 34 + 4                 # rock x      (4..37)
        if self.task == 2:                  # keep them apart so it is solvable
            for _ in range(12):
                if abs(rx - fx) >= 13:
                    break
                rx = rb(8) % 34 + 4
            if abs(rx - fx) < 13:
                rx = fx + 13 if fx + 13 <= 37 else fx - 13
        return (px, fx, rx)

    def new_episode(self, sc=None):
        if sc is None:
            sc = self.make_scenario()
        self.px = sc[0]
        self.fx = sc[1]
        self.rx = sc[2]
        self.hf = self.task != 1            # food present?
        self.hr = self.task == 1 or self.task == 2   # rock present?
        self.wdr = 0
        if self.wind:
            self.wdr = rb(8) % 3 - 1        # -1, 0 or +1 for this drop
        self.fy = 0
        self.S = []
        self.R = []
        self.ended = False
        self.caught = False

    def clear_stats(self):
        self.hist = []
        self.base = 0.0
        self.since = 0
        self.acc = 0
        self.accn = 0
        self.streak = 0

    def fresh_stats(self):
        self.clear_stats()
        self.pts = []
        self.marks = []
        self.total = 0
        self.wins = 0
        self.best = 0
        self.new_episode()

    def mark(self):
        n = len(self.pts)
        if not self.marks or self.marks[-1] != n:
            self.marks.append(n)

    def switch_task(self, t):
        self.task = t
        self.mind.soften(0.1, 0.5)
        self.clear_stats()
        self.mark()
        self.new_episode()

    def new_brain(self):
        self.mind.reset()
        self.fresh_stats()

    def beep(self, f, ms):
        if self.sound and not self.quiet:
            try:
                thumby.audio.play(f, ms)
            except Exception:
                pass

    # ---- one frame of the world ----
    def look(self):
        px = self.px
        a = 0.0
        if self.hf:
            a = (self.fx - px) / 21.0
            if self.fog:
                a += (rnd() - 0.5) * 2.0 * FOG
            if a > 1.0:
                a = 1.0
            elif a < -1.0:
                a = -1.0
        b = 0.0
        if self.hr:
            b = (self.rx - px) / 21.0
            if self.fog:
                b += (rnd() - 0.5) * 2.0 * FOG
            if b > 1.0:
                b = 1.0
            elif b < -1.0:
                b = -1.0
        c = self.fy / float(GROUND)
        e = (px - 21) / 15.0
        self.x = (a, b, c, e)
        self.mind.act(a, b, c, e)

    def step(self, forced):
        self.look()
        x = self.x
        p = self.mind.p
        if forced >= 0:                         # teach: copy the human
            a = forced
            self.mind.update(x[0], x[1], x[2], x[3], a, 1.0, LR_TEACH)
        elif self.learning:                     # explore: roll the dice
            r = rnd()
            if r < p[0]:
                a = 0
            elif r < p[0] + p[1]:
                a = 1
            else:
                a = 2
        else:                                   # play: pick the best move
            a = 0
            if p[1] > p[a]:
                a = 1
            if p[2] > p[a]:
                a = 2
        self.last_a = a

        px0 = self.px
        px = px0 + (a - 1) * 2
        if px < 6:
            px = 6
        elif px > 35:
            px = 35
        g = 0
        if self.hf:                             # food: closer is better
            g += near(self.fx, px0, px)
        if self.hr:                             # rock: farther is better
            g -= near(self.rx, px0, px)
        if forced < 0:
            self.S.append((x[0], x[1], x[2], x[3], a))
            self.R.append(SHAPE * g)
        self.px = px
        self.fy += 1
        if self.wind and self.fy % WIND_EVERY == 0:
            v = self.fx + self.wdr
            self.fx = 4 if v < 4 else (37 if v > 37 else v)
            v = self.rx + self.wdr
            self.rx = 4 if v < 4 else (37 if v > 37 else v)
        if self.fy >= GROUND:
            self.finish()
            return True
        return False

    def finish(self):
        h = TINY_ZONE if self.tiny else 6
        dist = self.fx - self.px
        caught = (not self.hf) or (-h <= dist <= h)
        dist = self.rx - self.px
        hit = self.hr and (-h <= dist <= h)
        ok = caught and not hit
        self.caught = caught
        self.ok = ok
        self.ended = True
        mind = self.mind
        rl = self.learning and not self.teach
        if rl:
            S = self.S
            R = self.R
            R[-1] += 1.0 if ok else -1.0
            tot = 0.0
            for r in R:
                tot += r
            mean = tot / len(R)
            b = self.base
            for t in range(len(S)):
                s = S[t]
                mind.update(s[0], s[1], s[2], s[3], s[4], R[t] - b, LR)
            mind.limit(WMAX)
            self.base = b + 0.05 * (mean - b)
        elif self.teach:
            mind.limit(WMAX)

        self.hist.append(1 if ok else 0)
        if len(self.hist) > 20:
            self.hist.pop(0)
        self.total += 1
        if ok:
            self.wins += 1
            self.streak += 1
            if self.streak > self.best:
                self.best = self.streak
        else:
            self.streak = 0
        if ok:
            self.acc += 1
        self.accn += 1
        if self.accn >= 10:
            self.pts.append(self.acc * 10)
            self.acc = 0
            self.accn = 0
            if len(self.pts) > PTS_MAX:
                self.pts.pop(0)
                self.marks = [m - 1 for m in self.marks if m > 0]

        if hit:
            self.msg = "OUCH"
        elif not caught:
            self.msg = "MISS"
        elif self.hf:
            self.msg = "YUM!"
        else:
            self.msg = "SAFE"
        self.msg_t = 14
        if ok:
            self.beep(1319, 40)
        else:
            self.beep(196, 110)

        # stuck in a rut? shake it up
        self.since += 1
        if rl and self.since >= STUCK and len(self.hist) >= 20 \
                and sum(self.hist) < 16:
            mind.jolt()
            mind.limit(WMAX)
            self.since = 0
            self.base = 0.0
            self.msg = "JOLT"
            self.beep(523, 150)

def node(x, y, v):
    lv = int(v * 3.0 + 0.5)
    if lv < 0:
        lv = 0
    elif lv > 3:
        lv = 3
    d.blit(NODES[lv], x - 2, y - 2, 5, 5, -1, 0, 0)

def wire(x0, y0, x1, y1, w, thr):
    a = w if w > 0 else -w
    if a < thr:
        return
    thick = a >= 1.8
    if w > 0:
        d.drawLine(x0, y0, x1, y1, 1)
        if thick:
            if abs(x1 - x0) >= abs(y1 - y0):
                d.drawLine(x0, y0 + 1, x1, y1 + 1, 1)
            else:
                d.drawLine(x0 + 1, y0, x1 + 1, y1, 1)
    else:
        n = max(abs(x1 - x0), abs(y1 - y0))
        if n == 0:
            return
        for i in range(0, n + 1, 2):
            x = x0 + (x1 - x0) * i // n
            y = y0 + (y1 - y0) * i // n
            d.setPixel(x, y, 1)
            if thick:
                d.setPixel(x + 1, y, 1)

def ctext(s, y, col=1):
    d.drawText(s, (72 - 6 * len(s)) // 2, y, col)

def kfmt(n):
    if n < 1000:
        return str(n)
    if n < 10000:
        return "%.1fk" % (n / 1000)
    return "%dk" % (n // 1000)

# --------------------------------------------------------------------------
# The network (mini panel and full-screen)
# --------------------------------------------------------------------------
P_IN = ((47, 3), (54, 3), (61, 3), (68, 3))

P_HID = ((47, 14), (54, 14), (61, 14), (68, 14))

P_OUT = ((49, 26), (57, 26), (65, 26))

B_IN = ((11, 4), (11, 12), (11, 20), (11, 28))

B_HID = ((36, 4), (36, 12), (36, 20), (36, 28))

B_OUT = ((60, 6), (60, 16), (60, 26))

GLYPH = ("<", "-", ">")

def draw_net(sim, ins, hids, outs, thr, big):
    m = sim.mind
    x = sim.x
    dead = m.dead
    for j in range(m.n):
        if dead[j]:
            continue
        hx = hids[j][0]
        hy = hids[j][1]
        for i in range(4):
            wire(ins[i][0], ins[i][1], hx, hy, m.wi[i][j], thr)
        for k in range(3):
            wire(hx, hy, outs[k][0], outs[k][1], m.wo[k][j], thr)
    # eyes (inputs) shown as brightness; an absent object's eye stays dark
    v0 = (x[0] + 1.0) * 0.5 if sim.hf else 0.0
    v1 = (x[1] + 1.0) * 0.5 if sim.hr else 0.0
    node(ins[0][0], ins[0][1], v0)
    node(ins[1][0], ins[1][1], v1)
    node(ins[2][0], ins[2][1], x[2])
    node(ins[3][0], ins[3][1], (x[3] + 1.0) * 0.5)
    for j in range(m.n):
        if dead[j]:
            d.blit(NODE_X, hids[j][0] - 2, hids[j][1] - 2, 5, 5, -1, 0, 0)
        else:
            node(hids[j][0], hids[j][1], (m.h[j] + 1.0) * 0.5)
    for k in range(3):
        cx = outs[k][0]
        cy = outs[k][1]
        if k == sim.last_a:
            d.drawFilledRectangle(cx - 3, cy - 3, 7, 7, 1)
            d.drawText(GLYPH[k], cx - 2, cy - 3, 0)
        else:
            d.drawFilledRectangle(cx - 3, cy - 3, 7, 7, 0)
            d.drawRectangle(cx - 3, cy - 3, 7, 7, 1)
            d.drawText(GLYPH[k], cx - 2, cy - 3, 1)
        if big:
            w = int(m.p[k] * 6.0 + 0.5)
            if w > 0:
                d.drawFilledRectangle(cx + 5, cy - 1, w, 3, 1)
        else:
            w = int(m.p[k] * 7.0 + 0.5)
            if w > 0:
                d.drawLine(cx - 3, 31, cx - 3 + w - 1, 31, 1)
    if big:
        d.drawText("F", 1, ins[0][1] - 3, 1)
        d.drawText("R", 1, ins[1][1] - 3, 1)
        d.drawText("T", 1, ins[2][1] - 3, 1)
        d.drawText("M", 1, ins[3][1] - 3, 1)

# --------------------------------------------------------------------------
# The world
# --------------------------------------------------------------------------
def draw_world(sim):
    px = sim.px
    fy = sim.fy
    # creature (a much smaller one when the TINY challenge is on)
    h = TINY_ZONE if sim.tiny else 6
    e = 1 if sim.tiny else 3
    d.drawFilledRectangle(px - h, 29, 2 * h + 1, 3, 1)
    if sim.hf:
        dx = sim.x[0]
    else:
        dx = sim.x[1]
    look = 0
    if dx > 0.08:
        look = 1
    elif dx < -0.08:
        look = -1
    d.setPixel(px - e + look, 30, 0)
    d.setPixel(px + e + look, 30, 0)
    # rock: block
    if sim.hr:
        rx = sim.rx
        d.drawFilledRectangle(rx - 2, fy - 1, 5, 5, 0)
        d.drawFilledRectangle(rx - 1, fy, 3, 3, 1)
    # food: plus (hidden once eaten)
    if sim.hf and not (sim.ended and sim.caught):
        fx = sim.fx
        d.drawFilledRectangle(fx - 2, fy - 1, 5, 5, 0)
        d.drawFilledRectangle(fx - 1, fy + 1, 3, 1, 1)
        d.drawFilledRectangle(fx, fy, 1, 3, 1)
    if sim.msg_t:
        d.drawFilledRectangle(0, 0, len(sim.msg) * 6 + 1, 9, 0)
        d.drawText(sim.msg, 1, 1, 1)
    # challenge indicators, top-right of the world
    s = ""
    if sim.wind:
        s += "W" + (">" if sim.wdr > 0 else ("<" if sim.wdr < 0 else "-"))
    if sim.fog:
        s += "F"
    if sim.tiny:
        s += "T"
    if s:
        x = 41 - len(s) * 6
        d.drawFilledRectangle(x - 1, 0, len(s) * 6 + 1, 9, 0)
        d.drawText(s, x, 1, 1)

def draw_strip(sim, si, view):
    d.drawLine(0, 32, 71, 32, 1)
    d.drawText(strip_text(sim, view), 0, 33, 1)
    if sim.teach:
        d.drawFilledRectangle(61, 33, 10, 7, 1)
        d.drawText("T", 64, 33, 0)
    elif not sim.learning:
        d.drawFilledRectangle(64, 34, 2, 5, 1)
        d.drawFilledRectangle(68, 34, 2, 5, 1)
    else:
        for i in range(5):
            bx = 62 + i * 2
            if i <= si:
                d.drawFilledRectangle(bx, 38 - i, 1, i + 1, 1)
            else:
                d.setPixel(bx, 38, 1)

BA, BB, BU, BD, BL, BR = 1, 2, 4, 8, 16, 32

_BTNS = (thumby.buttonA, thumby.buttonB, thumby.buttonU,
         thumby.buttonD, thumby.buttonL, thumby.buttonR)

class Pad:
    def __init__(self):
        self.now = 0
        self.old = 0

    def poll(self):
        self.old = self.now
        n = 0
        i = 0
        for b in _BTNS:
            if b.pressed():
                n |= 1 << i
            i += 1
        self.now = n

    def hit(self, mask):
        return (self.now & ~self.old) & mask

pad = Pad()

def wait_release():
    while True:
        pad.poll()
        if pad.now == 0:
            return
        time.sleep_ms(15)

def help_pages(pages):
    for lines in pages:
        t = 0
        while True:
            pad.poll()
            if pad.hit(BA):
                break
            t += 1
            d.fill(0)
            y = 1
            for s in lines:
                d.drawText(s, 0, y, 1)
                y += 8
            if (t >> 3) & 1:
                d.drawText("press A", 15, 33, 1)
            d.update()
        wait_release()

def flash(text, frames=24):
    for _ in range(frames):
        d.fill(0)
        ctext(text, 16, 1)
        d.update()

# --------------------------------------------------------------------------
# Menus
# --------------------------------------------------------------------------
def list_menu(items, sel):
    wait_release()
    n = len(items)
    while True:
        pad.poll()
        if pad.hit(BU):
            sel = (sel - 1) % n
        if pad.hit(BD):
            sel = (sel + 1) % n
        if pad.hit(BA):
            wait_release()
            return sel
        if pad.hit(BB):
            wait_release()
            return -1
        top = sel - 1
        if top > n - 4:
            top = n - 4
        if top < 0:
            top = 0
        d.fill(0)
        for r in range(4):
            i = top + r
            if i >= n:
                break
            y = 2 + r * 9
            col = 1
            if i == sel:
                d.drawFilledRectangle(0, y - 1, 72, 9, 1)
                col = 0
            ctext(items[i], y, col)
        if top > 0:
            d.drawLine(70, 1, 70, 3, 1)
        if top + 4 < n:
            d.drawLine(70, 36, 70, 38, 1)
        d.update()

# Neuron sprites: 5x5 circles, filled in more as the neuron fires harder.
# (column bytes, bit 0 = top row)  NODE_X is the cross for a cut neuron.
NODES = [bytearray(b"\x0e\x11\x11\x11\x0e"), bytearray(b"\x0e\x11\x15\x11\x0e"), bytearray(b"\x0e\x15\x1f\x15\x0e"), bytearray(b"\x0e\x1f\x1f\x1f\x0e")]
NODE_X = bytearray(b"\x11\x0a\x04\x0a\x11")

def draw_stats(sim):
    n = sim.total
    w = 100 * sim.wins // n if n else 0
    d.drawText("TRIES %d" % n, 2, 1, 1)
    d.drawText("WINS  %d%%" % w, 2, 9, 1)
    d.drawText("STREAK %d" % sim.streak, 2, 17, 1)
    d.drawText("BEST   %d" % sim.best, 2, 25, 1)


def strip_text(sim, view):
    name = TASKS[sim.task]
    if view == 2:
        return name + " stats"
    if view == 3:
        return name + " #" + kfmt(sim.total)
    if view == 4:
        return name + " steer"
    if view == 5:
        return name + " cells"
    n = len(sim.hist)
    if n:
        s = "%d%%" % (100 * sum(sim.hist) // n)
    else:
        s = "--"
    if sim.teach:
        return "YOU " + s
    return name + " " + s


HELP = (
    ("it learns by", "trial&error!", "FOOD: catch", "ROCK: dodge"),
    ("BOTH: catch", "food & dodge", "rock at once"),
    ("right: brain", "top: eyes", "bottom:moves", "bright = on"),
    ("L/R: task", "U/D: speed", "A: freeze", "B: next view"),
    ("hold A+B =", "the MENU:", "TEACH  LAB", "SAVE  LOAD"),
)


SPEEDS = (1, 2, 4, 8, 16)           # simulation steps per frame
PAUSES = (10, 8, 4, 0, 0)           # frames to hold after each drop
TEACH_PAUSE = 6
HOLD = 12                           # frames to hold A+B for the menu
NVIEWS = 6                          # world, brain, stats | graph, steer, cells


def main():
    d.setFPS(30)
    help_pages(HELP)

    sim = Sim()
    pol = Policy()
    nr = Neurons()
    si = 0              # speed index
    pause_t = 0
    view = 0            # 0 world, 1 brain, 2 stats, 3 graph, 4 steer, 5 cells
    hold = 0
    both_seen = False
    tick = 0            # frame counter for the thinking pulses

    while True:
        pad.poll()
        now = pad.now

        # A+B held = menu.  A / B alone act when released (so the combo
        # never triggers them by accident).
        act = ""
        menu = False
        if (now & 3) == 3:
            both_seen = True
            hold += 1
        else:
            hold = 0
        if hold >= HOLD:
            act = menu_flow(sim, "teach" if sim.teach else "")
            menu = True
        else:
            rel = pad.old & ~now
            if not both_seen:
                if rel & BA:
                    if sim.teach:
                        act = "stop"
                    else:
                        sim.learning = not sim.learning
                        sim.clear_stats()
                if rel & BB:
                    view = (view + 1) % NVIEWS
            if (now & 3) == 0:
                both_seen = False

        if act == "teach":
            sim.teach = True
            sim.msg = "GO!"
            sim.msg_t = 40
            si = 0
        elif act == "stop":
            sim.teach = False
            sim.clear_stats()
            sim.msg = "FREE"
            sim.msg_t = 20
        if act or menu:
            pause_t = 0
            sim.new_episode()
        if menu:
            hold = 0
            both_seen = False
            continue

        if not sim.teach:
            if pad.hit(BU) and si < 4:
                si += 1
            if pad.hit(BD) and si > 0:
                si -= 1
            if pad.hit(BL):
                sim.switch_task((sim.task + NT - 1) % NT)
                pause_t = 0
            if pad.hit(BR):
                sim.switch_task((sim.task + 1) % NT)
                pause_t = 0

        sim.quiet = SPEEDS[si] >= 4 and not sim.teach

        if pause_t > 0:
            pause_t -= 1
            if pause_t == 0:
                sim.new_episode()
        elif sim.teach:
            a = 1
            if (now & BL) and not (now & BR):
                a = 0
            elif (now & BR) and not (now & BL):
                a = 2
            if sim.step(a):
                pause_t = TEACH_PAUSE
        else:
            for _ in range(SPEEDS[si]):
                if sim.step(-1):
                    pause_t = PAUSES[si]
                    if pause_t == 0:
                        sim.new_episode()
                    else:
                        break

        if sim.msg_t:
            sim.msg_t -= 1
        if si >= 3 and not sim.teach and sim.msg != "JOLT":
            sim.msg_t = 0

        sim.look()                      # refresh brain view for the current scene
        tick += 1

        d.fill(0)
        if view == 0:
            draw_world(sim)
            d.drawLine(42, 0, 42, 31, 1)
            draw_net(sim, P_IN, P_HID, P_OUT, 0.6, False)
            draw_pulses(sim, P_IN, P_HID, P_OUT, 0.6, tick)
        elif view == 1:
            draw_net(sim, B_IN, B_HID, B_OUT, 0.45, True)
            draw_pulses(sim, B_IN, B_HID, B_OUT, 0.45, tick)
        elif view == 2:
            draw_stats(sim)
        elif view == 3:
            draw_graph(sim)
        elif view == 4:
            pol.update(sim, 8)
            draw_policy(sim, pol)
        else:
            nr.update(sim, 5)
            draw_neurons(sim, nr)
        draw_strip(sim, si, view)
        d.update()


# ============================================================================
# FILE HELPERS  (used for saved brains, scores and trophies)
# ============================================================================

# --------------------------------------------------------------------------
# Files: brain slots and exam high scores
# --------------------------------------------------------------------------
def _mkdirs(path):
    try:
        import os
    except ImportError:
        return
    cur = ""
    for part in path.strip("/").split("/"):
        cur += "/" + part
        try:
            os.mkdir(cur)
        except Exception:
            pass


def _write(name, txt):
    for dp in SAVE_DIRS:
        try:
            _mkdirs(dp)
            f = open(dp + name, "w")
            f.write(txt)
            f.close()
            return True
        except Exception:
            pass
    return False


def _read(name):
    for dp in SAVE_DIRS:
        try:
            f = open(dp + name)
            t = f.read()
            f.close()
            return t
        except Exception:
            pass
    return None


# ============================================================================
# SEE IT THINK: little signals run along the brain's strong connections
# ============================================================================
def bead(x, y):
    x = int(x)
    y = int(y)
    d.drawFilledRectangle(x - 1, y - 1, 3, 3, 0)
    d.setPixel(x, y, 1)


def draw_pulses(sim, ins, hids, outs, thr, tick):
    """A signal leaves every active eye along its strong wires to the neurons,
    then every firing neuron sends one on to the muscles."""
    m = sim.mind
    x = sim.x
    t1 = 0.2 + 0.6 * ((tick % 12) / 12.0)
    t2 = 0.2 + 0.6 * (((tick + 6) % 12) / 12.0)
    a = ((x[0] + 1.0) * 0.5 if sim.hf else 0.0,
         (x[1] + 1.0) * 0.5 if sim.hr else 0.0, x[2], (x[3] + 1.0) * 0.5)
    for j in range(4):
        if m.dead[j]:
            continue
        hx = hids[j][0]
        hy = hids[j][1]
        for i in range(4):
            w = m.wi[i][j]
            if a[i] > 0.55 and (w > thr or w < -thr):
                bead(ins[i][0] + (hx - ins[i][0]) * t1, ins[i][1] + (hy - ins[i][1]) * t1)
        if (m.h[j] + 1.0) * 0.5 > 0.55:
            for k in range(3):
                w = m.wo[k][j]
                if w > thr or w < -thr:
                    bead(hx + (outs[k][0] - hx) * t2, hy + (outs[k][1] - hy) * t2)


# ============================================================================
# THE LAB  (exam, surgery, challenges, and the graph / steer / cells views)
# ============================================================================

EXAM_N = 20         # drops in an exam


def save_brain(sim, slot):
    txt = "TNW2\n%d\n" % sim.task
    txt += " ".join(["%.5f" % v for v in sim.mind.dump()]) + "\n"
    return _write("brain%d.txt" % slot, txt)


def read_brain(slot):
    t = _read("brain%d.txt" % slot)
    if t is None:
        return None
    try:
        lines = t.split("\n")
        if lines[0] != "TNW2":
            return None
        return int(lines[1]), [float(x) for x in lines[2].split()]
    except Exception:
        return None


def load_brain(sim, slot):
    r = read_brain(slot)
    if r is None:
        return False
    task, vals = r
    if task < 0 or task > 2 or not sim.mind.load(vals):
        return False
    sim.task = task
    sim.mind.dead = [False] * NH
    sim.fresh_stats()
    return True


# --------------------------------------------------------------------------
# Exams: the same 20 drops for everyone, so scores can be compared
# --------------------------------------------------------------------------
def exam_scenarios(task):
    s = 12345 + task * 777
    out = []
    for _ in range(EXAM_N):
        v = []
        for _ in range(3):
            s = (s * 1103515245 + 12345) & 0x7FFFFFFF
            v.append(s >> 16)
        px = v[0] % 30 + 6
        fx = v[1] % 34 + 4
        rx = v[2] % 34 + 4
        if task == 2:
            for _ in range(60):
                if abs(rx - fx) >= 13:
                    break
                s = (s * 1103515245 + 12345) & 0x7FFFFFFF
                rx = (s >> 16) % 34 + 4
            if abs(rx - fx) < 13:
                rx = fx + 13 if fx + 13 <= 37 else fx - 13
        out.append((px, fx, rx))
    return out


def grade(score):
    if score >= EXAM_N:
        return "S"
    names = ("A+", "A", "A-", "B+", "B", "B-")
    k = EXAM_N - 1 - score
    if 0 <= k < 6:
        return names[k]
    if score >= 12:
        return "C"
    if score >= 9:
        return "D"
    return "F"


# --------------------------------------------------------------------------
# Graph view
# --------------------------------------------------------------------------
def draw_graph(sim):
    d.drawLine(11, 1, 11, 30, 1)
    d.drawLine(11, 30, 71, 30, 1)
    d.drawLine(9, 2, 11, 2, 1)          # 100%
    d.drawLine(9, 16, 11, 16, 1)        # 50%
    for x in range(14, 71, 4):
        d.setPixel(x, 16, 1)
    n = len(sim.pts)
    if n == 0:
        d.drawText("NO DATA", 22, 5, 1)
        return
    for m in sim.marks:                 # task switches / changes
        mx = 12 + m
        if 12 <= mx <= 70:
            for y in range(1, 30, 3):
                d.setPixel(mx, y, 1)
    py = 0
    for i in range(n):
        y = 29 - sim.pts[i] * 27 // 100
        x = 12 + i
        if i:
            d.drawLine(x - 1, py, x, y, 1)
        else:
            d.setPixel(x, y, 1)
        py = y


# --------------------------------------------------------------------------
# Policy view: steering (right minus left odds) vs. where the object is
# --------------------------------------------------------------------------
class Policy:
    def __init__(self):
        self.v = [0.0] * 33
        self.i = 0

    def update(self, sim, count):
        m = sim.mind
        for _ in range(count):
            i = self.i
            dx = (i - 16) / 16.0
            if sim.task == 1:
                m.act(0.0, dx, 0.6, 0.0)
            else:
                m.act(dx, 0.0, 0.6, 0.0)
            self.v[i] = m.p[2] - m.p[0]
            self.i = (i + 1) % 33


def draw_policy(sim, pol):
    for x in range(6, 71, 3):
        d.setPixel(x, 16, 1)
    for y in range(1, 31, 3):
        d.setPixel(38, y, 1)
    d.drawText("R", 0, 1, 1)
    d.drawText("L", 0, 24, 1)
    px = 0
    py = 0
    for i in range(33):
        x = 6 + i * 2
        y = 16 - int(pol.v[i] * 13.0)
        if i:
            d.drawLine(px, py, x, y, 1)
        px = x
        py = y
    dxv = sim.x[1] if sim.task == 1 else sim.x[0]
    i = int((dxv + 1.0) * 16.0 + 0.5)
    if i < 0:
        i = 0
    elif i > 32:
        i = 32
    x = 6 + i * 2
    y = 16 - int(pol.v[i] * 13.0)
    d.drawFilledRectangle(x - 2, y - 2, 5, 5, 0)
    d.drawFilledRectangle(x - 1, y - 1, 3, 3, 1)


# --------------------------------------------------------------------------
# Neurons view: what does each hidden neuron respond to?
# --------------------------------------------------------------------------
NS = 15                 # samples across the object's position


class Neurons:
    def __init__(self):
        self.v = [[0.0] * NS for _ in range(4)]
        self.i = 0

    def update(self, sim, count):
        m = sim.mind
        for _ in range(count):
            i = self.i
            dx = (i - 7) / 7.0
            if sim.task == 1:
                m.act(0.0, dx, 0.6, 0.0)
            else:
                m.act(dx, 0.0, 0.6, 0.0)
            for j in range(4):
                self.v[j][i] = m.h[j]
            self.i = (i + 1) % NS


def draw_neurons(sim, nr):
    dxv = sim.x[1] if sim.task == 1 else sim.x[0]
    cur = int((dxv + 1.0) * 7.0 + 0.5)
    if cur < 0:
        cur = 0
    elif cur > NS - 1:
        cur = NS - 1
    for j in range(4):
        x0 = (j % 2) * 36
        y0 = (j // 2) * 16
        cy = y0 + 8
        d.drawText(str(j + 1), x0, cy - 3, 1)
        px0 = x0 + 7
        for x in range(px0, px0 + 2 * NS - 1, 3):
            d.setPixel(x, cy, 1)
        if sim.mind.dead[j]:
            d.blit(NODE_X, px0 + NS - 2, cy - 2, 5, 5, -1, 0, 0)
            continue
        v = nr.v[j]
        px = 0
        py = 0
        for i in range(NS):
            x = px0 + i * 2
            y = cy - int(v[i] * 6.0)
            if i:
                d.drawLine(px, py, x, y, 1)
            px = x
            py = y
        x = px0 + cur * 2
        y = cy - int(v[cur] * 6.0)
        d.drawFilledRectangle(x - 1, y - 1, 3, 3, 1)


def slot_menu():
    items = []
    for s in range(1, 4):
        items.append("SLOT %d%s" % (s, "*" if read_brain(s) is not None else ""))
    items.append("BACK")
    r = list_menu(items, 0)
    if 0 <= r <= 2:
        return r + 1
    return -1


def surgery_menu(sim):
    sel = 0
    while True:
        dead = sim.mind.dead
        items = []
        for j in range(4):
            items.append("NEURON %d %s" % (j + 1, "CUT" if dead[j] else "OK"))
        items.append("HEAL ALL")
        items.append("BACK")
        sel = list_menu(items, sel)
        if sel < 0 or sel == 5:
            return
        if sel == 4:
            for j in range(4):
                dead[j] = False
        else:
            left = 0
            for j in range(4):
                if not dead[j]:
                    left += 1
            if dead[sel] or left > 1:       # always keep at least one neuron
                dead[sel] = not dead[sel]
            else:
                flash("KEEP ONE!", 18)
                continue
        sim.clear_stats()
        sim.mark()


# --------------------------------------------------------------------------
# Exam: the same 20 drops for every brain, then a grade
# --------------------------------------------------------------------------
def _exam_frame(ex, label):
    d.fill(0)
    draw_world(ex)
    d.drawLine(42, 0, 42, 31, 1)
    draw_net(ex, P_IN, P_HID, P_OUT, 0.6, False)
    d.drawLine(0, 32, 71, 32, 1)
    d.drawText(label, 0, 33, 1)
    d.update()


def exam_flow(sim):
    wait_release()
    sc = exam_scenarios(sim.task)
    ex = Sim(sim.mind)
    ex.task = sim.task
    ex.learning = False
    ex.sound = False
    right = 0
    for n in range(EXAM_N):
        ex.new_episode(sc[n])
        ex.msg_t = 0
        label = "EXAM %d/%d" % (n + 1, EXAM_N)
        done = False
        while not done:
            for _ in range(4):
                done = ex.step(-1)
                if done:
                    break
            ex.look()
            _exam_frame(ex, label)
        if ex.ok:
            right += 1
        for _ in range(6):
            _exam_frame(ex, label)
    scores = read_scores()
    t = sim.task
    new = right > scores[t]
    if new:
        scores[t] = right
        write_scores(scores)
    best = scores[t]
    wait_release()
    tick = 0
    while True:
        pad.poll()
        if pad.hit(BA) or pad.hit(BB):
            break
        tick += 1
        d.fill(0)
        ctext(TASKS[t] + " EXAM", 1, 1)
        ctext("%d/%d" % (right, EXAM_N), 11, 1)
        ctext("GRADE " + grade(right), 20, 1)
        if new and (tick >> 3) & 1:
            ctext("NEW BEST!", 30, 1)
        elif not new:
            ctext("BEST %d/%d" % (best, EXAM_N), 30, 1)
        d.update()
    wait_release()


def read_scores():
    sc = [0] * NT
    t = _read("scores.txt")
    try:
        w = t.split()
        if w[0] == "TNWS":
            for i in range(NT):
                if i + 1 < len(w):
                    sc[i] = int(w[i + 1])
    except Exception:
        pass
    return sc


def write_scores(sc):
    return _write("scores.txt", "TNWS " + " ".join([str(v) for v in sc]) + "\n")


# ============================================================================
# CHALLENGES, HELP, MENUS
# ============================================================================
def challenge_menu(sim):
    sel = 0
    while True:
        items = ("WIND: ON" if sim.wind else "WIND: OFF",
                 "FOG: ON" if sim.fog else "FOG: OFF",
                 "TINY: ON" if sim.tiny else "TINY: OFF", "BACK")
        sel = list_menu(items, sel)
        if sel < 0 or sel == 3:
            return
        if sel == 0:
            sim.wind = not sim.wind
        elif sel == 1:
            sim.fog = not sim.fog
        else:
            sim.tiny = not sim.tiny
        sim.clear_stats()
        sim.mark()


HELP_MORE = (
    ("TEACH: you", "steer: L/R", "brain copies", "A: let it go"),
    ("LAB: EXAM,", "SURGERY,", "CHALLENGES"),
    ("EXAM: fixed", "20 drop test", "graded A-F", "best saved"),
    ("SURGERY: cut", "neurons off:", "FOOD needs 1", "BOTH needs 2"),
    ("WIND: drift", "FOG: blurry"),
    ("TINY: small", "creature:", "be precise"),
    ("THINKING:", "dots travel", "along strong", "wires"),
    ("views (B):", "WORLD BRAIN", "STATS GRAPH", "STEER CELLS"),
)


def menu_flow(sim, mode):
    """Pause menu. mode: '' normal or 'teach'.
    Returns '' (just resume), 'teach' or 'stop'."""
    sel = 0
    while True:
        items = ("RESUME",
                 "STOP TEACH" if mode == "teach" else "TEACH IT",
                 "LAB >", "SAVE BRAIN", "LOAD BRAIN",
                 "SOUND: ON" if sim.sound else "SOUND: OFF",
                 "NEW BRAIN", "HOW TO")
        sel = list_menu(items, sel)
        if sel <= 0:
            return ""
        if sel == 1:
            return "stop" if mode == "teach" else "teach"
        elif sel == 2:
            if mode:
                flash("STOP TEACH 1ST")
            else:
                r = lab_menu(sim)
                if r != "back":
                    return r
        elif sel == 5:
            sim.sound = not sim.sound
        elif sel == 7:
            help_pages(HELP + HELP_MORE)
        elif mode:
            flash("STOP FIRST")
        elif sel == 3:
            s = slot_menu()
            if s > 0:
                flash("SAVED!" if save_brain(sim, s) else "SAVE FAILED")
        elif sel == 4:
            s = slot_menu()
            if s > 0:
                if load_brain(sim, s):
                    flash("LOADED!")
                    return ""
                flash("EMPTY SLOT")
        elif sel == 6:
            sim.new_brain()
            flash("NEW BRAIN")
            return ""


def lab_menu(sim):
    """Returns 'back' (stay in the pause menu) or '' (resume)."""
    sel = 0
    while True:
        items = ("EXAM", "SURGERY", "CHALLENGES", "BACK")
        sel = list_menu(items, sel)
        if sel < 0 or sel == 3:
            return "back"
        if sel == 0:
            exam_flow(sim)
            return ""
        if sel == 1:
            surgery_menu(sim)
        else:
            challenge_menu(sim)


main()
