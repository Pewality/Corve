# Tiny OS - keep every file of this folder together in /Games/TinyOS/
# This tiny file only finds its folder and starts the rest. Files: core.py shell.py office.py write.py fun.py arcade.py puzzle.py
import thumby, os, gc, machine
d = thumby.display
def bail(t):  # emergency screen that needs nothing else
    t = str(t)
    d.fill(0)
    for i in range(5): d.drawText(t[i * 12:i * 12 + 12], 0, i * 8, 1)
    d.update()
    while not thumby.buttonA.pressed(): pass
    machine.reset()
K = globals()
def find():
    c = []
    try: c.append(__file__.rsplit("/", 1)[0])
    except: pass
    c += ["/Games/TinyOS", "."]
    try: c += ["/Games/" + n for n in os.listdir("/Games")]
    except: pass
    for p in c:
        try:
            if "core.py" in os.listdir(p or "/"): return p or "/"
        except: pass
try: BASE
except NameError: BASE = find()
if not BASE: bail("core.py not found - copy ALL TinyOS files together")
for f in ("core.py", "shell.py"):
    try:
        with open(BASE + "/" + f) as h: src = h.read()
        gc.collect()
        exec(src, K)
        src = None
        gc.collect()
    except Exception as e: bail("%s %s %s" % (f, type(e).__name__, e))
boot()
