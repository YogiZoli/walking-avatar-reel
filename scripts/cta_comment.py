# Recipe F: Instagram-style comment CTA overlay. Generic: all client data are arguments.
# usage: cta_comment.py IN.mp4 OUT.mp4 --start 25.88 --dur 2.2 --keyword START --brand yourbrand --reply "..." [--title Comments ...]
# Needs fonts/Inter.ttf: https://github.com/google/fonts/raw/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf
import argparse, os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
p=argparse.ArgumentParser()
p.add_argument("inp"); p.add_argument("out")
p.add_argument("--start",type=float,required=True); p.add_argument("--dur",type=float,default=2.2)
p.add_argument("--keyword",default="START"); p.add_argument("--brand",default="brand")
p.add_argument("--brand_initial",default=None)
p.add_argument("--reply",default="Sending you the details by DM!")
p.add_argument("--title",default="Comments"); p.add_argument("--placeholder",default="Add a comment...")
p.add_argument("--post",default="Post"); p.add_argument("--author_tag",default="Author")
p.add_argument("--you",default="you"); p.add_argument("--now",default="now")
p.add_argument("--y",type=int,default=1060); p.add_argument("--fps",type=int,default=25)
p.add_argument("--brand_bg",default="1B2B4B"); p.add_argument("--brand_fg",default="BB935F")
p.add_argument("--t_type",type=float,default=0.32); p.add_argument("--t_send",type=float,default=1.05); p.add_argument("--t_reply",type=float,default=1.35)
a=p.parse_args()
hx=lambda h:tuple(int(h[i:i+2],16) for i in (0,2,4))
BBG,BFG=hx(a.brand_bg),hx(a.brand_fg)
S=2; W,H=1080,1920; CW,CH=1000,560; CX=40
F="fonts/Inter.ttf"
def font(sz,wt):
    f=ImageFont.truetype(F,sz*S)
    try: f.set_variation_by_axes([14 if sz<20 else 32, wt])
    except Exception:
        try: f.set_variation_by_name("Bold" if wt>=600 else "Regular")
        except Exception: pass
    return f
fT,fN,fB,fS,fP,fI=font(34,700),font(30,700),font(36,400),font(26,400),font(32,700),font(30,600)
BLACK=(20,20,20);GREY=(142,142,142);LG=(219,219,219);BLUE=(0,149,246);RED=(237,73,86)
def ease(t): t=max(0.,min(1.,t)); return 1-(1-t)**3
def avatar(d,x,y,r,bg,txt,fg,f):
    d.ellipse([x*S,y*S,(x+2*r)*S,(y+2*r)*S],fill=bg)
    w=d.textlength(txt,font=f); bb=f.getbbox(txt)
    d.text(((x+r)*S-w/2,(y+r)*S-(bb[1]+bb[3])/2),txt,font=f,fill=fg)
def heart(d,x,y,s,filled):
    import math
    pts=[]
    for i in range(60):
        t=2*math.pi*i/60; px=16*math.sin(t)**3; py=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        pts.append(((x+px*s/17)*S,(y-py*s/17)*S))
    if filled: d.polygon(pts,fill=RED)
    else: d.line(pts+[pts[0]],fill=GREY,width=3*S)
def card(t):
    im=Image.new("RGBA",(CW*S,CH*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,CW*S-1,CH*S-1],radius=40*S,fill=(255,255,255,255))
    d.rounded_rectangle([(CW/2-40)*S,16*S,(CW/2+40)*S,24*S],radius=4*S,fill=LG)
    w=d.textlength(a.title,font=fT); d.text(((CW*S-w)/2,44*S),a.title,font=fT,fill=BLACK)
    d.line([0,104*S,CW*S,104*S],fill=LG,width=2*S)
    posted=t>=a.t_send+0.07
    if posted:
        k=ease((t-a.t_send-0.07)/0.2); oy=int((1-k)*-20)
        avatar(d,30,130+oy,36,(225,228,235),a.you[:2].capitalize(),(90,95,110),fI)
        d.text((118*S,130*S+oy*S),a.you,font=fN,fill=BLACK); w=d.textlength(a.you+"  ",font=fN)
        d.text((118*S+w,132*S+oy*S),a.now,font=fS,fill=GREY)
        d.text((118*S,170*S+oy*S),a.keyword,font=fB,fill=BLACK)
        heart(d,CW-50,160+oy,15,t>=a.t_reply+0.12)
    if t>=a.t_reply:
        k=ease((t-a.t_reply)/0.2); oy=int((1-k)*-20)
        bi=a.brand_initial or a.brand[:1].upper()
        avatar(d,118,250+oy,30,BBG,bi,BFG,fI)
        d.text((194*S,248*S+oy*S),a.brand,font=fN,fill=BLACK); w=d.textlength(a.brand+"  ",font=fN)
        d.text((194*S+w,250*S+oy*S),a.author_tag+"  ·  "+a.now,font=fS,fill=GREY)
        words=a.reply.split(); lines=[""]
        for wd in words:
            tst=(lines[-1]+" "+wd).strip()
            if d.textlength(tst,font=fB)>(CW-230)*S: lines.append(wd)
            else: lines[-1]=tst
        for i,l in enumerate(lines[:2]): d.text((194*S,(288+46*i)*S+oy*S),l,font=fB,fill=BLACK)
    d.line([0,(CH-112)*S,CW*S,(CH-112)*S],fill=LG,width=2*S)
    avatar(d,26,CH-92,36,(225,228,235),a.you[:2].capitalize(),(90,95,110),fI)
    bx0,by0,bx1,by1=112,CH-92,CW-200,CH-20
    d.rounded_rectangle([bx0*S,by0*S,bx1*S,by1*S],radius=36*S,outline=LG,width=2*S)
    n=0
    if a.t_type<=t<a.t_send+0.07:
        n=min(len(a.keyword),int((t-a.t_type)/max(0.05,(a.t_send-0.1-a.t_type))*len(a.keyword))+1)
    txt=a.keyword[:n]; ty=by0*S+(by1-by0)*S/2
    if txt:
        bb=fB.getbbox(txt); d.text(((bx0+28)*S,ty-(bb[1]+bb[3])/2),txt,font=fB,fill=BLACK); cx=(bx0+28)*S+d.textlength(txt,font=fB)
    else:
        bb=fB.getbbox(a.placeholder); d.text(((bx0+28)*S,ty-(bb[1]+bb[3])/2),a.placeholder,font=fB,fill=GREY); cx=(bx0+26)*S
    if (int(t*4)%2==0 or 0<n<len(a.keyword)) and not posted:
        d.line([cx+3*S,ty-22*S,cx+3*S,ty+22*S],fill=BLUE,width=3*S)
    pc=BLUE if txt else (178,223,252)
    if a.t_send<=t<a.t_send+0.12: pc=(0,100,180)
    w=d.textlength(a.post,font=fP); bb=fP.getbbox(a.post)
    d.text(((CW-24)*S-w,ty-(bb[1]+bb[3])/2),a.post,font=fP,fill=pc)
    return im.resize((CW,CH),Image.LANCZOS)
fr="cta_frames"; shutil.rmtree(fr,ignore_errors=True); os.makedirs(fr)
N=int(round(a.dur*a.fps))
from PIL import ImageFilter
for i in range(N):
    t=i/a.fps; k=ease(t/0.25)
    c=card(t); full=Image.new("RGBA",(W,H),(0,0,0,0))
    sh=Image.new("RGBA",(CW+80,CH+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([40,48,CW+40,CH+48],radius=40,fill=(0,0,0,70))
    sh=sh.filter(ImageFilter.GaussianBlur(18))
    y=a.y+int((1-k)*140)
    full.alpha_composite(sh,(CX-40,y-40)); full.alpha_composite(c,(CX,y))
    if k<1: full.putalpha(full.getchannel("A").point(lambda v:int(v*k)))
    full.save(f"{fr}/f{i:04d}.png")
end=a.start+a.dur
fc=(f"[1:v]setpts=PTS-STARTPTS+{a.start}/TB[ov];[0:v][ov]overlay=0:0:eof_action=pass:enable='between(t,{a.start},{end-0.001})'[v]")
r=subprocess.run(["ffmpeg","-y","-loglevel","error","-i",a.inp,"-framerate",str(a.fps),"-i",f"{fr}/f%04d.png","-filter_complex",fc,
 "-map","[v]","-map","0:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",a.out])
print("rc",r.returncode,a.out)
