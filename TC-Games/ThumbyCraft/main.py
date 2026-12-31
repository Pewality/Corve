# ThumbyCraft for Thumby Color (MicroPython port): main.py = UI + boot + game loop
try:
    import engine_main
    import engine
    import engine_draw
    import framebuf
except ImportError:
    engine = None
import gc
import sys
import math

_LOG = []

def _fbdata():
    o = engine_draw.back_fb_data
    if callable(o):
        o = o()
    return o

def say(m):
    print(m)
    if engine is None:
        return
    try:
        _LOG.append(str(m)[:16])
        for k in range(3):
            if k < 2:
                while not engine.tick():
                    pass
                f = framebuf.FrameBuffer(_fbdata(), 128, 128, framebuf.RGB565)
                f.fill(0)
                n = len(_LOG)
                for i in range(max(0, n - 15), n):
                    f.text(_LOG[i], 0, (i - max(0, n - 15)) * 8 + 4, 0xFFFF)
            else:
                while not engine.tick():
                    pass
    except Exception:
        pass

def fail(e):
    if engine is None:
        raise e
    t = ""
    try:
        gc.collect()
        t = "mem free %d\n" % gc.mem_free()
    except Exception:
        pass
    # give the world back so the error can be formatted even when the heap was full
    try:
        G = globals()
        for n in ("g", "ui", "PRE", "T", "W", "BUF", "hold"):
            if n in G:
                G[n] = None
        if G.get("H"):
            G["H"].SCR = None
            G["H"].ICP = None
            G["H"].RSV = None
    except Exception:
        pass
    gc.collect()
    try:
        import io
        b = io.StringIO()
        sys.print_exception(e, b)
        t = b.getvalue() + t
    except Exception:
        t = type(e).__name__ + "\n" + t
    try:
        t += "\n".join(_LOG[-6:]) + "\n"
    except Exception:
        pass
    print(t)
    try:
        with open("last_error.txt", "w") as fo:
            fo.write(t)
    except Exception:
        pass
    ls = ["ThumbyCraft ERROR"]
    for ln in t.split("\n"):
        ln = ln.strip()
        while ln:
            ls.append(ln[:16])
            ln = ln[16:]
    ls = ls[:1] + ls[1:-7][-7:] + ls[-7:]
    while True:
        for k in range(3):
            while not engine.tick():
                pass
            f = framebuf.FrameBuffer(_fbdata(), 128, 128, framebuf.RGB565)
            f.fill(0)
            for i in range(len(ls)):
                f.text(ls[i], 0, i * 8 + 4, 0xF800 if i == 0 else 0xFFFF)

SIZES = ((108, 28, 108), (96, 28, 96), (80, 32, 80), (72, 32, 72), (64, 32, 64), (56, 32, 56), (48, 32, 48), (40, 28, 40), (32, 24, 32), (24, 20, 24))

say("ThumbyCraft")
H = R = D = SIM = tc_core = tc_gen = tc_gnl = None
PRE = None
try:
    gc.collect()
    f0 = gc.mem_free()
    say("free %dK" % (f0 // 1024))
    k = len(SIZES) - 1
    for i in range(len(SIZES)):
        if f0 > (3 * SIZES[i][0] * SIZES[i][1] * SIZES[i][2]) // 2 + 175000:
            k = i
            break
    while PRE is None:
        SX, SY, SZ = SIZES[k]
        N = SX * SY * SZ
        say("world %d %d %d" % (SX, SY, SZ))
        try:
            if H is None:
                hold = bytearray(N + 6144 + 24576)
                try:
                    import tc_base as H
                except SyntaxError:
                    import tc_basep as H
                    sys.modules["tc_base"] = H
                hold = None
                gc.collect()
                R = H
                D = H
            W = bytearray(N + 6144)
            BUF = bytearray(8192)
            T = H.tex()
            H.SCR = (bytearray(SX * SZ), bytearray(SX * SZ))
            if H.ICP is None:
                H.ICP = bytearray(41 * 512)
            if H.RSV is None:
                H.RSV = bytearray(6144)
            say("buffers %dK" % (gc.mem_free() // 1024))
            if tc_core is None:
                import tc_act
                gc.collect()
                say("act %dK" % (gc.mem_free() // 1024))
                import tc_core
                gc.collect()
                say("core %dK" % (gc.mem_free() // 1024))
            if SIM is None:
                import tc_sima
                gc.collect()
                say("sima %dK" % (gc.mem_free() // 1024))
                import tc_mob
                gc.collect()
                import tc_sim as SIM
            gc.collect()
            if tc_gen is None:
                import tc_gen
                gc.collect()
                say("gen %dK" % (gc.mem_free() // 1024))
            if tc_gnl is None:
                import tc_gnl
                gc.collect()
            gc.collect()
            say("left %dK" % (gc.mem_free() // 1024))
            for vm, vn in ((H, "tc_base"), (tc_act, "tc_act"), (tc_core, "tc_core"), (tc_sima, "tc_sima"), (tc_mob, "tc_mob"), (SIM, "tc_sim")):
                if getattr(vm, "VER", 0) != 18:
                    raise OSError("OLD FILE " + vn + ".py - replace it")
            if gc.mem_free() < 78000:
                raise MemoryError
            PRE = (T, BUF, W)
        except MemoryError:
            hold = W = BUF = T = None
            if H:
                H.SCR = None
                H.RSV = None
            for nm in ("tc_act", "tc_core", "tc_sima", "tc_mob", "tc_sim", "tc_gst", "tc_gen", "tc_gnl"):
                if nm in sys.modules and (nm in ("tc_act", "tc_core") and tc_core is None or nm in ("tc_sima", "tc_mob", "tc_sim") and SIM is None or nm in ("tc_gst", "tc_gen") and tc_gen is None or nm == "tc_gnl" and tc_gnl is None):
                    del sys.modules[nm]
            gc.collect()
            say("low RAM, smaller")
            if k >= len(SIZES) - 1:
                raise
            k += 1
    say("core ok %dK" % (gc.mem_free() // 1024))
    H.init(30)
except Exception as e:
    fail(e)

FONT = b'\x00\x00\x82$\x00Z}_\x9e<\xa1B\xab*\x00$")J"\xa8\n\xd0\x05\x14\x00\xc0\x01\x02\x00\xa4\x12o{\x97,\xa7b\x8eb\xc9[\x8ey\xef9\x92r\xef{\xce{\x10\x04\x14\x04\x11\x158\x0eTD\x82b\xe3+\xed+\xaek#9nk\xa7y\xa4yk9\xed[\x97tj\x12\xad[\'I\xed_mkj+\xa4ks+\xadk\x8e8\x92to[j[\xfd[\xadZ\x92Z\xa7r&i\x89HK2\x00*\x07\x00'
BG = 0x2104
HI = 0xFFE0
DIM = 0x8410
WH = 0xFFFF
RED = 0xF800
UP = H.UP
DN = H.DOWN
LF = H.LEFT
RT = H.RIGHT
BA = H.A
BB = H.B
BL = H.LB
BR = H.RB
BM = H.MENU
SCH = ("Classic", "Classic flip", "Walk+strafe", "Walk+turn", "Console+turn", "Console+strafe")
SCS = (0, 2, 4)

def nsch(c, d):
    i = SCS.index(c) if c in SCS else 0
    return SCS[(i + d) % 3]
HELP = (
    ("DPAD: TURN + PITCH", "LB HOLD: WALK", "RB TAP: JUMP", "2X LB HOLD: BACK", "A BREAK  B PLACE", "A+B: NEXT SLOT"),
    ("DPAD: TURN + PITCH", "RB HOLD: WALK", "LB TAP: JUMP", "2X RB HOLD: BACK", "A BREAK  B PLACE", "A+B: NEXT SLOT"),
    ("DPAD: WALK+STRAFE", "LB+DPAD: LOOK", "RB TAP: JUMP", "A BREAK  B PLACE", "A+B: NEXT SLOT", "2X RB IN CREATIVE: FLY"),
    ("DPAD: WALK + TURN", "LB+UP/DN: PITCH", "RB TAP: JUMP", "A BREAK  B PLACE", "A+B: NEXT SLOT", "2X RB IN CREATIVE: FLY"),
    ("DPAD: WALK + TURN", "B+DPAD: LOOK", "A JUMP", "LB PLACE", "RB BREAK/ATTACK", "LB+RB: NEXT SLOT"),
    ("DPAD: WALK+STRAFE", "B HOLD: LOOK", "A JUMP", "LB PLACE", "RB BREAK/ATTACK", "LB+RB: NEXT SLOT"),
)
SWORDS = (19, 20, 21, 37, 38, 39)
SKIP = (0, 45, 46, 47, 50, 52, 55, 56, 58, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 77, 79, 83, 95, 96, 97, 98, 118, 119, 120, 121)
CAT = [i for i in range(1, D.NITEM) if i not in SKIP] + list(range(216, 232))
TABN = ("ALL", "BLK", "ORE", "TOOL", "RED", "MISC", "EGG")
TABS = (
    (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 24, 25, 148, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 99, 101, 102, 122, 134, 135, 136, 137, 138, 139, 140, 141, 142),
    (11, 13, 15, 26, 27, 28, 29, 30, 31, 32, 33, 40, 41, 42, 43),
    (16, 17, 18, 19, 20, 21, 22, 23, 34, 35, 36, 37, 38, 39, 100, 112, 113, 114, 115, 116) + tuple(range(216, 232)),
    (33, 44, 53, 54, 57, 59, 60, 61, 62, 63, 76, 78, 80, 82),
)
KEYS = tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + ("SP", "DEL", "CLR", "OK")
CATOF = {}
for _i in CAT:
    CATOF[_i] = 5
for _i in tuple(range(123, 134)) + (143, 144, 145):
    CATOF[_i] = 6
for _k in range(4):
    for _i in TABS[_k]:
        CATOF[_i] = _k + 1
SPL = ("100X BETTER!", "ALSO TRY MINECRAFT!", "NOW WITH PIGS!", "MADE IN PYTHON!", "SSSSSS...", "BLOCKY!", "HUNGRY?", "WATCH THE LAVA!", "NEXT TO THE NETHER!")
SAVES = ("tc_save1.dat", "tc_save2.dat", "tc_save3.dat", "tc_save4.dat")

def nslots():
    # 3 slots; the 4th only shows once 1-3 are all used (or slot 4 already exists)
    if exists(SAVES[3]) or (exists(SAVES[0]) and exists(SAVES[1]) and exists(SAVES[2])):
        return 4
    return 3
AUTO = ("OFF", "60S", "IDLE", "EVENT")
FUELS = SIM.FUEL
SMELT = SIM.SMELT

def exists(n):
    try:
        import os
        os.stat(H.path(n))
        return True
    except Exception:
        return False

class UI:
    def __init__(s, g):
        s.g = g
        s.F = None
        s.icfree()
        s.pv = H.v16(H.ICP)
        s.screen = "play"
        s.sel = 0
        s.top = 0
        s.cx = 0
        s.cy = 0
        s.carry = [0, 0]
        s.th = []
        s.spl = 0
        s.pick = 0
        s.action = None
        s.ctx = None
        s.cs = 0
        s.ri = 0
        s.ct = -1000
        s.cl = []
        s.cn = 0
        s.lasthot = 0
        s.hot_t = 0
        s.cside = 0
        s.cat = 0
        s.ctop = 0
        s.tab = 0
        s.q = ""
        s.cf = 0
        s.kb = False
        s.kx = 0
        s.clist = CAT
        s.note = ""
        s.conf = False
        s.back = "pause"

    def icbuf(s, i):
        k = s.im[i]
        if k:
            return k - 1
        n = s.inx
        if n < 40:
            s.inx = n + 1
        else:
            n = s.ipos
            s.ipos = (n + 1) % 40
            s.im[s.ik[n]] = 0
        try:
            D.icon(i, H.ICP, n * 512)
        except MemoryError:
            gc.collect()
            D.icon(i, H.ICP, n * 512)
        s.ik[n] = i
        s.im[i] = n + 1
        return n

    def icfree(s):
        s.ik = [0] * 40
        s.im = bytearray(256)
        s.inx = 0
        s.ipos = 0

    def icon(s, i, x, y, sc=1):
        if i:
            R.blit(s.F, s.pv, x | (y << 8), 16 | (16 << 8) | (sc << 16) | (s.icbuf(i) << 24))

    def fill(s, x, y, w, h, c):
        if x < 0:
            w += x
            x = 0
        if y < 0:
            h += y
            y = 0
        if w > 0 and h > 0:
            R.fill(s.F, x | (y << 8), w | (h << 8), c)

    def text(s, x, y, t, c=WH, sc=1):
        F = s.F
        for ch in t:
            o = ord(ch)
            if 96 < o < 123:
                o -= 32
            if 32 <= o < 96:
                k = (o - 32) * 2
                if o != 32 and x >= 0 and y >= 0 and x < 128:
                    R.glyph(F, x | (y << 8), FONT[k] | (FONT[k + 1] << 8), c | (sc << 16))
            x += 4 * sc

    def ctext(s, y, t, c=WH, sc=1):
        s.text(64 - len(t) * 2 * sc, y, t, c, sc)

    def box(s, x, y, w, h, c):
        if x >= 0 and y >= 0 and w > 0 and h > 0 and w < 256 and h < 256:
            R.rbox(s.F, x | (y << 8), w | (h << 8), c)
            return
        s.fill(x, y, w, 1, c)
        s.fill(x, y + h - 1, w, 1, c)
        s.fill(x, y, 1, h, c)
        s.fill(x + w - 1, y, 1, h, c)

    def slot(s, x, y, i, n, sel=False, dim=False, mk=False):
        s.fill(x, y, 16, 16, 0x4A69 if sel else (0x2965 if not dim else 0x1082))
        if i:
            s.icon(i, x, y)
            if n > 1:
                t = str(n)
                s.fill(x + 15 - len(t) * 4, y + 10, len(t) * 4 + 1, 6, 0)
                s.text(x + 16 - len(t) * 4, y + 10, t)
        s.box(x, y, 16, 16, HI if sel else 0x4A69)
        if sel:
            s.box(x + 1, y + 1, 14, 14, HI)
        if mk:
            s.box(x + 2, y + 2, 12, 12, 0x07E0)

    def title(s, t):
        s.fill(0, 0, 128, 128, BG)
        s.fill(0, 0, 128, 9, 0x4208)
        s.text(3, 2, t, HI)

    def bar(s, y, p):
        s.fill(14, y, 100, 8, 0)
        s.box(14, y, 100, 8, WH)
        s.fill(16, y + 2, int(96 * p / 100), 4, 0x07E0)

    def hand(s):
        g = s.g
        i = g.inv_id[g.hot]
        dx = 0
        dy = 0
        if g.swing > 0 and not g.bow:
            u = 1.0 - g.swing / 0.28
            k = math.sin(u * 3.1416)
            if i in SWORDS:
                dx = -int(24 * k)
                dy = int(10 * k) - int(8 * math.sin(u * 6.2832))
            elif i and i < 40 and i != 22:
                dx = -int(12 * k)
                dy = -int(18 * k) + int(10 * k * k)
            else:
                dx = -int(10 * k)
                dy = -int(6 * k)
        if g.ground and not g.fly and abs(g.vx) + abs(g.vz) > 0.6:
            dx += int(math.sin(g.bob) * 2)
            dy += int(abs(math.cos(g.bob)) * 2)
        e = H.ticks() - s.hot_t
        if e < 260:
            dy += (260 - e) // 9
        if g.eat > 0 and i:
            p = g.eat / 0.9
            dx = -int(34 * min(1.0, (1.0 - p) * 6.0)) + int(math.sin(g.eat * 38.0) * 2)
            dy = -int(30 * min(1.0, (1.0 - p) * 6.0)) + int(abs(math.sin(g.eat * 19.0)) * 5)
        if i == 22 and g.bow > 0.0:
            p = g.bow
            ic = 22 if p < 0.12 else (232 if p < 0.45 else (233 if p < 0.85 else 234))
            dx = -int(22 * p)
            dy = -int(16 * p)
            if p >= 1.0:
                dx += (H.ticks() // 45) % 3 - 1
                dy += (H.ticks() // 70) % 3 - 1
            s.icon(ic, 92 + dx, 90 + dy, 2)
            return
        if i:
            s.icon(i, 92 + dx, 90 + dy, 2)
        else:
            s.fill(106 + dx, 96 + dy, 14, 26, 0xDCB0)
            s.fill(106 + dx, 96 + dy, 14, 5, 0xB48B)

    def hud(s):
        g = s.g
        s.hand()
        if g.hot != s.lasthot:
            s.lasthot = g.hot
            s.hot_t = H.ticks()
        pop = 3 - (H.ticks() - s.hot_t) // 40
        if pop < 0:
            pop = 0
        for k in range(8):
            if k == g.hot and pop:
                s.fill(k * 16, 112 - pop, 16, pop, 0)
                s.slot(k * 16, 112 - pop, g.inv_id[k], g.inv_n[k] if g.mode == 0 else 0, True)
            else:
                s.slot(k * 16, 112, g.inv_id[k], g.inv_n[k] if g.mode == 0 else 0, k == g.hot)
        s.fill(62, 64, 5, 1, WH)
        s.fill(64, 62, 1, 5, WH)
        if g.mode == 0:
            hp = int((g.hp + 1) // 2)
            if hp > 10:
                hp = 10
            fm = (1 << hp) - 1
            R.icons(s.F, 2 | (2 << 8), 1023 ^ fm, 0x4000)
            R.icons(s.F, 2 | (2 << 8), fm, RED)
            fd = int((g.food + 1) // 2)
            if fd > 10:
                fd = 10
            fm = (1 << fd) - 1
            low = g.food <= 4 and (H.ticks() // 400) & 1
            R.icons(s.F, 66 | (2 << 8), (1023 ^ fm) | 1024, 0x3180)
            R.icons(s.F, 66 | (2 << 8), fm | 1024, 0xFFFF if low else 0xBB65)
            R.icons(s.F, 66 | (2 << 8), (1023 ^ fm) | 2048, 0x2104)
            R.icons(s.F, 66 | (2 << 8), fm | 2048, 0xD6BA)
            if g.air < 9.5:
                am = (1 << int(g.air + 0.99)) - 1
                R.icons(s.F, 66 | (10 << 8), am | 3072, 0x4E7F)
                R.icons(s.F, 66 | (10 << 8), am | 4096, WH)
        if g.mode == 0:
            ap = g.armor()
            if ap:
                for k in range(10):
                    s.fill(2 + k * 6, 10, 5, 3, 0xBDF7 if ap > k * 2 + 1 else (0x7BEF if ap == k * 2 + 1 else 0x2104))
        if g.itl:
            s.ctext(88, g.itl, 0xFFE0)
            s.icon(g.iti, 64 - len(g.itl) * 2 - 18, 82)
        if g.fly:
            s.text(2, 104, "FLY", HI)
        if g.inv_t > 0 and g.dead <= 0:
            s.text(2, 96, "SAFE", 0x7FEF)
        if g.msg_t > 0:
            s.ctext(100, g.msg, WH)
            if g.mi:
                s.icon(g.mi, 64 - len(g.msg) * 2 - 18, 96)
        if g.brk is not None and g.brk_t > 0:
            s.fill(54, 74, 20, 3, 0)
            s.fill(55, 75, int(18 * min(1.0, g.brk_t / max(0.05, g.brk_need))), 1, WH)
        if g.coords:
            h = int(g.yaw * 1.2732395 + 8.5) & 7
            s.text(2, (16 if g.armor() else 12) if g.mode == 0 else 2, "X%d Y%d Z%d %s" % (g.wpos()[0], int(g.py), g.wpos()[1], ("N", "NE", "E", "SE", "S", "SW", "W", "NW")[h]), 0xDEFB)
        if g.showfps:
            s.text(110, 104, "%d" % g.fps, WH)
        if g.flash > 0:
            s.box(0, 0, 128, 112, RED)
            s.box(1, 1, 126, 110, RED)

    def open(s, name, ctx=None):
        s.screen = name
        s.sel = 0
        s.top = 0
        s.cx = 0
        s.cy = 0
        s.cs = 0
        s.ctx = ctx
        s.pick = 0
        s.ri = 0
        if name == "craft":
            s.cbook()

    def pause_items(s):
        g = s.g
        o = lambda v: "ON" if v else "OFF"
        it = ["RESUME", "DROP ITEM", "DROP STACK", "INVENTORY", "CRAFT", "GOALS", "CONTROLS: " + SCH[g.scheme].upper(), "SAVE WORLD", "SAVE TO SLOT", "LOAD WORLD"]
        if g.mode:
            it.append("MODE: CREATIVE (A: SURVIVAL)")
            it.append("FLY SPEED: %d" % (g.flyspd + 1))
        else:
            it.append("MODE: SURVIVAL (A: CREATIVE)" if g.cc else "MODE: SURVIVAL")
            it.append("KEEP INVENTORY: " + o(g.keep))
        return it + ["INVERT Y: " + o(g.invy), "VOLUME: %d" % g.volume, "AUTO SAVE: " + AUTO[g.autosave],
                     "VIEW DIST: " + ("FAR", "MED", "NEAR")[g.vd], "RESOLUTION: " + ("NORMAL", "SHARP", "HIGH")[g.sharp], "WEATHER: " + ("AUTO", "CLEAR", "RAIN", "STORM")[g.wmode],
                     "FPS: " + o(g.showfps), "COORDS: " + o(g.coords), "SET SPAWN HERE", "SWAP COLORS: " + o(H.SWAP), "NEW WORLD", "TITLE SCREEN", "QUIT GAME"]

    def draw_pause(s):
        s.title("THUMBYCRAFT")
        it = s.pause_items()
        n = len(it)
        if s.sel < s.top:
            s.top = s.sel
        if s.sel > s.top + 11:
            s.top = s.sel - 11
        for k in range(12):
            j = s.top + k
            if j >= n:
                break
            y = 11 + k * 9
            if j == s.sel:
                s.fill(0, y - 1, 128, 9, 0x4A69)
            s.text(4, y + 1, it[j], HI if j == s.sel else WH)
        if s.note:
            s.fill(0, 120, 128, 8, 0)
            s.text(2, 121, s.note, HI)

    def key_pause(s, ev):
        g = s.g
        s.back = "pause"
        if ev:
            s.note = ""
        n = len(s.pause_items())
        if ev & (UP | DN | LF | RT | BB | BM):
            s.conf = False
        if ev & UP:
            s.sel = (s.sel - 1) % n
        if ev & DN:
            s.sel = (s.sel + 1) % n
        if ev & (BB | BM):
            s.screen = "play"
            return
        d = 1 if ev & (BA | RT) else (-1 if ev & LF else 0)
        if not d:
            return
        k = s.pause_items()[s.sel].split(":")[0]
        a = ev & BA
        if k == "RESUME" and a:
            s.screen = "play"
        elif k == "DROP ITEM" and a:
            g.drop_held(False)
            s.screen = "play"
        elif k == "DROP STACK" and a:
            g.drop_held(True)
            s.screen = "play"
        elif k == "INVENTORY" and a:
            s.open("cat" if g.mode else "inv")
        elif k == "CRAFT" and a:
            s.open("craft")
        elif k == "GOALS" and a:
            s.open("goals")
        elif k == "CONTROLS":
            if a:
                s.open("controls")
                s.cs = g.scheme
            else:
                g.scheme = nsch(g.scheme, d)
        elif k == "SAVE WORLD" and a:
            s.action = ("auto",)
        elif k == "SAVE TO SLOT" and a:
            s.open("save")
        elif k == "LOAD WORLD" and a:
            s.open("load")
        elif k == "MODE" and a and (g.mode or g.cc):
            g.mode = 1 - g.mode
            g.fly = False
            g.say("CREATIVE MODE" if g.mode else "SURVIVAL MODE", 2.0)
            s.screen = "play"
        elif k == "INVERT Y":
            g.invy = not g.invy
        elif k == "VOLUME":
            g.volume = (g.volume + d) % 11
            H.volume(g.volume / 10.0)
        elif k == "AUTO SAVE":
            g.autosave = (g.autosave + d) % 4
        elif k == "VIEW DIST":
            g.vd = (g.vd + d) % 3
            g.q = (0, 2, 4)[g.vd]
        elif k == "RESOLUTION":
            g.sharp = (g.sharp + d) % 3
        elif k == "KEEP INVENTORY":
            g.keep = not g.keep
        elif k == "WEATHER":
            g.wmode = (g.wmode + d) % 4
        elif k == "FLY SPEED":
            g.flyspd = (g.flyspd + d) % 3
        elif k == "FPS":
            g.showfps = not g.showfps
        elif k == "COORDS":
            g.coords = not g.coords
        elif k == "SET SPAWN HERE" and a:
            g.spawn = (g.px, g.py, g.pz)
            g.bed = None
            g.say("SPAWN SET", 2.0)
            s.screen = "play"
        elif k == "SWAP COLORS":
            H.SWAP = not H.SWAP
        elif k == "NEW WORLD" and a:
            s.action = ("new",)
        elif k == "TITLE SCREEN" and a:
            if g.dirty and not s.conf:
                s.conf = True
                s.note = "UNSAVED! A AGAIN: LEAVE"
            else:
                s.conf = False
                s.screen = "title"
                s.sel = 0
        elif k == "QUIT GAME" and a:
            if g.dirty and not s.conf:
                s.conf = True
                s.note = "UNSAVED! A AGAIN: QUIT"
            else:
                s.action = ("quit",)

    def draw_inv(s):
        g = s.g
        s.title("INVENTORY")
        for k in range(32):
            x = (k & 7) * 16
            y = 14 + (k >> 3) * 16 + (4 if k >= 8 else 0)
            s.slot(x, y, g.inv_id[k], g.inv_n[k], k == s.cx + s.cy * 8, False, k == g.hot)
        k = s.cx + s.cy * 8
        if s.carry[0]:
            s.text(2, 86, "HOLD " + D.NAMES[s.carry[0]].upper() + " X%d" % s.carry[1], HI)
        elif g.inv_id[k]:
            s.text(2, 86, D.NAMES[g.inv_id[k]].upper() + " X%d" % g.inv_n[k])
        s.text(2, 96, "GREEN BOX = HOTBAR SLOT %d" % (g.hot + 1), 0x07E0)
        s.text(2, 104, "A:PICK/PUT B:THROW/BACK", DIM)
        s.text(2, 112, "MENU/LB/RB: SLOT", DIM)
        if s.carry[0]:
            s.icon(s.carry[0], 100, 92)

    def key_inv(s, ev):
        g = s.g
        if ev & LF:
            s.cx = (s.cx - 1) % 8
        if ev & RT:
            s.cx = (s.cx + 1) % 8
        if ev & UP:
            s.cy = (s.cy - 1) % 4
        if ev & DN:
            s.cy = (s.cy + 1) % 4
        if ev & BL:
            g.hot = (g.hot - 1) % 8
        if ev & (BR | BM):
            g.hot = (g.hot + 1) % 8
        k = s.cx + s.cy * 8
        if ev & BA:
            c = s.carry
            if c[0] == 0:
                c[0] = g.inv_id[k]
                c[1] = g.inv_n[k]
                g.inv_id[k] = 0
                g.inv_n[k] = 0
            elif g.inv_id[k] == c[0] and g.maxstack(c[0]) > 1:
                a = min(c[1], 64 - g.inv_n[k])
                g.inv_n[k] += a
                c[1] -= a
                if c[1] == 0:
                    c[0] = 0
            else:
                i, n = g.inv_id[k], g.inv_n[k]
                g.inv_id[k] = c[0]
                g.inv_n[k] = c[1]
                c[0] = i
                c[1] = n
        if ev & BB:
            if s.carry[0]:
                g.throw(s.carry[0], s.carry[1])
                s.carry[0] = 0
                s.screen = "play"
                return
            s.screen = "pause"

    def cbuild(s):
        q = s.q.lower()
        l = []
        for i in CAT:
            if q:
                if q in D.NAMES[i].lower():
                    l.append(i)
            elif s.tab == 0 or CATOF[i] == s.tab:
                l.append(i)
        s.clist = l
        s.cat = 0
        s.ctop = 0

    def settab(s, d):
        s.tab = (s.tab + d) % 7
        s.q = ""
        s.cbuild()

    def draw_cat(s):
        g = s.g
        s.title("CREATIVE")
        s.text(96, 2, "SLOT %d" % (g.hot + 1), HI)
        x = 0
        for k in range(7):
            t = TABN[k]
            w = len(t) * 4 + 3
            on = k == s.tab and not s.q
            s.fill(x, 10, w, 9, 0x4A69 if on else 0x2104)
            s.text(x + 2, 12, t, HI if on else DIM)
            if s.cf == 1 and k == s.tab:
                s.box(x, 10, w, 9, HI)
            x += w + 1
        s.fill(0, 20, 128, 9, 0x1082)
        s.box(0, 20, 128, 9, HI if s.cf == 2 else 0x4A69)
        cur = "_" if (s.kb and (H.ticks() // 300) & 1) else ""
        s.text(3, 22, "FIND " + s.q.upper() + cur, WH if s.q or s.kb else DIM)
        if s.kb:
            for k in range(30):
                x = (k & 7) * 16
                y = 30 + (k >> 3) * 16
                on = k == s.kx
                s.fill(x, y, 16, 16, 0x4A69 if on else 0x2104)
                s.box(x, y, 16, 16, HI if on else 0x2965)
                t = KEYS[k]
                s.text(x + 8 - len(t) * 2, y + 5, t, HI if on else WH)
            s.text(2, 95, "TYPE TO FILTER", HI)
            s.text(2, 103, "A:KEY B:CLOSE MENU:SLOT", DIM)
        else:
            L = s.clist
            for r in range(4):
                for c in range(8):
                    j = (s.ctop + r) * 8 + c
                    if j < len(L):
                        s.slot(c * 16, 30 + r * 16, L[j], 0, j == s.cat and s.cf == 0)
            if s.cf == 0 and s.cat < len(L):
                s.text(2, 95, D.NAMES[L[s.cat]].upper(), HI)
            elif not L:
                s.text(2, 95, "NOTHING FOUND", RED)
            else:
                s.text(2, 95, "%d ITEMS" % len(L), DIM)
            s.text(2, 103, "A:TAKE LB/RB:TAB MENU:SLOT", DIM)
        for k in range(8):
            s.slot(k * 16, 112, g.inv_id[k], 0, False, False, k == g.hot)

    def key_cat(s, ev):
        g = s.g
        if ev & BM:
            g.hot = (g.hot + 1) & 7
        if s.kb:
            k = s.kx
            if ev & LF:
                k = (k - 1) % 30
            if ev & RT:
                k = (k + 1) % 30
            if ev & UP:
                k = k - 8 if k >= 8 else (k + 24 if k + 24 < 30 else k + 16)
            if ev & DN:
                k = k + 8 if k + 8 < 30 else k & 7
            s.kx = k
            if ev & BA:
                t = KEYS[k]
                if t == "OK":
                    s.kb = False
                    s.cf = 0
                else:
                    if t == "DEL":
                        s.q = s.q[:-1]
                    elif t == "CLR":
                        s.q = ""
                    elif len(s.q) < 14:
                        s.q += " " if t == "SP" else t.lower()
                    s.cbuild()
            if ev & BB:
                s.kb = False
                s.cf = 0
            return
        if ev & BL:
            s.settab(-1)
        if ev & BR:
            s.settab(1)
        L = s.clist
        n = len(L)
        if s.cf == 0:
            if n:
                if ev & LF:
                    s.cat = (s.cat - 1) % n
                if ev & RT:
                    s.cat = (s.cat + 1) % n
                if ev & DN:
                    s.cat = s.cat + 8 if s.cat + 8 < n else s.cat & 7
                    if s.cat >= n:
                        s.cat = n - 1
            if ev & UP:
                if s.cat >= 8:
                    s.cat -= 8
                else:
                    s.cf = 2
            r = s.cat // 8
            if r < s.ctop:
                s.ctop = r
            if r > s.ctop + 3:
                s.ctop = r - 3
            if ev & BA and n:
                i = L[s.cat]
                g.inv_id[g.hot] = i
                g.inv_n[g.hot] = 1 if i in tc_core.TOOLS else 64
        elif s.cf == 2:
            if ev & DN:
                s.cf = 0
            if ev & UP:
                s.cf = 1
            if ev & BA:
                s.kb = True
        else:
            if ev & LF:
                s.settab(-1)
            if ev & RT:
                s.settab(1)
            if ev & DN:
                s.cf = 2
        if ev & BB:
            s.screen = "pause"

    def can(s, rc):
        g = s.g
        if g.mode == 1:
            return True
        need = {}
        for i in rc[1]:
            if i:
                need[i] = need.get(i, 0) + 1
        for i in need:
            if g.count(i) < need[i]:
                return False
        return True

    def cbook(s):
        a = []
        b = []
        for k in range(len(D.RECIPES)):
            if s.can(D.RECIPES[k]):
                a.append(k)
            else:
                b.append(k)
        s.cl = a + b
        s.cn = len(a)

    def draw_craft(s):
        g = s.g
        s.title("CRAFT - %d READY" % s.cn)
        L = s.cl
        n = len(L)
        for r in range(5):
            for c in range(4):
                j = (s.top + r) * 4 + c
                if j >= n:
                    break
                rc = D.RECIPES[L[j]]
                x = c * 16
                y = 11 + r * 16
                s.slot(x, y, rc[2], 0, j == s.ri)
                if j >= s.cn:
                    for yy in (2, 6, 10, 14):
                        s.fill(x + 1, y + yy, 14, 1, 0x1082)
        rc = D.RECIPES[L[s.ri]]
        need = {}
        for i in rc[1]:
            if i:
                need[i] = need.get(i, 0) + 1
        miss = 0
        for k in range(9):
            i = rc[1][k]
            x = 68 + (k % 3) * 17
            y = 12 + (k // 3) * 17
            s.fill(x, y, 16, 16, 0x2104)
            if i:
                s.icon(i, x, y)
                ok = g.mode == 1 or g.count(i) >= need[i]
                if not ok and not miss:
                    miss = i
                s.box(x, y, 16, 16, 0x07E0 if ok else RED)
            else:
                s.box(x, y, 16, 16, 0x2965)
        e = H.ticks() - s.ct
        dy = 0
        if e < 300:
            dy = int(8 * math.sin(e * 0.0105))
        s.slot(68, 66 - dy, rc[2], rc[3])
        s.text(88, 70, "<- MAKES %d" % rc[3], DIM)
        s.text(66, 86, D.NAMES[rc[2]].upper(), HI)
        if not miss:
            s.text(66, 95, "A: CRAFT", 0x07E0)
        else:
            s.text(66, 95, "MISSING:", RED)
            s.text(66, 103, "%d %s" % (need[miss], D.NAMES[miss].upper()[:12]), WH)
        s.text(2, 94, "%d/%d" % (s.ri + 1, len(L)), DIM)
        s.text(2, 104, "HAVE %d" % g.count(rc[2]) if g.mode == 0 else "", DIM)
        s.text(2, 118, "A:CRAFT LB/RB:PAGE B:BACK", DIM)

    def key_craft(s, ev):
        g = s.g
        n = len(s.cl)
        if ev & LF:
            s.ri = (s.ri - 1) % n
        if ev & RT:
            s.ri = (s.ri + 1) % n
        if ev & UP and s.ri >= 4:
            s.ri -= 4
        if ev & DN:
            s.ri = min(n - 1, s.ri + 4)
        if ev & BL:
            s.ri = max(0, s.ri - 20)
        if ev & BR:
            s.ri = min(n - 1, s.ri + 20)
        r = s.ri // 4
        if r < s.top:
            s.top = r
        if r > s.top + 4:
            s.top = r - 4
        if ev & BA:
            ri = s.cl[s.ri]
            rc = D.RECIPES[ri]
            if s.can(rc):
                for i in rc[1]:
                    if i:
                        g.take(i)
                if g.add_item(rc[2], rc[3]):
                    g.say("INVENTORY FULL")
                s.ct = H.ticks()
                s.cbook()
                s.ri = s.cl.index(ri)
            else:
                g.say("MISSING ITEMS")
        if ev & (BB | BM):
            s.screen = "pause"

    def draw_ctl(s):
        s.title("CONTROLS")
        s.ctext(16, "< " + SCH[s.cs].upper() + " >", HI)
        for k, t in enumerate(HELP[s.cs]):
            s.text(8, 32 + k * 10, t)
        s.text(8, 92, "HOLD MENU: DROP", HI)
        s.text(2, 104, "L/R: CHOOSE", DIM)
        s.text(2, 112, "A: PICK  B: BACK", DIM)

    def key_ctl(s, ev):
        if ev & LF:
            s.cs = nsch(s.cs, -1)
        if ev & RT:
            s.cs = nsch(s.cs, 1)
        if ev & BA:
            s.g.scheme = s.cs
            s.screen = "pause"
        if ev & (BB | BM):
            s.screen = "pause"

    def draw_save(s, load):
        s.title("LOAD WORLD" if load else "SAVE TO SLOT")
        n = nslots()
        for k in range(n):
            y = 16 + k * 14
            if k == s.sel:
                s.fill(0, y - 2, 128, 12, 0x4A69)
            s.text(6, y, "SLOT %d" % (k + 1), HI if k == s.sel else WH)
            u = exists(SAVES[k])
            s.text(60, y, ("USED" if u else "EMPTY") + (" *" if SAVES[k] == cur_save() else ""), 0xFFE0 if u else DIM)
        s.text(2, 86, "A: " + ("LOAD" if load else "SAVE") + "  B: BACK", DIM)
        if s.note:
            s.text(2, 100, s.note, HI)

    def key_save(s, ev, load):
        if ev:
            s.note = ""
        n = nslots()
        if s.sel >= n:
            s.sel = 0
        if ev & UP:
            s.sel = (s.sel - 1) % n
        if ev & DN:
            s.sel = (s.sel + 1) % n
        if ev & BA:
            if load and not exists(SAVES[s.sel]):
                s.note = "EMPTY SLOT"
            elif not load and s.sel == 3 and not exists(SAVES[3]):
                s.screen = "ask4"
                s.sel = 0
            else:
                s.action = ("load" if load else "save", SAVES[s.sel])
        if ev & (BB | BM):
            s.screen = s.back

    def draw_ask4(s):
        s.title("SAVE WORLD")
        s.ctext(30, "ALL 3 SLOTS ARE FULL", WH)
        s.ctext(46, "USE A 4TH SLOT?", HI, 1)
        for k, t in enumerate(("YES: USE SLOT 4", "NO: CANCEL")):
            y = 64 + k * 14
            on = k == s.sel
            s.fill(14, y, 100, 11, 0x7BCF if on else 0x4A69)
            s.box(14, y, 100, 11, WH if on else 0x2104)
            s.ctext(y + 3, t, 0xFFE0 if on else WH)
        s.text(2, 112, "SLOT 4 IS THE LAST ONE.", DIM)
        s.text(2, 120, "NEXT SAVES REPLACE IT", DIM)

    def key_ask4(s, ev):
        if ev & (UP | DN):
            s.sel ^= 1
        if ev & BA:
            if s.sel == 0:
                s.screen = "pause"
                s.action = ("save", SAVES[3])
            else:
                s.screen = "pause"
        if ev & (BB | BM):
            s.screen = "pause"

    def draw_chest(s):
        g = s.g
        ch = g.chests[s.ctx]
        s.title("DISPENSER" if g.W[s.ctx] in (76, 77) else "CHEST")
        for k in range(24):
            s.slot((k & 7) * 16, 10 + (k >> 3) * 16, ch[0][k], ch[1][k], s.cs == k)
        for k in range(32):
            s.slot((k & 7) * 16, 62 + (k >> 3) * 16, g.inv_id[k], g.inv_n[k], s.cs == 24 + k)

    def key_chest(s, ev):
        g = s.g
        ch = g.chests[s.ctx]
        if ev & LF:
            s.cs = (s.cs - 1) % 56
        if ev & RT:
            s.cs = (s.cs + 1) % 56
        if ev & UP:
            s.cs = (s.cs - 8) % 56
        if ev & DN:
            s.cs = (s.cs + 8) % 56
        if ev & BA:
            if s.cs < 24:
                i, c = ch[0][s.cs], ch[1][s.cs]
                if i:
                    left = g.add_item(i, c)
                    ch[1][s.cs] = left
                    if left == 0:
                        ch[0][s.cs] = 0
            else:
                k = s.cs - 24
                i, c = g.inv_id[k], g.inv_n[k]
                if i:
                    for j in range(24):
                        if c and ch[0][j] == i and ch[1][j] + c <= 64 and g.maxstack(i) > 1:
                            ch[1][j] += c
                            c = 0
                    for j in range(24):
                        if c and ch[0][j] == 0:
                            ch[0][j] = i
                            ch[1][j] = c
                            c = 0
                    if c == 0:
                        g.inv_id[k] = 0
                        g.inv_n[k] = 0
        if ev & (BB | BM):
            s.screen = "play"

    def draw_furn(s):
        g = s.g
        f = g.furn[s.ctx]
        s.title("FURNACE")
        s.text(4, 11, "IN", DIM)
        s.slot(4, 18, f[0], f[1], s.cs == 0)
        s.text(4, 36, "FUEL", DIM)
        s.slot(4, 43, f[2], f[3], s.cs == 1)
        s.fill(32, 28, 40, 6, 0)
        s.fill(33, 29, int(38 * min(1.0, f[7] / 3.0)), 4, HI)
        if f[6] > 0:
            s.fill(46, 44, 8, 8, 0xFC40)
            s.fill(48, 42, 4, 4, HI)
        s.text(84, 11, "OUT", DIM)
        s.slot(84, 18, f[4], f[5], s.cs == 2)
        for k in range(32):
            s.slot((k & 7) * 16, 62 + (k >> 3) * 16, g.inv_id[k], g.inv_n[k], s.cs == 3 + k)

    def key_furn(s, ev):
        g = s.g
        f = g.furn[s.ctx]
        c = s.cs
        if ev & LF:
            s.cs = (c - 1) % 3 if c < 3 else 3 + (c - 3 - 1) % 32
        if ev & RT:
            s.cs = (c + 1) % 3 if c < 3 else 3 + (c - 3 + 1) % 32
        if ev & UP:
            s.cs = 1 if c < 11 and c >= 3 else (c if c < 3 else c - 8)
        if ev & DN:
            s.cs = 3 if c < 3 else (3 + (c - 3 + 8) % 32)
        if ev & BA:
            c = s.cs
            if c < 3:
                o = c * 2
                i, n = f[o], f[o + 1]
                if i:
                    left = g.add_item(i, n)
                    f[o + 1] = left
                    if left == 0:
                        f[o] = 0
            else:
                k = c - 3
                i, n = g.inv_id[k], g.inv_n[k]
                if i:
                    o = -1
                    if i in SMELT and f[0] in (0, i):
                        o = 0
                    elif i in FUELS and f[2] in (0, i):
                        o = 2
                    if o >= 0 and f[o + 1] + n <= 64:
                        f[o] = i
                        f[o + 1] += n
                        g.inv_id[k] = 0
                        g.inv_n[k] = 0
        if ev & (BB | BM):
            s.screen = "play"

    def draw_pano(s, t):
        if not s.th:
            for k in range(256):
                a = k * 0.0245437
                s.th.append((int(7 * math.sin(a) + 4 * math.sin(a * 3 + 1)), int(5 * math.sin(a * 2 + 2) + 3 * math.sin(a * 5))))
        for k in range(5):
            s.fill(0, k * 14, 128, 14, (0x5CBF, 0x6D1F, 0x7DDF, 0x8E3F, 0x9EBF)[k])
        sx = 150 - int(t * 4) % 190
        s.fill(sx, 14, 10, 10, 0xFFE0)
        s.fill(sx + 2, 16, 6, 6, 0xFFF4)
        for k in range(4):
            cx = (k * 58 - int(t * 7)) % 220 - 40
            cy = 6 + (k * 19) % 28
            s.fill(cx, cy, 26, 6, 0xFFFF)
            s.fill(cx + 5, cy - 3, 14, 4, 0xFFFF)
            s.fill(cx + 3, cy + 6, 22, 2, 0xDEFB)
        o1 = int(t * 6)
        o2 = int(t * 12)
        for x in range(0, 128, 2):
            h = 56 + s.th[(x // 2 + o1 // 2) & 255][0]
            s.fill(x, h, 2, 80 - h, 0x5B6F)
        for x in range(0, 128, 2):
            h = 64 + s.th[(x // 2 + o2 // 2 + 90) & 255][1]
            s.fill(x, h, 2, 80 - h, 0x3C84)
            s.fill(x, h, 2, 2, 0x4DA5)
        for k in range(5):
            tx = (k * 47 - int(t * 22)) % 235 - 30
            s.fill(tx + 3, 62, 3, 12, 0x6A65)
            s.fill(tx - 2, 52, 13, 6, 0x2BC5)
            s.fill(tx, 47, 9, 6, 0x35E7)
            s.fill(tx + 2, 58, 9, 5, 0x2584)
        s.fill(0, 74, 128, 4, 0x4E26)
        s.fill(0, 78, 128, 50, 0x4A27)
        for k in range(14):
            s.fill((k * 37 - int(t * 22)) % 128, 80 + (k * 11) % 44, 3, 2, 0x3984)

    def btn(s, y, t, on, x=14, w=100, c0=0x6B4D, c1=0x7BCF):
        s.fill(x, y, w, 11, c1 if on else c0)
        s.fill(x, y, w, 1, 0xBDF7)
        s.fill(x, y, 1, 11, 0xBDF7)
        s.fill(x, y + 10, w, 1, 0x2104)
        s.fill(x + w - 1, y, 1, 11, 0x2104)
        if on:
            s.box(x - 1, y - 1, w + 2, 13, WH)
        cx = x + (w >> 1)
        s.text(cx + 1 - len(t) * 2, y + 3, t, 0x2104)
        s.text(cx - len(t) * 2, y + 2, t, 0xFFE0 if on else WH)

    def draw_title(s, hasauto):
        g = s.g
        t = H.ticks() / 1000.0
        s.draw_pano(t)
        for (txt, sc, y) in (("THUMBY", 2, 5), ("CRAFT", 3, 19)):
            x = 64 - len(txt) * 2 * sc
            for k in (3, 2, 1):
                s.text(x + k, y + k, txt, 0x2104, sc)
            s.text(x - 1, y, txt, 0x0000, sc)
            s.text(x, y - 1, txt, 0x0000, sc)
            s.text(x, y, txt, 0xBDF7, sc)
            s.text(x + 1, y, txt, 0xBDF7, sc)
        bb = int(2.5 * math.sin(t * 2.2))
        s.icon(3, 4, 12 + bb)
        s.icon(2, 108, 12 - bb)
        sp = SPL[s.spl]
        by = int(1.5 * math.sin(t * 5))
        s.text(65 - len(sp) * 2, 46 + by, sp, 0x4200)
        s.text(64 - len(sp) * 2, 45 + by, sp, 0xFFE0)
        it = ["NEW WORLD", "LOAD WORLD", "CONTROLS: " + SCH[g.scheme].upper()]
        for k, tx in enumerate(it):
            s.btn(60 + k * 14, tx, k == s.sel)
        # 5th button shares the last row with SWAP COLORS so the menu looks like 4 rows
        s.btn(102, "SWAP: " + ("ON" if H.SWAP else "OFF"), s.sel == 3, 14, 49)
        s.btn(102, "QUIT", s.sel == 4, 65, 49)
        s.text(2, 119, "THUMBYCRAFT V5", 0x9CD3)
        s.text(100, 119, "UP/DN A", 0x9CD3)

    def draw_mode(s):
        s.title("NEW WORLD - MODE")
        it = (("SURVIVAL", "NO CREATIVE IN THIS WORLD"), ("CREATIVE", "SWITCH TO SURVIVAL AND BACK"))
        for k in range(2):
            y = 20 + k * 42
            on = k == s.sel
            s.fill(8, y, 112, 36, 0x4A69 if on else 0x2965)
            s.box(8, y, 112, 36, HI if on else 0x4A69)
            s.ctext(y + 6, it[k][0], HI if on else WH, 2)
            s.ctext(y + 24, it[k][1], WH if on else DIM)
        s.ctext(108, "A: START   B: BACK", DIM)

    def key_mode(s, ev):
        if ev & (UP | DN):
            s.sel ^= 1
        if ev & BA:
            s.action = ("newm", s.sel)
        if ev & (BB | BM):
            s.screen = s.back

    def draw_dead(s):
        g = s.g
        s.ctext(30, "YOU DIED!", WH, 2)
        if g.why:
            s.ctext(50, "KILLED BY " + g.why if g.why not in ("FELL", "LAVA", "DROWNED", "CACTUS", "STARVED") else g.why, 0xFDB4)
        s.ctext(60, "SCORE %d" % (g.kills * 10 + g.days * 5), 0xFFE0)
        if g.wait > 0.9:
            for k, t in enumerate(("RESPAWN", "TITLE SCREEN")):
                y = 72 + k * 14
                on = k == g.dsel
                s.fill(24, y, 80, 11, 0x7BCF if on else 0x4A69)
                s.box(24, y, 80, 11, WH if on else 0x2104)
                s.ctext(y + 3, t, 0xFFE0 if on else WH)
            if g.items:
                s.ctext(96, "YOUR ITEMS ARE ON THE GROUND", DIM)
        else:
            s.ctext(76, "...", DIM)

    def popup(s, t, p=None):
        s.fill(10, 50, 108, 28, 0)
        s.box(10, 50, 108, 28, WH)
        s.ctext(54, t, WH)
        if p is not None:
            s.bar(66, p)

gc.collect()
say("ui code ok %dK" % (gc.mem_free() // 1024))

try:
    SX, SY, SZ = SIZES[k]
    gm = tc_core.Game(SX, SY, SZ, PRE)
    PRE = None
    say("game ok %dK" % (gc.mem_free() // 1024))
    gm.T16 = H.v16(gm.T)
    gm.B16 = H.v16(gm.BUF)
    ui = UI(gm)
    gm.apply_cover()
except Exception as e:
    fail(e)
try:
    g = gm
    gc.collect()
    say("ready %dK" % (gc.mem_free() // 1024))
except Exception as e:
    fail(e)

prev = 0
last = H.ticks()
hold = {}
fps_n = 0
fps_t = 0.0
auto_t = 0.0
idle_t = 0.0
menu_t = 0.0
menu_d = 0.0
g.dirty = False
g.atk_cd = 0.0
g.lastjump = -1000
g.br_t = -1000
JM = (H.RB, H.LB, H.RB, H.RB, H.A, H.A)

def present(fb):
    if H.SWAP and fb is not None:
        R.swap16(fb, 32768)
    H.show()

def flip(draw):
    while not H.tick():
        pass
    fb = H.fb()
    ui.F = H.v16(fb)
    draw()
    present(fb)

def run_gen(nether, W, sx, sy, sz, seed, pg):
    g.icc.clear()
    g.ic8.clear()
    g.lt = []
    g.parts = []
    g.arrows = []
    gc.collect()
    if nether:
        return tc_gnl.gen_nether(W, sx, sy, sz, seed, pg)
    return tc_gen.gen(W, sx, sy, sz, seed, pg)
    gc.collect()


def clear_dims():
    import os
    for n in ("tc_dim0.dat", "tc_dim1.dat"):
        try:
            os.remove(H.path(n))
        except OSError:
            pass

def new_world(mode=0):
    H.rsv_free()
    try:
        new_world2(mode)
    finally:
        H.rsv_take()

def new_world2(mode=0):
    seed = H.ticks() & 0xFFFF
    clear_dims()

    def pg(p):
        flip(lambda: (ui.fill(0, 0, 128, 128, BG), ui.popup("GENERATING", p)))
    flip(lambda: ui.popup("GENERATING", 0))
    g.reset_state()
    g.slot = None
    g.mode = mode
    g.cc = mode == 1
    g.seed = seed
    sp, pt = run_gen(0, g.W, SX, SY, SZ, seed, pg)
    g.fill_loot()
    gc.collect()
    g.spawn = (sp[0] + 0.5, float(sp[1]), sp[2] + 0.5)
    g.portal = pt
    g.respawn()
    g.tod = 0.05
    if g.mode == 1:
        for k, i in enumerate((1, 9, 12, 24, 25, 22, 23, 57)):
            g.inv_id[k] = i
            g.inv_n[k] = 64
    g.rescan()
    g.glast = g.tod
    ui.screen = "play"
    g.dirty = False

def cur_save():
    return SAVES[g.slot] if g.slot is not None else None

def pick_slot():
    # the world's own slot, else the first empty one of 1-3, else slot 4 (None = ask first)
    if g.slot is not None:
        return SAVES[g.slot]
    for k in range(3):
        if not exists(SAVES[k]):
            return SAVES[k]
    if not exists(SAVES[3]):
        return None
    return SAVES[3]

def do_save(name):
    if g.dim:
        ui.note = "LEAVE THE NETHER TO SAVE"
        return
    flip(lambda: ui.popup("SAVING", 0))
    gc.collect()
    try:
        g.save(name)
        if name in SAVES[:4]:
            g.slot = SAVES.index(name)
            ui.note = "SAVED SLOT %d" % (g.slot + 1)
        else:
            ui.note = "AUTO SAVED"
        g.dirty = False
    except MemoryError:
        gc.collect()
        ui.note = "SAVE FAILED: NO MEMORY"
    except OSError as e:
        ui.note = "SAVE FAILED: NO SPACE"
    except Exception as e:
        print("save", e)
        ui.note = "SAVE FAILED: " + str(e)[:10].upper()
    if ui.screen == "play":
        g.say(ui.note, 2.0)

def autosave():
    # no separate auto file: keep the world's own slot up to date (or the first empty slot of 1-3)
    n = cur_save()
    if n is None:
        for k in range(3):
            if not exists(SAVES[k]):
                n = SAVES[k]
                break
    if n:
        do_save(n)

quitting = False

def do_quit():
    global quitting
    if g.dirty and g.autosave and not g.dim:
        autosave()
    flip(lambda: (ui.fill(0, 0, 128, 128, 0), ui.popup("BYE!", None)))
    quitting = True
    H.quit()

def do_load(name):
    flip(lambda: ui.popup("LOADING", 0))
    try:
        r = g.load(name)
        if r is True:
            clear_dims()
            g.slot = SAVES.index(name) if name in SAVES[:4] else None
            g.dirty = False
            ui.screen = "play"
            g.rescan()
            return
        ui.note = "WRONG SIZE" if r == "size" else "BAD FILE"
    except Exception as e:
        ui.note = "LOAD FAILED"
    ui.screen = "load"

def go_dim(resp=False, again=False):
    H.rsv_free()
    try:
        return go_dim2(resp, again)
    finally:
        H.rsv_take()

def go_dim2(resp=False, again=False):
    d = 1 - g.dim
    flip(lambda: ui.popup("TRAVELLING", 0))
    if g.dim == 0:
        g.pos0 = (g.px, g.py, g.pz)
    g.mobs = []
    g.parts = []
    g.arrows = []
    g.rsset = set()
    g.lights = set()
    g.fq = set()
    g.fall = set()
    g.fcur = []
    gc.collect()
    try:
        g.save("tc_dim%d.dat" % g.dim)
        gc.collect()
        there = "tc_dim%d.dat" % d
        ok = exists(there) and g.load(there, None, True) is True
        g.dim = d
        if not ok:
            g.items = []
            g.chests = {}
            g.furn = {}
            g.meta = {}
            g.timers = {}
            def pg(p):
                flip(lambda: (ui.fill(0, 0, 128, 128, BG), ui.popup("BUILDING", p)))
            if d == 1:
                sp, pt = run_gen(1, g.W, SX, SY, SZ, g.seed, pg)
                g.portal = pt
                g.fill_loot()
            else:
                sp, pt = run_gen(0, g.W, SX, SY, SZ, g.seed, pg)
                g.spawn = (sp[0] + 0.5, float(sp[1]), sp[2] + 0.5)
                g.portal = pt
                g.fill_loot()
            g.rescan()
        gc.collect()
    except Exception as e:
        print("travel", e)
        g.dim = 1 - d
        g.say("TRAVEL ERR " + str(e)[:14], 4.0)
        g.pin = 0.0
        g.pgate = True
        try:
            g.load("tc_dim%d.dat" % g.dim, None, True)
        except Exception:
            pass
        if isinstance(e, MemoryError) and not again:
            g.items = []
            gc.collect()
            return go_dim(resp, True)
        return
    if d == 1:
        g.arrive(g.portal[0] - 1, g.portal[1], g.portal[2] + 1)
        g.say("THE NETHER", 2.5)
        g.mobs = []
        g.t_mob = 9.0
    elif resp or not g.pos0:
        g.respawn()
    else:
        g.arrive(g.pos0[0], g.pos0[1], g.pos0[2])
        g.say("OVERWORLD", 2.0)

def render(F, fb):
    g.frame += 1
    if (g.frame & 15) == 1:
        g.pick_lights()
    g.setup_render(0)
    R.render(g.S, g.W, g.T16, g.B16)
    R.expand(F, g.B16)
    if g.rf & 2:
        R.refine2(g.S, g.W, g.T16, F)
    if g.rf & 1:
        R.refine(g.S2, g.W, g.T16, F)
    SIM.draw_sprites(g, F)
    g.tg = g.target(5.0) if g.dead <= 0 else None
    if g.dead > 0:
        g.lq = None
    SIM.draw_target(g, F)
    SIM.draw_weather(g, F)

def play(held, edges, dt, now):
    global auto_t, idle_t, menu_t, menu_d
    sc = g.scheme
    if edges & H.MENU and g.dead <= 0:
        menu_t = now
        menu_d = 0.0
    if menu_t:
        if held & H.MENU:
            # hold MENU: drops the held item, keeps dropping while held
            if now - menu_t > 300 and now - menu_d > 160 and g.dead <= 0:
                menu_d = now
                g.drop_held(now - menu_t > 1200)
        else:
            quick = menu_d == 0.0 and g.dead <= 0
            menu_t = 0.0
            if quick:
                ui.open("pause")
                if g.autosave == 3 and g.dirty:
                    autosave()
                return
    g.time_of_day(dt)
    if g.msg_t > 0:
        g.msg_t -= dt
    if g.flash > 0:
        g.flash -= dt
    if g.shake > 0:
        g.shake -= dt
    g.atk_cd -= dt
    if g.swing > 0:
        g.swing -= dt
    if g.dead > 0:
        if g.dead > 0.05:
            g.dead -= dt
        g.wait += dt
        if g.wait > 0.9:
            if edges & (H.UP | H.DOWN):
                g.dsel ^= 1
            if edges & H.A:
                if g.dsel:
                    g.dead = 0.0
                    g.dsel = 0
                    ui.screen = "title"
                    ui.sel = 0
                    return
                if g.dim:
                    go_dim(True)
                else:
                    g.respawn()
                g.say("RESPAWNED", 1.5)
        SIM.parts_step(g, dt)
        return
    if g.go:
        g.go = False
        go_dim()
        return
    mv, st, jump = g.controls(dt, held, now)
    if edges & JM[sc]:
        if now - g.lastjump < 350 and g.mode == 1:
            g.fly = not g.fly
            g.say("FLYING" if g.fly else "FLY OFF")
            g.lastjump = -1000
        else:
            g.lastjump = now
    g.physics(dt, mv, st, jump)
    if g.cam is None:
        return
    pl = H.B if sc < 4 else H.LB
    br = H.A if sc < 4 else H.RB
    if edges & pl:
        g.pl_t = now
    if edges & br:
        g.br_t = now
    if (held & pl) and (held & br) and not g.chord and abs(g.pl_t - g.br_t) < 150:
        g.chord = True
        g.hot = (g.hot + 1) & 7
        g.pl_t = -1
        i = g.inv_id[g.hot]
        g.say(D.NAMES[i] if i else "EMPTY")
    if not (held & (pl | br)):
        g.chord = False
    if edges & pl:
        g.pl_d = now
        g.pl_r = now
    bw = g.held() == 22 and g.eat <= 0
    if bw:
        g.pl_t = -1
        if (held & pl) and not g.chord:
            if g.bow == 0.0 and g.mode == 0 and g.count(23) == 0:
                g.say("NO ARROWS")
                g.bow = -1.0
            elif g.bow >= 0.0:
                g.bow = min(1.0, g.bow + dt / 0.9)
        else:
            if g.bow > 0.0 and not g.chord:
                g.shoot(g.bow)
            g.bow = 0.0
    else:
        g.bow = 0.0
    if g.eat > 0:
        g.eat -= dt
        if len(g.parts) < 20 and (g.frame & 3) == 0:
            ex, ey, ez, fx, fy, fz = g.cam[0:6]
            g.parts.append([ex + fx * 0.7, ey - 0.25, ez + fz * 0.7, (g.rnd() - 0.5) * 1.5, 0.5 + g.rnd(), (g.rnd() - 0.5) * 1.5, 0.35, SIM.icol(g, g.eat_i)])
    if not bw and (held & pl) and not g.chord and g.pl_t < 0 and now - g.pl_d >= 450 and now - g.pl_r >= 250:
        g.pl_r = now
        g.place(True)
        g.swing = 0.28
        g.dirty = True
    if g.pl_t >= 0 and not g.chord and now - g.pl_t >= 100:
        g.pl_t = -1
        r = g.place()
        g.swing = 0.28
        g.dirty = True
        if r:
            if r[0] == "chest":
                ui.open("chest", r[1])
            else:
                ui.open("furn", r[1])
    if (held & br) and not g.chord and now - g.br_t >= 100:
        dmg = D.DMGT[g.held()]
        if g.atk_cd <= 0 and g.mobs and SIM.attack(g, dmg):
            g.atk_cd = 0.45
            g.brk = None
            g.swing = 0.28
        else:
            tg = g.tg
            if tg and g.get(tg[0], tg[1], tg[2]) != tg[6]:
                tg = None
            if tg and tc_core.THN[tg[6]] and g.held() in SWORDS:
                tg = None
            if tg:
                if g.swing <= 0:
                    g.swing = 0.28
                key = (tg[0], tg[1], tg[2])
                if key == g.brk:
                    g.brk_t += dt
                else:
                    g.brk = key
                    g.brk_t = 0.0
                    g.brk_need = g.break_time(tg[6], g.held())
                if g.brk_t >= g.brk_need:
                    g.break_block(tg[0], tg[1], tg[2], g.held())
                    g.tg = None
                    g.brk = None
                    g.brk_t = 0.0
                    g.dirty = True
            else:
                g.brk = None
    else:
        g.brk = None
        g.brk_t = 0.0
    SIM.step(g, dt)
    H.check(g, dt)
    if held:
        idle_t = 0.0
    else:
        idle_t += dt
    auto_t += dt
    if g.dirty and g.dim == 0 and ((g.autosave == 1 and auto_t > 60) or (g.autosave == 2 and idle_t > 6)):
        auto_t = 0.0
        idle_t = 0.0
        autosave()

def repeat(held, now):
    r = 0
    for bit in (H.UP, H.DOWN, H.LEFT, H.RIGHT):
        if held & bit:
            t = hold.get(bit)
            if t is None:
                hold[bit] = now
            elif now - t > 350:
                hold[bit] = now - 230
                r |= bit
        else:
            hold.pop(bit, None)
    return r

def title_keys(ev):
    col = 1 if ui.sel == 4 else 0
    row = 3 if ui.sel >= 3 else ui.sel
    if ev & (H.UP | H.DOWN):
        row = (row + (1 if ev & H.DOWN else -1)) % 4
        ui.sel = row if row < 3 else 3 + col
    k = ui.sel
    if k >= 3 and ev & (H.LEFT | H.RIGHT):
        ui.sel = 3 if ev & H.LEFT else 4
        return
    d = 1 if ev & (H.A | H.RIGHT) else (-1 if ev & H.LEFT else 0)
    if not d:
        return
    if k == 0 and ev & H.A:
        ui.open("mode")
        ui.back = "title"
    elif k == 1 and ev & H.A:
        ui.back = "title"
        ui.open("load")
    elif k == 2:
        g.scheme = nsch(g.scheme, d)
    elif k == 3 and ev & H.A:
        H.SWAP = not H.SWAP
    elif k == 4 and ev & H.A:
        do_quit()

HOOK = None

started = False

def run():
    n = 0
    while True:
        try:
            main()
            return
        except MemoryError:
            # heap too fragmented: spend the spare block and carry on where we were
            if n > 8 or not H.rsv_rescue():
                raise
            n += 1

def main():
    global prev, last, fps_n, fps_t, started
    if not started:
        started = True
        ui.screen = "title"
        ui.spl = H.ticks() % len(SPL)
    while True:
        if not H.tick():
            continue
        if quitting or (HOOK and HOOK()):
            return
        now = H.ticks()
        dt = (now - last) / 1000.0
        last = now
        if dt > 0.1:
            dt = 0.1
        held = H.buttons()
        edges = held & ~prev
        prev = held
        ev = edges | repeat(held, now)
        fb = H.fb()
        F = H.v16(fb)
        ui.F = F
        scr = ui.screen
        if scr == "title":
            title_keys(ev)
            if ui.screen == "title":
                ui.draw_title(False)
        elif scr == "play":
            play(held, edges, dt, now)
            if ui.screen == "play":
                render(F, fb)
                if g.dead > 0:
                    R.tint(F, 16384)
                ui.hud()
                if g.dead > 0:
                    ui.draw_dead()
                fps_n += 1
                fps_t += dt
                if fps_t >= 1.0:
                    if H.RSV is None:
                        H.rsv_retake()
                    g.fps = fps_n
                    g.since += 1
                    if g.fps < 22 and g.q < 8:
                        g.q += 1
                        g.good = 0
                        if g.since < 20:
                            g.hold = min(64, g.hold * 2)
                    elif g.fps >= 29:
                        g.good += 1
                        if g.good >= g.hold and g.q > (0, 2, 4)[g.vd]:
                            g.q -= 1
                            g.good = 0
                            g.since = 0
                    else:
                        g.good = 0
                    fps_n = 0
                    fps_t = 0.0
            else:
                continue
        else:
            if scr == "pause":
                ui.key_pause(ev)
            elif scr == "inv":
                ui.key_inv(ev)
            elif scr == "cat":
                ui.key_cat(ev)
            elif scr == "craft":
                ui.key_craft(ev)
            elif scr == "controls":
                ui.key_ctl(ev)
            elif scr == "ask4":
                ui.key_ask4(ev)
            elif scr == "save":
                ui.key_save(ev, False)
            elif scr == "load":
                ui.key_save(ev, True)
            elif scr == "chest":
                ui.key_chest(ev)
            elif scr == "furn":
                ui.key_furn(ev)
            elif scr == "goals":
                H.key(ui, ev)
            elif scr == "mode":
                ui.key_mode(ev)
            g.time_of_day(dt * 0.0)
            if g.msg_t > 0:
                g.msg_t -= dt
            a = ui.action
            if a:
                ui.action = None
                if a[0] == "new":
                    ui.open("mode")
                    ui.back = "pause"
                elif a[0] == "newm":
                    new_world(a[1])
                elif a[0] == "save":
                    do_save(a[1])
                elif a[0] == "auto":
                    n = pick_slot()
                    if n is None:
                        ui.screen = "ask4"
                        ui.sel = 0
                    else:
                        do_save(n)
                elif a[0] == "quit":
                    do_quit()
                    return
                elif a[0] == "load":
                    do_load(a[1])
                continue
            scr = ui.screen
            if scr == "pause":
                ui.draw_pause()
            elif scr == "inv":
                ui.draw_inv()
            elif scr == "cat":
                ui.draw_cat()
            elif scr == "craft":
                ui.draw_craft()
            elif scr == "controls":
                ui.draw_ctl()
            elif scr == "ask4":
                ui.draw_ask4()
            elif scr == "save":
                ui.draw_save(False)
            elif scr == "load":
                ui.draw_save(True)
            elif scr == "chest":
                ui.draw_chest()
            elif scr == "furn":
                ui.draw_furn()
            elif scr == "goals":
                H.draw(ui)
            elif scr == "mode":
                ui.draw_mode()
            elif scr == "play":
                continue
        present(fb)

if __name__ != "tcsim":
    try:
        run()
    except KeyboardInterrupt:
        print("stopped by you")
    except Exception as e:
        fail(e)
