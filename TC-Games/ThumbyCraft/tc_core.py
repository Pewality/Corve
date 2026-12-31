# ThumbyCraft core: state, physics, controls, interaction, crafting, save/load
VER = 18
import math
import gc
from array import array
import tc_base as D
import tc_base as R
import tc_base as H
import tc_act

sin = math.sin
cos = math.cos
floor = math.floor

LV = ((30, 1, 600, 0), (30, 2, 400, 540), (26, 2, 350, 400), (22, 2, 200, 330), (20, 2, 0, 370), (18, 2, 0, 220), (16, 2, 0, 110), (14, 2, 0, 45), (12, 2, 0, 0))
_th = bytearray(256)
for _i in (12, 62, 74):
    _th[_i] = 1
for _i in (44, 45):
    _th[_i] = 2
for _i in (46, 47, 53, 63, 75) + tuple(range(200, 216)):
    _th[_i] = 3
THN = bytes(_th)
THB = ((0.28, 0.72, 0.0, 0.8, 0.28, 0.72), (0.2, 0.8, 0.0, 0.7, 0.2, 0.8), (0.0, 1.0, 0.0, 0.2, 0.0, 1.0))
del _th, _i
TOOLS = (16, 17, 18, 19, 20, 21, 22, 34, 35, 36, 37, 38, 39, 100, 112, 113, 114, 115) + tuple(range(216, 232))
RS_IDS = (43, 44, 45, 46, 47, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 71, 72, 73, 74, 75, 76, 77, 78, 79, 82, 83)

FOOD = {103: 4.0, 104: 2.0, 105: 8.0, 106: 3.0, 107: 8.0, 108: 2.0, 109: 6.0, 110: 2.0, 111: 6.0, 116: 8.0, 117: 3.0}

class Game(tc_act.Act):
    def __init__(s, SX, SY, SZ, pre=None):
        s.SX = SX
        s.SY = SY
        s.SZ = SZ
        N = SX * SY * SZ
        s.N = N
        s.offF = N
        s.offT = N + 256
        s.offA = N + 1024
        s.offD = N + 2048
        if pre:
            s.T, s.BUF, s.W = pre
        else:
            s.W = bytearray(N + 2048 + 4096)
            s.BUF = bytearray(64 * 64 * 2)
            s.T = D.tex()
        s.offR = (len(s.T) - 2048) // 2
        s.S = array("i", [0] * 96)
        s.S2 = array("i", [0] * 96)
        s.sharp = 1
        s.dsel = 0
        s.keep = False
        s.cc = False
        s.icc = {}
        s.ic8 = {}
        W = s.W
        for i in range(len(D.NAMES)):
            W[N + i] = D.RF[i]
            for k in range(3):
                W[N + 256 + i * 3 + k] = D.TILES[i * 3 + k]
            a = D.AVG[i]
            W[N + 1024 + i * 2] = a & 255
            W[N + 1024 + i * 2 + 1] = a >> 8
            W[N + 1536 + i] = D.TOPT[i]
        s.seed = 1
        s.mode = 0
        s.scheme = 0
        s.invy = False
        s.rstep = 1
        s.dim = 0
        s.showfps = False
        s.coords = False
        s.autosave = 0
        s.volume = 5
        s.wmode = 0
        s.flyspd = 1
        s.vd = 1
        s.q = 2
        s.good = 0
        s.hold = 8
        s.since = 99
        s.rn = 12345
        s.reset_state()

    def rnd(s):
        s.rn = (s.rn * 75 + 74) % 65537
        return s.rn / 65537.0

    def reset_state(s):
        s.px = s.SX / 2.0
        s.py = s.SY - 4.0
        s.pz = s.SZ / 2.0
        s.bc = None
        s.tout = False
        s.wx = 0
        s.wz = 0
        s.vx = s.vy = s.vz = 0.0
        s.yaw = 0.0
        s.pitch = 0.0
        s.hp = 20.0
        s.food = 20.0
        s.t_hung = 0.0
        s.t_starve = 0.0
        s.air = 10.0
        s.fly = False
        s.ground = False
        s.inw = False
        s.dead = 0.0
        s.wait = 0.0
        s.won = 0.0
        s.hot = 0
        s.inv_id = bytearray(32)
        s.inv_n = bytearray(32)
        s.tod = 0.1
        s.meta = {}
        s.chests = {}
        s.furn = {}
        s.mobs = []
        s.arrows = []
        s.fq = set()
        s.fall = set()
        s.rsset = set()
        s.rs_dirty = True
        s.rsd = {}
        s.rs_P = set()
        s.rs_t = 0.0
        s.lights = set()
        s.lt = []
        s.timers = {}
        s.spawn = (s.SX / 2.0, s.SY - 4.0, s.SZ / 2.0)
        s.portal = (0, 0, 0)
        s.brk = None
        s.brk_t = 0.0
        s.flash = 0.0
        s.msg = ""
        s.arm = bytearray(4)
        s.msg_t = 0.0
        s.lastwalk = 0
        s.rev = False
        s.pl_t = -1
        s.chord = False
        s.t_fluid = 0.0
        s.t_lava = 0
        s.fcur = []
        s.t_fall = 0.0
        s.t_fall = 0.0
        s.t_mob = 0.0
        s.t_regen = 0.0
        s.items = []
        s.t_cact = 0.0
        s.shake = 0.0
        s.fallv = 0.0
        s.dim = 0
        s.pos0 = None
        s.bed = None
        s.slept = 0
        s.pin = 0.0
        s.pgate = False
        s.go = False
        s.boom = None
        s.parts = []
        s.swing = 0.0
        s.bob = 0.0
        s.inv_t = 0.0
        s.why = ""
        s.deaths = 0
        s.tg = None
        s.bolt = 0.0
        s.bx = 60
        s.nb = 8.0
        s.wl = 0.0
        s.weather = 0
        s.wt = 90.0
        s.gmask = 0
        s.kills = 0
        s.days = 0
        s.gt = 0.0
        s.glast = 0.0

    def get(s, x, y, z):
        if y >= s.SY:
            return 0
        if y < 0:
            return 92
        return s.W[((x % s.SX) * s.SZ + z % s.SZ) * s.SY + y]

    def set(s, x, y, z, b, f=-1):
        if y < 1 or y >= s.SY - s.dim:
            return
        x %= s.SX
        z %= s.SZ
        i = (x * s.SZ + z) * s.SY + y
        o = s.W[i]
        if b in D.PVB:
            if f < 0:
                f = s.meta.get(i, 0 if b > 60 else 4)
            if b == 56 and f > 7:
                b = 192 + (f & 7)
            else:
                b = D.PVB[b] + (f & 3 if b > 60 else (f if f < 6 else 4))
        if o == b:
            return
        s.W[i] = b
        if b == 0 or o == 0 or D.RF[o] & 8 or D.RF[b] & 8 or b in (7, 91):
            s.fq.add(i)
            s.fq_nb(x, y, z)
        if D.SOLID[b] == 0 and b != 4 and b != 93:
            if s.get(x, y + 1, z) in (4, 93):
                s.fall.add(i + 1)
        if b in (4, 93):
            s.fall.add(i)
        if o in RS_IDS or b in RS_IDS or o >= 152 or b >= 152 or s.rsset:
            if b in RS_IDS or b >= 152:
                s.rsset.add(i)
            else:
                s.rsset.discard(i)
            s.rs_dirty = True
        if b in (12, 73, 102, 142):
            if len(s.lights) >= 192:
                s.lights.pop()
            s.lights.add(i)
        elif o in (12, 73, 102, 142):
            s.lights.discard(i)
        if i in s.meta and not (b == o):
            if b not in RS_IDS and b not in (24, 25, 76, 77) and b < 152:
                del s.meta[i]

    def wrap_player(s):
        a = floor(s.px / s.SX)
        b = floor(s.pz / s.SZ)
        s.wx += a
        s.wz += b
        kx = a * s.SX
        kz = b * s.SZ
        s.px -= kx
        s.pz -= kz
        for m in s.mobs:
            m[1] -= kx
            m[3] -= kz
        for L in (s.items, s.arrows, s.parts):
            for e in L:
                e[0] -= kx
                e[2] -= kz

    def wpos(s):
        if s.bc is None:
            return 0, 0
        return int(s.px + s.wx * s.SX - s.bc[0]), int(s.pz + s.wz * s.SZ - s.bc[1])

    def lim(s):
        if s.bc is None:
            return -99999, 99999, -99999, 99999
        ax = s.bc[0] - s.wx * s.SX
        az = s.bc[1] - s.wz * s.SZ
        return ax - 200, ax + 199, az - 200, az + 199

    def border(s):
        vx = s.px + s.wx * s.SX
        vz = s.pz + s.wz * s.SZ
        if s.bc is None:
            s.bc = (int(vx), int(vz))
            return
        ex = vx - s.bc[0]
        ez = vz - s.bc[1]
        B = 200.0
        if ex > B:
            s.px -= ex - B
            s.vx = 0.0
        elif ex < -B:
            s.px += -B - ex
            s.vx = 0.0
        if ez > B:
            s.pz -= ez - B
            s.vz = 0.0
        elif ez < -B:
            s.pz += -B - ez
            s.vz = 0.0
        if abs(ex) > B - 8 or abs(ez) > B - 8:
            s.say("WORLD BORDER", 0.6)

    def fq_nb(s, x, y, z):
        SZ = s.SZ
        SY = s.SY
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)):
            a = (x + dx) % s.SX
            b = y + dy
            c = (z + dz) % SZ
            if 0 < b < SY:
                s.fq.add((a * SZ + c) * SY + b)

    def idx(s, x, y, z):
        return ((x % s.SX) * s.SZ + z % s.SZ) * s.SY + y

    def xyz(s, i):
        SY = s.SY
        y = i % SY
        r = i // SY
        return r // s.SZ, y, r % s.SZ

    def hits(s, x, y, z):
        x0 = int(x + 1023.7) - 1024
        x1 = int(x + 1024.3) - 1024
        z0 = int(z + 1023.7) - 1024
        z1 = int(z + 1024.3) - 1024
        y0 = int(y + 1024.0) - 1024
        y1 = int(y + 1025.7) - 1024
        if y0 < 0:
            return True
        SY = s.SY
        if y1 >= SY:
            y1 = SY - 1
        W = s.W
        SOL = D.SOLID
        SX = s.SX
        SZ = s.SZ
        for a in range(x0, x1 + 1):
            ax = (a % SX) * SZ
            for c in range(z0, z1 + 1):
                i = (ax + c % SZ) * SY
                for b in range(y0, y1 + 1):
                    if SOL[W[i + b]]:
                        return True
        return False

    def set_held(s, i):
        if s.mode == 1:
            return
        k = s.hot
        if s.inv_n[k] <= 1:
            s.inv_id[k] = i
            s.inv_n[k] = 1
        else:
            s.inv_n[k] -= 1
            s.add_item(i, 1)

    def maxstack(s, i):
        if i in TOOLS:
            return 1
        return 64

    def add_item(s, i, n):
        if i == 0 or n <= 0:
            return n
        if s.mode == 1:
            for k in range(32):
                if s.inv_id[k] == i:
                    return 0
        ms = s.maxstack(i)
        for k in range(32):
            if s.inv_id[k] == i and s.inv_n[k] < ms:
                a = min(n, ms - s.inv_n[k])
                s.inv_n[k] += a
                n -= a
                if n == 0:
                    return 0
        for k in range(32):
            if s.inv_id[k] == 0:
                a = min(n, ms)
                s.inv_id[k] = i
                s.inv_n[k] = a
                n -= a
                if n == 0:
                    return 0
        return n

    def count(s, i):
        c = 0
        for k in range(32):
            if s.inv_id[k] == i:
                c += s.inv_n[k]
        return c

    def take(s, i, n=1):
        if s.mode == 1:
            return True
        if s.count(i) < n:
            return False
        for k in range(32):
            if s.inv_id[k] == i:
                a = min(n, s.inv_n[k])
                s.inv_n[k] -= a
                n -= a
                if s.inv_n[k] == 0:
                    s.inv_id[k] = 0
                if n == 0:
                    break
        return True

    def held(s):
        return s.inv_id[s.hot]

    def say(s, t, d=1.5):
        s.mi = 0
        s.msg = t
        s.msg_t = d

    @staticmethod
    def norm(grid):
        rows = [grid[0:3], grid[3:6], grid[6:9]]
        rows = [r for r in rows if any(r)]
        if not rows:
            return ()
        cols = [c for c in range(3) if any(r[c] for r in rows)]
        c0 = cols[0]
        c1 = cols[-1]
        return tuple(tuple(r[c0:c1 + 1]) for r in rows)

    def setup_render(s, dt):
        S = s.S
        yaw = s.yaw
        pit = s.pitch
        cp = cos(pit)
        fx = sin(yaw) * cp
        fy = sin(pit)
        fz = cos(yaw) * cp
        rx = cos(yaw)
        rz = -sin(yaw)
        ux = -sin(yaw) * sin(pit)
        uy = cp
        uz = -cos(yaw) * sin(pit)
        RW = 64
        tw = 0.78
        th = 0.78
        s.tw = tw
        s.th = th
        s.RW = RW
        ex = s.px
        ey = s.py + 1.55
        ez = s.pz
        if s.shake > 0:
            ex += (s.shake * 0.05) * (1 if (int(s.tod * 9999) & 1) else -1)
        if s.dead > 0:
            ey -= 1.1 * (1.0 - s.dead / 2.5)
        elif s.ground and not s.fly and abs(s.vx) + abs(s.vz) > 0.6:
            ey += sin(s.bob) * 0.045
        s.cam = (ex, ey, ez, fx, fy, fz, rx, 0.0, rz, ux, uy, uz)

        def f(v):
            return int(v * 65536)
        S[0] = s.SX
        S[1] = s.SY
        S[2] = s.SZ
        kx = round(ex % s.SX - ex)
        kz = round(ez % s.SZ - ez)
        a, b, c2, d = s.lim()
        S[32] = b + 1 + kx
        S[33] = a - 1 + kx
        S[34] = d + 1 + kz
        S[35] = c2 - 1 + kz
        S[36] = (H.ticks() >> 7) & 255
        S[3] = f(ex % s.SX)
        S[4] = f(ey)
        S[5] = f(ez % s.SZ)
        S[6] = f(fx - rx * tw + ux * th)
        S[7] = f(fy + uy * th)
        S[8] = f(fz - rz * tw + uz * th)
        S[9] = f(rx * 2 * tw / RW)
        S[10] = 0
        S[11] = f(rz * 2 * tw / RW)
        S[12] = f(-ux * 2 * th / RW)
        S[13] = f(-uy * 2 * th / RW)
        S[14] = f(-uz * 2 * th / RW)
        S[15] = RW
        S[16] = RW
        S[17] = s.sky
        mx = LV[s.q][0] - int(s.wl * 2)
        S[18] = mx if mx > 10 else 10
        S[30] = s.offR
        S[31] = (100 << 16) // S[18]
        S[19] = 1 | (2 if s.lt else 0) | (4 if s.dim else 0)
        S[20] = s.dark
        if s.bolt > 0:
            S[17] = 0xDF7F
            S[20] = 0
        lv = LV[s.q]
        S[21] = lv[1]
        s.rf = (2 if lv[3] else 0) | (1 if s.sharp and lv[2] else 0)
        S[22] = 2
        S[23] = 1 if D.RF[s.get(int(floor(ex)), int(floor(ey)), int(floor(ez)))] & 8 else 0
        S[24] = len(s.lt)
        S[26] = s.offF
        S[27] = s.offT
        S[28] = s.offA
        S[29] = s.offD
        k = 0
        for (a, b, c) in s.lt:
            S[40 + k * 3] = a
            S[41 + k * 3] = b
            S[42 + k * 3] = c
            k += 1
        S[25] = (lv[3] * (s.sharp + 1)) >> 1
        S[38] = 5 if s.sharp < 2 else 2
        S[39] = 9 if s.sharp < 2 else 4
        S2 = s.S2
        for k in range(32):
            S2[k] = S[k]
        for k in range(9, 15):
            S2[k] = S[k] // 2
        S2[25] = lv[2] if s.sharp < 2 else lv[2] * 4
        S2[33] = 5 if s.sharp < 2 else 2
        S2[34] = 9 if s.sharp < 2 else 4

    frame = 0
    rf = 0
    lq = None
    pl_d = 0
    slot = None
    itl = ""
    bow = 0.0
    mi = 0
    iti = 0
    itk = 0
    eat = 0.0
    eat_i = 0
    pl_r = 0
    sky = 0x7DDF
    dark = 0
    tw = 0.78
    th = 0.78
    RW = 64
    cam = None
    lt = []

    def time_of_day(s, dt):
        if s.dim == 1:
            s.dark = 1
            s.sky = 0x4082
            s.wl = 0.0
            s.weather = 0
            s.bolt = 0.0
            return
        s.tod += dt / 300.0
        if s.tod >= 1.0:
            s.tod -= 1.0
        t = s.tod
        if t < 0.55:
            c = (120, 180, 255)
            s.dark = 0
        elif t < 0.62:
            k = (t - 0.55) / 0.07
            c = (int(120 - 90 * k), int(180 - 130 * k), int(255 - 190 * k))
            s.dark = 1 if k < 0.5 else 2
        elif t < 0.92:
            c = (30, 50, 65)
            s.dark = 3
        else:
            k = (t - 0.92) / 0.08
            c = (int(30 + 90 * k), int(50 + 130 * k), int(65 + 190 * k))
            s.dark = 2 if k < 0.5 else 1
        if s.dark >= 3:
            c = (8, 10, 28)
        if s.wmode == 0:
            s.wt -= dt
            if s.wt <= 0:
                r = s.rnd()
                s.weather = 0 if r < 0.55 else (1 if r < 0.88 else 2)
                s.wt = 50.0 + s.rnd() * 100.0
        else:
            s.weather = s.wmode - 1
        tg = float(s.weather)
        if s.wl < tg:
            s.wl = min(tg, s.wl + dt * 0.4)
        elif s.wl > tg:
            s.wl = max(tg, s.wl - dt * 0.4)
        if s.wl > 0:
            k = 1.0 - 0.22 * s.wl
            m = (c[0] + c[1] + c[2]) // 3
            c = (int((c[0] + m) * 0.5 * k), int((c[1] + m) * 0.5 * k), int((c[2] + m) * 0.5 * k))
            if s.wl > 1.5 and s.dark < 3:
                s.dark += 1
        if s.weather == 2 and s.wl > 1.5:
            s.nb -= dt
            if s.nb <= 0:
                s.bolt = 0.2
                s.nb = 4.0 + s.rnd() * 10.0
                s.bx = 12 + int(s.rnd() * 100)
        if s.bolt > 0:
            s.bolt -= dt
        s.sky = ((c[0] >> 3) << 11) | ((c[1] >> 2) << 5) | (c[2] >> 3)

    def pick_lights(s):
        s.lt = []
        if not s.lights:
            return
        SY = s.SY
        SZ = s.SZ
        px = int(s.px)
        py = int(s.py)
        pz = int(s.pz)
        bd = [14] * 8
        bi = [-1] * 8
        for i in s.lights:
            y = i % SY
            r = i // SY
            dx = r // SZ - px
            dz = r % SZ - pz
            if dx > s.SX // 2:
                dx -= s.SX
            elif dx < -(s.SX // 2):
                dx += s.SX
            if dz > SZ // 2:
                dz -= SZ
            elif dz < -(SZ // 2):
                dz += SZ
            d = abs(dx) + abs(y - py) + abs(dz)
            if d < bd[7]:
                j = 7
                while j > 0 and bd[j - 1] > d:
                    bd[j] = bd[j - 1]
                    bi[j] = bi[j - 1]
                    j -= 1
                bd[j] = d
                bi[j] = i
        s.lt = [s.xyz(i) for i in bi if i >= 0]

    def thit(s, bx, x, y, z, ex, ey, ez, fx, fy, fz):
        # does the view ray really touch the thin shape inside this cell? (torches, levers, dust...)
        lo = 0.0
        hi = 99.0
        for k in range(3):
            if k == 0:
                o = ex - x
                d = fx
            elif k == 1:
                o = ey - y
                d = fy
            else:
                o = ez - z
                d = fz
            a = bx[k * 2]
            c = bx[k * 2 + 1]
            if d > -0.0001 and d < 0.0001:
                if o < a or o > c:
                    return False
            else:
                t1 = (a - o) / d
                t2 = (c - o) / d
                if t1 > t2:
                    t1, t2 = t2, t1
                if t1 > lo:
                    lo = t1
                if t2 < hi:
                    hi = t2
        return lo <= hi

    def target(s, reach=5.0, liq=False):
        ex, ey, ez, fx, fy, fz = s.cam[0:6]
        x = int(floor(ex))
        y = int(floor(ey))
        z = int(floor(ez))
        sx = 1 if fx > 0 else -1
        sy = 1 if fy > 0 else -1
        sz = 1 if fz > 0 else -1
        BIG = 1e9
        tdx = abs(1.0 / fx) if fx else BIG
        tdy = abs(1.0 / fy) if fy else BIG
        tdz = abs(1.0 / fz) if fz else BIG
        tmx = ((x + 1 - ex) if sx > 0 else (ex - x)) * tdx
        tmy = ((y + 1 - ey) if sy > 0 else (ey - y)) * tdy
        tmz = ((z + 1 - ez) if sz > 0 else (ez - z)) * tdz
        nx = ny = nz = 0
        t = 0.0
        s.tout = False
        s.lq = None
        x0, x1, z0, z1 = s.lim()
        while t < reach:
            if tmx < tmy and tmx < tmz:
                t = tmx
                tmx += tdx
                x += sx
                nx, ny, nz = -sx, 0, 0
            elif tmy < tmz:
                t = tmy
                tmy += tdy
                y += sy
                nx, ny, nz = 0, -sy, 0
            else:
                t = tmz
                tmz += tdz
                z += sz
                nx, ny, nz = 0, 0, -sz
            if t > reach or x < x0 or x > x1 or z < z0 or z > z1:
                break
            b = s.get(x, y, z)
            if b == 0:
                continue
            if THN[b] and not s.thit(THB[THN[b] - 1], x, y, z, ex, ey, ez, fx, fy, fz):
                continue
            if D.RF[b] & 8 or b in D.LAVA:
                if liq == 1:
                    s.tout = x + nx < x0 or x + nx > x1 or z + nz < z0 or z + nz > z1
                    return (x, y, z, nx, ny, nz, b)
                if ny == 1 and s.lq is None:
                    s.lq = (x, y, z, nx, ny, nz, b)
                    if liq == 2:
                        s.tout = x + nx < x0 or x + nx > x1 or z + nz < z0 or z + nz > z1
                        return s.lq
            else:
                s.tout = x + nx < x0 or x + nx > x1 or z + nz < z0 or z + nz > z1
                return (x, y, z, nx, ny, nz, b)
        return None

    def controls(s, dt, held, now):
        sc = s.scheme
        U = 1 if held & H.UP else 0
        Dn = 1 if held & H.DOWN else 0
        L = 1 if held & H.LEFT else 0
        Rr = 1 if held & H.RIGHT else 0
        mv = st = tu = pi = 0
        jump = False
        if sc < 2:
            walkb = H.LB if sc == 0 else H.RB
            jb = H.RB if sc == 0 else H.LB
            tu = Rr - L
            pi = U - Dn
            w = held & walkb
            if w and not s.lastwalk:
                if now - s.lastrel < 320:
                    s.rev = True
            if not w:
                if s.lastwalk:
                    s.lastrel = now
                s.rev = False
            s.lastwalk = w
            if w:
                mv = -1 if s.rev else 1
            jump = bool(held & jb)
        elif sc == 2:
            if held & H.LB:
                tu = Rr - L
                pi = U - Dn
            else:
                mv = U - Dn
                st = Rr - L
            jump = bool(held & H.RB)
        elif sc == 3:
            tu = Rr - L
            if held & H.LB:
                pi = U - Dn
            else:
                mv = U - Dn
            jump = bool(held & H.RB)
        else:
            if held & H.B:
                tu = Rr - L
                pi = U - Dn
            else:
                mv = U - Dn
                if sc == 4:
                    tu = Rr - L
                else:
                    st = Rr - L
            jump = bool(held & H.A)
        if tu:
            s.yaw += tu * 1.9 * dt
        if pi:
            s.pitch += pi * (-1 if s.invy else 1) * 1.4 * dt
            if s.pitch > 1.45:
                s.pitch = 1.45
            if s.pitch < -1.45:
                s.pitch = -1.45
        return mv, st, jump

    lastrel = -1000
    fps = 0
    brk_need = 1.0

    def apply_cover(s):
        for b in (87, 88):
            s.W[s.offF + b] &= 191

    def physics(s, dt, mv, st, jump):
        yaw = s.yaw
        fx = sin(yaw)
        fz = cos(yaw)
        rx = cos(yaw)
        rz = -sin(yaw)
        feet = s.get(int(floor(s.px)), int(floor(s.py + 0.2)), int(floor(s.pz)))
        mid = s.get(int(floor(s.px)), int(floor(s.py + 0.9)), int(floor(s.pz)))
        head = s.get(int(floor(s.px)), int(floor(s.py + 1.55)), int(floor(s.pz)))
        inw = bool(D.RF[feet] & 8 or D.RF[mid] & 8)
        lava = feet in D.LAVA or mid in D.LAVA
        ladder = feet == 48 or mid == 48
        s.inw = inw
        sp = 4.4
        wx = (fx * mv + rx * st)
        wz = (fz * mv + rz * st)
        if mv and st:
            wx *= 0.72
            wz *= 0.72
        if s.inv_t > 0:
            s.inv_t -= dt
        if s.fly:
            sp = (6.0, 9.0, 14.0)[s.flyspd]
            s.vx = wx * sp
            s.vz = wz * sp
            s.vy = 0.0
            if mv:
                s.vy = sin(s.pitch) * sp * mv
                s.vx = fx * cos(s.pitch) * mv * sp + rx * st * sp
                s.vz = fz * cos(s.pitch) * mv * sp + rz * st * sp
            if jump:
                s.vy = sp * 0.7
        else:
            k = 12.0 if s.ground else 4.0
            if inw or lava:
                sp = 2.6
                k = 5.0
                if lava:
                    sp = 1.3
                    k = 3.0
            tx = wx * sp
            tz = wz * sp
            a = min(1.0, k * dt)
            s.vx += (tx - s.vx) * a
            s.vz += (tz - s.vz) * a
            if ladder:
                s.vy = 3.0 if (jump or mv > 0) else 0.0
                if mv < 0:
                    s.vy = -3.0
            elif inw or lava:
                s.vy += (-5.0 if not jump else 9.0) * dt
                s.vy *= (1.0 - min(1.0, (6.0 if lava else 3.0) * dt))
                if jump and not D.SOLID[s.get(int(floor(s.px)), int(floor(s.py + 1.7)), int(floor(s.pz)))] and not (D.RF[head] & 8):
                    s.vy = 6.0
            else:
                s.vy -= 24.0 * dt
                if s.vy < -40.0:
                    s.vy = -40.0
                if jump and s.ground:
                    s.vy = 7.6
        stp = (mv != 0 or st != 0) and not s.fly and not inw and not ladder and (s.ground or s.vy > 0.5)
        nx = s.px + s.vx * dt
        if not s.hits(nx, s.py, s.pz):
            s.px = nx
        elif stp and not s.hits(nx, s.py + 1.02, s.pz):
            if s.ground:
                s.vy = 7.6
        else:
            s.vx = 0.0
        nz = s.pz + s.vz * dt
        if not s.hits(s.px, s.py, nz):
            s.pz = nz
        elif stp and not s.hits(s.px, s.py + 1.02, nz):
            if s.ground:
                s.vy = 7.6
        else:
            s.vz = 0.0
        n0 = 0
        while n0 < 8 and s.hits(s.px, s.py, s.pz):
            s.py += 0.5
            n0 += 1
            if s.vy < 0:
                s.vy = 0.0
        dyv = s.vy * dt
        nst = int(abs(dyv) / 0.4) + 1
        sub = dyv / nst
        s.ground = False
        for _i in range(nst):
            ny = s.py + sub
            if not s.hits(s.px, ny, s.pz):
                s.py = ny
                continue
            if s.vy < 0:
                s.ground = True
                if not s.fly:
                    below = s.get(int(floor(s.px)), int(floor(s.py - 0.1)), int(floor(s.pz)))
                    if s.vy < -12.0 and s.mode == 0 and not inw:
                        h = s.vy * s.vy / 48.0
                        s.hurt(h - 3.0 if h <= 6.0 else 3.0 + (h - 6.0) * 1.3333, "FELL")
                    if below == 80 and s.vy < -4.0:
                        s.vy = -s.vy * 0.85
                        s.ground = False
                        return
                if s.fly and s.vy < -1.0:
                    s.fly = False
                s.py = floor(ny) + 1.0
            s.vy = 0.0
            break
        if s.py < 1.0:
            s.py = 1.5
        if s.px < 0.0 or s.px >= s.SX or s.pz < 0.0 or s.pz >= s.SZ:
            s.wrap_player()
        s.border()
        if s.py > s.SY + 8:
            s.py = s.SY + 8
        if s.ground and not s.fly:
            s.bob += (abs(s.vx) + abs(s.vz)) * dt * 1.7
        if s.mode == 0:
            if lava:
                s.hurt(4.0 * dt, "LAVA")
            if D.RF[head] & 8 and head in (7, 64, 65, 66, 67, 68, 69, 70):
                s.air -= dt
                if s.air < 0:
                    s.air = 0
                    s.hurt(2.0 * dt, "DROWNED")
            else:
                s.air = min(10.0, s.air + dt * 4)
            s.t_hung += dt * (1.7 if abs(s.vx) + abs(s.vz) > 1.0 else 1.0)
            if s.t_hung > 40.0:
                s.t_hung = 0.0
                if s.food > 0:
                    s.food = max(0.0, s.food - 1.0)
            s.t_regen += dt
            if s.t_regen > 1.0:
                s.t_regen = 0
                if s.food >= 14 and s.hp < 20 and s.hp > 0:
                    s.hp = min(20.0, s.hp + 0.7)
                    s.t_hung += 2.0
            if s.food <= 0 and s.hp > 2:
                s.t_starve += dt
                if s.t_starve > 4.0:
                    s.t_starve = 0.0
                    s.hp -= 1.0
                    s.flash = 0.25
                    s.why = "STARVED"
            else:
                s.t_starve = 0.0
        bi = s.get(int(floor(s.px)), int(floor(s.py + 0.3)), int(floor(s.pz)))
        if bi == 95:
            if not s.pgate:
                s.pin += dt
                if s.pin > 0.08:
                    s.pin = 0.0
                    s.go = True
        else:
            s.pin = 0.0
            s.pgate = False
        if s.mode == 0:
            s.t_cact -= dt
            if s.t_cact <= 0:
                hit = False
                for ox in (-0.45, 0.0, 0.45):
                    for oz in (-0.45, 0.0, 0.45):
                        for oy in (0.2, 1.0):
                            if s.get(int(floor(s.px + ox)), int(floor(s.py + oy)), int(floor(s.pz + oz))) == 86:
                                hit = True
                if hit:
                    s.t_cact = 0.5
                    s.hurt(1.0, "CACTUS")

    def armor(s):
        a = 0
        for i in s.arm:
            if i:
                a += D.ARM[i - 216]
        return a

    def hurt(s, d, why=""):
        if s.mode == 1 or s.dead > 0 or s.inv_t > 0:
            return
        if why not in ("FELL", "LAVA", "DROWNED", "STARVED"):
            d *= 1.0 - 0.04 * s.armor()
        s.hp -= d
        s.flash = 0.25
        if why:
            s.why = why
        if s.hp <= 0:
            s.hp = 0
            s.dead = 2.5
            s.wait = 0.0
            s.deaths += 1
            if not s.keep:
                s.drop_all()
            s.fly = False

    def safe(s, ix, iz, y0):
        for d in range(s.SY):
            for yy in (y0 + d, y0 - d):
                if 1 < yy < s.SY - 2:
                    f = s.get(ix, yy, iz)
                    u = s.get(ix, yy - 1, iz)
                    if not D.SOLID[f] and not D.SOLID[s.get(ix, yy + 1, iz)] and D.SOLID[u] and u not in D.LAVA and f != 95 and not (D.RF[f] & 8):
                        return yy
        return -1

    def respawn(s):
        x, y, z = s.spawn
        if s.bed and s.get(s.bed[0], s.bed[1], s.bed[2]) == 99:
            x = s.bed[0] + 0.5
            y = s.bed[1] + 1.0
            z = s.bed[2] + 0.5
        else:
            if s.bed:
                s.say("YOUR BED WAS MISSING", 3.0)
            s.bed = None
        ix = int(x)
        iz = int(z)
        y0 = int(y)
        by = s.safe(ix, iz, y0)
        if by < 0:
            by = min(s.SY - 4, max(2, y0))
            s.set(ix, by - 1, iz, 1)
            s.set(ix, by, iz, 0)
            s.set(ix, by + 1, iz, 0)
        s.px = ix + 0.5
        s.pz = iz + 0.5
        s.py = float(by)
        s.bc = None
        s.wx = s.wz = 0
        s.vx = s.vy = s.vz = 0.0
        s.hp = 20.0
        s.food = 20.0
        s.t_hung = 0.0
        s.t_starve = 0.0
        s.air = 10.0
        s.dead = 0.0
        s.inv_t = 3.0
        s.mobs = []
        s.arrows = []
        s.parts = []

    def arrive(s, x, y, z):
        s.bc = None
        s.wx = s.wz = 0
        ix = int(x)
        iz = int(z)
        for r in range(0, 5):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if max(abs(dx), abs(dz)) != r:
                        continue
                    by = s.safe(ix + dx, iz + dz, int(y))
                    if by >= 0 and abs(by - int(y)) < 4:
                        s.px = ix + dx + 0.5
                        s.pz = iz + dz + 0.5
                        s.py = float(by)
                        s.vx = s.vy = s.vz = 0.0
                        s.inv_t = 2.0
                        s.pgate = True
                        s.mobs = []
                        s.arrows = []
                        return
        s.px = x + 0.5
        s.py = y + 1.0
        s.pz = z + 0.5

    def burst(s, x, y, z, b, n=7):
        c = D.AVG[b]
        P = s.parts
        for k in range(n):
            if len(P) >= 24:
                del P[0]
            P.append([x + 0.5, y + 0.5, z + 0.5, (s.rnd() - 0.5) * 4.0, 1.5 + s.rnd() * 3.0, (s.rnd() - 0.5) * 4.0, 0.7 + s.rnd() * 0.5, c])

    def facing(s):
        if s.pitch > 0.9:
            return 4
        if s.pitch < -0.9:
            return 5
        a = s.yaw % 6.2832
        if a < 0.785 or a >= 5.4978:
            return 2
        if a < 2.356:
            return 0
        if a < 3.927:
            return 3
        return 1
