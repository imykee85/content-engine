"""Renders the film on Modal cards. modal run cloud.py --plan test|film"""
import modal, pathlib, time, json
HERE = pathlib.Path(__file__).parent
V, SHA = "5.2.6", "cb46b4a3f2cb033e4a1813d024ca5b184bd8738194e5aca8e6d313cd8a4cde4e"; NAME = f"blender-{V}-linux-x64"
app = modal.App("eclipse-race-ad")
image = (modal.Image.debian_slim(python_version="3.12").apt_install("curl", "xz-utils", "ffmpeg", "util-linux", "libgl1", "libegl1", "libxi6", "libxrender1", "libxxf86vm1", "libxfixes3", "libxkbcommon0", "libsm6", "libice6", "libgomp1")
    .run_commands(f"curl -fsSL https://download.blender.org/release/Blender{V[:3]}/{NAME}.tar.xz -o /tmp/b.tar.xz && echo '{SHA}  /tmp/b.tar.xz' | sha256sum -c - && tar xJf /tmp/b.tar.xz -C /opt && mv /opt/{NAME} /opt/blender && rm /tmp/b.tar.xz")
    .add_local_dir(HERE, "/film", ignore=lambda p: p.suffix not in (".py", ".png", ".npz", ".otf") or len(p.parts) > 1))
@app.function(image=image, gpu="L40S", cpu=4, memory=16384, timeout=1500, max_containers=6, retries=0)
def draw(script, frames, w, samples):
    import subprocess, os, glob
    t = time.time(); os.makedirs("/out", exist_ok=True); [os.remove(f) for f in glob.glob("/out/*")]
    p = subprocess.run(["/opt/blender/blender", "-b", "--factory-startup", "-P", f"/film/{script}", "--", "/out", frames, str(w), str(samples), "OPTIX"], capture_output=True, text=True)
    log = "\n".join(l for l in p.stdout.split("\n") if l.startswith(("FRAME", "DEVICE")) or "Error" in l or "Traceback" in l)
    return {os.path.basename(f): open(f, "rb").read() for f in glob.glob("/out/*.png")}, time.time() - t, log + p.stderr[-1500:]
TEST = [("act1.py", "71"), ("act2.py", "224"), ("act2g.py", "331")]
FILM = [("act1.py", f) for f in ("1-24", "25-48", "49-62", "63-76", "77-100", "101-116", "117-132", "133-156")] + [("act2.py", f) for f in ("157-186", "187-210", "211-234", "235-258", "259-270", "271-292", "293-316")] + [("act2g.py", f) for f in ("317-326", "327-336", "337-346", "347-356")]
@app.local_entrypoint()
def main(plan: str = "test", w: int = 960, samples: int = 96, out: str = "cloudout"):
    jobs = TEST if plan == "test" else FILM; o = HERE / out; o.mkdir(exist_ok=True)
    if plan not in ("test", "film"): jobs = [tuple(j.split(":")) for j in plan.split("/")]
    tot = 0
    for (s, f), r in zip(jobs, draw.starmap([(s, f, w, samples) for s, f in jobs], order_outputs=True, return_exceptions=True)):
        if isinstance(r, Exception): print("FAILED", s, f, r); continue
        d, t, log = r; tot += t; [(o / k).write_bytes(b) for k, b in d.items()]; print("JOB", s, f, len(d), "pictures", f"{t:.0f}s"); print(log[-900:])
    print(f"CARD SECONDS {tot:.0f}  about ${tot * (0.000553 + 4 * 0.0000131 + 16 * 0.00000222):.2f}")
