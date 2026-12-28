"""29 to 37 and the desk on Modal cards. modal run cloud2.py --plan race|desk|<tool:shot:frames,...> --w 1280 --samples 128 --out raw2"""
import modal, pathlib, time
HERE = pathlib.Path(__file__).parent; DESK = HERE.parent / "desk3d"
V, SHA = "5.2.6", "cb46b4a3f2cb033e4a1813d024ca5b184bd8738194e5aca8e6d313cd8a4cde4e"; NAME = f"blender-{V}-linux-x64"
app = modal.App("eclipse-race-ad-2")
def keep_desk(p):
    s = p.as_posix(); return s in ("mesa.py", "cams.py", "go.py") or s.startswith(("tex/", "pl/", "ph2/", "ph/Camera_01/", "ph/potted_plant_04/", "pt/smoked_walnut")) or p.name == "Inter-Bold.otf"
image = (modal.Image.debian_slim(python_version="3.12").apt_install("curl", "xz-utils", "ffmpeg", "util-linux", "libgl1", "libegl1", "libxi6", "libxrender1", "libxxf86vm1", "libxfixes3", "libxkbcommon0", "libsm6", "libice6", "libgomp1")
    .run_commands(f"curl -fsSL https://download.blender.org/release/Blender{V[:3]}/{NAME}.tar.xz -o /tmp/b.tar.xz && echo '{SHA}  /tmp/b.tar.xz' | sha256sum -c - && tar xJf /tmp/b.tar.xz -C /opt && mv /opt/{NAME} /opt/blender && rm /tmp/b.tar.xz")
    .add_local_dir(HERE, "/film", ignore=lambda p: len(p.parts) > 1 or not (p.suffix in (".py", ".npz", ".npy", ".otf") or p.name in ("liv_R.png", "liv_L.png", "livs_R.png", "green_col.png", "orange_col.png", "green_em.png", "orange_em.png")))
    .add_local_dir(DESK, "/desk", ignore=lambda p: not keep_desk(p)))
@app.function(image=image, gpu="L40S", cpu=4, memory=16384, timeout=1500, max_containers=6, retries=0)
def draw(tool, shot, frames, w, samples):
    import subprocess, os, glob
    t = time.time(); os.makedirs("/out", exist_ok=True); [os.remove(f) for f in glob.glob("/out/*")]; B = ["/opt/blender/blender", "-b", "--factory-startup", "-P"]
    if tool == "race": c = B + ["/film/race.py", "--", shot, "/out", frames, str(w), str(samples), "OPTIX"]
    elif tool == "aer": c = B + ["/film/aer29.py", "--", "/out", frames, "2720", "48", "OPTIX"]
    else: c = B + ["/desk/go.py", "--", shot, "/out", frames, str(w), str(samples), "GPU", "/desk/pl", "/desk/ph2"]
    p = subprocess.run(c, capture_output=True, text=True)
    log = "\n".join(l for l in p.stdout.split("\n") if "Error" in l or "Traceback" in l)
    return {os.path.basename(f): open(f, "rb").read() for f in glob.glob("/out/*.png")}, time.time() - t, log + p.stderr[-900:]
R = {"K": (601, 632), "G": (641, 672), "S": (671, 762), "T": (672, 740), "P": (801, 832), "W": (761, 790), "F": (841, 894), "V": (901, 936), "R": (951, 986)}
cut = lambda t, k, a, b, n: [(t, k, f"{i}-{min(i + n - 1, b)}") for i in range(a, b + 1, n)]
@app.local_entrypoint()
def main(plan: str = "race", w: int = 1280, samples: int = 128, out: str = "raw2"):
    if plan == "race": jobs = [j for k, (a, b) in R.items() for j in cut("race", k, a, b, 18)] + cut("aer", "29", 1, 50, 25)
    elif plan == "desk": jobs = cut("desk", "A", 1, 56, 28) + cut("desk", "B", 1, 190, 32)
    else: jobs = [tuple(j.split(":")) for j in plan.split("/")]
    tot = 0; o = HERE / out
    for (t_, s, f), r in zip(jobs, draw.starmap([(*j, 480 if j[1] == "R" else w, samples) for j in jobs], order_outputs=False if 0 else True, return_exceptions=True)):
        if isinstance(r, Exception): print("FAILED", t_, s, f, r); continue
        d, t, log = r; tot += t; (o / s).mkdir(parents=True, exist_ok=True); [(o / s / k).write_bytes(b) for k, b in d.items()]; print("JOB", t_, s, f, len(d), "pictures", f"{t:.0f}s", log[-300:] if "Error" in log else "", flush=True)
    print(f"CARD SECONDS {tot:.0f}  about ${tot * (0.000553 + 4 * 0.0000131 + 16 * 0.00000222):.2f}")
