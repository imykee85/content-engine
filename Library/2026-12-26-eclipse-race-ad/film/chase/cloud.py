"""Renders the film on Modal cards. modal run cloud.py --plan test|film"""
import modal, pathlib, time, json
HERE = pathlib.Path(__file__).parent
V, SHA = "5.2.6", "cb46b4a3f2cb033e4a1813d024ca5b184bd8738194e5aca8e6d313cd8a4cde4e"; NAME = f"blender-{V}-linux-x64"
app = modal.App("eclipse-race-chase")
image = (modal.Image.debian_slim(python_version="3.12").apt_install("curl", "xz-utils", "ffmpeg", "util-linux", "libgl1", "libegl1", "libxi6", "libxrender1", "libxxf86vm1", "libxfixes3", "libxkbcommon0", "libsm6", "libice6", "libgomp1")
    .run_commands(f"curl -fsSL https://download.blender.org/release/Blender{V[:3]}/{NAME}.tar.xz -o /tmp/b.tar.xz && echo '{SHA}  /tmp/b.tar.xz' | sha256sum -c - && tar xJf /tmp/b.tar.xz -C /opt && mv /opt/{NAME} /opt/blender && rm /tmp/b.tar.xz")
    .add_local_dir(HERE, "/film", ignore=lambda p: len(p.parts) > 1 or not (p.suffix in (".py", ".npz", ".npy", ".otf") or p.name in ("liv_R.png","liv_L.png","livs_R.png","green_col.png","orange_col.png","green_em.png","orange_em.png"))))
@app.function(image=image, gpu="L40S", cpu=4, memory=16384, timeout=1500, max_containers=6, retries=0)
def draw(script, frames, w, samples):
    import subprocess, os, glob
    t = time.time(); os.makedirs("/out", exist_ok=True); [os.remove(f) for f in glob.glob("/out/*")]
    p = subprocess.run(["/opt/blender/blender", "-b", "--factory-startup", "-P", "/film/chase.py", "--", script, "/out", frames, str(w), str(samples), "OPTIX"], capture_output=True, text=True)
    log = "\n".join(l for l in p.stdout.split("\n") if l.startswith(("FRAME", "DEVICE")) or "Error" in l or "Traceback" in l)
    return {os.path.basename(f): open(f, "rb").read() for f in glob.glob("/out/*.png")}, time.time() - t, log + p.stderr[-1500:]
S = {"3A": (357, 372), "3B": (373, 386), "3F": (387, 416), "3C": (417, 440), "3G": (441, 460), "3D": (461, 472), "3H": (473, 500), "3E": (501, 556)}
TEST = [(k, f"{a}-{b}") for k, (a, b) in S.items()]
FILM = [(k, f"{i}-{min(i + 9, b)}") for k, (a, b) in S.items() for i in range(a, b + 1, 10)]
@app.local_entrypoint()
def main(plan: str = "test", w: int = 960, samples: int = 96, out: str = "cloudout"):
    jobs = TEST if plan == "test" else FILM; o = HERE / out; o.mkdir(exist_ok=True)
    if plan not in ("test", "film"): jobs = [tuple(j.split(":")) for j in plan.split("/")]
    tot = 0
    for (s, f), r in zip(jobs, draw.starmap([(s, f, w, samples) for s, f in jobs], order_outputs=True, return_exceptions=True)):
        if isinstance(r, Exception): print("FAILED", s, f, r); continue
        d, t, log = r; tot += t; [(o / k).write_bytes(b) for k, b in d.items()]; print("JOB", s, f, len(d), "pictures", f"{t:.0f}s"); print(log[-900:])
    print(f"CARD SECONDS {tot:.0f}  about ${tot * (0.000553 + 4 * 0.0000131 + 16 * 0.00000222):.2f}")
