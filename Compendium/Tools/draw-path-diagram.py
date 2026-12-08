import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
img = Image.open(src).convert("RGB")
W, H = img.size
HEAD = (505, 715)
HOR = 885
def win(h, frac):
    w = h * 9 / 16
    top = HEAD[1] - frac * h
    return (HEAD[0] - w / 2, top, HEAD[0] + w / 2, top + h)
wins = [
    ("9 s", win(533, 0.46), "Close profile. Sea still behind him."),
    ("10 s", win(560, 0.60), "Rise and tilt up. Horizon slides down."),
    ("11 s", win(590, 0.70), "Horizon reaches the bottom edge."),
    ("12 s", win(590, 0.74), "Horizon gone. Him against sky and cloud."),
]
cols = [(230, 80, 60), (240, 160, 40), (60, 170, 90), (60, 120, 230)]
f = ImageFont.load_default(size=22)
fs = ImageFont.load_default(size=17)
ft = ImageFont.load_default(size=28)
# left panel
lh = 840
sc = lh / H
left = img.resize((int(W * sc), lh))
d0 = ImageDraw.Draw(left)
for (name, b, _), c in zip(wins, cols):
    d0.rectangle([b[0]*sc, b[1]*sc, b[2]*sc, b[3]*sc], outline=c, width=4)
    d0.text((b[2]*sc + 6, b[1]*sc), name, fill=c, font=f)
d0.line([0, HOR*sc, left.size[0], HOR*sc], fill=(255, 255, 255), width=2)
d0.text((8, HOR*sc + 4), "horizon", fill=(255, 255, 255), font=fs)
# right crops
cw, ch = 270, 480
canvas = Image.new("RGB", (left.size[0] + 40 + 4 * (cw + 20) + 20, 1000), (18, 18, 18))
d = ImageDraw.Draw(canvas)
d.text((20, 14), "Camera move, 9 to 12 s: rise + tilt up, he stays in the lower third", fill=(240, 240, 240), font=ft)
canvas.paste(left, (20, 80))
x = left.size[0] + 40
for (name, b, cap), c in zip(wins, cols):
    crop = img.crop(tuple(int(v) for v in b)).resize((cw, ch))
    canvas.paste(crop, (x, 80))
    d.rectangle([x-3, 77, x+cw+2, 80+ch+2], outline=c, width=4)
    d.text((x, 80+ch+14), name, fill=c, font=f)
    # wrap caption
    words, line, y = cap.split(), "", 80+ch+48
    for w_ in words:
        t = (line + " " + w_).strip()
        if d.textlength(t, font=fs) > cw:
            d.text((x, y), line, fill=(220, 220, 220), font=fs); y += 22; line = w_
        else:
            line = t
    d.text((x, y), line, fill=(220, 220, 220), font=fs)
    x += cw + 20
d.text((left.size[0] + 40, 80+ch+150), "Mock-up cut from the still. The real clip also has parallax.", fill=(170, 170, 170), font=fs)
canvas.save(out)
print(canvas.size)
