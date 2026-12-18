# Big title standing in the room BEHIND the walking presenter (free person cut-out with rembg u2net_human_seg).
#
# Prepare once per walking clip (in the HeyGen sandbox or any Linux box with ffmpeg):
#   mkdir fr mask
#   ffmpeg -ss <clip start s> -i walk.mp4 -frames:v <N> -vf "<same scale/crop as your build>" fr/%04d.png
#   pip install "rembg[cpu]"   (first run downloads the u2net_human_seg model)
#   python3 -c "import glob,os; from rembg import new_session,remove; from PIL import Image; s=new_session('u2net_human_seg'); [remove(Image.open(f),session=s,only_mask=True).save('mask/'+os.path.basename(f)) for f in sorted(glob.glob('fr/*.png'))]"
# Then:
#   python3 title_behind.py fr mask walk_title.mp4 --lines "YOUR" "TITLE" --size 205 --y 150
# and put walk_title.mp4 (no audio) into the finished Reel at the exact frames of that walking clip,
# with the brand wave on top, keeping the Reel's own audio.
#
# Placement tip: put the words in the upper band (y about 150, size about 205 for 1080x1920),
# so the head covers part of the first line and the second line is still readable.
import argparse, glob, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

p = argparse.ArgumentParser()
p.add_argument("fr"); p.add_argument("mk"); p.add_argument("out")
p.add_argument("--lines", nargs="+", default=["YOUR", "TITLE"])
p.add_argument("--start", type=float, default=0.32, help="seconds into the clip when the title starts rising")
p.add_argument("--y", type=int, default=150)
p.add_argument("--size", type=int, default=205)
p.add_argument("--fps", type=int, default=25)
p.add_argument("--font", default="Lora.ttf")
p.add_argument("--colors", nargs="+", default=["1B2B4B", "BB935F"], help="hex colour per line, repeats")
a = p.parse_args()

hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
F = sorted(glob.glob(a.fr + "/*.png")); M = sorted(glob.glob(a.mk + "/*.png"))
W, H = Image.open(F[0]).size
f = ImageFont.truetype(a.font, a.size)
try:
    f.set_variation_by_name("Bold")
except Exception:
    pass

def text_layer(k):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = a.y + int((1 - k) * 80)
    for i, l in enumerate(a.lines):
        w = d.textlength(l, font=f); col = hx(a.colors[i % len(a.colors)])
        d.text(((W - w) / 2, y + i * int(a.size * 1.02)), l, font=f, fill=col + (int(255 * k),))
    return im

masks = [np.asarray(Image.open(m).convert("L")).astype(np.float32) / 255 for m in M]
pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                       "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
for i, fp in enumerate(F):
    t = i / a.fps; k = max(0., min(1., (t - a.start) / 0.4)); k = 1 - (1 - k) ** 3   # rise and fade in over 0.4 s
    bg = np.asarray(Image.open(fp).convert("RGB")).astype(np.float32)
    lo, hi = max(0, i - 1), min(len(masks) - 1, i + 1)
    m = (masks[lo] + 2 * masks[i] + masks[hi]) / 4                                      # calm the mask edge over time
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
    if k > 0:
        tl = np.asarray(text_layer(k)).astype(np.float32); ta = tl[..., 3:4] / 255
        comp = bg * (1 - ta) + tl[..., :3] * ta
        out = bg * m[..., None] + comp * (1 - m[..., None])                            # person stays in front
    else:
        out = bg
    pr.stdin.write(out.clip(0, 255).astype(np.uint8).tobytes())
pr.stdin.close(); pr.wait(); print("done", a.out, len(F))
