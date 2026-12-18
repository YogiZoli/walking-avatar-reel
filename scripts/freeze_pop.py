# Freeze frame with colour pop: the world turns grey, the presenter stays in colour with a soft accent glow,
# a short white flash and a small punch-in zoom. Use it in a silent gap right after a key sentence.
#
# Prepare (in the HeyGen sandbox or any Linux box with ffmpeg):
#   ffmpeg -ss <take source time> -i walk.mp4 -frames:v 1 -vf "<same scale/crop as your build>" f.png   (clean frame, no caption)
#   pip install "rembg[cpu]"
#   python3 -c "from rembg import new_session,remove; from PIL import Image; s=new_session('u2net_human_seg'); remove(Image.open('f.png'),session=s,only_mask=True).save('m.png')"
# Then:
#   python3 freeze_pop.py f.png m.png freeze.mp4 --frames 20 --zoom 1.06 --glow BB935F
# Draw the sentence's caption on top again (in colour), overlay the brand wave, and put the clip into the Reel at the
# exact frames of the gap. If the gap is shorter than the freeze, start the next graphic later and drop the same number of
# its last hold frames, so the total length and the voice stay unchanged.
import argparse, subprocess, numpy as np
from PIL import Image, ImageFilter

p = argparse.ArgumentParser()
p.add_argument("frame"); p.add_argument("mask"); p.add_argument("out")
p.add_argument("--frames", type=int, default=20)
p.add_argument("--zoom", type=float, default=1.06)
p.add_argument("--glow", default="BB935F", help="accent colour of the edge glow (hex)")
p.add_argument("--fps", type=int, default=25)
p.add_argument("--grey_dim", type=float, default=0.85, help="brightness of the grey world")
a = p.parse_args()

img = Image.open(a.frame).convert("RGB"); W, H = img.size
mk = Image.open(a.mask).convert("L").filter(ImageFilter.GaussianBlur(1.2))
col = np.asarray(img).astype(np.float32)
g = np.asarray(img.convert("L")).astype(np.float32)[..., None] * a.grey_dim
grey = np.repeat(g, 3, axis=2)
m = np.asarray(mk).astype(np.float32)[..., None] / 255
dil = mk.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(14))
ring = np.clip(np.asarray(dil).astype(np.float32)[..., None] / 255 - m, 0, 1)
gc = np.array([int(a.glow[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                       "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
for i in range(a.frames):
    k = min(1.0, i / 3.0)                      # colour drains in 3 frames
    e = 1 - (1 - min(1.0, i / 4.0)) ** 3       # punch-in eases in over 4 frames
    world = col * (1 - k) + grey * k
    out = world * (1 - m) + col * m
    out = out * (1 - ring * 0.85 * k) + gc * ring * 0.85 * k
    if i < 3:
        out = out + (255 - out) * (0.75 * (1 - i / 3))   # white flash
    fr = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    z = 1 + (a.zoom - 1) * e
    if z > 1.0001:
        w2, h2 = int(W / z), int(H / z)
        fr = fr.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.LANCZOS)
    pr.stdin.write(np.asarray(fr).tobytes())
pr.stdin.close(); pr.wait(); print("done", a.out, a.frames)
