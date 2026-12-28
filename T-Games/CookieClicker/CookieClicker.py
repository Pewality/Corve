# Cookie Clicker for the TinyCircuits Thumby (72x40 mono, MicroPython)
#
# Install: copy to /Games/CookieClicker/CookieClicker.py on the Thumby.
#
# Controls
#   LEFT / RIGHT : switch view  (Cookie <-> Store <-> Stats/Prestige)
#   Cookie view  : A = bake (hold A to auto-repeat)
#   Store view   : UP/DOWN = scroll, A = buy
#   Stats view   : UP/DOWN = scroll, A = sound on/off,
#                  HOLD B for 2s = Ascend (permanent CpS bonus)
#   Any view     : B = grab a Golden Cookie when one is on screen
#
# Saving: thumby.saveData (autosaves every ~15s when something changed,
# and immediately on ascension / achievements).

import os
import time
import math
import random
import thumby

try:
    import ujson as json
except ImportError:
    import json

ticks_ms = time.ticks_ms
ticks_diff = time.ticks_diff
ticks_add = time.ticks_add

SAVE_NAME = "CookieClicker"
SAVE_FILE = "/Saves/CookieClicker.json"   # fallback if thumby.saveData fails
SAVE_KEYS = ("ck", "tot", "run", "own", "upl", "ups", "chips", "asc", "ach",
             "clk", "gold", "snd")

# ------------------------------------------------------------------ data
POWER = 1.0             # global building multiplier: 1.0 = real Cookie Clicker pace
CLICK_BASE = 1.0        # cookies per click at the very start
CLICK_CPS = 0.01        # each click also gives this fraction of your CpS

NAMES = ("Cursor", "Grandma", "Farm", "Mine", "Factory", "Bank", "Temple",
         "Wizard", "Shipmnt", "Alchemy", "Portal", "TimeMch", "Antimat")
BASE_COST = (15.0, 100.0, 1100.0, 12000.0, 130000.0, 1.4e6, 2.0e7, 3.3e8,
             5.1e9, 7.5e10, 1.0e12, 1.4e13, 1.7e14)
BASE_CPS = (0.1, 1.0, 8.0, 47.0, 260.0, 1400.0, 7800.0, 44000.0,
            2.6e5, 1.6e6, 1.0e7, 6.5e7, 4.3e8)
NB = len(NAMES)
GROWTH = 1.15

# Upgrades: (name, cost, kind, index, need, mult)
#   'c' click power x mult        (unlocks when total baked >= need)
#   'b' building[index] x mult    (unlocks when owned[index] >= need)
#   'g' ALL production x mult     (unlocks when total baked >= need)
#   'x' golden-cookie perks       (index 0 = spawn faster, 1 = effects last
#                                  2x, 2 = cookies stay 2x longer)
# NOTE: the first 11 entries keep their order so old saves still match.
UPS = [
    ("Tap x2", 500.0, 'c', 0, 200.0, 2.0),
    ("Tap x2 II", 5e4, 'c', 0, 2e4, 2.0),
    ("Tap x2 III", 5e6, 'c', 0, 2e6, 2.0),
]
for _i in range(8):
    UPS.append((NAMES[_i] + " x2", BASE_COST[_i] * 50.0, 'b', _i, 10, 2.0))
for _n, _c in (("IV", 5e8), ("V", 5e10), ("VI", 5e12)):
    UPS.append(("Tap x2 " + _n, _c, 'c', 0, _c * 0.4, 2.0))
for _i in range(8, NB):
    UPS.append((NAMES[_i] + " x2", BASE_COST[_i] * 50.0, 'b', _i, 10, 2.0))
for _t in ((" x2+", 500.0, 25, 2.0), (" x3", 5000.0, 50, 3.0),
           (" x3+", 50000.0, 100, 3.0)):
    for _i in range(NB):
        UPS.append((NAMES[_i] + _t[0], BASE_COST[_i] * _t[1], 'b', _i,
                    _t[2], _t[3]))
UPS.append(("Warm Oven", 2e4, 'g', 0, 5e3, 1.5))
UPS.append(("Baker's Hat", 5e6, 'g', 0, 1e6, 1.5))
UPS.append(("Gold Whisk", 5e9, 'g', 0, 1e9, 2.0))
UPS.append(("Choc Rain", 5e12, 'g', 0, 1e12, 2.0))
UPS.append(("Sugar Rush", 5e15, 'g', 0, 1e15, 3.0))
UPS.append(("Cosmic Oven", 5e18, 'g', 0, 1e18, 5.0))
UPS.append(("Lucky Day", 2e6, 'x', 0, 3e5, 1.0))
UPS.append(("Long Fx", 2e8, 'x', 1, 3e7, 1.0))
UPS.append(("Gold Eye", 2e10, 'x', 2, 3e9, 1.0))
N_UPS = len(UPS)

# Achievements: (name, kind, a, b)
#   k clicks>=a, t total>=a, o owned[a]>=b, g golden>=a, p ascents>=a,
#   u upgrades bought>=a
ACH = (
    ("First Bake", 'k', 1, 0),
    ("100 Clicks", 'k', 100, 0),
    ("Hundred", 't', 100.0, 0),
    ("Thousand", 't', 1e3, 0),
    ("Million", 't', 1e6, 0),
    ("Billion", 't', 1e9, 0),
    ("Trillion", 't', 1e12, 0),
    ("10 Cursors", 'o', 0, 10),
    ("Nana Club", 'o', 1, 10),
    ("Farmhand", 'o', 2, 10),
    ("Industry", 'o', 4, 1),
    ("Banker", 'o', 5, 1),
    ("Faithful", 'o', 6, 1),
    ("Sorcerer", 'o', 7, 1),
    ("Lucky!", 'g', 1, 0),
    ("Goldmine", 'g', 10, 0),
    ("Ascended", 'p', 1, 0),
    ("Shipping", 'o', 8, 1),
    ("Alchemist", 'o', 9, 1),
    ("Gatekeeper", 'o', 10, 1),
    ("Time Lord", 'o', 11, 1),
    ("Antimatter", 'o', 12, 1),
    ("Upgraded", 'u', 1, 0),
    ("Overhaul", 'u', 25, 0),
    ("Quadrillion", 't', 1e15, 0),
)
N_ACH = len(ACH)

SUF = ("", "K", "M", "B", "T", "Qa", "Qi", "Sx")
BOUNCE = (0, 2, 3, 3, 2, 1, 0)

ASC_HOLD = 2.0          # seconds of holding B to ascend
ASC_DIV = 1e6           # run cookies needed per (chip^2)
CHIP_BONUS = 0.10       # +10% CpS per prestige chip

U, D, L, R, A, B = 0, 1, 2, 3, 4, 5


def _btn(*names):
    for n in names:
        b = getattr(thumby, n, None)
        if b is not None:
            return b
    raise AttributeError("thumby has no button " + names[0])


BTNS = (_btn("buttonU", "dpadU"), _btn("buttonD", "dpadD"),
        _btn("buttonL", "dpadL"), _btn("buttonR", "dpadR"),
        _btn("buttonA"), _btn("buttonB"))


# --------------------------------------------------------------- helpers
def _mkdir(path):
    try:
        os.mkdir(path)
    except Exception:
        pass


def rnd(a, b):
    """Random int in [a, b]."""
    return a + (random.getrandbits(16) * (b - a + 1)) // 65536


def _sc(n):
    if n < 100:
        t = int(n * 10 + 0.5)
        if t % 10:
            return "%d.%d" % (t // 10, t % 10)
        return "%d" % (t // 10)
    return "%d" % int(n)


def fmt(n):
    """Compact number: 12, 0.3, 1.2K, 34M, 5.6B ..."""
    if n < 1000:
        return _sc(n)
    i = 0
    while n >= 999.95 and i < 7:
        n /= 1000.0
        i += 1
    return _sc(n) + SUF[i]


def make_bitmap(w, h, fn):
    """Build a Thumby-format bitmap (column bytes, LSB = top pixel)."""
    buf = bytearray(w * ((h + 7) // 8))
    for y in range(h):
        for x in range(w):
            if fn(x, y):
                buf[(y >> 3) * w + x] |= 1 << (y & 7)
    return buf


_CHIPS = ((7, 7), (14, 6), (11, 12), (5, 14), (16, 15), (10, 18), (17, 10))


_SPECKS = ((10, 4), (15, 10), (4, 9), (8, 10), (19, 14), (13, 16), (6, 19), (14, 20), (18, 7))


def _cookie_px(x, y):
    dx = x - 11.5
    dy = y - 11.5
    d = dx * dx + dy * dy
    if d > 132.0:                    # outside disc (r ~ 11.5)
        return False
    if 90.0 < d < 104.0:             # thin inner bevel ring
        return False
    if (x, y) in _SPECKS:            # tiny dark crumbs
        return False
    for c in _CHIPS:                 # chocolate chips (2x2 holes)
        if c[0] <= x <= c[0] + 1 and c[1] <= y <= c[1] + 1:
            return False
    return True


def _gold_px(x, y):
    dx = x - 4
    dy = y - 4
    d = dx * dx + dy * dy
    if 9 <= d <= 20:                 # outer ring
        return True
    if d < 9 and (dx == 0 or dy == 0) and d <= 4:   # centre plus
        return True
    return False


COOKIE = make_bitmap(24, 24, _cookie_px)
GOLD = make_bitmap(9, 9, _gold_px)

ICON_ART = (
    ("#......", "##.....", "###....", "####...", "#####..", "###....", ".#.#..."),  # cursor
    (".#####.", "#.....#", "#.#.#.#", "#.....#", "#.###.#", ".#...#.", "..###.."),  # grandma
    (".#...#.", "..#.#..", "...#...", "...#...", ".#.#.#.", "#######", "......."),  # farm
    (".###...", "#...#..", "....#..", "...#.#.", "..#...#", ".#.....", "#......"),  # mine
    (".#.#...", ".#.#...", ".#.####", "#######", "#.#.#.#", "#######", "#######"),  # factory
    ("...#...", "..###..", ".#####.", "#######", ".#.#.#.", ".#.#.#.", "#######"),  # bank
    ("...#...", "..###..", "..#.#..", ".#####.", ".#.#.#.", "#######", "#######"),  # temple
    ("...#...", "..###..", "..###..", ".#####.", ".#####.", "#######", "......."),  # wizard
    ("...#...", "..###..", "..#.#..", "..###..", ".#####.", ".#.#.#.", "#.....#"),  # shipment
    ("..###..", "...#...", "..###..", ".#...#.", "#.###.#", "#.###.#", ".#####."),  # alchemy
    (".#####.", "#.....#", "#.###.#", "#.#.#.#", "#.###.#", "#.....#", ".#####."),  # portal
    (".#####.", "#..#..#", "#..#..#", "#..##.#", "#.....#", "#.....#", ".#####."),  # time machine
    ("#.....#", ".#...#.", "..###..", "..###..", "..###..", ".#...#.", "#.....#"),  # antimatter
)
MINI_ART = (".#####.", "#######", "##.####", "#######", "####.##", "#######", ".#####.")


def art_bitmap(rows, inv=False):
    return make_bitmap(7, 7, lambda x, y: (rows[y][x] == '#') != inv)


ICONS = [art_bitmap(a) for a in ICON_ART]
ICONS_INV = [art_bitmap(a, True) for a in ICON_ART]
MINI = art_bitmap(MINI_ART)

# small sine table for the milk waves (values -2..2)
SINT = tuple(int(round(1.6 * math.sin(i * 6.2832 / 24))) for i in range(24))


# ------------------------------------------------------------------ game
class Game:
    def __init__(self):
        # persistent
        self.cookies = 0.0
        self.total = 0.0
        self.run = 0.0
        self.owned = [0] * NB
        self.ups = [0] * N_UPS
        self.chips = 0
        self.asc = 0
        self.ach = 0
        self.clicks = 0
        self.golds = 0
        self.snd = True
        # derived
        self.pmult = 1.0
        self.base_cps = 0.0
        self.click_base = 1.0
        self.cps = 0.0
        self.cval = 1.0
        # session
        self.view = 0
        self.sel = 0
        self.top = 0
        self.st_off = 0
        self.bn = -1
        self.parts = []
        self.fz = 0.0
        self.cf = 0.0
        self.fz_max = 30.0
        self.cf_max = 13.0
        self.fxm = 1.0
        self.gcd = 1.0
        self.glm = 1.0
        self.gold = None
        self.gold_life = 0.0
        self.gold_cd = float(rnd(25, 50))
        self.toast = ""
        self.toast_t = 0.0
        self.hold_t = 0.0
        self.hold_a = 0.0
        self.rep = 0.0
        self.b_used = False
        self.prev = [False] * 6
        self.cur = [False] * 6
        self.q = []
        self.q_until = ticks_ms()
        self.dirty = False
        self.save_t = 0.0
        self.ach_t = 0.0
        self.tick_t = 0.0
        self.frame = 0
        self.title = True
        self.ach_n = 0
        self.rain_n = 0
        self.rain = [[rnd(0, 68), rnd(0, 38), rnd(2, 4)] for _ in range(8)]
        self.sd = None
        self.save_ok = 0          # 0 = not yet, 1 = saved OK, 2 = FAILED
        self.saved_flash = 0
        self.load()
        self.ach_n = self.count_ach()
        self.recalc()
        self.save()               # write once at start: proves saving works

    # ------------------------------------------------------- save / load
    def snapshot(self):
        return {
            "ck": self.cookies, "tot": self.total, "run": self.run,
            "own": self.owned, "upl": self.ups, "chips": self.chips,
            "asc": self.asc, "ach": self.ach, "clk": self.clicks,
            "gold": self.golds, "snd": self.snd, "v": 3,
        }

    def apply(self, dt):
        g = dt.get
        try:
            self.cookies = float(g("ck", 0.0))
            self.total = float(g("tot", 0.0))
            self.run = float(g("run", 0.0))
            own = g("own", None) or [0] * NB
            self.owned = [int(own[i]) if i < len(own) else 0
                          for i in range(NB)]
            upl = g("upl", None)
            if upl is None:              # migrate old bitmask saves
                old = int(g("ups", 0))
                upl = [(old >> j) & 1 for j in range(N_UPS)]
            self.ups = [1 if (j < len(upl) and upl[j]) else 0
                        for j in range(N_UPS)]
            self.chips = int(g("chips", 0))
            self.asc = int(g("asc", 0))
            self.ach = int(g("ach", 0))
            self.clicks = int(g("clk", 0))
            self.golds = int(g("gold", 0))
            self.snd = bool(g("snd", True))
        except Exception:
            pass

    def load(self):
        data = None
        try:
            sd = thumby.saveData
            sd.setName(SAVE_NAME)
            self.sd = sd
            if sd.hasItem("tot"):
                data = {}
                for k in SAVE_KEYS:
                    if sd.hasItem(k):
                        data[k] = sd.getItem(k)
        except Exception:
            self.sd = None
        if data is None:                 # try the fallback file
            try:
                f = open(SAVE_FILE, "r")
                data = json.loads(f.read())
                f.close()
            except Exception:
                data = None
        if data:
            self.apply(data)

    def save(self):
        self.dirty = False
        self.save_t = 0.0
        snap = self.snapshot()
        ok = False
        if self.sd is not None:
            try:
                for k in snap:
                    self.sd.setItem(k, snap[k])
                try:
                    self.sd.save()
                except OSError:          # /Saves folder missing: create + retry
                    _mkdir("/Saves")
                    self.sd.save()
                ok = True
            except Exception:
                ok = False
        if not ok:                       # fallback: plain JSON file
            try:
                _mkdir("/Saves")
                f = open(SAVE_FILE, "w")
                f.write(json.dumps(snap))
                f.close()
                ok = True
            except Exception:
                ok = False
        self.save_ok = 1 if ok else 2
        if ok:
            self.saved_flash = 25

    # ------------------------------------------------------------ economy
    def recalc(self):
        bm = [1.0] * NB
        cm = 1.0
        gm = 1.0
        gcd = 1.0
        fxm = 1.0
        glm = 1.0
        for j in range(N_UPS):
            if self.ups[j]:
                u = UPS[j]
                k = u[2]
                if k == 'c':
                    cm *= u[5]
                elif k == 'b':
                    bm[u[3]] *= u[5]
                elif k == 'g':
                    gm *= u[5]
                elif u[3] == 0:
                    gcd = 0.6
                elif u[3] == 1:
                    fxm = 2.0
                else:
                    glm = 2.0
        base = 0.0
        for i in range(NB):
            base += self.owned[i] * BASE_CPS[i] * bm[i]
        self.pmult = 1.0 + CHIP_BONUS * self.chips
        self.base_cps = base * self.pmult * gm * POWER
        self.click_base = CLICK_BASE * cm * self.pmult * gm
        self.gcd = gcd
        self.fxm = fxm
        self.glm = glm
        self.update_eff()

    def update_eff(self):
        self.cps = self.base_cps * (7.0 if self.fz > 0 else 1.0)
        n = 0
        if self.cps >= 1.0:
            n = 1 + int(math.log(self.cps) / 1.2)
        self.rain_n = 8 if n > 8 else n
        cv = self.click_base + CLICK_CPS * self.base_cps
        self.cval = cv * (77.0 if self.cf > 0 else 1.0)

    def item_cost(self, it):
        if it[0] == 0:
            x = BASE_COST[it[1]] * (GROWTH ** self.owned[it[1]])
            if x < 1e6:
                x = float(int(x + 0.5))
            return x
        return UPS[it[1]][1]

    def unlocked(self, j):
        u = UPS[j]
        if u[2] == 'b':
            return self.owned[u[3]] >= u[4]
        return self.total >= u[4]

    def store_list(self):
        out = [(0, i) for i in range(NB)]
        ul = []
        for j in range(N_UPS):
            if not self.ups[j] and self.unlocked(j):
                ul.append((UPS[j][1], j))
        ul.sort()
        for c, j in ul:
            out.append((1, j))
        return out

    def item_name(self, it):
        if it[0] == 0:
            return NAMES[it[1]]
        return UPS[it[1]][0]

    def buy(self, it):
        c = self.item_cost(it)
        if self.cookies < c:
            self.sfx(((170, 90),))
            return
        self.cookies -= c
        if it[0] == 0:
            self.owned[it[1]] += 1
        else:
            self.ups[it[1]] = 1
        self.recalc()
        self.sfx(((880, 35), (1320, 60)))
        self.save()

    def asc_gain(self):
        r = self.run / ASC_DIV
        if r < 1.0:
            return 0
        return int(math.sqrt(r))

    def ascend(self):
        gain = self.asc_gain()
        if gain < 1:
            return
        self.chips += gain
        self.asc += 1
        self.cookies = 0.0
        self.run = 0.0
        self.owned = [0] * NB
        self.ups = [0] * N_UPS
        self.fz = 0.0
        self.cf = 0.0
        self.gold = None
        self.hold_t = 0.0
        self.recalc()
        self.view = 0
        self.sel = 0
        self.top = 0
        self.say("+%d CHIPS!" % gain, 3.0)
        self.sfx(((523, 70), (659, 70), (784, 70), (1047, 150)))
        self.check_ach()
        self.save()

    # ------------------------------------------------------- achievements
    def ach_ok(self, i):
        a = ACH[i]
        k = a[1]
        if k == 'k':
            return self.clicks >= a[2]
        if k == 't':
            return self.total >= a[2]
        if k == 'o':
            return self.owned[a[2]] >= a[3]
        if k == 'g':
            return self.golds >= a[2]
        if k == 'u':
            return sum(self.ups) >= a[2]
        return self.asc >= a[2]

    def check_ach(self):
        for i in range(N_ACH):
            if not ((self.ach >> i) & 1) and self.ach_ok(i):
                self.ach |= 1 << i
                self.ach_n = self.count_ach()
                self.say("*" + ACH[i][0] + "*", 2.0)
                self.sfx(((988, 60), (1319, 120)))
                self.dirty = True
                self.save_t = 99.0   # save soon

    # ------------------------------------------------------------- helpers
    def say(self, msg, t=1.6):
        self.toast = msg
        self.toast_t = t

    def sfx(self, seq, force=True):
        if not self.snd:
            return
        if force:
            self.q = list(seq)
            self.q_until = ticks_ms()
        elif not self.q and ticks_diff(ticks_ms(), self.q_until) >= 0:
            self.q = list(seq)
            self.q_until = ticks_ms()

    def sfx_step(self, now):
        if self.q and ticks_diff(now, self.q_until) >= 0:
            f, d = self.q.pop(0)
            thumby.audio.play(f, d)
            self.q_until = ticks_add(now, d)

    def jp(self, i):
        return self.cur[i] and not self.prev[i]

    def earn(self, v):
        self.cookies += v
        self.total += v
        self.run += v

    def click(self):
        v = self.cval
        self.earn(v)
        self.clicks += 1
        self.bn = 0
        self.dirty = True
        if len(self.parts) < 4:
            t = "+" + fmt(v)
            px = min(rnd(40, 60), 72 - 6 * len(t))
            self.parts.append([px, 8, t, 14])
        self.sfx(((1200, 14),), False)

    def spawn_gold(self):
        self.gold = (rnd(0, 62), rnd(0, 30))
        self.gold_life = 10.0 * self.glm
        self.sfx(((1568, 45), (2093, 45), (1568, 45), (2093, 70)))

    def collect_gold(self):
        self.gold = None
        self.gold_cd = float(rnd(45, 100)) * self.gcd
        self.golds += 1
        self.dirty = True
        r = rnd(0, 99)
        if r < 45:
            bonus = min(self.cookies * 0.15, self.cps * 900.0) + 13.0
            self.earn(bonus)
            self.say("LUCKY +" + fmt(bonus), 2.2)
        elif r < 80:
            self.fz = 30.0 * self.fxm
            self.fz_max = self.fz
            self.update_eff()
            self.say("FRENZY x7!", 2.2)
        else:
            self.cf = 13.0 * self.fxm
            self.cf_max = self.cf
            self.update_eff()
            self.say("CLICK x77!", 2.2)
        self.sfx(((1047, 40), (1319, 40), (1568, 90)))
        self.check_ach()

    # -------------------------------------------------------------- update
    def read_input(self):
        self.prev = self.cur
        self.cur = [b.pressed() for b in BTNS]

    def update(self, dt):
        self.frame += 1

        # production
        g = self.cps * dt
        if g > 0:
            self.earn(g)

        # timed effects
        if self.fz > 0:
            self.fz -= dt
            if self.fz <= 0:
                self.fz = 0.0
                self.update_eff()
        if self.cf > 0:
            self.cf -= dt
            if self.cf <= 0:
                self.cf = 0.0
                self.update_eff()
        if self.toast_t > 0:
            self.toast_t -= dt
        if self.saved_flash > 0:
            self.saved_flash -= 1

        # bounce + particles
        if self.bn >= 0:
            self.bn += 1
            if self.bn >= len(BOUNCE):
                self.bn = -1
        for p in self.parts:
            p[1] -= 1
            p[3] -= 1
        if self.view == 0:
            for i in range(self.rain_n):
                q = self.rain[i]
                if self.frame % q[2] == 0:
                    q[1] += 1
                    if q[1] > 38:
                        q[1] = -3
                        q[0] = rnd(0, 68)
        self.parts = [p for p in self.parts if p[3] > 0]

        # golden cookie lifecycle
        if self.gold is None:
            self.gold_cd -= dt
            if self.gold_cd <= 0:
                self.spawn_gold()
        else:
            self.gold_life -= dt
            if self.gold_life <= 0:
                self.gold = None
                self.gold_cd = float(rnd(40, 90)) * self.gcd

        # B: golden cookie (any view)
        if self.cur[B]:
            if self.jp(B) and self.gold is not None:
                self.collect_gold()
                self.b_used = True
        else:
            self.b_used = False

        # view switching
        if self.jp(R):
            self.view = (self.view + 1) % 3
            self.hold_t = 0.0
        elif self.jp(L):
            self.view = (self.view + 2) % 3
            self.hold_t = 0.0

        if self.dirty and (self.jp(R) or self.jp(L)):
            self.save()
        v = self.view
        if v == 0:
            self.upd_cookie(dt)
        elif v == 1:
            self.upd_store()
        else:
            self.upd_stats(dt)

        # periodic jobs
        self.ach_t += dt
        if self.ach_t >= 0.5:
            self.ach_t = 0.0
            self.check_ach()
        self.save_t += dt
        if self.dirty and self.save_t >= 5.0:
            self.save()

    def upd_cookie(self, dt):
        if self.jp(A):
            self.click()
            self.hold_a = 0.0
            self.rep = 0.0
        elif self.cur[A]:
            self.hold_a += dt
            if self.hold_a > 0.35:
                self.rep += dt
                if self.rep >= 0.12:
                    self.rep -= 0.12
                    self.click()
        else:
            self.hold_a = 0.0
            self.rep = 0.0

    def upd_store(self):
        items = self.store_list()
        n = len(items)
        if self.sel >= n:
            self.sel = n - 1
        if self.jp(D) and self.sel < n - 1:
            self.sel += 1
            self.sfx(((660, 8),), False)
        if self.jp(U) and self.sel > 0:
            self.sel -= 1
            self.sfx(((660, 8),), False)
        if self.sel < self.top:
            self.top = self.sel
        if self.sel > self.top + 2:
            self.top = self.sel - 2
        if self.jp(A):
            self.buy(items[self.sel])
            n2 = len(self.store_list())
            if self.sel >= n2:
                self.sel = n2 - 1

    def stat_lines(self):
        ln = [
            "Baked " + fmt(self.total),
            "Run " + fmt(self.run),
            "Chips %d" % self.chips,
            "Bonus x" + fmt(self.pmult),
            "Ascents %d" % self.asc,
            "Upgr %d/%d" % (sum(self.ups), N_UPS),
            "Sound:" + ("ON" if self.snd else "OFF"),
            "Save:" + ("OK" if self.save_ok == 1 else
                       ("FAILED" if self.save_ok == 2 else "--")),
            "Ach %d/%d" % (self.count_ach(), N_ACH),
        ]
        for i in range(N_ACH):
            if (self.ach >> i) & 1:
                ln.append("*" + ACH[i][0])
            else:
                ln.append("-" + ACH[i][0])
        return ln

    def count_ach(self):
        c = 0
        for i in range(N_ACH):
            if (self.ach >> i) & 1:
                c += 1
        return c

    def upd_stats(self, dt):
        n = len(self.stat_lines())
        if self.jp(D) and self.st_off < n - 3:
            self.st_off += 1
        if self.jp(U) and self.st_off > 0:
            self.st_off -= 1
        if self.jp(A):
            self.snd = not self.snd
            self.dirty = True
            if self.snd:
                self.sfx(((880, 40),))
        # ascension hold
        if (self.cur[B] and not self.b_used and self.asc_gain() >= 1):
            prev = self.hold_t
            self.hold_t += dt
            if int(prev * 2.5) != int(self.hold_t * 2.5):
                self.sfx(((330 + int(self.hold_t * 250), 25),))
            if self.hold_t >= ASC_HOLD:
                self.ascend()
        else:
            self.hold_t = 0.0

    # ---------------------------------------------------------------- draw
    def dots(self):
        d = thumby.display
        for i in range(3):
            x = 61 + i * 4
            if i == self.view:
                d.drawFilledRectangle(x, 1, 3, 3, 1)
            else:
                d.setPixel(x + 1, 2, 1)

    def draw(self):
        d = thumby.display
        d.fill(0)
        v = self.view
        if v == 0:
            self.draw_cookie()
        elif v == 1:
            self.draw_store()
        else:
            self.draw_stats()
        self.draw_gold()
        if self.toast_t > 0:
            w = len(self.toast) * 6
            d.drawFilledRectangle(0, 32, 72, 8, 1)
            d.drawText(self.toast, (72 - w) // 2, 32, 0)
        if self.saved_flash > 0:          # little check mark = game saved
            d.drawFilledRectangle(62, 4, 9, 7, 0)
            for i in range(7):
                d.setPixel(63 + i, 7 + i if i < 3 else 11 - i, 1)

    def draw_milk(self, level):
        d = thumby.display
        base = 39 - level
        ph = self.frame // 2
        d.drawFilledRectangle(0, base + 2, 72, level - 1, 1)
        for x in range(72):
            c = base + SINT[(x + ph) % 24]
            if c < base + 2:
                d.drawFilledRectangle(x, c, 1, base + 2 - c, 1)

    def label(self, txt, y):
        d = thumby.display
        d.drawFilledRectangle(0, y, len(txt) * 6, 8, 0)
        d.drawText(txt, 0, y, 1)

    def draw_cookie(self):
        d = thumby.display
        # falling mini cookies (more CpS = more rain)
        for i in range(self.rain_n):
            q = self.rain[i]
            x = q[0]
            y = q[1]
            if 0 <= y < 36:
                d.setPixel(x + 1, y, 1)
                d.drawFilledRectangle(x, y + 1, 3, 1, 1)
                d.setPixel(x + 1, y + 2, 1)
        # milk rises with achievements
        self.draw_milk(3 + self.ach_n * 2 // N_ACH)
        # left column: count + CpS
        self.label(fmt(self.cookies), 0)
        self.label("cookies", 8)
        if self.fz > 0:
            d.drawFilledRectangle(0, 16, int(42 * self.fz / self.fz_max), 1, 1)
        if self.cf > 0:
            d.drawFilledRectangle(0, 17, int(42 * self.cf / self.cf_max), 1, 1)
        self.label(fmt(self.cps), 18)
        if self.fz > 0 and (self.cf <= 0 or (self.frame // 20) % 2 == 0):
            self.label("FRENZY", 26)
        elif self.cf > 0:
            self.label("CLICK!", 26)
        else:
            self.label("per sec", 26)
        # the big cookie
        off = BOUNCE[self.bn] if self.bn >= 0 else 0
        d.blit(COOKIE, 46, 6 - off, 24, 24, -1, 0, 0)
        for p in self.parts:
            w = len(p[2]) * 6
            d.drawFilledRectangle(p[0] - 1, p[1] - 1, w + 1, 9, 0)
            d.drawText(p[2], p[0], p[1], 1)
        self.dots()

    def draw_title(self):
        d = thumby.display
        d.fill(0)
        self.draw_milk(4)
        d.blit(COOKIE, 3, 5, 24, 24, -1, 0, 0)
        d.drawText("Cookie", 31, 4, 1)
        d.drawText("Clicker", 30, 13, 1)
        if (self.frame // 12) % 2 == 0:
            d.drawText("Press A", 30, 24, 1)
        thumby.display.drawLine(31, 22, 70, 22, 1)

    def draw_store(self):
        d = thumby.display
        items = self.store_list()
        n = len(items)
        d.blit(MINI, 0, 0, 7, 7, -1, 0, 0)
        d.drawText(fmt(self.cookies), 9, 0, 1)
        self.dots()
        for it in items:
            if it[0] == 1 and self.cookies >= self.item_cost(it):
                if (self.frame // 8) % 2:
                    d.drawText("UP", 47, 0, 1)
                break
        for r in range(3):
            idx = self.top + r
            if idx >= n:
                break
            it = items[idx]
            y = 8 + r * 8
            sel = (idx == self.sel)
            if sel:
                d.drawFilledRectangle(0, y, 68, 8, 1)
            col = 0 if sel else 1
            if it[0] == 0:
                ic = ICONS_INV[it[1]] if sel else ICONS[it[1]]
                d.blit(ic, 1, y, 7, 7, -1, 0, 0)
                d.drawText(NAMES[it[1]], 9, y, col)
                s = str(self.owned[it[1]])
                d.drawText(s, 68 - 6 * len(s), y, col)
            else:
                d.drawText(self.item_name(it), 1, y, col)
        # scrollbar
        d.drawLine(71, 8, 71, 31, 1)
        if n > 3:
            th = max(3, 24 * 3 // n)
            pos = (24 - th) * self.top // (n - 3)
            d.drawFilledRectangle(70, 8 + pos, 2, th, 1)
        # cost line
        it = items[self.sel]
        c = self.item_cost(it)
        d.drawText("$" + fmt(c), 0, 32, 1)
        if self.cookies >= c:
            d.drawFilledRectangle(50, 32, 22, 8, 1)
            d.drawText("BUY", 52, 32, 0)

    def draw_stats(self):
        d = thumby.display
        d.blit(MINI, 0, 0, 7, 7, -1, 0, 0)
        d.drawText("STATS", 9, 0, 1)
        self.dots()
        ln = self.stat_lines()
        for r in range(3):
            i = self.st_off + r
            if i < len(ln):
                d.drawText(ln[i], 0, 8 + r * 8, 1)
        gain = self.asc_gain()
        if gain < 1:
            d.drawText("Need 1M run", 0, 32, 1)
        elif self.hold_t > 0:
            w = int(72 * self.hold_t / ASC_HOLD)
            d.drawRectangle(0, 33, 72, 7, 1)
            d.drawFilledRectangle(0, 33, w, 7, 1)
        else:
            d.drawText("Hold B +%d" % gain, 0, 32, 1)

    def draw_gold(self):
        if self.gold is None:
            return
        if self.gold_life < 3.0 and (self.frame // 3) % 2:
            return
        d = thumby.display
        x, y = self.gold
        d.drawFilledRectangle(x - 1, y - 1, 11, 11, 0)
        d.blit(GOLD, x, y, 9, 9, -1, 0, 0)
        cx = x + 4
        cy = y + 4
        r = 6 + (self.frame // 3) % 2
        d.setPixel(cx - r, cy, 1)
        d.setPixel(cx + r, cy, 1)
        d.setPixel(cx, cy - r, 1)
        d.setPixel(cx, cy + r, 1)
        r2 = 9 - r
        d.setPixel(cx - r2, cy - r2, 1)
        d.setPixel(cx + r2, cy + r2, 1)


# ------------------------------------------------------------------ main
def main():
    g = Game()
    thumby.display.setFPS(30)
    last = ticks_ms()
    while True:
        now = ticks_ms()
        dt = ticks_diff(now, last) / 1000.0
        last = now
        if dt > 1.0:
            dt = 1.0
        g.read_input()
        if g.title:
            g.frame += 1
            if g.jp(A) or g.jp(B):
                g.title = False
                g.sfx(((784, 60), (1047, 90)))
            g.draw_title()
        else:
            g.update(dt)
            g.draw()
        g.sfx_step(now)
        thumby.display.update()


main()
