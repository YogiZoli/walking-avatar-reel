# point_caption.py (rev 3): caption box that pops out where the presenter points (format A), then pulses.
# Colours and font always come from the client card (brand colours and typography); the defaults are neutral.
# usage: python3 point_caption.py OUTDIR --text "word" --cx 780 --cy 690 --n 70 --start 14
#        [--font <brand font .ttf> --size 100 --bg <brand box hex> --fg <brand text hex> --pulse 0.06 --period 15]
# writes OUTDIR/0001.png ... RGBA 1080x1920; cx,cy = box centre; the box scales around its centre.
import argparse,os,math
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument("out");p.add_argument("--text",required=True)
p.add_argument("--cx",type=int,required=True);p.add_argument("--cy",type=int,required=True)
p.add_argument("--n",type=int,required=True);p.add_argument("--start",type=int,default=0)
p.add_argument("--font",default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf");p.add_argument("--size",type=int,default=92)
p.add_argument("--padx",type=int,default=30);p.add_argument("--pady",type=int,default=16)
p.add_argument("--bg",default="222222");p.add_argument("--fg",default="FFFFFF")
p.add_argument("--pulse",type=float,default=0.06);p.add_argument("--period",type=float,default=15)
a=p.parse_args();os.makedirs(a.out,exist_ok=True)
h=lambda s:tuple(int(s[i:i+2],16) for i in (0,2,4))
f=ImageFont.truetype(a.font,a.size)
try:f.set_variation_by_name('Bold')
except Exception:pass
l,t,r,b=f.getbbox(a.text);tw,th=r-l,b-t
bw=tw+2*a.padx;bh=th+2*a.pady
S=2  # draw at 2x for clean scaling
box=Image.new("RGBA",(bw*S,bh*S),(0,0,0,0));d=ImageDraw.Draw(box)
d.rounded_rectangle([0,0,bw*S-1,bh*S-1],radius=22*S,fill=h(a.bg)+(255,))
f2=ImageFont.truetype(a.font,a.size*S)
try:f2.set_variation_by_name('Bold')
except Exception:pass
d.text((a.padx*S-l*S,a.pady*S-t*S),a.text,font=f2,fill=h(a.fg)+(255,))
def sc(k):
    if k<0:return 0
    if k<5:return 0.55+0.51*k/5
    if k<8:return 1.06-0.06*(k-5)/3
    q=(k-8)/a.period;return 1+a.pulse*(0.5-0.5*math.cos(2*math.pi*q))
for i in range(a.n):
    fr=Image.new("RGBA",(1080,1920),(0,0,0,0));k=i-a.start;s=sc(k)
    if s>0:
        al=min(1.0,(k+1)/4);w=max(1,round(bw*s));hh=max(1,round(bh*s))
        bb=box.resize((w,hh),Image.LANCZOS)
        if al<1:
            R,G,B,A=bb.split();A=A.point(lambda v:int(v*al));bb=Image.merge("RGBA",(R,G,B,A))
        fr.alpha_composite(bb,(a.cx-w//2,a.cy-hh//2))
    fr.save(os.path.join(a.out,f"{i+1:04d}.png"))
print("box",bw,bh,"rest x",a.cx-bw//2,a.cx+bw//2,"peak right",a.cx+round(bw*max(1.06,1+a.pulse))//2)
