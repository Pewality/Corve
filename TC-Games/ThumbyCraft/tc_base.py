# ThumbyCraft base: hardware layer + viper renderer + game data + goals
try:
    import engine_main
except ImportError:
    pass
import time
try:
    import engine
    import engine_io
    import engine_draw
    REAL = True
except ImportError:
    REAL = False

UP = 1
DOWN = 2
LEFT = 4
RIGHT = 8
A = 16
B = 32
LB = 64
RB = 128
MENU = 256

_btns = []
_t0 = 0
SWAP = False

def path(n):
    return n

def show():
    return

def init(fps=30):
    global _btns, _t0
    if REAL:
        try:
            engine.fps_limit(fps)
        except Exception:
            pass
        names = (("DPAD_UP", "UP"), ("DPAD_DOWN", "DOWN"), ("DPAD_LEFT", "LEFT"), ("DPAD_RIGHT", "RIGHT"),
                 ("A", "A"), ("B", "B"), ("LB", "LB"), ("RB", "RB"), ("MENU", "MENU"))
        _btns = []
        for n1, n2 in names:
            o = getattr(engine_io, n1, None)
            if o is None:
                o = getattr(engine_io, n2, None)
            _btns.append(o)
    _t0 = ticks()

def ticks():
    try:
        return time.ticks_ms()
    except AttributeError:
        return int(time.time() * 1000)

def tick():
    if REAL:
        return engine.tick()
    time.sleep(0.001)
    return True

def fb():
    if REAL:
        o = engine_draw.back_fb_data
        if callable(o):
            o = o()
        return o
    return None

def buttons():
    m = 0
    i = 0
    for o in _btns:
        if o is not None:
            try:
                if o.is_pressed:
                    m |= 1 << i
            except Exception:
                pass
        i += 1
    return m

def quit():
    # leave the game: try the engine's exit calls, then a hard reset
    if REAL:
        for nm in ("reset", "end", "stop"):
            f = getattr(engine, nm, None)
            if f:
                try:
                    f()
                except Exception:
                    pass
    try:
        import machine
        machine.reset()
    except Exception:
        pass

def volume(v):
    if REAL:
        try:
            engine.setting_volume(v, False)
        except Exception:
            pass

class P16:
    def __init__(s, b):
        s.b = b

    def __getitem__(s, i):
        b = s.b
        i += i
        return b[i] | (b[i + 1] << 8)

    def __setitem__(s, i, v):
        b = s.b
        i += i
        b[i] = v & 255
        b[i + 1] = (v >> 8) & 255

    def __len__(s):
        return len(s.b) >> 1


def v16(b):
    try:
        return memoryview(b).cast("H")
    except Exception:
        return b  # viper ptr16 takes a bytearray directly (tc_basep uses P16 here)

import micropython

VER = 18

@micropython.viper
def shd(c: int, l: int) -> int:
    if l <= 0:
        return c
    if l == 1:
        return c - ((c >> 2) & 0x39E7)
    if l == 2:
        return (c >> 1) & 0x7BEF
    if l == 3:
        h = (c >> 1) & 0x7BEF
        return h - ((h >> 2) & 0x39E7)
    return (c >> 2) & 0x39E7

@micropython.viper
def torch(S: ptr32, ix: int, iy: int, iz: int) -> int:
    best = 0
    k = int(S[24])
    while k > 0:
        k -= 1
        q = 40 + k * 3
        dd = int(S[q]) - ix
        if dd < 0:
            dd = -dd
        ee = int(S[q + 1]) - iy
        if ee < 0:
            ee = -ee
        gg = int(S[q + 2]) - iz
        if gg < 0:
            gg = -gg
        if dd > (int(S[0]) >> 1):
            dd = int(S[0]) - dd
        if gg > (int(S[2]) >> 1):
            gg = int(S[2]) - gg
        dd = dd + ee + gg
        if dd <= 3:
            return 3
        if dd <= 6:
            if best < 2:
                best = 2
        elif dd <= 9:
            if best < 1:
                best = 1
    return best

@micropython.viper
def recip(T: ptr16, base: int, a: int) -> int:
    m = a
    sh = 0
    if m >= 131072:
        m >>= 6
        sh = 6
    elif m >= 32768:
        m >>= 4
        sh = 4
    elif m >= 8192:
        m >>= 2
        sh = 2
    while m >= 2048:
        m >>= 1
        sh += 1
    while m < 1024:
        m <<= 1
        sh -= 1
    r = int(T[base + m - 1024]) << 4
    if sh >= 0:
        r = r >> sh
    else:
        r = r << (0 - sh)
    if r > 4194304:
        r = 4194304
    return r

@micropython.viper
def fcell(a: int, ye: int, yx: int) -> int:
    b = a & 255
    ys = 65536
    if (a & 256) == 0:
        lv = 8
        if b >= 64 and b <= 70:
            lv = b - 63
        elif b >= 96 and b <= 98:
            lv = b - 95
        elif b >= 118 and b <= 121:
            lv = b - 114
        if b == 7 or (b >= 64 and b <= 70) or (a & 512) != 0:
            ys = lv * 7282
        else:
            if b == 91:
                lv = 4
            ys = lv * 13107
            if b == 46 or b == 47 or b == 53:
                ys = 3277
            elif b == 63 or b == 75 or b >= 200:
                ys = 8192
    if ye <= ys:
        return 1
    if yx < ys:
        return 2
    return 0

@micropython.viper
def bdr(S: ptr32, i: int, t: int, ax: int) -> int:
    rx = i & 255
    ry = (i >> 8) & 255
    ox = int(S[3])
    oy = int(S[4])
    oz = int(S[5])
    dy = int(S[7]) + rx * int(S[10]) + ry * int(S[13])
    a = 0
    b = 0
    if ax == 0:
        dz = int(S[8]) + rx * int(S[11]) + ry * int(S[14])
        a = oz + (((dz >> 6) * t) >> 8)
    else:
        dx = int(S[6]) + rx * int(S[9]) + ry * int(S[12])
        a = ox + (((dx >> 6) * t) >> 8)
    b = oy + (((dy >> 6) * t) >> 8)
    k = ((a >> 14) + (b >> 14) + int(S[36])) & 7
    if k < 2:
        return 2
    return 1

@micropython.viper
def ray(S: ptr32, W: ptr8, T: ptr16, i: int) -> int:
    rx = i & 255
    ry = (i >> 8) & 255
    SX = int(S[0])
    SY = int(S[1])
    SZ = int(S[2])
    ox = int(S[3])
    oy = int(S[4])
    oz = int(S[5])
    dx = int(S[6]) + rx * int(S[9]) + ry * int(S[12])
    dy = int(S[7]) + rx * int(S[10]) + ry * int(S[13])
    dz = int(S[8]) + rx * int(S[11]) + ry * int(S[14])
    sky = int(S[17])
    maxs = int(S[18])
    flg = int(S[19])
    dark = int(S[20])
    offF = int(S[26])
    offT = int(S[27])
    offA = int(S[28])
    offD = int(S[29])
    offR = int(S[30])
    invm = int(S[31])
    ix = ox >> 16
    iy = oy >> 16
    iz = oz >> 16
    sx = 1
    sy = 1
    sz = 1
    adx = dx
    ady = dy
    adz = dz
    fx = ((ix + 1) << 16) - ox
    fy = ((iy + 1) << 16) - oy
    fz = ((iz + 1) << 16) - oz
    if dx < 0:
        sx = -1
        adx = -dx
        fx = ox - (ix << 16)
    if dy < 0:
        sy = -1
        ady = -dy
        fy = oy - (iy << 16)
    if dz < 0:
        sz = -1
        adz = -dz
        fz = oz - (iz << 16)
    tdx = 4194304
    tdy = 4194304
    tdz = 4194304
    if adx > 256:
        tdx = int(recip(T, offR, adx))
    if ady > 256:
        tdy = int(recip(T, offR, ady))
    if adz > 256:
        tdz = int(recip(T, offR, adz))
    tmx = ((fx >> 8) * tdx) >> 8
    tmy = ((fy >> 8) * tdy) >> 8
    tmz = ((fz >> 8) * tdz) >> 8
    n = 0
    t = 0
    ax = 0
    nw = int(S[23]) * 2
    col = -1
    ux = ix
    uz = iz
    bw = 0
    bx = int(S[32])
    bz = int(S[34])
    if sx < 0:
        bx = int(S[33])
    if sz < 0:
        bz = int(S[35])
    while n < maxs:
        if tmx < tmy:
            if tmx < tmz:
                ax = 0
                t = tmx
                tmx += tdx
                ix += sx
                ux += sx
            else:
                ax = 2
                t = tmz
                tmz += tdz
                iz += sz
                uz += sz
        else:
            if tmy < tmz:
                ax = 1
                t = tmy
                tmy += tdy
                iy += sy
            else:
                ax = 2
                t = tmz
                tmz += tdz
                iz += sz
                uz += sz
        n += 1
        if iy < 0 or iy >= SY:
            break
        if bw == 0:
            if ax == 0:
                if ux == bx:
                    bw = int(bdr(S, i, t, 0))
            elif ax == 2:
                if uz == bz:
                    bw = int(bdr(S, i, t, 2))
        if ix < 0:
            ix += SX
        elif ix >= SX:
            ix -= SX
        if iz < 0:
            iz += SZ
        elif iz >= SZ:
            iz -= SZ
        b = int(W[(ix * SZ + iz) * SY + iy])
        if b == 0:
            continue
        fl = int(W[offF + b])
        if fl & 64:
            continue
        top = 0
        if fl & 136:
            pu = 0
            if iy + 1 < SY:
                pv = int(W[(ix * SZ + iz) * SY + iy + 1])
                if (int(W[offF + pv]) & fl & 136) != 0:
                    pu = 256
            fi = tmx
            if tmy < fi:
                fi = tmy
            if tmz < fi:
                fi = tmz
            pv = iy << 16
            c = oy + (((dy >> 6) * t) >> 8) - pv
            l = oy + (((dy >> 6) * fi) >> 8) - pv
            pct = int(fcell(b + pu + ((flg & 4) << 7), c, l))
            if pct == 0:
                continue
            if fl & 8:
                nw += 1
                continue
            if pct == 2:
                ax = 1
                top = 1
        pu = 0
        pv = 0
        fi = 0
        if ax == 0:
            pu = oz + (((dz >> 6) * t) >> 8)
            pv = 7 - ((oy + (((dy >> 6) * t) >> 8)) >> 13 & 7)
            pu = (pu >> 13) & 7
        elif ax == 1:
            pu = (ox + (((dx >> 6) * t) >> 8)) >> 13 & 7
            pv = (oz + (((dz >> 6) * t) >> 8)) >> 13 & 7
            if sy < 0 and top == 0:
                fi = 1
            else:
                fi = 2
        else:
            pu = (ox + (((dx >> 6) * t) >> 8)) >> 13 & 7
            pv = 7 - ((oy + (((dy >> 6) * t) >> 8)) >> 13 & 7)
        pct = ((t >> 14) * invm) >> 16
        tl = -1
        if fl & 4:
            qf = b & 7
            nf = 5
            if ax == 1:
                if sy < 0 or (fl & 128):
                    nf = 4
            elif ax == 0:
                nf = 0
                if sx > 0:
                    nf = 1
            else:
                nf = 2
                if sz > 0:
                    nf = 3
            fi = 1
            if nf == qf:
                fi = 0
            elif nf == (qf ^ 1):
                fi = 2
            elif nf == 4:
                tl = int(W[offF + 1536 + b])
                if tl == 0:
                    tl = -1
        if tl < 0:
            tl = int(W[offT + b * 3 + fi])
        c = int(T[(tl << 6) + (pv << 3) + pu])
        if c == 0xF81F:
            continue
        if fl & 16:
            if pu != 0 and pu != 7 and pv != 0 and pv != 7:
                continue
        if (flg & 1) and pct > 45:
            c = int(W[offA + b * 2]) | (int(W[offA + b * 2 + 1]) << 8)
        l = 0
        if ax == 1:
            if sy > 0:
                l = 3
        elif ax == 0:
            l = 1
        else:
            l = 2
        l += dark
        if flg & 2:
            l -= int(torch(S, ix, iy, iz))
        if fl & 32:
            l = 0
        if l < 0:
            l = 0
        if l > 4:
            l = 4
        c = int(shd(c, l))
        col = c
        break
    depth = 255
    if col < 0:
        c = sky
    else:
        c = col
        depth = t >> 11
        if depth > 255:
            depth = 255
        pct = ((t >> 14) * invm) >> 16
        if pct >= 55:
            if pct < 70:
                c = int(shd(c, 1)) + ((sky >> 2) & 0x39E7)
            elif pct < 85:
                c = ((c >> 1) & 0x7BEF) + ((sky >> 1) & 0x7BEF)
            else:
                h = (c >> 2) & 0x39E7
                c = h + sky - ((sky >> 2) & 0x39E7)
    if nw > 0:
        if nw >= 5:
            c = 0x0214
            if col >= 0:
                c = int(shd(0x03B9, dark))
        else:
            c = ((c >> 1) & 0x7BEF) + 0x0150 + (nw << 1)
    if bw == 2:
        c = ((c >> 1) & 0x7BEF) + 0x228F
    elif bw == 1:
        c = c - ((c >> 2) & 0x39E7) + 0x1147
    if i < 65536:
        W[offD + (ry << 6) + rx] = depth
    return c & 0xFFFF

@micropython.viper
def render(S: ptr32, W: ptr8, T: ptr16, F: ptr16):
    st = int(S[21])
    offD = int(S[29])
    ry = 0
    while ry < 56:
        rx = 0
        while rx < 64:
            c = int(ray(S, W, T, (ry << 8) | rx))
            b = ry * 64 + rx
            F[b] = c
            if st == 2:
                F[b + 1] = c
                F[b + 64] = c
                F[b + 65] = c
                d = int(W[offD + b])
                W[offD + b + 1] = d
                W[offD + b + 64] = d
                W[offD + b + 65] = d
            rx += st
        ry += st

@micropython.viper
def expand(F: ptr16, B: ptr16):
    y = 0
    while y < 56:
        x = 0
        while x < 64:
            c = int(B[y * 64 + x])
            b = y * 256 + x * 2
            F[b] = c
            F[b + 1] = c
            F[b + 128] = c
            F[b + 129] = c
            x += 1
        y += 1

@micropython.viper
def tint(F: ptr16, n: int):
    i = 0
    while i < n:
        c = int(F[i])
        r = (((c >> 11) & 31) + 62) >> 2
        g = ((c >> 5) & 63) >> 2
        b = (c & 31) >> 2
        F[i] = (r << 11) | (g << 5) | b
        i += 1

@micropython.viper
def refine(S: ptr32, W: ptr8, T: ptr16, F: ptr16) -> int:
    offD = int(S[29])
    lim = int(S[25])
    dthr = int(S[33])
    cthr = int(S[34])
    cnt = 0
    y = 0
    while y < 55:
        x = 0
        while x < 63:
            b = y * 64 + x
            fo = y * 256 + x * 2
            c = int(F[fo])
            c1 = int(F[fo + 2])
            c2 = int(F[fo + 256])
            d0 = int(W[offD + b])
            d1 = int(W[offD + b + 1])
            d2 = int(W[offD + b + 64])
            g0 = (c >> 5) & 63
            e = 0
            if d0 - d1 > dthr or d1 - d0 > dthr or d0 - d2 > dthr or d2 - d0 > dthr:
                e = 1
            else:
                g1 = (c1 >> 5) & 63
                g2 = (c2 >> 5) & 63
                if g0 - g1 > cthr or g1 - g0 > cthr or g0 - g2 > cthr or g2 - g0 > cthr:
                    e = 1
            if e == 1 and cnt < lim:
                cnt += 1
                X = x * 2
                Y = y * 2
                o = Y * 128 + X
                F[o + 1] = int(ray(S, W, T, (Y << 8) | (X + 1) | 65536))
                F[o + 128] = int(ray(S, W, T, ((Y + 1) << 8) | X | 65536))
                F[o + 129] = int(ray(S, W, T, ((Y + 1) << 8) | (X + 1) | 65536))
            x += 1
        y += 1
    return cnt

@micropython.viper
def refine2(S: ptr32, W: ptr8, T: ptr16, F: ptr16) -> int:
    offD = int(S[29])
    lim = int(S[25])
    dthr = int(S[38])
    cthr = int(S[39])
    cnt = 0
    y = 0
    while y < 54:
        x = 0
        while x < 62:
            b = y * 64 + x
            fo = y * 256 + x * 2
            c = int(F[fo])
            c1 = int(F[fo + 4])
            c2 = int(F[fo + 512])
            d0 = int(W[offD + b])
            d1 = int(W[offD + b + 2])
            d2 = int(W[offD + b + 128])
            g0 = (c >> 5) & 63
            e = 0
            if d0 - d1 > dthr or d1 - d0 > dthr or d0 - d2 > dthr or d2 - d0 > dthr:
                e = 1
            else:
                g1 = (c1 >> 5) & 63
                g2 = (c2 >> 5) & 63
                if g0 - g1 > cthr or g1 - g0 > cthr or g0 - g2 > cthr or g2 - g0 > cthr:
                    e = 1
            if e == 1 and cnt < lim:
                cnt += 1
                k = 0
                while k < 3:
                    xx = x + 1
                    yy = y
                    if k == 1:
                        xx = x
                        yy = y + 1
                    elif k == 2:
                        yy = y + 1
                    cc = int(ray(S, W, T, (yy << 8) | xx))
                    o = yy * 256 + xx * 2
                    F[o] = cc
                    F[o + 1] = cc
                    F[o + 128] = cc
                    F[o + 129] = cc
                    k += 1
            x += 2
        y += 2
    return cnt

@micropython.viper
def rect_d(S: ptr32, W: ptr8, F: ptr16, K: ptr32):
    offD = int(S[29])
    x0 = int(K[0])
    y0 = int(K[1])
    x1 = int(K[2])
    y1 = int(K[3])
    dp = int(K[4])
    c = int(K[5])
    if x0 < 0:
        x0 = 0
    if y0 < 0:
        y0 = 0
    if x1 > 64:
        x1 = 64
    if y1 > 64:
        y1 = 64
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            if dp < int(W[offD + (y << 6) + x]):
                b = (y * 2) * 128 + x * 2
                F[b] = c
                F[b + 1] = c
                F[b + 128] = c
                F[b + 129] = c
            x += 1
        y += 1

@micropython.viper
def line_d(S: ptr32, W: ptr8, F: ptr16, K: ptr32):
    offD = int(S[29])
    n = int(K[7])
    inv = int(K[6])
    xf = (int(K[0]) << 16) + 32768
    yf = (int(K[1]) << 16) + 32768
    df = int(K[4]) << 16
    sx = int(K[2]) * inv
    sy = int(K[3]) * inv
    sd = int(K[5]) * inv
    col = int(K[8])
    bias = int(K[9])
    i = 0
    while i <= n:
        x = xf >> 16
        y = yf >> 16
        if x >= 0 and x < 128 and y >= 0 and y < 128:
            if (df >> 16) <= int(W[offD + ((y >> 1) << 6) + (x >> 1)]) + bias:
                F[y * 128 + x] = col
        xf += sx
        yf += sy
        df += sd
        i += 1

@micropython.viper
def fill(F: ptr16, xy: int, wh: int, c: int):
    x = xy & 255
    y = xy >> 8
    w = wh & 255
    h = wh >> 8
    if x + w > 128:
        w = 128 - x
    if y + h > 128:
        h = 128 - y
    j = 0
    while j < h:
        b = (y + j) * 128 + x
        i = 0
        while i < w:
            F[b + i] = c
            i += 1
        j += 1

@micropython.viper
def blit(F: ptr16, src: ptr16, xy: int, whs: int):
    x = int(xy) & 255
    y = int(xy) >> 8
    w = whs & 255
    h = (whs >> 8) & 255
    s = (whs >> 16) & 255
    so = (whs >> 24) * 256
    j = 0
    sj = 0
    cj = 0
    while j < h * s:
        py = y + j
        if py >= 0 and py < 128:
            i = 0
            si = 0
            ci = 0
            while i < w * s:
                px = x + i
                if px >= 0 and px < 128:
                    c = int(src[so + sj * w + si])
                    if c != 0xF81F:
                        F[py * 128 + px] = c
                i += 1
                ci += 1
                if ci == s:
                    ci = 0
                    si += 1
        j += 1
        cj += 1
        if cj == s:
            cj = 0
            sj += 1

@micropython.viper
def rbox(F: ptr16, xy: int, wh: int, c: int):
    x = xy & 255
    y = xy >> 8
    w = wh & 255
    h = wh >> 8
    i = 0
    while i < w:
        if x + i < 128:
            if y < 128:
                F[y * 128 + x + i] = c
            if y + h - 1 < 128:
                F[(y + h - 1) * 128 + x + i] = c
        i += 1
    j = 0
    while j < h:
        if y + j < 128:
            if x < 128:
                F[(y + j) * 128 + x] = c
            if x + w - 1 < 128:
                F[(y + j) * 128 + x + w - 1] = c
        j += 1

@micropython.viper
def icons(F: ptr16, xy: int, mp: int, c: int):
    x0 = xy & 255
    y0 = xy >> 8
    kind = (mp >> 10) & 7
    step = 6
    if kind >= 3:
        step = 5
    k = 0
    while k < 10:
        if (mp >> k) & 1:
            r = 0
            while r < 5:
                bt = 0
                if kind == 0:
                    if r == 0:
                        bt = 10
                    elif r == 1 or r == 2:
                        bt = 31
                    elif r == 3:
                        bt = 14
                    else:
                        bt = 4
                elif kind == 1:
                    if r == 0 or r == 4:
                        bt = 14
                    else:
                        bt = 30
                elif kind == 2:
                    if r == 4:
                        bt = 3
                elif kind == 3:
                    if r < 4:
                        bt = 30
                else:
                    if r == 1:
                        bt = 8
                q = 0
                while q < 5:
                    if (bt >> (4 - q)) & 1:
                        px = x0 + k * step + q
                        py = y0 + r
                        if px < 128 and py < 128:
                            F[py * 128 + px] = c
                    q += 1
                r += 1
        k += 1

@micropython.viper
def glyph(F: ptr16, xy: int, bits: int, cs: int):
    x = xy & 255
    y = xy >> 8
    c = cs & 0xFFFF
    s = cs >> 16
    r = 0
    while r < 5:
        q = 0
        while q < 3:
            if (bits >> (14 - r * 3 - q)) & 1:
                j = 0
                while j < s:
                    i = 0
                    while i < s:
                        px = x + q * s + i
                        py = y + r * s + j
                        if px >= 0 and px < 128 and py >= 0 and py < 128:
                            F[py * 128 + px] = c
                        i += 1
                    j += 1
            q += 1
        r += 1

@micropython.viper
def swap16(F: ptr8, n: int):
    i = 0
    while i < n:
        a = int(F[i])
        F[i] = F[i + 1]
        F[i + 1] = a
        i += 2

@micropython.viper
def rle_enc(src: ptr8, pos: int, n: int, dst: ptr8) -> int:
    o = 0
    i = pos
    end = pos + n
    while i < end:
        v = int(src[i])
        k = 1
        while i + k < end and k < 255 and int(src[i + k]) == v:
            k += 1
        dst[o] = k
        dst[o + 1] = v
        o += 2
        i += k
    return o

@micropython.viper
def rle_encs(src: ptr8, pos: int, ns: int, dst: ptr8) -> int:
    n = ns & 65535
    st = ns >> 16
    o = 0
    i = 0
    while i < n:
        v = int(src[pos + i * st])
        k = 1
        while i + k < n and k < 255 and int(src[pos + (i + k) * st]) == v:
            k += 1
        dst[o] = k
        dst[o + 1] = v
        o += 2
        i += k
    return o

@micropython.viper
def rle_decs(src: ptr8, nbs: int, dst: ptr8, pos: int) -> int:
    nb = nbs & 65535
    st = nbs >> 16
    i = 0
    c = 0
    while i < nb:
        k = int(src[i])
        v = int(src[i + 1])
        j = 0
        while j < k:
            dst[pos + (c + j) * st] = v
            j += 1
        c += k
        i += 2
    return c

@micropython.viper
def rle_dec(src: ptr8, nb: int, dst: ptr8, pos: int) -> int:
    i = 0
    o = pos
    while i < nb:
        k = int(src[i])
        v = int(src[i + 1])
        j = 0
        while j < k:
            dst[o + j] = v
            j += 1
        o += k
        i += 2
    return o

NAMES=('air', 'stone', 'dirt', 'grass', 'sand', 'wood', 'leaves', 'water', 'cobble', 'plank', 'glass', 'coal ore', 'torch', 'iron ore', 'stick', 'iron', 'wood pick', 'stone pick', 'iron pick', 'wood sword', 'stone sword', 'iron sword', 'bow', 'arrow', 'furnace', 'chest', 'silver ore', 'gold ore', 'diamond ore', 'redstone ore', 'silver', 'gold', 'diamond', 'redstone', 'silver pick', 'gold pick', 'diamond pick', 'silver sword', 'gold sword', 'diamond sword', 'silver block', 'gold block', 'diamond block', 'redstone block', 'lever', 'lever (on)', 'wire', 'wire', 'ladder', 'trapdoor', 'trapdoor', 'door', 'door', 'pressure pad', 'piston', 'piston', 'piston arm', 'TNT', 'TNT!', 'observer', 'note block', 'lamp', 'NOT gate', 'delay', 'water', 'water', 'water', 'water', 'water', 'water', 'water', 'observer', 'note block', 'lamp', 'NOT gate', 'delay', 'dispenser', 'dispenser', 'target', 'target', 'slime block', 'slimeball', 'sticky piston', 'sticky piston', 'snow', 'sandstone', 'cactus', 'vine', 'lily pad', 'snowy rock', 'ice', 'lava', 'obsidian', 'gravel', 'flint', 'portal', 'lava', 'lava', 'lava')
TILES=b'\x00\x00\x00\x01\x01\x01\x02\x02\x02\x03\x04\x02\x05\x05\x05\x06\x07\x08\t\t\t\n\n\n\x0b\x0b\x0b\x0c\x0c\x0c\r\r\r\x0e\x0e\x0e\x0f\x0f\x0f\x10\x10\x10\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x11\x12\x13\x14\x15\x16\x17\x17\x17\x18\x18\x18\x19\x19\x19\x1a\x1a\x1a\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x1b\x1b\x1b\x1c\x1c\x1c\x1d\x1d\x1d\x1e\x1e\x1e\x1f\x1f\x1f   !!!"""###$$$$$$%%%%%%&&&\'(\')*)+,+-.-/0/1213435657879:9\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n;<;=>=???@A@BCBD\x0b\x0bE\x0b\x0bFFFGGGHHH\x00\x00\x00IJIKLKMMMNNNOOOPPPQQQRM\x0bSSSTTTUUUVVV\x00\x00\x00WWWTTTTTTTTT'
AVG=(0, 31695, 33445, 15589, 58960, 29284, 7141, 4823, 27469, 35558, 52859, 16904, 35555, 39916, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 27470, 35624, 40212, 44236, 29973, 41740, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 46584, 54692, 28283, 45315, 21130, 21097, 26786, 61763, 39717, 31397, 31397, 35557, 35557, 33842, 29581, 31694, 31696, 45933, 60721, 29678, 29351, 33575, 31694, 33840, 4823, 4823, 4823, 4823, 4823, 4823, 4823, 41999, 41959, 63014, 52174, 54320, 27469, 27469, 62903, 65399, 24009, 0, 21705, 21769, 63423, 56914, 15495, 13381, 11398, 63423, 42655, 60290, 4197, 31694, 0, 39354, 60290, 60290, 60290)
RF=b'\x00\x00\x00\x00\x00\x00\x00\x08\x00\x00\x10\x00 \x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00 \x00\x00\x00\x00\x00\x08\x08\x08\x08\x08\x08\x08\x00\x00 \x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00 \x00\x00\x00    '
HARD=b'\x00\x1e\x06\x07\x06\x14\x03\xff\x1e\x0f\x05(\x002\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00#\x1977<7\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00<<<<\x05\x05\x00\x00\x04\n\n\n\n\x04\x14\x14\x14\x00\x00\x14\x0f\x05\x05\x05\xff\xff\xff\xff\xff\xff\xff\x14\x0f\x05\x05\x05##\x08\x08\x05\x00\x14\x14\x04\x0e\x06\x02\x00\x1e\x05\xff\x96\x07\x00\xff\xff\xff\xff'
NEED=b'\x00\x01\x00\x00\x00\x00\x00\x00\x01\x00\x00\x01\x00\x02\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x00\x03\x03\x03\x03\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x02\x02\x02\x02\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x00\x00\x04\x00\x00\x00\x00\x00\x00'
DROP=b'\x00\x08\x02\x02\x04\x05\x0e\x00\x08\t\x00\x0b\x0c\r\x0e\x0f\x10\x11\x12\x13\x14\x15\x16\x17\x18\x19\x1a\x1b !\x1e\x1f !"#$%&\'()*+,,!!01133566699;<=>?\x00\x00\x00\x00\x00\x00\x00;<=>?LLNNPQRRTUV\x00X\x08\x00\x00\\]^_\x00\x00\x00'
SOLID=b'\x00\x01\x01\x01\x01\x01\x01\x00\x01\x01\x01\x01\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x01\x01\x01\x01\x01\x00\x00\x00\x01\x00\x01\x00\x00\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x00\x01\x01\x01\x01\x01\x00\x00\x01\x01\x00\x01\x01\x00\x00\x00\x00\x00'
PLACE=b'\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\x0c\r\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x18\x19\x1a\x1b\x1c\x1d\x00\x00\x00.\x00\x00\x00\x00\x00\x00()*+,,..01133566699;<=>?\x00\x00\x00\x00\x00\x00\x00;<=>?LLNNP\x00RRTUVWXYZ[\\]\x00\x00\x00\x00\x00'
TIERV=b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x03\x03\x04\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
SPEED=b'\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x02\x03\x05\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x05\x06\x08\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01'
DMGT=b'\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x03\x04\x05\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x05\x05\x07\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01'
RECIPES=(
('Planks',b'\x05\x00\x00\x00\x00\x00\x00\x00\x00',9,4),
('Sticks',b'\t\x00\x00\t\x00\x00\x00\x00\x00',14,4),
('Wood pick',b'\t\t\t\x00\x0e\x00\x00\x0e\x00',16,1),
('Stone pick',b'\x08\x08\x08\x00\x0e\x00\x00\x0e\x00',17,1),
('Iron pick',b'\x0f\x0f\x0f\x00\x0e\x00\x00\x0e\x00',18,1),
('Wood sword',b'\x00\t\x00\x00\t\x00\x00\x0e\x00',19,1),
('Stone sword',b'\x00\x08\x00\x00\x08\x00\x00\x0e\x00',20,1),
('Iron sword',b'\x00\x0f\x00\x00\x0f\x00\x00\x0e\x00',21,1),
('Torches',b'\x0b\x00\x00\x0e\x00\x00\x00\x00\x00',12,4),
('Furnace',b'\x08\x08\x08\x08\x00\x08\x08\x08\x08',24,1),
('Chest',b'\t\t\t\t\x00\t\t\t\t',25,1),
('Silver pick',b'\x1e\x1e\x1e\x00\x0e\x00\x00\x0e\x00',34,1),
('Gold pick',b'\x1f\x1f\x1f\x00\x0e\x00\x00\x0e\x00',35,1),
('Diamond pick',b'   \x00\x0e\x00\x00\x0e\x00',36,1),
('Silver sword',b'\x00\x1e\x00\x00\x1e\x00\x00\x0e\x00',37,1),
('Gold sword',b'\x00\x1f\x00\x00\x1f\x00\x00\x0e\x00',38,1),
('Diamond sword',b'\x00 \x00\x00 \x00\x00\x0e\x00',39,1),
('Silver block',b'\x1e\x1e\x1e\x1e\x1e\x1e\x1e\x1e\x1e',40,1),
('Gold block',b'\x1f\x1f\x1f\x1f\x1f\x1f\x1f\x1f\x1f',41,1),
('Diamond block',b'         ',42,1),
('Redstone block',b'!!!!!!!!!',43,1),
('Lever',b'\x00\x0e\x00\x00\x08\x00\x00\x00\x00',44,1),
('Ladders',b'\x0e\x00\x0e\x0e\x0e\x0e\x0e\x00\x0e',48,3),
('Trapdoor',b'\x00\x00\x00\t\t\t\t\t\t',49,2),
('Door', b'\t\t\x00\t\t\x00\t\t\x00', 51, 3),
('Pressure pad',b'\x00\x00\x00\x00\x00\x00\x01\x01\x00',53,1),
('Piston',b'\t\t\t\x08\x0f\x08\x08!\x08',54,1),
('TNT', b'\x93\x04\x93\x04\x93\x04\x93\x04\x93', 57, 1),
('Bow', b'\x00\x0e\x95\x0e\x00\x95\x00\x0e\x95', 22, 1),
('Slime block', b'QQQQQQQQQ', 80, 1),
('Sticky piston',b'\x00Q\x00\x006\x00\x00\x00\x00',82,1),
('Dispenser',b'\x08\x08\x08\x08\x16\x08\x08!\x08',76,1),
('Target', b'\x00!\x00!\x8b!\x00!\x00', 78, 1),
('Arrows', b'^\x00\x00\x0e\x00\x00\x97\x00\x00', 23, 4),
)

NAMES = NAMES + ("bed", "flint and steel", "netherrack", "glowstone", "apple", "raw pork", "cooked pork", "raw beef", "steak", "raw mutton", "cooked mutton", "raw chicken", "cooked chicken")
TILES = TILES + bytes((91, 90, 12, 0, 0, 0, 88, 88, 88, 89, 89, 89)) + bytes(27)
AVG = AVG + (37381, 0, 29029, 60939, 0, 0, 0, 0, 0, 0, 0, 0, 0)
RF = RF + bytes((0, 0, 0, 32)) + bytes(9)
HARD = HARD + bytes((10, 0, 8, 5)) + bytes(9)
NEED = NEED + bytes(13)
DROP = DROP + bytes(range(99, 112))
SOLID = SOLID + bytes((1, 0, 1, 1)) + bytes(9)
PLACE = PLACE + bytes((99, 0, 101, 102)) + bytes(9)
TIERV = TIERV + bytes(13)
SPEED = SPEED + bytes((1,) * 13)
DMGT = DMGT + bytes((1,) * 13)
RECIPES = RECIPES + (
    ("Flint and steel", b"\x0f^\x00\x00\x00\x00\x00\x00\x00", 100, 1),
    ('Bed', b'\x94\x94\x94\t\t\t\x00\x00\x00', 99, 1),
)

NAMES = NAMES + ("bucket", "water bucket", "lava bucket", "milk bucket", "golden apple", "rotten flesh")
TILES = TILES + bytes(18)
AVG = AVG + (0, 0, 0, 0, 0, 0)
RF = RF + bytes(6)
HARD = HARD + bytes(6)
NEED = NEED + bytes(6)
DROP = DROP + bytes(range(112, 118))
SOLID = SOLID + bytes(6)
PLACE = PLACE + bytes(6)
TIERV = TIERV + bytes(6)
SPEED = SPEED + bytes((1,) * 6)
DMGT = DMGT + bytes((1,) * 6)
NAMES = NAMES + ("lava", "lava", "lava", "lava", "bedrock")
TILES = TILES + TILES[288:291] * 4 + bytes((92, 92, 92))
AVG = AVG + (AVG[96],) * 4 + (14759,)
_r = bytearray(RF)
for _i in (91, 96, 97, 98):
    _r[_i] |= 128
RF = bytes(_r) + bytes((_r[96],) * 4) + bytes(1)
HARD = HARD + bytes((HARD[96],) * 4) + bytes((255,))
NEED = NEED + bytes(5)
DROP = DROP + bytes(5)
SOLID = SOLID + bytes((SOLID[96],) * 4) + bytes((1,))
PLACE = PLACE + bytes((0, 0, 0, 0, 122))
TIERV = TIERV + bytes(5)
SPEED = SPEED + bytes((1,) * 5)
DMGT = DMGT + bytes((1,) * 5)
LAVA = (91, 96, 97, 98, 118, 119, 120, 121)
NAMES = NAMES + ("zombie egg", "skeleton egg", "creeper egg", "pig egg", "cow egg", "sheep egg", "chicken egg", "spider egg", "piglin egg", "magma egg", "blaze egg")
TILES = TILES + bytes(33)
AVG = AVG + (0,) * 11
RF = RF + bytes(11)
HARD = HARD + bytes(11)
NEED = NEED + bytes(11)
DROP = DROP + bytes(range(123, 134))
SOLID = SOLID + bytes(11)
PLACE = PLACE + bytes(11)
TIERV = TIERV + bytes(11)
SPEED = SPEED + bytes((1,) * 11)
DMGT = DMGT + bytes((1,) * 11)
NAMES = NAMES + ("mossy cobble", "stone bricks", "sandstone", "chiseled sandstone", "bookshelf", "hay bale", "terracotta", "pumpkin", "jack o'lantern", "wolf egg", "villager egg", "slime egg", "bone")
TILES = TILES + bytes((93, 93, 93, 94, 94, 94, 96, 95, 96, 96, 97, 96, 12, 98, 12, 100, 99, 100, 101, 101, 101, 103, 102, 102, 103, 104, 102)) + bytes(12)
AVG = AVG + (23274, 31727, 55900, 54834, 23145, 48325, 37608, 54114, 54210) + (0,) * 4
RF = RF + bytes(8) + bytes((32,)) + bytes(4)
HARD = HARD + bytes((30, 30, 12, 12, 15, 8, 25, 8, 8, 0, 0, 0, 0))
NEED = NEED + bytes((1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0))
DROP = DROP + bytes(range(134, 147))
SOLID = SOLID + bytes((1,) * 9) + bytes(4)
PLACE = PLACE + bytes(range(134, 143)) + bytes(4)
TIERV = TIERV + bytes(13)
SPEED = SPEED + bytes((1,) * 13)
DMGT = DMGT + bytes((1,) * 13)
RECIPES = RECIPES + (
    ("Bucket", b"\x0f\x00\x0f\x00\x0f\x00\x00\x00\x00", 112, 1),
    ("Golden apple", b"\x1f\x1f\x1f\x1f\x67\x1f\x1f\x1f\x1f", 116, 1),
    ("Stone bricks", b"\x01\x01\x00\x01\x01\x00\x00\x00\x00", 135, 4),
    ("Sandstone", b"\x04\x04\x00\x04\x04\x00\x00\x00\x00", 136, 1),
    ("Chiseled sandstone", b"\x88\x00\x00\x88\x00\x00\x00\x00\x00", 137, 1),
    ("Bookshelf", b"\x09\x09\x09\x0e\x0e\x0e\x09\x09\x09", 138, 1),
    ("Mossy cobble", b"\x08\x00\x00\x57\x00\x00\x00\x00\x00", 134, 1),
    ("Jack o'lantern", b"\x8d\x00\x00\x0c\x00\x00\x00\x00\x00", 142, 1),
)

NAMES = NAMES + ("gunpowder", "wool", "string", "leather", "feather")
TILES = TILES + bytes((0, 0, 0, 135, 135, 135)) + bytes(9)
AVG = AVG + (27469, 59000, 0, 0, 0)
RF = RF + bytes(5)
HARD = HARD + bytes((0, 8, 0, 0, 0))
NEED = NEED + bytes(5)
DROP = DROP + bytes(range(147, 152))
SOLID = SOLID + bytes((0, 1, 0, 0, 0))
PLACE = PLACE + bytes((0, 148, 0, 0, 0))
TIERV = TIERV + bytes(5)
SPEED = SPEED + bytes((1,) * 5)
DMGT = DMGT + bytes((1,) * 5)

# ---- v18c: Minecraft-style redstone blocks, directional pistons and repeaters
NITEM = 152
PVB = {54: 152, 55: 160, 56: 168, 82: 176, 83: 184, 63: 200, 75: 208}
_pb = bytearray(range(256))
for _k in range(6):
    for _g, _v in ((152, 54), (160, 55), (168, 56), (176, 82), (184, 83), (192, 56)):
        _pb[_g + _k] = _v
for _k in range(4):
    _pb[200 + _k] = 63
    _pb[208 + _k] = 75
PB = bytes(_pb)
_n = list(NAMES) + [""] * (232 - len(NAMES))
_gn = {152: "piston", 160: "piston", 168: "piston", 176: "sticky piston", 184: "sticky piston", 192: "sticky piston", 200: "repeater", 208: "repeater"}
for _i in range(152, 216):
    _n[_i] = _gn.get(_i & 248, "")
_n[46] = _n[47] = "redstone dust"
_n[62] = _n[74] = "redstone torch"
_n[63] = _n[75] = "repeater"
NAMES = tuple(_n)
_t = bytearray(TILES) + bytes(3 * (232 - len(TILES) // 3))
_a = list(AVG) + [0] * (232 - len(AVG))
_r = bytearray(RF) + bytes(232 - len(RF))
_h = bytearray(HARD) + bytes(232 - len(HARD))
_nd = bytearray(NEED) + bytes(232 - len(NEED))
_d = bytearray(DROP) + bytes(232 - len(DROP))
_s = bytearray(SOLID) + bytes(232 - len(SOLID))
_p = bytearray(PLACE) + bytes(232 - len(PLACE))
_tv = bytearray(TIERV) + bytes(232 - len(TIERV))
_sp = bytearray(SPEED) + bytes([1] * (232 - len(SPEED)))
_dm = bytearray(DMGT) + bytes([1] * (232 - len(DMGT)))
_top = bytearray(256)
def _tr(i, a, c, e):
    _t[i * 3] = a
    _t[i * 3 + 1] = c
    _t[i * 3 + 2] = e
# torches (cutout), lever, dust, plate
_tr(12, 105, 106, 107)
_tr(62, 108, 107, 107)
_tr(74, 109, 107, 107)
_tr(44, 110, 107, 107)
_tr(45, 111, 107, 107)
_tr(46, 114, 107, 112)
_tr(47, 114, 107, 113)
_tr(53, 116, 107, 115)
_tr(57, 133, 134, 134)
for _i in (46, 47, 53):
    _r[_i] |= 128
_r[74] = 32
_s[62] = _s[74] = _s[63] = _s[75] = 0
_s[44] = _s[45] = 0
_r[63] |= 128
_r[75] |= 128
_tr(63, 124, 124, 131)
_tr(75, 124, 124, 132)
# legacy piston ids (worlds saved before v18c): side, top=front, bottom=back
_tr(54, 118, 117, 119)
_tr(55, 118, 120, 119)
_tr(56, 121, 117, 121)
_tr(82, 118, 122, 119)
_tr(83, 118, 123, 119)
_RT = (125, 127, 129, 131)
_RN = (126, 128, 130, 132)
for _g, _v in ((152, 54), (160, 55), (168, 56), (176, 82), (184, 83), (192, 56), (200, 63), (208, 75)):
    for _k in range(6 if _g < 200 else 4):
        _i = _g + _k
        _a[_i] = _a[_v]
        _r[_i] = _r[_v] | 4
        _h[_i] = _h[_v]
        _nd[_i] = _nd[_v]
        _d[_i] = _d[_v]
        _s[_i] = _s[_v]
        if _g == 152:
            _tr(_i, 117, 118, 119)
        elif _g == 160:
            _tr(_i, 120, 118, 119)
        elif _g == 168:
            _tr(_i, 117, 121, 121)
        elif _g == 176:
            _tr(_i, 122, 118, 119)
        elif _g == 184:
            _tr(_i, 123, 118, 119)
        elif _g == 192:
            _tr(_i, 122, 121, 121)
        else:
            _tr(_i, 124, 124, 124)
            _top[_i] = (_RT if _g == 200 else _RN)[_k]
            _s[_i] = 0
ARM = (1, 3, 2, 1, 2, 6, 5, 2, 2, 5, 3, 1, 3, 8, 6, 3)
_an = ("leather cap", "leather tunic", "leather pants", "leather boots", "iron helmet", "iron chestplate", "iron leggings", "iron boots", "gold helmet", "gold chestplate", "gold leggings", "gold boots", "diamond helmet", "diamond chestplate", "diamond leggings", "diamond boots")
_am = (150, 15, 31, 32)
_ap = (b"\x01\x01\x01\x01\x00\x01\x00\x00\x00", b"\x01\x00\x01\x01\x01\x01\x01\x01\x01", b"\x01\x01\x01\x01\x00\x01\x01\x00\x01", b"\x00\x00\x00\x01\x00\x01\x01\x00\x01")
_ar = ()
for _k in range(16):
    _i = 216 + _k
    _n[_i] = _an[_k]
    _d[_i] = _i
    _tv[_i] = 0
    _a[_i] = (0xB3E9, 0xC618, 0xFE60, 0x4FFB)[_k >> 2]
    _ar += (('', bytes(_am[_k >> 2] if _b else 0 for _b in _ap[_k & 3]), _i, 1),)
ARMR = _ar
NAMES = tuple(_n)
del _an, _am, _ap, _ar, _k, _i
TILES = bytes(_t)
AVG = tuple(_a)
RF = bytes(_r)
HARD = bytes(_h)
NEED = bytes(_nd)
DROP = bytes(_d)
SOLID = bytes(_s)
PLACE = bytes(_p)
TIERV = bytes(_tv)
SPEED = bytes(_sp)
DMGT = bytes(_dm)
TOPT = bytes(_top)
RECIPES = RECIPES + ARMR
RECIPES = RECIPES + (
    ("Note block", b"\t\t\t\t!\t\t\t\t", 60, 1),
    ("Redstone lamp", b"\x00!\x00!f!\x00!\x00", 61, 1),
    ("Redstone torch", b"\x21\x00\x00\x0e\x00\x00\x00\x00\x00", 62, 1),
    ("Repeater", b">!>\x01\x01\x01\x00\x00\x00", 63, 1),
)
del _t, _a, _r, _h, _nd, _d, _s, _p, _tv, _sp, _dm, _top, _n, _gn, _pb, _RT, _RN


GOALS = (
    ("TIMBER", 0, 5), ("PLANKS", 0, 9), ("WOOD PICK", 0, 16), ("LIGHT A TORCH", 0, 12),
    ("STONE PICK", 0, 17), ("BUILD A FURNACE", 0, 24), ("SMELT IRON", 0, 15), ("IRON PICK", 0, 18),
    ("CRAFT A BOW", 0, 22), ("STORAGE CHEST", 0, 25), ("MAKE GLASS", 0, 10), ("FIND REDSTONE", 0, 33),
    ("BUILD A PISTON", 0, 54), ("POWER A LAMP", 0, 61), ("DANGEROUS TNT", 0, 57), ("FIND GOLD", 0, 31),
    ("FIND DIAMOND", 0, 32), ("DIAMOND PICK", 0, 36), ("SLIMEBALL", 0, 81), ("OBSIDIAN", 0, 92),
    ("DEEP MINER", 1, 0), ("SLAY 3 ZOMBIES", 2, 3), ("SURVIVE 3 DAYS", 3, 3), ("LIGHT A PORTAL", 4, 0), ("FLINT AND STEEL", 0, 100), ("ENTER THE NETHER", 5, 0), ("SLEEP IN A BED", 6, 0),
)
NG = len(GOALS)
REW = {0: (14, 8), 1: (14, 8), 3: (12, 8), 4: (12, 8), 5: (1, 16), 7: (23, 16), 8: (23, 16),
       12: (8, 16), 15: (12, 16), 16: (15, 4), 19: (8, 32), 20: (1, 16), 21: (23, 24), 22: (8, 32),
       23: (32, 2), 25: (102, 8), 26: (9, 8)}

def count(g):
    n = 0
    for i in range(NG):
        n += (g.gmask >> i) & 1
    return n

def check(g, dt):
    t = g.tod
    if t < g.glast - 0.5:
        g.days += 1
    g.glast = t
    g.gt += dt
    if g.gt < 1.0 or g.mode == 1:
        return
    g.gt = 0.0
    for i in range(NG):
        if (g.gmask >> i) & 1:
            continue
        nm, k, a = GOALS[i]
        ok = False
        if k == 0:
            ok = g.count(a) > 0
        elif k == 1:
            ok = g.py < g.SY * 0.22 and g.dim == 0
        elif k == 2:
            ok = g.kills >= a
        elif k == 3:
            ok = g.days >= a
        elif k == 4:
            ok = g.won > 0
        elif k == 5:
            ok = g.dim == 1
        else:
            ok = g.slept > 0
        if ok:
            g.gmask |= 1 << i
            r = REW.get(i)
            if r:
                g.add_item(r[0], r[1])
            g.say("GOAL: " + nm, 2.6)
            return

def draw(ui):
    g = ui.g
    ui.title("GOALS %d/%d" % (count(g), NG))
    if ui.sel < ui.top:
        ui.top = ui.sel
    if ui.sel > ui.top + 10:
        ui.top = ui.sel - 10
    for k in range(11):
        j = ui.top + k
        if j >= NG:
            break
        y = 11 + k * 9
        if j == ui.sel:
            ui.fill(0, y - 1, 128, 9, 0x4A69)
        d = (g.gmask >> j) & 1
        ui.text(4, y + 1, "+" if d else "-", 0x07E0 if d else 0x8410)
        ui.text(12, y + 1, GOALS[j][0], 0xFFE0 if j == ui.sel else (0x07E0 if d else 0xFFFF))
    nm, kd, a = GOALS[ui.sel]
    if kd == 2:
        s = "KILLS %d/%d" % (min(g.kills, a), a)
    elif kd == 3:
        s = "DAYS %d/%d" % (min(g.days, a), a)
    elif kd == 1:
        s = "MINE BELOW Y%d" % int(g.SY * 0.22)
    elif kd == 4:
        s = "REACH THE RUIN"
    else:
        s = "GET " + NAMES[a].upper()
    r = REW.get(ui.sel)
    if r:
        s += " +%d %s" % (r[1], NAMES[r[0]].upper())
    ui.fill(0, 111, 128, 17, 0x2965)
    ui.text(3, 114, s[:30], 0xFFFF)
    if g.mode == 1:
        ui.text(3, 121, "SURVIVAL ONLY", 0x8410)

def key(ui, ev):
    if ev & 1:
        ui.sel = (ui.sel - 1) % NG
    if ev & 2:
        ui.sel = (ui.sel + 1) % NG
    if ev & (32 | 256):
        ui.open("pause")

try:
    import binascii as _B
except ImportError:
    import ubinascii as _B
from array import array as _arr

_AF = None
_AI = None

def _art_open():
    ds = [""]
    try:
        ds.append(__file__.rsplit("/", 1)[0] + "/")
    except Exception:
        pass
    ds.append("/Games/ThumbyCraft/")
    ds.append("/")
    for d in ds:
        try:
            return open(d + "tc_data.py", "rb")
        except OSError:
            pass
    raise OSError("tc_data.py missing: put it in /Games/ThumbyCraft")

def _q(ln):
    return ln[ln.index(b'"') + 1:ln.rindex(b'"')]

def tex():
    global _AF, _AI
    if _AF is not None:
        _AF.close()
        _AF = None
    f = _art_open()
    ix = _arr("I", [0] * 176)
    ni = 0
    pos = 0
    mode = 0
    t = None
    n = 0
    p = 0
    while True:
        ln = f.readline()
        if not ln:
            break
        if mode == 1:
            if ln[0] == 41:
                mode = 0
            else:
                d = _B.a2b_base64(_q(ln))
                t[p:p + len(d)] = d
                p += len(d)
        elif mode == 2:
            if ln[0] == 41:
                mode = 0
            else:
                ix[ni] = pos
                ni += 1
        elif ln.startswith(b"TEXN"):
            n = int(ln.split(b"=")[1])
            t = bytearray(n + 2048)
        elif ln.startswith(b"TEX"):
            mode = 1
        elif ln.startswith(b"ICO"):
            mode = 2
        pos += len(ln)
    _AF = f
    _AI = ix
    for m in range(1024):
        v = (1 << 26) // (1024 + m)
        if v > 65535:
            v = 65535
        t[n + m * 2] = v & 255
        t[n + m * 2 + 1] = v >> 8
    return t

def icon(n, o, k=0):
    if n > 215:
        n -= 64
    _AF.seek(_AI[n])
    d = _B.a2b_base64(_q(_AF.readline()))
    p = d[0] * 2 + 1
    for i in range(p, p + 128):
        v = d[i]
        j = 1 + (v >> 4) * 2
        o[k] = d[j]
        o[k + 1] = d[j + 1]
        j = 1 + (v & 15) * 2
        o[k + 2] = d[j]
        o[k + 3] = d[j + 1]
        k += 4
    return o
LOOT = []
SCR = None
ICP = None
RSV = None
_rd = 0

def rsv_free():
    # hand back the rainy-day block so a save/load/travel can find a big free chunk
    global RSV, _rd
    import gc
    _rd += 1
    RSV = None
    gc.collect()

def rsv_rescue():
    # out of RAM in the middle of play: spend the spare block so the retry has room
    global RSV
    import gc
    if RSV is None:
        return False
    RSV = None
    gc.collect()
    return True

def rsv_retake():
    global RSV
    if RSV is None and _rd <= 0:
        try:
            RSV = bytearray(6144)
        except MemoryError:
            pass

def rsv_take():
    global RSV, _rd
    _rd -= 1
    if _rd <= 0:
        _rd = 0
        if RSV is None:
            try:
                RSV = bytearray(6144)
            except MemoryError:
                pass
