# fs_cfg.py - YOUR settings. Optional: delete a line to use the built-in default.
# (Defaults are also built into fs_sys.py, so this file can never break the game.)

# ---- controls / camera ----
INVERT_PITCH = False   # True = Up pulls the nose up
START_VIEW = 0         # 0 = chase, 1 = cockpit, 2 = far chase
START_ON_RUNWAY = True # True = begin on the runway ready for take-off
CHASE_D = 14.0         # chase camera distance behind the plane (x plane size)
CHASE_H = 4.0          # chase camera height above the plane (x plane size)
FAR_D = 32.0
FAR_H = 10.0
EYE = 1.6              # cockpit eye height above the plane's belly line
CAM_LAG = 4.0          # chase camera swing speed (lower = lazier, smoother)

# ---- speed / smoothness ----
FPS = 20               # target frame rate
LINE_BUDGET = 190      # max wireframe lines per frame (terrain + objects); lower = faster
LOD_MIN = 0.55         # adaptive detail never drops below this
CACHE_R = 500          # how far around you the world is generated
RESEED = 60            # regenerate when you move this far from the cache centre
QUALITY = 0            # 0 = fast (default), 1 = normal, 2 = pretty  (terrain detail, trees, clouds)
CLOUDS = True          # translucent clouds (turn off if the frame rate drops)
EXPLOSIONS = True      # crash explosions (turn off for an instant crash screen)
DEBUG = False          # True = show lines-per-frame

# ---- Thumby Color hardware ----
RUMBLE = False         # vibration motor (OFF by default - it drains the battery)
LED = True             # front RGB LED (green landing, red warnings, gold rings)
BUTTON_POLL = True
PRESENT_MODE = "auto"  # "auto" | "tick" | "update"  (see fs_hw.py - fixes flicker)
TEXT_W = 6             # width of one character of the engine's default font
TEXT_H = 8             # height of one line of it

# ---- realism ----
GRAV = 9.0             # gravity in world units / s^2
KT = 1.6               # world units/s -> knots shown on the HUD
FT = 3.3               # world units -> feet shown on the HUD
FUEL = True            # fuel tank: land on the runway and stop to refuel
EASY_PITCH = True      # forgiving pitch: taps pull up crisply, early stall protection
ASSIST = True          # True = auto-trim (holds your climb/dive angle, helps in turns)
                       # False = raw feel: no trim, the nose wanders as speed changes
TURB = 1.0             # turbulence strength (0 = glass smooth)

# ---- day / night ----
DAY_LENGTH = 240       # seconds for a full day-night cycle

# ---- landscape ----
PLATEAU = 10.0         # height of the flat ground under the airport and towns
SEA = 0.0              # water level (lakes are anything below this)

# ---- runway / start area ----
RWY_HL = 400           # runway half length
RWY_HW = 10            # runway half width
CLEAR_X = 230          # flat, obstacle-free corridor half-width around the runway
CLEAR_Z0 = -1150       # ...from here (approach side)
CLEAR_Z1 = 560         # ...to here

# ---- rings (score gates) ----
RING_R = 16
RING_DIST = 380
RING_AGL_MIN = 45      # rings float this far above the ground at least
RING_AGL_MAX = 150     # ...and at most

# ---- world layout ----
CELL = 120             # terrain cell (mountains / radio towers)
REGION = 600           # settlement region (towns / cities)
GRID = 60              # ground grid spacing
MAP_SCALES = (8, 18, 40)    # world units per map pixel

# ---- camera optics (128x128 screen) ----
FOCAL = 62.0           # ~90 degree FOV
NEAR = 1.0

# ---- level-of-detail distances (squared) ----
DRAW_R2 = 380 * 380
MID_D2 = 220 * 220
NEAR_D2 = 100 * 100
HOUSE_D2 = 150 * 150

# ---- object kinds ----
K_MTN, K_LAT, K_SKY, K_MID, K_HOUSE = 0, 1, 2, 3, 4
CORN = ((-1, -1), (1, -1), (1, 1), (-1, 1))
