# hook_above.py (rev 2): text hook box above the presenter's head (one or more lines), pops in, then pulses (--pulse 0 holds still).
# Colours and font always come from the client card (brand colours and typography); the defaults are neutral.
# usage: python3 hook_above.py OUTDIR --lines "Line one" "Line two" --cx 540 --cy 150 --n 50 --start 0
#        [--font <brand font .ttf> --size 78 --bg <box hex> --fg <text hex> --gap 8]
# writes OUTDIR/0001.png ... RGBA 1080x1920; cx,cy = box centre.
import argparse,os,math
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument("out");p.add_argument("--lines",nargs="+",required=True)
p.add_argument("--cx",type=int,default=540);p.add_argument("--cy",type=int,required=True)
p.add_argument("--n",type=int,required=True);p.add_argument("--start",type=int,default=0)
p.add_argument("--font",default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf");p.add_argument("--size",type=int,default=78)
p.add_argument("--padx",type=int,default=34);p.add_argument("--pady",type=int,default=18);p.add_argument("--gap",type=int,default=8)
p.add_argument("--bg",default="222222");p.add_argument("--fg",default="FFFFFF")
p.add_argument("--pulse",type=float,default=0.06);p.add_argument("--period",type=float,default=15)
a=p.parse_args();os.makedirs(a.out,exist_ok=True)
h=lambda s:tuple(int(s[i:i+2],16) for i in (0,2,4))
S=2
f=ImageFont.truetype(a.font,a.size*S)
try:f.set_variation_by_name('Bold')
except Exception:pass
bbs=[f.getbbox(t) for t in a.lines];lh=max(b[3]-b[1] for b in bbs)
tw=max(b[2]-b[0] for b in bbs);bw=tw+2*a.padx*S;bh=len(a.lines)*lh+(len(a.lines)-1)*a.gap*S+2*a.pady*S
box=Image.new("RGBA",(bw,bh),(0,0,0,0));d=ImageDraw.Draw(box)
d.rounded_rectangle([0,0,bw-1,bh-1],radius=24*S,fill=h(a.bg)+(255,))
y=a.pady*S
for t,b in zip(a.lines,bbs):
    w=b[2]-b[0];d.text(((bw-w)//2-b[0],y-b[1]+(lh-(b[3]-b[1]))//2),t,font=f,fill=h(a.fg)+(255,));y+=lh+a.gap*S
bw1,bh1=bw//S,bh//S
def sc(k):
    if k<0:return 0
    if k<5:return 0.6+0.46*k/5
    if k<8:return 1.06-0.06*(k-5)/3
    q=(k-8)/a.period;return 1+a.pulse*(0.5-0.5*math.cos(2*math.pi*q))
for i in range(a.n):
    fr=Image.new("RGBA",(1080,1920),(0,0,0,0));k=i-a.start;s=sc(k)
    if s>0:
        al=min(1.0,(k+1)/4);w=max(1,round(bw1*s));hh=max(1,round(bh1*s))
        bb=box.resize((w,hh),Image.LANCZOS)
        if al<1:
            R,G,B,A=bb.split();A=A.point(lambda v:int(v*al));bb=Image.merge("RGBA",(R,G,B,A))
        fr.alpha_composite(bb,(a.cx-w//2,a.cy-hh//2))
    fr.save(os.path.join(a.out,f"{i+1:04d}.png"))
pk=1+max(a.pulse,0.06)
print("box",bw1,bh1,"x",a.cx-bw1//2,a.cx+bw1//2,"y",a.cy-bh1//2,a.cy+bh1//2,"peak x",a.cx-round(bw1*pk)//2,a.cx+round(bw1*pk)//2,"peak y",a.cy-round(bh1*pk)//2,a.cy+round(bh1*pk)//2)
