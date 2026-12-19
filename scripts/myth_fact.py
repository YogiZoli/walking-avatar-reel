# myth_fact.py (rev 7): "myth / fact" screen (format M), myth on top, fact below, no hyphenation.
# Each half: a big round icon on its own row (red X for the myth, green check for the fact), the label below it, then the text.
# Order: the red X pops in first, then the myth label and text slide in and a thick line strikes through each line;
# at --fact_at the green check pops in first, then the fact label and text pop in, then they pulse. The finished layout is measured and centred between the top
# of the frame and --safe_bottom (top of the brand wave), so the space above and below is equal.
# Colours and font always come from the client card (brand colours and typography); the defaults are neutral.
# usage: python3 myth_fact.py OUT.mp4 --myth "Line 1|Line 2" --fact "Line 1|Line 2" --fact_at 34 --n 82
#        [--myth_label MYTH --fact_label FACT --font <brand font> --size 150 --label_scale 1.15 --bg F2F2F2 --dark 222222
#         --accent 888888 --red C0392B --check 2EAA4F --pulse 0.05 --period 15 --safe_bottom 1760]
import argparse,math,subprocess,os,shutil
from PIL import Image,ImageDraw,ImageFont,ImageChops
p=argparse.ArgumentParser();p.add_argument("out")
p.add_argument("--myth",required=True);p.add_argument("--fact",required=True)
p.add_argument("--myth_label",default="MYTH");p.add_argument("--fact_label",default="FACT")
p.add_argument("--fact_at",type=int,default=30);p.add_argument("--n",type=int,default=80);p.add_argument("--fps",type=int,default=25)
p.add_argument("--font",default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf");p.add_argument("--size",type=int,default=150)
p.add_argument("--label_scale",type=float,default=1.15)
p.add_argument("--bg",default="F2F2F2");p.add_argument("--dark",default="222222");p.add_argument("--accent",default="888888")
p.add_argument("--red",default="C0392B");p.add_argument("--check",default="2EAA4F")
p.add_argument("--pulse",type=float,default=0.05);p.add_argument("--period",type=float,default=15)
p.add_argument("--speed",type=float,default=1.0)  # 1.5 = every animation 1.5x longer
p.add_argument("--safe_bottom",type=int,default=1760);p.add_argument("--margin",type=int,default=90)
a=p.parse_args()
h=lambda s:tuple(int(s[i:i+2],16) for i in (0,2,4))
W,H,BW=1080,1920,1000
def F(sz):
    f=ImageFont.truetype(a.font,sz)
    try:f.set_variation_by_name('Bold')
    except Exception:pass
    return f
myth=a.myth.split("|");fact=a.fact.split("|")
_d=ImageDraw.Draw(Image.new("RGB",(10,10)))
def dims(sz):
    ls=int(sz*a.label_scale);CR=int(ls*0.5);LH=int(sz*1.13);IG=24;LG=48
    hb=lambda n:2*CR+IG+ls+LG+LH*n
    return ls,CR,LH,IG,LG,hb(len(myth)),hb(len(fact))
GAPM=110;avail=a.safe_bottom-2*a.margin;sz=a.size
while sz>40:
    ls,CR,LH,IG,LG,hm,hf=dims(sz)
    if max(_d.textlength(t,font=F(sz)) for t in myth+fact)<=960 and hm+GAPM+hf<=avail: break
    sz-=2
ls,CR,LH,IG,LG,hm,hf=dims(sz);fs,fl=F(sz),F(ls)
def ease(t):t=max(0,min(1,t));return 1-(1-t)**3
def icon(d,c,kind,prog):
    if prog<=0:return
    r=CR*(prog*1.1 if prog<0.8 else 1.1-0.1*(prog-0.8)/0.2)
    d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],fill=h(a.check if kind=="check" else a.red)+(255,))
    if prog>0.6:
        k=CR/52;w=int(12*k)
        if kind=="check":d.line([(c[0]-24*k,c[1]+2*k),(c[0]-6*k,c[1]+22*k),(c[0]+28*k,c[1]-20*k)],fill=(255,255,255,255),width=w,joint="curve")
        else:
            q=19*k;d.line([(c[0]-q,c[1]-q),(c[0]+q,c[1]+q)],fill=(255,255,255,255),width=w);d.line([(c[0]-q,c[1]+q),(c[0]+q,c[1]-q)],fill=(255,255,255,255),width=w)
def textblock(lines,lab,labcol,strikes=None):
    hh=ls+LG+LH*len(lines)+10
    im=Image.new("RGBA",(BW,hh),(0,0,0,0));d=ImageDraw.Draw(im)
    lw=d.textlength(lab,font=fl);d.text(((BW-lw)/2,0),lab,font=fl,fill=h(labcol)+(255,))
    bb=d.textbbox(((BW-lw)/2,0),lab,font=fl);d.rectangle([bb[0],bb[3]+10,bb[2],bb[3]+18],fill=h(labcol)+(255,))
    y=ls+LG;rows=[]
    for t in lines:
        w=d.textlength(t,font=fs);x=(BW-w)/2;d.text((x,y),t,font=fs,fill=h(a.dark)+(255,));rows.append(d.textbbox((x,y),t,font=fs));y+=LH
    if strikes:
        th=max(12,sz//6)
        for b2,s in zip(rows,strikes):
            if s<=0:continue
            ym=(b2[1]+b2[3])/2+sz*0.03;x0=b2[0]-14;x1=x0+(b2[2]-b2[0]+28)*min(1,s)
            d.rounded_rectangle([x0,ym-th/2,x1,ym+th/2],radius=th//2,fill=h(a.red)+(255,))
    return im
def fade(im,al):
    if al>=1:return im
    im=im.copy();im.putalpha(im.getchannel("A").point(lambda v:int(v*al)));return im
# timing: myth icon 0-6, myth text slides in from 5, strikes from 14 (5 frames apart, 7 frames each);
#         fact icon pops at fact_at, fact text pops 6 frames later, then pulses (icon pulses with it).
SP=a.speed;MT=5*SP;ST=14*SP;xe=0
def frame(i,top):
    fr=Image.new("RGBA",(W,H),h(a.bg)+(255,));d=ImageDraw.Draw(fr)
    ydiv=top+hm+GAPM//2;gl=ease(i/10);d.rectangle([W/2-380*gl,ydiv-2,W/2+380*gl,ydiv+2],fill=h(a.accent)+(255,))
    icon(d,(W//2,top+CR),"x",ease(i/(6*SP)))
    t=ease((i-MT)/(8*SP)) if i>=MT else 0
    if t>0:
        st=[ease((i-ST-j*5*SP)/(7*SP)) if i>=ST+j*5*SP else 0 for j in range(len(myth))]
        b=fade(textblock(myth,a.myth_label,a.red,st),t)
        fr.alpha_composite(b,(40+int(-60*(1-t)),top+2*CR+IG))
    k=i-a.fact_at;yf=top+hm+GAPM
    if k>=0:
        k2=k-6*SP;ps=1.0
        if k2>=9*SP:ps=1+a.pulse*(0.5-0.5*math.cos(2*math.pi*(k2-9*SP)/a.period))
        ip=ease(k/(5*SP))
        if ps>1:
            r0=CR;CRs=CR
        icon(d,(W//2,yf+CR),"check",ip)
        if k2>=0:
            if k2<5*SP:s=0.6+0.5*ease(k2/(5*SP))
            elif k2<9*SP:s=1.1-0.1*ease((k2-5*SP)/(4*SP))
            else:s=ps
            tb=textblock(fact,a.fact_label,a.accent);bw,bh=int(BW*s),int(tb.height*s);tb=fade(tb.resize((bw,bh),Image.LANCZOS),min(1,(k2+1)/4))
            fr.alpha_composite(tb,(W//2-bw//2,yf+2*CR+IG+tb.height//2-bh//2 if False else yf+2*CR+IG+(int(tb.height/s) if s else 0)//2-bh//2))
    return fr
# measure the settled layout (fact at rest, after the pop, before the pulse grows) and centre it
probe=frame(a.fact_at+int(15*a.speed)+1,0).convert("RGB");diff=ImageChops.difference(probe,Image.new("RGB",(W,H),h(a.bg)));bb=diff.getbbox()
top=int((a.safe_bottom-(bb[3]-bb[1]))/2-bb[1])
tmp="mf_tmp";shutil.rmtree(tmp,ignore_errors=True);os.makedirs(tmp)
for i in range(a.n):frame(i,top).convert("RGB").save(f"{tmp}/{i:04d}.png")
subprocess.run(["ffmpeg","-loglevel","error","-y","-framerate",str(a.fps),"-i",f"{tmp}/%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","16",a.out],check=True)
shutil.rmtree(tmp);print("ok",a.out,"text",sz,"label",ls,"icon r",CR,"content y",bb[1]+top,"-",bb[3]+top,"margins",bb[1]+top,a.safe_bottom-(bb[3]+top))
