# infoloop.py: animated step infographic with looping motion (client neutral)
# python3 infoloop.py OUT.mp4 --title "T" --step "Label|thumb.png|0.15" --step "Label2|icon:doc|2.1" --dur 3.76
import argparse,math,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ap=argparse.ArgumentParser();ap.add_argument("out");ap.add_argument("--title",default="")
ap.add_argument("--step",action="append",required=True);ap.add_argument("--dur",type=float,default=4.0)
ap.add_argument("--font",default="Lora.ttf");ap.add_argument("--bg",default="F5F5F5");ap.add_argument("--dark",default="1F2937")
ap.add_argument("--accent",default="2F80ED");ap.add_argument("--fps",type=int,default=25);ap.add_argument("--period",type=float,default=1.2)
ap.add_argument("--nowave",action="store_true")
a=ap.parse_args()
hx=lambda s:tuple(int(s[i:i+2],16) for i in (0,2,4))
BG,DK,AC=hx(a.bg),hx(a.dark),hx(a.accent);WH=(255,255,255);GR=(205,198,186)
W,H=1080,1920
def L(s):
    f=ImageFont.truetype(a.font,s)
    try:f.set_variation_by_name('Bold')
    except Exception:pass
    return f
def ease(t):t=max(0,min(1,t));return 1-(1-t)**3
def back(t):
    t=max(0,min(1,t));c=1.70158;return 1+(c+1)*(t-1)**3+c*(t-1)**2
steps=[]
for s in a.step:
    lab,src,t0=s.split("|");steps.append((lab,src,float(t0)))
n=len(steps);R=125;CX=250
top,bot=640,1400;ys=[top+(bot-top)*i/max(1,n-1) for i in range(n)] if n>1 else [1000]
def circ_img(src,r):
    sz=2*r;im=Image.new("RGBA",(sz,sz),(0,0,0,0))
    if src.startswith("icon:"):
        d=ImageDraw.Draw(im);d.ellipse([0,0,sz-1,sz-1],fill=DK)
        # document with check
        x0,y0,x1,y1=r-55,r-70,r+55,r+70;d.rounded_rectangle([x0,y0,x1,y1],radius=14,fill=WH)
        for k in range(3):d.line([(x0+22,y0+30+k*26),(x1-22,y0+30+k*26)],fill=GR,width=9)
        d.line([(r-30,r+30),(r-8,r+52),(r+36,r+6)],fill=AC,width=16,joint="curve")
        return im
    src_im=Image.open(src).convert("RGB");w,h=src_im.size;m=min(w,h)
    src_im=src_im.crop(((w-m)//2,(h-m)//2,(w+m)//2,(h+m)//2)).resize((sz,sz),Image.LANCZOS)
    mask=Image.new("L",(sz,sz),0);ImageDraw.Draw(mask).ellipse([0,0,sz-1,sz-1],fill=255)
    im.paste(src_im,(0,0),mask);return im
thumbs=[circ_img(s[1],R) for s in steps]
# label wrap
fl=L(70)
def wrap(txt,font,maxw):
    words=txt.split();lines=[];cur=""
    for w_ in words:
        t=(cur+" "+w_).strip()
        if ImageDraw.Draw(Image.new("L",(1,1))).textlength(t,font=font)<=maxw:cur=t
        else:lines.append(cur);cur=w_
    lines.append(cur);return lines
labels=[wrap(s[0],fl,560) for s in steps]
bg=Image.new("RGBA",(W,H),BG+(255,))
if not a.nowave:
    d=ImageDraw.Draw(bg);pts=[(x,1790+18*math.sin(x/140)) for x in range(0,W+10,10)]
    d.polygon(pts+[(W,H),(0,H)],fill=DK);d.line(pts,fill=AC,width=8)
ft=L(100);fn=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",46)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(a.fps),"-i","-",
   "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",a.out],stdin=subprocess.PIPE)
N=int(round(a.dur*a.fps))
for i in range(N):
    t=i/a.fps;im=bg.copy();d=ImageDraw.Draw(im)
    if a.title:
        ta=ease(t/0.35);w=d.textlength(a.title,font=ft);y=290+int(40*(1-ta))
        d.text(((W-w)/2,y),a.title,font=ft,fill=DK+(int(255*ta),))
        uw=int(220*ease((t-0.15)/0.4));d.rounded_rectangle([W/2-uw/2,y+135,W/2+uw/2,y+145],radius=5,fill=AC+(int(255*ta),))
    # active step
    act=-1
    for k,s in enumerate(steps):
        if t>=s[2]:act=k
    # connector: no static line; it draws itself in the accent colour and reaches the next node as that step appears
    for k in range(n-1):
        ya,yb=ys[k]+R,ys[k+1]-R
        fa=ease((t-steps[k+1][2]+0.45)/0.45)
        if fa>0:d.line([(CX,ya),(CX,ya+(yb-ya)*fa)],fill=AC+(255,),width=10)
    # looping pulse on the filled path (from first node to active node)
    if act>=1:
        y0,y1=ys[0],ys[act];ph=(t%a.period)/a.period;yy=y0+(y1-y0)*ph
        gl=Image.new("RGBA",(W,H),(0,0,0,0));gd=ImageDraw.Draw(gl);gd.ellipse([CX-34,yy-34,CX+34,yy+34],fill=AC+(150,))
        gl=gl.filter(ImageFilter.GaussianBlur(12));im.alpha_composite(gl);d=ImageDraw.Draw(im)
        d.ellipse([CX-14,yy-14,CX+14,yy+14],fill=WH+(255,))
    for k,(lab,src,t0) in enumerate(steps):
        u=t-t0
        if u<0:continue
        sc=back(u/0.45);al=min(1,u/0.2)
        if k==act:sc*=1+0.035*math.sin(2*math.pi*(t%a.period)/a.period)
        r=max(2,int(R*sc));th=thumbs[k].resize((2*r,2*r),Image.LANCZOS)
        if al<1:
            th=th.copy();th.putalpha(th.getchannel("A").point(lambda v:int(v*al)))
        ring=8;d.ellipse([CX-r-ring,ys[k]-r-ring,CX+r+ring,ys[k]+r+ring],fill=(AC if k==act else WH)+(int(255*al),))
        im.alpha_composite(th,(CX-r,int(ys[k]-r)));d=ImageDraw.Draw(im)
        # number badge
        bx,by=CX-int(r*0.78),int(ys[k]-r*0.78);bs=int(40*min(1,sc));bs=bs if u>0.18 else 0
        if bs>4:
            d.ellipse([bx-bs,by-bs,bx+bs,by+bs],fill=AC+(int(255*al),),outline=WH+(int(255*al),),width=5)
            s_=str(k+1);bb=d.textbbox((0,0),s_,font=fn);d.text((bx-(bb[2]+bb[0])/2,by-(bb[3]+bb[1])/2),s_,font=fn,fill=WH+(int(255*al),))
        # label slides in
        la=ease((u-0.08)/0.4)
        if la>0:
            lines=labels[k];lh=84;y=ys[k]-lh*len(lines)/2+4;x=CX+R+60+int(80*(1-la))
            col=DK if (k==act or act<0) else tuple(int(c*0.75+b*0.25) for c,b in zip(DK,BG))
            for j,ln in enumerate(lines):d.text((x,y+j*lh),ln,font=fl,fill=col+(int(255*la),))
    p.stdin.write(im.convert("RGB").tobytes())
p.stdin.close();p.wait();print("done",p.returncode,N)
