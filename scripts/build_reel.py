"""Assemble a 9:16 walking avatar Reel from finished parts (run in the HeyGen sandbox).

Needs ffmpeg, Pillow and a TTF font. Edit the CONFIG block, then:
    python3 build_reel.py [output.mp4]

Every segment is cut frame exact (tpad + trim), so the continuous master voice
stays in sync with each lip-synced presenter clip.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------- CONFIG ----------------
FPS = 25
W, H = 1080, 1920
MASTER_VOICE = "master_vo.wav"          # one continuous voice track for the whole Reel
TITLE_FONT = "Lora.ttf"                 # brand font for the hook title (variable fonts: Bold is used if present)
CAPTION_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BRAND_DARK = (27, 43, 75)               # caption box and title text colour
BRAND_LIGHT = (247, 241, 230)           # title box colour
CAPTION_BOX_HEX = "0x1B2B4B"
CAPTION_Y = 1380
BOTTOM_OVERLAY = "wave.png"             # full-frame transparent PNG on top of everything, or None
HOOK_TITLE = ("Your hook?", 0.15, 1.9, 1300)  # text, start s, end s, y; or None

# (kind, file, source start in seconds, length in frames). kind: "v" video, "i" still image (slow zoom)
SEGMENTS = [
    ("v", "presenter_open.mp4", 0.00, 90),
    ("v", "walk_a.mp4", 0.16, 70),
    ("v", "animation_1.mp4", 0.00, 82),
    ("v", "walk_b.mp4", 0.20, 68),
    ("v", "offer.mp4", 0.00, 117),
    ("i", "image_1.png", 0.00, 50),
    ("v", "animation_2.mp4", 0.00, 44),
    ("v", "walk_a.mp4", 3.20, 60),
    ("v", "urgency.mp4", 0.00, 66),
    ("v", "walk_b.mp4", 4.40, 55),
    ("v", "cta.mp4", 0.00, 60),
]

# (start s, end s, text) on the final timeline
CAPTIONS = [
    (1.95, 3.4, "First key phrase"),
    (3.7, 6.3, "Second key phrase"),
]
# ----------------------------------------


def hook_title_png(path):
    text, _, _, y = HOOK_TITLE
    font = ImageFont.truetype(TITLE_FONT, 110)
    try:
        font.set_variation_by_name("Bold")
    except Exception:
        pass
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=font)
    d.rounded_rectangle([(W - w) / 2 - 45, y, (W + w) / 2 + 45, y + 170], radius=40, fill=BRAND_LIGHT + (240,))
    d.text(((W - w) / 2, y + 12), text, font=font, fill=BRAND_DARK)
    im.save(path)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "reel.mp4"
    fit = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
           f"fps={FPS},setsar=1,format=yuv420p")
    inputs, graph = [], []
    for i, (kind, src, ss, n) in enumerate(SEGMENTS):
        if kind == "i":
            inputs += ["-loop", "1", "-t", str(n / FPS + 1), "-i", src]
            graph.append(
                f"[{i}:v]scale={int(W * 1.25)}:{int(H * 1.25)},"
                f"zoompan=z='1+0.0018*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
                f"trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[s{i}]")
        else:
            inputs += ["-ss", str(ss), "-i", src]
            graph.append(f"[{i}:v]{fit},tpad=stop_mode=clone:stop_duration=2,trim=end_frame={n},setpts=PTS-STARTPTS[s{i}]")
    n_seg = len(SEGMENTS)
    graph.append("".join(f"[s{i}]" for i in range(n_seg)) + f"concat=n={n_seg}:v=1:a=0[base]")
    last, idx = "base", n_seg

    if HOOK_TITLE:
        hook_title_png("hook_title.png")
        inputs += ["-loop", "1", "-i", "hook_title.png"]
        graph.append(f"[{last}][{idx}:v]overlay=0:0:shortest=1:enable='between(t,{HOOK_TITLE[1]},{HOOK_TITLE[2]})'[hook]")
        last, idx = "hook", idx + 1
    if BOTTOM_OVERLAY and os.path.exists(BOTTOM_OVERLAY):
        inputs += ["-loop", "1", "-i", BOTTOM_OVERLAY]
        graph.append(f"[{last}][{idx}:v]overlay=0:0:shortest=1[ovl]")
        last, idx = "ovl", idx + 1
    for j, (a, b, text) in enumerate(CAPTIONS):
        with open(f"cap{j}.txt", "w", encoding="utf-8") as f:
            f.write(text)
        graph.append(
            f"[{last}]drawtext=fontfile={CAPTION_FONT}:textfile=cap{j}.txt:fontsize=64:fontcolor=white:"
            f"box=1:boxcolor={CAPTION_BOX_HEX}:boxborderw=26:x=(w-text_w)/2:y={CAPTION_Y}:"
            f"enable='between(t,{a},{b})'[c{j}]")
        last = f"c{j}"

    total = sum(s[3] for s in SEGMENTS) / FPS
    inputs += ["-i", MASTER_VOICE]
    graph.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={total},"
                 f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    cmd = (["ffmpeg", "-y", "-loglevel", "error"] + inputs +
           ["-filter_complex", ";".join(graph), "-map", f"[{last}]", "-map", "[a]", "-t", str(total),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", out])
    r = subprocess.run(cmd)
    print("exit", r.returncode, "length s", total, "file", out)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
