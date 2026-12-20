"""Example: the organ-delivery highway sequence (5 shots, ~12 s at 24 fps).

Run inside Blender (MCP run_python: exec(open(path).read())) or:
    blender -b -P example/build_highway.py -- --save highway.blend
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
sys.path.insert(0, os.path.join(HERE, "..", "blender"))
import importlib, povkit as pk
pk = importlib.reload(pk)

FPS = 24
pk.new_scene(fps=FPS)
pk.sky(sun_elevation=34, sun_rotation=60, strength=1.0, clouds=0.6)
world = pk.highway(length=1100, lanes=2, start_y=-120, trees=50)

# hero: red naked bike, rider in a red/white suit, medical cooler strapped behind
bike = pk.motorbike("bike", color="#a10f18")
rider = pk.rider("rider", bike=bike)
cooler = pk.cooler_box("cooler", size=(0.4, 0.32, 0.34))
cooler.parent = bike; cooler.location = bpy_loc = (0, -0.66, 0.9)
dash = pk.speedo("speedo", "100", "MPH")
dash.parent = bike; dash.location = (0, 0.52, 1.12); dash.rotation_euler = (math.radians(-35), 0, 0)

lane_l, lane_r = world["lanes_fwd"]
END = 300
# 160 km/h (100 mph), weaving between the lanes
pk.drive(bike, lane_r, 0, 160, (1, END), weave=[(100, lane_l), (175, lane_r), (240, lane_l)])

# police cruiser closing in from behind
cop = pk.car("police", "#14161a", "police")
pk.drive(cop, lane_l, -45, 167, (1, END), weave=[(120, lane_r), (230, lane_l)], lean=False, bump=0.0)
pk.beacons(cop, 1, END, rate=5)

# traffic going our way is slower, so we pass it; a few oncoming cars on the left
pk.traffic(world, count=12, frames=(1, END), y_range=(40, 900), speed=(70, 95), oncoming=5, avoid=[bike, cop])

pk.look(engine="EEVEE", samples=48, motion_blur=0.5)

# ── shots (frame ranges cut back to back in the edit) ──
s1 = pk.chase_cam(bike, (1, 60), offset=(0.5, 3.4, 0.55), look=(0, 0, 0.95), lens=15, orbit=(-10, 12), lag=0.35, name="s01_front_low")
s2 = pk.chase_cam(bike, (61, 120), offset=(0.15, -1.9, 1.2), look=(0, 3.5, 0.95), lens=18, shake=0.01, name="s02_behind_label")
s3 = pk.insert_cam(dash, (121, 156), dist=0.34, angle=(0.15, -1, 0.9), lens=40, dof=2.2, name="s03_speedo")
s4 = pk.chase_cam(cop, (157, 228), offset=(-2.4, 4.2, 1.15), look=(0, 0.6, 0.95), lens=17, orbit=(-20, 15), lag=0.2, name="s04_police")
s5 = pk.chase_cam(bike, (229, 300), offset=(-1.6, -2.9, 0.55), look=(0, 3, 0.9), lens=15, orbit=(-40, 10), lag=0.3, name="s05_weave_swoop", bounds=world["cam_bounds_fwd"])

if "--save" in sys.argv:
    import bpy
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index("--save") + 1]))
print("shots:", pk.shots())
