# ROADSTER AIR - Tesla Roadster on compressed-air jets.  Thumby / MicroPython.  NEEDS rgfx.py in the same folder (drawing code)
# A (hold): 4 lift jets ON, release: OFF.   B (hold): rear rocket booster.
# UP/DOWN: forward/back on the ground, TILT nose down/up in the air (no button needed)
# LEFT/RIGHT: steer (front-wheel jets).  Land slower than 12 m/s (43 km/h) or you crash!
# SKYSCRAPERS: touch a wall slowly and the car's suction turns on by itself. On a wall the
# arrows drive UP/DOWN/LEFT/RIGHT, A jumps off, the roof is a landing place. Hit one fast = crash.
# The air tank (small, 0.5 s cooldown when empty) refills by itself.   LEFT+RIGHT held 0.5s: pause menu.
# MODES: FREE, RINGS (fly through the hoops).
# UP+DOWN together: next camera (CHASE, FAR, UNDER, COCKPIT = first person, banks with the car).
import thumby, math, time, gc
from array import array
from random import random as rnd
D = thumby.display
D.setFPS(30)
dl = D.drawLine; dp = D.setPixel; tx = D.drawText
sin = math.sin; cos = math.cos; sqrt = math.sqrt; atan2 = math.atan2; asin = math.asin; floor = math.floor
import sys
def findlib():
    import os
    c = ['/Games/TeslaRoadster']
    try: c.append(__file__.rsplit('/', 1)[0] or '/')
    except Exception: pass
    try:
        for d in os.listdir('/Games'): c.append('/Games/' + d)
    except Exception: pass
    c.append('/')
    for d in c:
        try:
            if 'rgfx.py' in os.listdir(d):
                if d not in sys.path: sys.path.append(d)
                return
        except Exception: pass
try: import rgfx
except ImportError: findlib()
from rgfx import setcam, cam, pr, seg, clip, grid, bld, cockpit, drawcar, jets, splash, SX, SZ, FX, CX, CY

STAR = []
for _i in range(20):
    while True:
        _v = (rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1)
        _m = _v[0] * _v[0] + _v[1] * _v[1] + _v[2] * _v[2]
        if 0.1 < _m < 1.0:
            break
    STAR.append((_v[0] / sqrt(_m), _v[1] / sqrt(_m), _v[2] / sqrt(_m)))
WORLD = ((9.8, 1.0, 1.0), (3.7, 0.2, 1.0), (1.6, 0.0, 1.0), (24.8, 1.8, 1.5))
OPT = (("MODE", ("FREE", "RINGS", "BALL")), ("WORLD", ("EARTH", "MARS", "MOON", "JUPITER")),
       ("PARTS", ("LOW", "MED", "HIGH")), ("CAM", ("CHASE", "FAR", "UNDER", "COCKPIT")),
       ("SOUND", ("OFF", "ON")), ("FPS", ("HIDE", "SHOW")), ("TILT", ("AUTO", "FREE")), ("GRID", ("OFF", "ON")), ("SPAWN", ("LOW", "MED", "HIGH")), ("FUEL", ("NORMAL", "INFINITE")))
CFG = [0, 0, 1, 0, 1, 0, 0, 1, 1, 0]
NOPT = 10
FNX = (1.0, -1.0, 0.0, 0.0)
FNZ = (0.0, 0.0, 1.0, -1.0)
CD = (1, 2, 4)
PR = (thumby.buttonU.pressed, thumby.buttonD.pressed, thumby.buttonL.pressed,
      thumby.buttonR.pressed, thumby.buttonA.pressed, thumby.buttonB.pressed)


def keys():
    return PR[0]() + 2 * PR[1]() + 4 * PR[2]() + 8 * PR[3]() + 16 * PR[4]() + 32 * PR[5]()


def beep(f, ms):
    if CFG[4]:
        try: thumby.audio.play(f, ms)
        except Exception: pass


def hs(v=None):
    try:
        s = thumby.saveData
        s.setName("RoadsterAir")
        if v is None:
            return int(s.getItem("hs")) if s.hasItem("hs") else 0
        s.setItem("hs", v); s.save()
    except Exception:
        pass
    return 0


def pyl(i, j):
    a = (i * 1103 + j * 2713 + 11) & 1023
    if a % 20 >= CD[CFG[8]] and (i or j != 1):
        return None
    b = ((((i * 197 + 13) & 1023) * ((j * 311 + 17) & 1023) >> 4) ^ a) & 255
    c = (a ^ b) & 31; k = (b >> 4) & 3
    return (i * 60 + 22 + (a & 15), j * 60 + 22 + ((a >> 4) & 15), 14.0 + c * 0.5 if k < 2 else (38.0 + c if k == 2 else 80.0 + c * 1.5),
            6.0 + (b & 3) * 2.5, 6.0 + ((b >> 2) & 3) * 2.5)


def rot(ax, ay, az, bx, by, bz, t):
    c = cos(t); s = sin(t)
    return (ax * c + bx * s, ay * c + by * s, az * c + bz * s, bx * c - ax * s, by * c - ay * s, bz * c - az * s)






def menu(resume):
    old = CFG[:3] + CFG[8:9]
    n_it = NOPT + (2 if resume else 1)
    sel = off = 0
    prev = keys()
    while True:
        k = keys(); n = k & ~prev; prev = k
        if n & 1: sel = (sel - 1) % n_it
        if n & 2: sel = (sel + 1) % n_it
        if 0 < sel <= NOPT and n & 28:
            o = OPT[sel - 1][1]
            CFG[sel - 1] = (CFG[sel - 1] + (len(o) - 1 if n & 4 else 1)) % len(o)
        if n & 32 or (n & 16 and sel == 0): break
        if n & 16 and sel == NOPT + 1: return 2
        off = min(max(off, sel - 3), sel)
        D.fill(0)
        for r in range(4):
            i = off + r
            if i >= n_it: break
            s = ("RESUME" if resume else "GO!") if i == 0 else ("QUIT" if i == NOPT + 1 else OPT[i - 1][0] + " " + OPT[i - 1][1][CFG[i - 1]])
            tx((">" if i == sel else " ") + s, 0, 2 + r * 10, 1)
        D.update()
    return 1 if old != CFG[:3] + CFG[8:9] else 0


def title():
    t = 0.0
    prev = keys()
    T4 = [0.5] * 4
    while True:
        k = keys(); n = k & ~prev; prev = k
        if n & 16: return
        if n & 32:
            menu(False); prev = keys()
        t += 0.04
        D.fill(0)
        for i in range(-3, 4): dl(36 + i * 3, 29, 36 + i * 20, 40, 1)
        for j in range(4):
            y = 29 + int(11 * (((j + t * 0.8) % 4) / 4.0) ** 2)
            dl(0, y, 71, y, 1)
        ca = cos(t * 0.9); sa = sin(t * 0.9)
        R = (ca, -sa * 0.296, -sa * 0.955); U = (0.0, 0.955, -0.296); F = (sa, ca * 0.296, ca * 0.955)
        drawcar(0.0, -1.6, 7.0, R, U, F)
        jets(0.0, -1.6, 7.0, R, U, F, T4, 0.0, 0.0, False)
        D.drawFilledRectangle(0, 32, 72, 8, 0); tx("A PLAY B OPT", 0, 33, 1)
        D.drawFilledRectangle(6, 0, 60, 8, 0); tx("ROADSTER AIR", 0, 0, 1)
        D.update()


def gameover(score):
    best = hs()
    nb = score > best
    if nb: hs(score); best = score
    prev = keys(); t = 0
    while True:
        k = keys(); n = k & ~prev; prev = k
        if n & 16: return True
        if n & 32: return False
        t += 1
        D.fill(0)
        tx("TIME UP", 15, 2, 1); tx("SCORE " + str(score), 0, 13, 1); tx("BEST " + str(best), 0, 22, 1)
        if nb and (t & 8): tx("NEW!", 48, 22, 1)
        tx("A:GO  B:MENU", 0, 32, 1)
        D.update()


def ballmenu():
    s = 0; p = 63
    while True:
        k = keys(); e = k & ~p; p = k
        if e & 3: s ^= 1
        if e & 16: return s + 1
        if e & 32: return 0
        D.fill(0); tx("BALL", 24, 0, 1)
        tx(("> " if s == 0 else "  ") + "FREEPLAY", 6, 12, 1); tx(("> " if s else "  ") + "VS CPU", 6, 22, 1)
        tx("A:GO B:BACK", 3, 33, 1); D.update()


def loadball(c):
    try:
        gc.collect(); import rbphys; gc.collect(); import rball; gc.collect()
        rbphys.MD[0] = c
        if c: import rbcpu; gc.collect(); rball.CP = rbcpu
        return rball
    except Exception as e:
        m = repr(e); p = keys()
        while True:
            k = keys()
            if k & ~p & 48: break
            p = k
            D.fill(0); tx("BALL LOAD", 0, 0, 1)
            for i in range(3): tx(m[i * 12:i * 12 + 12], 0, 10 + i * 9, 1)
            tx("A:BACK", 0, 33, 1); D.update()
    return None


def play():
    gc.collect()
    mode, world, camm = CFG[0], CFG[1], CFG[3]
    g, rho, lk = WORLD[world]
    NA, NS = ((4, 6), (7, 10), (12, 16))[CFG[2]]
    A = array('f', [9999.0] * (NA * 3))
    S = array('f', [0.0] * (NS * 6)); SL = array('f', [0.0] * NS); SK = array('b', [0] * NS)
    T = [0.0] * 4
    RG = [0.0, 12.0 if mode else 0.0, 60.0, 0.0, 1.0]
    rsp = 0.0; pi = 0
    px = py = pz = vx = vy = vz = 0.0
    fx = 0.0; fy = 0.0; fz = 1.0
    ux = 0.0; uy = 1.0; uz = 0.0
    rx = 1.0; ry = 0.0; rz = 0.0
    wp = wr = wy = 0.0
    cj = 0.0
    sL = sR = 0.0
    bon = False
    TK = 70.0; tank = TK; cool = 0.0
    ng = 4
    gnd = True
    score = combo = 0
    since = 99.0; tleft = 45.0; air = 0.0
    msg = ""
    mt = crash_t = 0.0
    flash = 0
    chx = 0.0; chz = 1.0
    cfx = 0.0; cfy = 0.0; cfz = 1.0
    ccx = 0.0; ccy = 4.0; ccz = -9.0
    crx = 1.0; cry = 0.0; crz = 0.0
    cux = 0.0; cuy = 1.0; cuz = 0.0
    sp = sa = wx = wz = tt = hold_t = agl = 0.0
    dtm = 0.033
    frame = ox = oy = rdist = lod = shk = tg = lt = 0
    bi = bj = -99; BC = []
    wl = fc = 0
    bx = bz = hw_ = hd_ = bh = fh = lv = inv = pd = lastb = 0.0
    lfx = lfz = tux = tuy = tuz = tfx = tfy = tfz = 0.0
    bd = None
    acc = 0.0

    def spawn(kd, x, y, z, a, b, c_, lf):
        nonlocal pi
        j = pi * 6
        S[j] = x; S[j + 1] = y; S[j + 2] = z; S[j + 3] = a; S[j + 4] = b; S[j + 5] = c_
        SL[pi] = lf; SK[pi] = kd
        pi = pi + 1 if pi < NS - 1 else 0










    def newring():
        h = atan2(fx, fz) + (rnd() - 0.5) * 1.6
        d = 70.0 + rnd() * 55.0
        RG[0] = px + sin(h) * d
        RG[1] = 5.0 + rnd() * 28.0
        RG[2] = pz + cos(h) * d
        h += rnd() - 0.5
        RG[3] = sin(h); RG[4] = cos(h)
        a = pyl(floor(RG[0] / 60.0), floor(RG[2] / 60.0))
        if a and abs(RG[0] - a[0]) < a[3] + 10.0 and abs(RG[2] - a[1]) < a[4] + 10.0 and RG[1] < a[2] + 10.0:
            if a[2] < 50.0: RG[1] = a[2] + 10.0
            else: RG[0] = a[0] + (a[3] + 16.0) * (1.0 if RG[0] >= a[0] else -1.0)

    if mode == 1: newring()
    if mode == 2:
        a = ballmenu()
        if not a: return False
        RB = loadball(a - 1)
        if not RB: return False
        RB.init(); pz = -30.0; lod = 2
        if RB.CP: RB.CP.reset()
    t0 = time.ticks_ms()
    while True:
        now = time.ticks_ms()
        dt = time.ticks_diff(now, t0) / 1000.0
        t0 = now
        dtm += (dt - dtm) * 0.08
        lt += 1
        if lt > 20 and dtm > 0.036 and lod < 3: lod += 1; lt = 0
        elif lt > 240 and dtm < 0.0345 and lod: lod -= 1; lt = 0
        dt = 0.05 if dt > 0.05 else (0.01 if dt < 0.01 else dt)
        frame += 1; tt += dt
        k = keys()
        if (k & 12) == 12:
            hold_t += dt
            if hold_t > 0.5:
                r = menu(True)
                if r == 1: return True
                if r == 2: return False
                camm = CFG[3]; hold_t = 0.0
                gc.collect(); t0 = time.ticks_ms()
                continue
        else:
            hold_t = 0.0
        if (k & 3) == 3:
            if not tg: camm = (camm + 1) & 3; tg = 1
        else: tg = 0
        if mt > 0: mt -= dt
        wx = 3.0 * sin(tt * 0.13) * rho if mode != 2 else 0.0; wz = 2.0 * cos(tt * 0.09) * rho if mode != 2 else 0.0
        boom = False

        pd = dt * 0.3 if crash_t > 0 else dt
        if crash_t > 0:
            crash_t -= dt
            fx, fy, fz, ux, uy, uz = rot(fx, fy, fz, ux, uy, uz, wp * pd)
            ux, uy, uz, rx, ry, rz = rot(ux, uy, uz, rx, ry, rz, wr * pd)
            if crash_t <= 0:
                if mode == 1 and tleft <= 0: return gameover(score)
                fx = chx; fz = chz
                py = 0.0; gnd = True; ng = 4
                a = pyl(floor(px / 60.0), floor(pz / 60.0)) if mode != 2 else None
                if a and abs(px - a[0]) < a[3] + 7.0 and abs(pz - a[1]) < a[4] + 7.0: px = 0.0; fx = 0.0; fz = 1.0
                fy = 0.0; ux = 0.0; uy = 1.0; uz = 0.0
                rx = fz; ry = 0.0; rz = -fx
                vx = vy = vz = wp = wr = wy = cj = 0.0
                tank = TK; cool = 0.0; air = 0.0; wl = 0; lv = 0.0; inv = 1.5; acc = 0.0
                for i in range(NS): SL[i] = 0.0
        else:
            fwd = (k & 1) - ((k & 2) >> 1)
            yin = ((k & 8) >> 3) - ((k & 4) >> 2)
            kA = k & 16
            bon = (k & 32) != 0 and cool <= 0.0 and tank > 1.0
            tf = 0.0 if cool > 0.0 or tank <= 0.0 else (1.0 if tank > 10.0 else 0.5 + tank * 0.05)
            hn = sqrt(fx * fx + fz * fz)
            hxn, hzn = (fx / hn, fz / hn) if hn > 0.01 else (0.0, 1.0)
            vf = vx * hxn + vz * hzn
            vrt = vx * hzn - vz * hxn

            if inv > 0.0: inv -= dt
            fh = 0.0; bd = None
            bd = pyl(floor(px / 60.0), floor(pz / 60.0)) if mode != 2 else None
            if bd and abs(px - bd[0]) < bd[3] and abs(pz - bd[1]) < bd[4] and py >= bd[2] - 0.8: fh = bd[2]
            hgt = py - fh
            if wl == 1:
                st = 0.0; T[0] = T[1] = T[2] = T[3] = 0.0; sL = sR = cj = 0.0
                nx_ = FNX[fc]; nz_ = FNZ[fc]
                if kA:
                    wl = 0; vx += nx_ * 7.0; vz += nz_ * 7.0; vy += 2.0; inv = 0.8
                    lv = 0.7; lfx = nx_; lfz = nz_
                else:
                    ix = ((k & 8) >> 3) - ((k & 4) >> 2)
                    vm = 13.0 + (12.0 if bon else 0.0)
                    kk = min(1.0, 6.0 * dt)
                    vx += (-nz_ * ix * vm - vx) * kk; vy += (fwd * vm - vy) * kk; vz += (nx_ * ix * vm - vz) * kk
                    sp = sa = sqrt(vx * vx + vy * vy + vz * vz)
                    if sp > 1.0:
                        n = 1.0 / sp; tfx = vx * n; tfy = vy * n; tfz = vz * n
                    else:
                        tfx = fx; tfy = fy; tfz = fz
                    tux = nx_; tuy = 0.0; tuz = nz_
                    px += vx * dt; py += vy * dt; pz += vz * dt
                    kk = min(1.0, 15.0 * dt)
                    if fc == 0: px += (bx + hw_ - px) * kk
                    elif fc == 1: px += (bx - hw_ - px) * kk
                    elif fc == 2: pz += (bz + hd_ - pz) * kk
                    else: pz += (bz - hd_ - pz) * kk
                    q = fc
                    if fc < 2:
                        if pz > bz + hd_: fc = 2; pz = bz + hd_
                        elif pz < bz - hd_: fc = 3; pz = bz - hd_
                    elif px > bx + hw_: fc = 0; px = bx + hw_
                    elif px < bx - hw_: fc = 1; px = bx - hw_
                    if fc != q:
                        d = vx * FNX[fc] + vz * FNZ[fc]
                        vx -= FNX[fc] * d; vz -= FNZ[fc] * d
                    if py > bh - 0.3:
                        wl = 0; py = bh; px -= nx_ * 2.0; pz -= nz_ * 2.0
                        vx = -nx_ * 5.0; vy = 0.0; vz = -nz_ * 5.0
                        lv = 0.5; lfx = -nx_; lfz = -nz_; inv = 1.0
                        if bx != lastb:
                            lastb = bx; pts = 50 + int(bh); score += pts; msg = "ROOF +" + str(pts); mt = 0.9; beep(1100, 80)
                    elif py < 0.5 and fwd < 0:
                        wl = 0; py = 0.0; px += nx_ * 2.0; pz += nz_ * 2.0
                        vx = nx_ * 5.0; vy = 0.0; vz = nz_ * 5.0
                        lv = 0.5; lfx = nx_; lfz = nz_; inv = 1.0
                    elif py < 0.0: py = 0.0
            elif wl == 2:
                st = 0.0; T[0] = T[1] = T[2] = T[3] = 0.0; sL = sR = cj = 0.0; ng = 0; wp = wr = wy = 0.0
                px, py, pz, vx, vy, vz, tfx, tfy, tfz = RB.stick(dt, px, py, pz, yin, fwd, kA, bon)
                tux = RB.W[1]; tuy = 0.0; tuz = RB.W[2]
                if not RB.W[0]: wl = 0; lv = 0.5; lfx = tux; lfz = tuz; inv = 1.0
            else:
                cj += ((1.0 if kA else 0.0) - cj) * (dt * 25.0 if dt < 0.04 else 1.0)
                if cj < 0.01: cj = 0.0
                T[0] = T[1] = T[2] = T[3] = 0.0
                st = 0.0
                pc = rc = 0.0
                if ng == 0 or kA:
                    if CFG[6] == 0 or (hgt < 3.0 and not fwd):
                        th = asin(fy if -1.0 < fy < 1.0 else (1.0 if fy > 0 else -1.0))
                        tc = -0.6 * fwd if fwd else min(0.45, max(-0.45, 0.035 * vf))
                        pc = 26.0 * (tc - th) - 8.0 * wp
                    else:
                        pc = 8.0 * (-1.8 * fwd - wp)
                    pc = min(9.0, max(-9.0, pc))
                    rc = min(9.0, max(-9.0, 26.0 * (0.06 * wy * vf - 0.05 * vrt - atan2(-ry, uy)) - 8.0 * wr))
                    wp += pc * tf * dt; wr += rc * tf * dt
                if cj > 0:
                    for j in range(4):
                        T[j] = min(1.0, max(0.0, cj + 0.04 * (pc * SZ[j] - rc * SX[j]))) * tf
                        st += T[j]
                yc = min(1.0, max(-1.0, 3.0 * (1.7 * yin - wy)))
                sL = yc * tf if yc > 0 else 0.0
                sR = -yc * tf if yc < 0 else 0.0

                vax = vx - wx; vaz = vz - wz
                bf = vax * fx + vy * fy + vaz * fz
                bu = vax * ux + vy * uy + vaz * uz
                br = vax * rx + vy * ry + vaz * rz
                sa = sqrt(bf * bf + bu * bu + br * br)
                sp = sqrt(vx * vx + vy * vy + vz * vz)
                df = (24.0 if bon else 0.0) - (0.0022 * abs(bf) + 0.03) * bf * rho
                du = (0.012 * abs(bu) + 0.05) * bu * rho
                dr = (0.006 * abs(br) + 0.05) * br * rho
                a_up = 5.4 * lk * st * (1.0 + (0.3 * (1.0 - hgt / 3.0) if hgt < 3.0 else 0.0))
                a_sd = 4.0 * (sL - sR)
                vx += (ux * (a_up - du) + rx * (a_sd - dr) + fx * df) * dt
                vy += (uy * (a_up - du) + ry * (a_sd - dr) + fy * df - g) * dt
                vz += (uz * (a_up - du) + rz * (a_sd - dr) + fz * df) * dt
                kk = 0.8 + 0.02 * sa * rho
                wp -= wp * kk * dt; wr -= wr * kk * dt
                wy += (2.27 * (sL - sR) - 0.6 * kk * wy + 0.05 * rho * br) * dt

                vy0 = vy
                ng = 0
                if hgt < 2.2:
                    pa = ra = 0.0
                    for j in range(4):
                        ex = SX[j] * 0.95; ez = SZ[j] * 1.2
                        d = -(hgt + ex * ry + ez * fy)
                        if d > 0:
                            ng += 1
                            fw = min(90.0, max(0.0, 26.0 * min(d, 0.5) - (4.0 if vy < 0 else 7.0) * vy))
                            vy += fw * dt
                            ox_ = ex * rx + ez * fx; oz_ = ex * rz + ez * fz
                            pa -= (-oz_ * rx + ox_ * rz) * fw / 1.5
                            ra -= (-oz_ * fx + ox_ * fz) * fw / 0.9
                    wp += pa * dt; wr += ra * dt
                    if hgt + uy * 1.15 < 0 and inv <= 0.0: boom = True
                if ng:
                    if (vy0 < -12.0 or uy < 0.6) and inv <= 0.0: boom = True
                    gr = ng * 0.25
                    kk = min(1.0, 7.0 * gr * dt)
                    vx -= hzn * vrt * kk + hxn * vf * 0.12 * gr * dt
                    vz += hxn * vrt * kk - hzn * vf * 0.12 * gr * dt
                    if fwd > 0:
                        vx += hxn * 13.0 * gr * dt; vz += hzn * 13.0 * gr * dt
                    elif fwd < 0:
                        dec = min(vf - 1.0, 20.0 * gr * dt) if vf > 1.0 else (8.0 * gr * dt if vf > -9.0 else 0.0)
                        vx -= hxn * dec; vz -= hzn * dec
                    wy += (yin * 1.6 * vf / (abs(vf) + 5.0) - wy) * min(1.0, 8.0 * gr * dt)
                    kk = min(1.0, 3.0 * gr * dt)
                    wp -= wp * kk; wr -= wr * kk

                fx, fy, fz, ux, uy, uz = rot(fx, fy, fz, ux, uy, uz, wp * dt)
                ux, uy, uz, rx, ry, rz = rot(ux, uy, uz, rx, ry, rz, wr * dt)
                fx, fy, fz, rx, ry, rz = rot(fx, fy, fz, rx, ry, rz, wy * dt)
                n = 1.0 / sqrt(fx * fx + fy * fy + fz * fz)
                fx *= n; fy *= n; fz *= n
                rx = uy * fz - uz * fy; ry = uz * fx - ux * fz; rz = ux * fy - uy * fx
                n = 1.0 / sqrt(rx * rx + ry * ry + rz * rz)
                rx *= n; ry *= n; rz *= n
                ux = fy * rz - fz * ry; uy = fz * rx - fx * rz; uz = fx * ry - fy * rx
                px += vx * dt; py += vy * dt; pz += vz * dt
                if bd and py < bd[2] - 0.8:
                    ex_ = px - bd[0]; ez_ = pz - bd[1]
                    dxm = bd[3] + 1.2 - abs(ex_); dzm = bd[4] + 1.2 - abs(ez_)
                    if dxm > 0.0 and dzm > 0.0:
                        if dxm < dzm: q = 0 if ex_ > 0 else 1; pushd = dxm
                        else: q = 2 if ez_ > 0 else 3; pushd = dzm
                        nx_ = FNX[q]; nz_ = FNZ[q]
                        px += nx_ * pushd; pz += nz_ * pushd
                        vn = -(vx * nx_ + vz * nz_)
                        if vn > 0.0:
                            if vn > 20.0 and inv <= 0.0: boom = True
                            elif kA or vn < 0.5:
                                vx += nx_ * vn * 1.3; vz += nz_ * vn * 1.3; wy += (rnd() - 0.5) * vn * 0.2
                            else:
                                wl = 1; fc = q; bx = bd[0]; bz = bd[1]; hw_ = bd[3]; hd_ = bd[4]; bh = bd[2]
                                vx += nx_ * vn; vz += nz_ * vn; ng = 0; wp = wr = wy = 0.0
                                msg = "SUCTION"; mt = 0.8; beep(500, 50)
            if lv > 0.0 and not wl:
                lv -= dt; tux = 0.0; tuy = 1.0; tuz = 0.0; tfx = lfx; tfy = 0.0; tfz = lfz
            if wl or lv > 0.0:
                kk = min(1.0, 10.0 * dt)
                ux += (tux - ux) * kk; uy += (tuy - uy) * kk; uz += (tuz - uz) * kk
                n = 1.0 / sqrt(ux * ux + uy * uy + uz * uz)
                ux *= n; uy *= n; uz *= n
                fx += (tfx - fx) * kk; fy += (tfy - fy) * kk; fz += (tfz - fz) * kk
                n = fx * ux + fy * uy + fz * uz
                fx -= ux * n; fy -= uy * n; fz -= uz * n
                n = sqrt(fx * fx + fy * fy + fz * fz)
                if n < 0.1:
                    fx = -uz; fy = 0.0; fz = ux; n = sqrt(fx * fx + fz * fz)
                    if n < 0.01: fx = 1.0; n = 1.0
                n = 1.0 / n
                fx *= n; fy *= n; fz *= n
                rx = uy * fz - uz * fy; ry = uz * fx - ux * fz; rz = ux * fy - uy * fx

            if cool > 0.0: cool -= dt
            else:
                tank = min(TK, tank + (7.0 + (14.0 if ng >= 3 or wl else 0.0) - 5.5 * st - 3.0 * (sL + sR) - (28.0 if bon else 0.0)) * dt)
                if tank <= 0.0: tank = 0.0; cool = 0.5
            if CFG[9]: tank = TK; cool = 0.0

            if boom:
                crash_t = 1.5; flash = 1; mt = 0.0
                beep(110, 300)
                for i in range(NS):
                    a = rnd() * 6.283; m = 6.0 + rnd() * 14.0
                    spawn(3, px, py + 0.8, pz, vx * 0.5 + cos(a) * m, 4.0 + (rnd() * 2.0 - 0.4) * m * 0.7, vz * 0.5 + sin(a) * m, 0.5 + rnd() * 0.4)
                vx = vy = vz = 0.0
                wp = (rnd() - 0.5) * 9.0; wr = (rnd() - 0.5) * 9.0
                gnd = bon = False; wl = 0; lv = 0.0
                ng = 0; sL = sR = air = 0.0
                T[0] = T[1] = T[2] = T[3] = 0.0
                if mode == 1: tleft -= 6.0
            else:
                if ng > 0 and not gnd and air > 1.2:
                    pts = int(air * 6)
                    if vy0 < -8.0:
                        pts = 0; msg = "HARD LAND"; shk = 8; beep(200, 120)
                    else:
                        if vy0 > -4.0: pts += 25; msg = "SMOOTH +"
                        else: msg = "LAND +"
                        beep(900, 40)
                        msg += str(pts)
                    score += pts; mt = 0.7
                gnd = ng > 0 or wl
                air = 0.0 if gnd else air + dt
                if gnd: acc = 0.0
                else:
                    acc += wp * dt
                    if acc > 5.8 or acc < -5.8:
                        acc = 0.0; score += 150; msg = "FLIP +150"; mt = 0.7; beep(1400, 60)
                for j in range(0 if mode == 2 and lod > 1 else 4):
                    if T[j] > 0.05 and ((j + frame) & 1) == 0:
                        pw = 9.0 + 12.0 * T[j]
                        spawn(2, px + rx * SX[j] * 0.9 + fx * SZ[j] * 1.2 + ux * 0.2, py + ry * SX[j] * 0.9 + fy * SZ[j] * 1.2 + uy * 0.2,
                              pz + rz * SX[j] * 0.9 + fz * SZ[j] * 1.2 + uz * 0.2, vx - ux * pw + (rnd() - .5) * 4,
                              vy - uy * pw + (rnd() - .5) * 4, vz - uz * pw + (rnd() - .5) * 4, 0.35 + rnd() * 0.25)
                if (sL > 0.1 or sR > 0.1) and (frame & 1):
                    sd = -1.0 if sL > 0.1 else 1.0
                    spawn(2, px + rx * 1.05 * sd + fx * 1.25 + ux * 0.35, py + ry * 1.05 * sd + fy * 1.25 + uy * 0.35,
                          pz + rz * 1.05 * sd + fz * 1.25 + uz * 0.35, vx + rx * 14.0 * sd, vy + ry * 14.0 * sd, vz + rz * 14.0 * sd, 0.3)
                if bon:
                    spawn(2, px - fx * 2.2 + ux * 0.45, py - fy * 2.2 + uy * 0.45, pz - fz * 2.2 + uz * 0.45,
                          vx - fx * 30.0 + (rnd() - .5) * 5, vy - fy * 30.0 + (rnd() - .5) * 5, vz - fz * 30.0 + (rnd() - .5) * 5, 0.4 + rnd() * 0.3)
                if gnd and sp > 5.0 and (frame & 1) and not wl:
                    sd = 1.0 if rnd() < 0.5 else -1.0
                    spawn(3, px + rx * sd - fx * 1.15, fh + 0.1, pz + rz * sd - fz * 1.15, vx * 0.3 + (rnd() - .5) * 3, 2.0 + rnd() * 3,
                          vz * 0.3 + (rnd() - .5) * 3, 0.5 + rnd() * 0.5)
                elif wl and sp > 3.0 and (frame & 1):
                    sd = 1.0 if rnd() < 0.5 else -1.0
                    spawn(3, px + rx * sd - fx * 1.15, py + ry * sd - fy * 1.15, pz + rz * sd - fz * 1.15, ux * (1.0 + rnd() * 2.0) + (rnd() - .5) * 2,
                          (rnd() - .5) * 2 + 1.0, uz * (1.0 + rnd() * 2.0) + (rnd() - .5) * 2, 0.5 + rnd() * 0.4)
                if mode == 1:
                    since += dt; tleft -= dt
                    dx = px - RG[0]; dy = py + 0.6 - RG[1]; dz = pz - RG[2]
                    s_ = dx * RG[3] + dz * RG[4]
                    if rsp != 0.0 and rsp * s_ <= 0:
                        x = dx - RG[3] * s_; z = dz - RG[4] * s_
                        if x * x + dy * dy + z * z < 100.0:
                            combo = combo + 1 if since < 9.0 else 0
                            pts = 100 + 25 * min(combo, 8)
                            score += pts; since = 0.0
                            tleft = min(45.0, tleft + 8.0)
                            msg = "RING +" + str(pts); mt = 0.6
                            beep(1000 + 80 * min(combo, 8), 70)
                            newring()
                            s_ = 0.0
                    rsp = s_
                    if tleft <= 0: return gameover(score)

        if mode == 2:
            px, py, pz, vx, vy, vz, a = RB.step(dt, g, px, py, pz, vx, vy, vz, fx, fy, fz, ux, uy, uz, kA)
            if RB.W[0] and not wl: wl = 2; msg = "STICK"; mt = 0.6; beep(500, 50)
            if a == 1:
                msg = "GOAL!"; mt = 1.5; beep(1300, 150)
                if RB.CP: msg = "YOU WIN!" if RB.B[10] > 4 else ("CPU WINS" if RB.B[11] > 4 else ("GOAL!" if RB.B[2] > 0 else "CPU SCORES"))
            elif a == 3 and RB.CP:
                RB.CP.reset()
                px = 0.0; py = 0.0; pz = -30.0; vx = vy = vz = wp = wr = wy = 0.0; fx = 0.0; fy = 0.0; fz = 1.0; ux = 0.0; uy = 1.0; uz = 0.0
                rx = 1.0; ry = 0.0; rz = 0.0; chx = 0.0; chz = 1.0; wl = 0; lv = 0.0; RB.W[0] = 0
                if RB.B[10] > 4 or RB.B[11] > 4: RB.B[10] = 0; RB.B[11] = 0
            elif a == 4 and (frame & 3) == 0: beep(260, 30)
            if RB.CP:
                q = RB.CP.think(dt, px, py, pz, frame); px += q[0]; pz += q[1]
            tank = TK; cool = 0.0
            if vy < -7.0: vy = -7.0
        kk = min(1.0, dt * 5.0)
        hn = sqrt(fx * fx + fz * fz)
        if wl == 1:
            chx += (-FNX[fc] - chx) * kk; chz += (-FNZ[fc] - chz) * kk
        elif wl == 2:
            chx += (-RB.W[1] - chx) * kk; chz += (-RB.W[2] - chz) * kk
        elif hn > 0.15 and crash_t <= 0:
            x = fx / hn; z = fz / hn
            if mode == 2 and camm < 2:
                m = (RB.B[0] - px) ** 2 + (RB.B[2] - pz) ** 2
                if m > 16.0: m = 0.4 / sqrt(m); x = x * 0.6 + (RB.B[0] - px) * m; z = z * 0.6 + (RB.B[2] - pz) * m
            chx += (x - chx) * kk; chz += (z - chz) * kk
        n = 1.0 / sqrt(chx * chx + chz * chz)
        chx *= n; chz *= n
        fpv = camm == 3 and crash_t <= 0
        if fpv:
            cfx = fx; cfy = fy; cfz = fz; crx = rx; cry = ry; crz = rz; cux = ux; cuy = uy; cuz = uz
            ccx = px + ux * 0.95 + fx * 0.1; ccz = pz + uz * 0.95 + fz * 0.1
            ccy = max(py + uy * 0.95 + fy * 0.1, 0.4)
            ox = 0; oy = -4
        else:
            tc_, dist = ((0.20, 9.0), (0.30, 15.0), (-0.2, 8.0), (0.20, 9.0))[camm]
            if mode == 2 and camm < 2: tc_, dist = ((0.42, 14.5), (0.7, 34.0))[camm]
            if crash_t > 0: dist += (3.3 - dist) * min(1.0, (1.5 - crash_t) * 2.4)
            ct_ = cos(tc_); st_ = sin(tc_)
            cfx = chx * ct_; cfy = -st_; cfz = chz * ct_
            crx = chz; cry = 0.0; crz = -chx
            cux = chx * st_; cuy = ct_; cuz = chz * st_
            ccx = px - cfx * dist; ccy = max(py + 0.8 - cfy * dist, 1.0); ccz = pz - cfz * dist
            ox = oy = 0
        if shk > 0 and crash_t <= 0:
            shk -= 1
            ox = int(rnd() * 3) - 1; oy += int(rnd() * 3) - 1
        elif bon and crash_t <= 0 and (frame & 3) == 0: oy += 1

        setcam(ccx, ccy, ccz, cfx, cfy, cfz, crx, cry, crz, cux, cuy, cuz, ox, oy, px, pz, chx, chz, lod)
        if flash > 0:
            flash -= 1
            D.fill(1); D.update()
            continue
        D.fill(0)
        agl = py
        if cuy > 0.05 or cuy < -0.05:
            sl = cry / cuy; yl = CY + oy + FX * cfy / cuy - CX * sl
            if -200.0 < yl < 240.0: dl(0, int(yl), 71, int(yl + 71 * sl), 1)
        if world == 2:
            for sx_, sy_, sz_ in STAR:
                zv = sx_ * cfx + sy_ * cfy + sz_ * cfz
                if zv > 0.15 and sy_ > 0.02:
                    s = FX / zv
                    xs = int(CX + ox + (sx_ * crx + sy_ * cry + sz_ * crz) * s); ys = int(CY + oy - (sx_ * cux + sy_ * cuy + sz_ * cuz) * s)
                    if 0 <= xs < 72 and 0 <= ys < 40: dp(xs, ys, 1)
        if world == 0:
            xc, yc, zc = cam(ccx + 45.0, ccy + 38.0, ccz + 81.0)
            if zc > 0.2:
                xs = int(CX + ox + xc * FX / zc); ys = int(CY + oy - yc * FX / zc)
                if 2 < xs < 69 and 2 < ys < 38:
                    dp(xs, ys, 1); dp(xs + 1, ys, 1); dp(xs - 1, ys, 1); dp(xs, ys + 1, 1); dp(xs, ys - 1, 1)
        Sg = 10.0 if agl < 12 else (20.0 if agl < 40 else (40.0 if agl < 110 else 0.0))
        if mode == 2: Sg = 0.0
        if Sg and CFG[7] and not wl: grid(Sg, 5 - (lod if lod < 2 else 2))
        elif Sg and not wl:
            n = floor((ccx + cfx * Sg * 2.0) / Sg); m = floor((ccz + cfz * Sg * 2.0) / Sg)
            for i in range(n - 2, n + 2):
                for j in range(m - 2, m + 2):
                    a = (i * 1103 + j * 2713 + 11) & 1023
                    xs = (i + a * 0.000977) * Sg - ccx; zs = (j + ((a * 37 + i) & 1023) * 0.000977) * Sg - ccz
                    zv = xs * cfx - ccy * cfy + zs * cfz
                    if zv > 0.5:
                        x = int(CX + ox + (xs * crx - ccy * cry + zs * crz) * FX / zv); y = int(CY + oy - (xs * cux - ccy * cuy + zs * cuz) * FX / zv)
                        if 0 <= x < 72 and 0 <= y < 40: dp(x, y, 1)
        n = floor(ccx / 60.0); m = floor(ccz / 60.0)
        if (n != bi or m != bj) and mode != 2:
            bi = n; bj = m; BC = []
            for i in range(n - 3, n + 4):
                for j in range(m - 3, m + 4):
                    a = pyl(i, j)
                    if a: BC.append((a, i * 60.0 + 30.0, j * 60.0 + 30.0))
        for a, xc, zc in BC:
            ex = xc - ccx; ez = zc - ccz
            if ex * ex + ez * ez < 24000.0 and ex * cfx + ez * cfz > -75.0: bld(a)
        if wl == 1:
            hl = hd_ if fc < 2 else hw_
            v0 = bx + FNX[fc] * hw_ + FNZ[fc] * hl - ccx; w0 = bz + FNZ[fc] * hd_ - FNX[fc] * hl - ccz
            v1 = bx + FNX[fc] * hw_ - FNZ[fc] * hl - ccx; w1 = bz + FNZ[fc] * hd_ + FNX[fc] * hl - ccz
            yy = -ccy
            a0 = v0 * crx + yy * cry + w0 * crz; b0 = v0 * cux + yy * cuy + w0 * cuz; d0 = v0 * cfx + yy * cfy + w0 * cfz
            a1 = v1 * crx + yy * cry + w1 * crz; b1 = v1 * cux + yy * cuy + w1 * cuz; d1 = v1 * cfx + yy * cfy + w1 * cfz
            for j in range(-2, 4):
                y = (floor(py / 6.0) + j) * 6.0
                if 0.0 < y < bh: clip(a0 + y * cry, b0 + y * cuy, d0 + y * cfy, a1 + y * cry, b1 + y * cuy, d1 + y * cfy)
            if CFG[7]:
                nc = int(hl * 0.4)
                for k in range(1, nc):
                    t = k / nc
                    v0 = a0 + (a1 - a0) * t; v1 = b0 + (b1 - b0) * t; v2 = d0 + (d1 - d0) * t
                    clip(v0, v1, v2, v0 + bh * cry, v1 + bh * cuy, v2 + bh * cfy)
        if mode == 2:
            RB.arena()
            if wl == 2: RB.wgrid(px, py, pz)
            elif CFG[7]: RB.grid(px + chx * 6.0, pz + chz * 6.0)
            if RB.CP: RB.CP.draw()
            RB.ball()
        elif agl < 70:
            seg(-5.8, 0.0, pz - 8.0, -5.8, 0.0, pz + 120.0)
            seg(5.8, 0.0, pz - 8.0, 5.8, 0.0, pz + 120.0)
            z0 = floor(pz / 16.0) * 16.0
            if not CFG[7]:
                for q in range(4 - lod * 2): seg(0.0, 0.0, z0 + q * 16.0, 0.0, 0.0, z0 + q * 16.0 + 6.0)
        if mode == 1:
            a = None
            for q in range(9):
                ang = q * 0.7854
                nb = pr(RG[0] + RG[4] * cos(ang) * 9.0, RG[1] + sin(ang) * 9.0, RG[2] - RG[3] * cos(ang) * 9.0)
                if a and nb: dl(a[0], a[1], nb[0], nb[1], 1)
                a = nb
            xc, yc, zc = cam(RG[0], RG[1], RG[2])
            p = pr(RG[0], RG[1], RG[2])
            if not (p and 4 < p[0] < 67 and 4 < p[1] < 35):
                m = sqrt(xc * xc + yc * yc) + 0.001
                s_ = 1.0 if zc > 0.5 else -1.0
                xs = int(CX + s_ * xc / m * 30.0); ys = int(CY - s_ * yc / m * 15.0)
                dl(xs - 2, ys, xs + 2, ys, 1); dl(xs, ys - 2, xs, ys + 2, 1)
            rdist = int(sqrt(xc * xc + yc * yc + zc * zc))

        if rho > 0.05 and mode != 2:
            for i in range(0, NA * (4 - lod) // 4 * 3, 3):
                x = A[i] - px; y = A[i + 1] - py; z = A[i + 2] - pz
                d2 = x * x + y * y + z * z
                if d2 > 1500.0:
                    al = rnd() * 30.0 - (6.0 if sp > 15 else 15.0); sd = (rnd() - 0.5) * 26.0; vt = (rnd() - 0.5) * 14.0 + 2.0
                    A[i] = px + fx * al + rx * sd + ux * vt; A[i + 1] = py + fy * al + ry * sd + uy * vt; A[i + 2] = pz + fz * al + rz * sd + uz * vt
                    continue
                if d2 < 30.0:
                    f2 = (sa + 6.0) * 2.2 * dt / ((d2 + 1.0) * (sqrt(d2) + 0.3))
                    A[i] += x * f2; A[i + 1] += y * f2; A[i + 2] += z * f2
                x = A[i] - ccx; y = A[i + 1] - ccy; z = A[i + 2] - ccz
                zv = x * cfx + y * cfy + z * cfz
                if 0.5 < zv < 90.0:
                    xs = int(CX + ox + (x * crx + y * cry + z * crz) * FX / zv); ys = int(CY + oy - (x * cux + y * cuy + z * cuz) * FX / zv)
                    if 0 <= xs < 72 and 0 <= ys < 40:
                        if sa > 40.0 and zv < 60.0:
                            q = min(0.5, sa * 0.0025)
                            dl(xs, ys, xs + int((xs - CX) * q), ys + int((ys - CY) * q), 1)
                        else:
                            dp(xs, ys, 1)
        for i in range(0 if mode == 2 and lod > 1 else NS * (4 - lod) // 4):
            lf = SL[i]
            if lf <= 0: continue
            SL[i] = lf - pd
            j = i * 6
            a = S[j + 3]; b = S[j + 4]; c_ = S[j + 5]
            if SK[i] == 2: kk = 1.0 - pd * 1.2
            else: kk = 1.0 - pd * 0.8; b -= g * pd
            a *= kk; b *= kk; c_ *= kk
            S[j] += a * pd; S[j + 1] += b * pd; S[j + 2] += c_ * pd
            m = fh if fh > 0.0 and abs(S[j] - bd[0]) < bd[3] and abs(S[j + 2] - bd[1]) < bd[4] else 0.0
            if S[j + 1] < m:
                S[j + 1] = m + 0.05
                if SK[i] == 2:
                    SK[i] = 3; SL[i] = 0.4 + rnd() * 0.5
                    a = rnd() * 6.283; kk = 5.0 + rnd() * 10.0; b = 0.2 + rnd() * 1.3
                    c_ = sin(a) * kk; a = cos(a) * kk
                else: b = -b * 0.4; a *= 0.7; c_ *= 0.7
            S[j + 3] = a; S[j + 4] = b; S[j + 5] = c_
            x = S[j] - ccx; y = S[j + 1] - ccy; z = S[j + 2] - ccz
            zv = x * cfx + y * cfy + z * cfz
            if 0.5 < zv < 90.0:
                xs = int(CX + ox + (x * crx + y * cry + z * crz) * FX / zv); ys = int(CY + oy - (x * cux + y * cuy + z * cuz) * FX / zv)
                if 0 <= xs < 72 and 0 <= ys < 40:
                    dp(xs, ys, 1)
                    if zv < 4.0 or SK[i] == 2:
                        dp(xs + 1, ys, 1); dp(xs, ys + 1, 1)
        dx, dy, dz = cam(px, py, pz)
        if fpv: cockpit(k & 16, tf, bon, sp, tt, vx, vy, vz, frame)
        else:
            R = (rx * crx + ry * cry + rz * crz, rx * cux + ry * cuy + rz * cuz, rx * cfx + ry * cfy + rz * cfz)
            U = (ux * crx + uy * cry + uz * crz, ux * cux + uy * cuy + uz * cuz, ux * cfx + uy * cfy + uz * cfz)
            F = (fx * crx + fy * cry + fz * crz, fx * cux + fy * cuy + fz * cuz, fx * cfx + fy * cfy + fz * cfz)
        if crash_t <= 0:
            if not fpv:
                drawcar(dx, dy, dz, R, U, F)
                jets(dx, dy, dz, R, U, F, T, sL, sR, bon, (hgt, uy, ry, fy) if hgt < 4.0 else None)
            if not wl:
                p = pr(px + rx * 1.3, fh, pz + rz * 1.3); q = pr(px - rx * 1.3, fh, pz - rz * 1.3)
                if p and q: dl(p[0], p[1], q[0], q[1], 1)
                if hgt < 9.0 and uy > 0.5 and st > 0.2 and (mode != 2 or lod < 2): splash((hgt, rx, ry, rz, ux, uy, uz, fx, fy, fz), T, fh, tt, bd if fh > 0.0 else None)
                if agl - fh > 3.0 and not fpv:
                    p = pr(px, fh, pz)
                    if p: dl(p[0], p[1], int(CX + ox + dx * FX / dz), int(CY + oy - dy * FX / dz), 1)
        else:
            drawcar(dx, dy, dz, R, U, F, min(0.8, (1.5 - crash_t) * 0.8))
            if dz > 0.5 and crash_t > 0.5:
                rad = (1.5 - crash_t) * 3.2 * FX / dz
                for q in range(12):
                    dp(int(CX + dx * FX / dz + cos(q * 0.5236) * rad), int(CY - dy * FX / dz + sin(q * 0.5236) * rad * 0.7), 1)
                    dp(int(CX + dx * FX / dz + cos(q * 0.5236 + 0.26) * rad * 0.6), int(CY - dy * FX / dz + sin(q * 0.5236 + 0.26) * rad * 0.42), 1)
            if (frame & 4) and crash_t > 0.2: tx("CRASH", 21, 24, 1)
        tx(str(int(sp * 3.6)), 0, 0, 1)
        if mode != 2: al = str(int(agl)) + "m"; tx(al, 72 - 6 * len(al), 0, 1)
        if mt > 0: tx(msg, (72 - 6 * len(msg)) // 2, 10, 1)
        elif vy < -9.5 and agl < 45.0 and not gnd and (frame & 2): tx("PULL UP", 15, 10, 1)
        elif wl == 1: tx("SUCTION", 15, 10, 1)
        elif cool > 0.0: tx("NO AIR", 18, 10, 1)
        elif tank < 12.0 and (frame & 4): tx("LOW AIR", 15, 10, 1)
        if not gnd and crash_t <= 0:
            dl(71, 20, 71, 20 - int(max(-19.0, min(19.0, vy * 0.9))), 1); dp(70, 31, 1)
        ys = 26 if fpv else 31
        if mode == 2:
            ts = str(RB.B[10]) + ("-" + str(RB.B[11]) if RB.CP else ""); tx(ts, 36 - 3 * len(ts), ys, 1)
        else: tx(str(score), 0, ys, 1)
        if mode == 1:
            ts = "T" + str(int(tleft)); tx(ts, 72 - 6 * len(ts), ys, 1)
            ts = str(rdist) + "m"; tx(ts, 36 - 3 * len(ts), ys, 1)
        if CFG[5]: tx(str(int(1.0 / dtm)), 30, 0, 1)
        if tank > 0.5 and mode != 2: dl(0, 39, int(tank * (72.0 / TK)), 39, 1)
        D.update()


while True:
    title()
    while play(): pass
