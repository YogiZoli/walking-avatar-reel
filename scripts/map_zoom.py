# Recipe B: stylised map zoom to the clinic (public-domain Natural Earth data, no attribution needed).
# usage: map_zoom.py OUT.mp4 --mode hu|dk [--title "Hook?"] [--logo logo.png --city Budapest | --label "Brand · City"] [--from_label København]
# Needs: Lora.ttf, ne_50m_admin_0_countries.geojson and ne_50m_rivers_lake_centerlines.geojson from github.com/nvkelso/natural-earth-vector (public domain).
# The two modes are examples: hu = Europe to Budapest, dk = Copenhagen to Budapest with a flight arc. Edit keys, hi, BUD and CPH for another place.
import json, math, argparse, subprocess
from PIL import Image, ImageDraw, ImageFont
p=argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--mode",default="hu")
p.add_argument("--title",default="Your hook?"); p.add_argument("--label",default="Brand · City")
p.add_argument("--from_label",default="København"); p.add_argument("--logo",default=None); p.add_argument("--city",default="Budapest"); p.add_argument("--fps",type=int,default=25)
a=p.parse_args()
W,H=1080,1920; S=2
CREAM=(247,241,230); SEA=(214,221,232); NAVY=(27,43,75); GOLD=(187,147,95); LAND=(250,246,238); RIVER=(150,170,200)
def merc(lon,lat):
    x=math.radians(lon); y=math.log(math.tan(math.pi/4+math.radians(lat)/2)); return x,y
def ease(t): t=max(0.,min(1.,t)); return t*t*(3-2*t)
def eout(t): t=max(0.,min(1.,t)); return 1-(1-t)**3
C=json.load(open("ne_50m_admin_0_countries.geojson"))
polys=[]  # (iso, [ring xy...])
for f in C["features"]:
    pr=f["properties"]; iso=pr.get("ADM0_A3") or pr.get("ISO_A3")
    g=f["geometry"]; parts=g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]
    for poly in parts:
        ring=poly[0]
        lons=[q[0] for q in ring]; lats=[q[1] for q in ring]
        if max(lons)<-30 or min(lons)>60 or max(lats)<25 or min(lats)>75: continue
        polys.append((iso,[merc(q[0],max(-85,min(85,q[1]))) for q in ring]))
R=json.load(open("ne_50m_rivers_lake_centerlines.geojson")); rivers=[]
for f in R["features"]:
    if (f["properties"].get("name") or "") not in ("Danube","Rhine","Elbe","Vistula","Tisza","Oder"): continue
    g=f["geometry"]; parts=g["coordinates"] if g["type"]=="MultiLineString" else [g["coordinates"]]
    for ln in parts: rivers.append([merc(q[0],q[1]) for q in ln])
BUD=merc(19.04,47.50); CPH=merc(12.57,55.68)
def L(sz):
    f=ImageFont.truetype("Lora.ttf",sz*S)
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    return f
fT=L(110); fL=L(54); fS=L(44)
# camera keyframes: (t, center lon, center lat, width in degrees of lon)
if a.mode=="hu":
    D=2.0; keys=[(0.0,15.0,50.0,30.0),(1.3,19.3,47.3,8.0),(2.0,19.1,47.35,6.2)]; hi=["HUN"]; t_pin=1.0
else:
    D=3.2; keys=[(0.0,11.0,56.0,10.0),(0.8,11.6,55.6,11.5),(1.7,15.8,51.8,20.0),(2.6,19.3,47.4,8.0),(3.2,19.1,47.35,6.2)]; hi=["DNK","HUN"]; t_pin=2.4
def cam(t):
    for i in range(len(keys)-1):
        t0,x0,y0,w0=keys[i]; t1,x1,y1,w1=keys[i+1]
        if t<=t1 or i==len(keys)-2:
            k=ease((t-t0)/(t1-t0))
            lon=x0+(x1-x0)*k; lat=y0+(y1-y0)*k; w=math.exp(math.log(w0)+(math.log(w1)-math.log(w0))*k)
            return merc(lon,lat), w
def frame(t):
    (cx,cy),wdeg=cam(t); sc=W*S/math.radians(wdeg)
    # keep the target slightly above centre (title sits low)
    oy=H*S*0.42
    P=lambda q:((q[0]-cx)*sc+W*S/2,(cy-q[1])*sc+oy)
    im=Image.new("RGB",(W*S,H*S),SEA); d=ImageDraw.Draw(im)
    for iso,ring in polys:
        pts=[P(q) for q in ring]
        xs=[q[0] for q in pts]; ys=[q[1] for q in pts]
        if max(xs)<0 or min(xs)>W*S or max(ys)<0 or min(ys)>H*S: continue
        fill=LAND
        if iso in hi:
            if iso=="HUN": k=eout((t-0.3)/0.5) if a.mode=="hu" else eout((t-1.9)/0.5)
            else: k=eout(t/0.4)*(1-0.6*eout((t-1.6)/0.6))
            fill=tuple(int(LAND[j]+(GOLD[j]-LAND[j])*0.55*k) for j in range(3))
        d.polygon(pts,fill=fill,outline=NAVY+(0,),width=1)
        d.line(pts,fill=(120,132,155),width=max(2,int(1.2*S)))
        if iso in hi and fill!=LAND: d.line(pts+[pts[0]],fill=NAVY,width=int(3*S))
    for ln in rivers:
        pts=[P(q) for q in ln]; d.line(pts,fill=RIVER,width=int(2.5*S))
    if a.mode=="dk":
        # flight arc Copenhagen -> Budapest, drawn 1.0..2.3 s
        k=eout((t-1.0)/1.3)
        if k>0:
            A=P(CPH); B=P(BUD); mx=(A[0]+B[0])/2+0.18*(B[1]-A[1]); my=(A[1]+B[1])/2-0.18*(B[0]-A[0])
            n=60; pts=[]
            for i in range(int(n*k)+1):
                u=i/n; pts.append(((1-u)**2*A[0]+2*(1-u)*u*mx+u*u*B[0],(1-u)**2*A[1]+2*(1-u)*u*my+u*u*B[1]))
            for i in range(0,len(pts)-1,2): d.line([pts[i],pts[i+1]],fill=GOLD,width=int(7*S))
        # Copenhagen dot and label
        al=eout(t/0.3)*(1-eout((t-2.2)/0.4))
        if al>0.02:
            A=P(CPH); r=14*S; d.ellipse([A[0]-r,A[1]-r,A[0]+r,A[1]+r],fill=NAVY,outline=GOLD,width=5*S)
            pill(d,A[0],A[1]-120*S,a.from_label,fS,al)
    # Budapest pin
    k=eout((t-t_pin)/0.35)
    if k>0:
        B=P(BUD); drop=(1-k)*140*S; x,y=B[0],B[1]-drop
        r=34*S; d.ellipse([x-r,y-2.6*r-r,x+r,y-2.6*r+r],fill=NAVY)
        d.polygon([(x-r*0.75,y-2.6*r+r*0.55),(x+r*0.75,y-2.6*r+r*0.55),(x,y)],fill=NAVY)
        rr=13*S; d.ellipse([x-rr,y-2.6*r-rr,x+rr,y-2.6*r+rr],fill=GOLD)
        if a.logo: logo_card(im,x,y-2.6*r-r-40*S,eout((t-t_pin-0.15)/0.3))
        else: pill(d,x,y-2.6*r-150*S,a.label,fL,eout((t-t_pin-0.15)/0.3))
    # hook title (same look as v13, y=1300), 0.15 s on
    ta=eout((t-0.15)/0.25)
    if ta>0 and a.title:  # --title "" draws no title (map used mid-video)
        w=d.textlength(a.title,font=fT); y=1300*S
        ov=Image.new("RGBA",im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
        od.rounded_rectangle([(W*S-w)/2-45*S,y,(W*S+w)/2+45*S,y+170*S],radius=40*S,fill=CREAM+(int(240*ta),))
        od.text(((W*S-w)/2,y+12*S),a.title,font=fT,fill=NAVY+(int(255*ta),))
        im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
    return im.resize((W,H),Image.LANCZOS)
LOGO=None
def logo_card(im,cx,bottom,al):
    global LOGO
    if al<=0 or not a.logo: return
    if LOGO is None:
        L0=Image.open(a.logo).convert("RGB"); w=520*S; LOGO=L0.resize((w,int(w*L0.height/L0.width)),Image.LANCZOS)
    f=fS; pad=34*S; gap=10*S
    dd=ImageDraw.Draw(im); tw=dd.textlength(a.city,font=f); bb=f.getbbox(a.city); th=bb[3]-bb[1]
    cw=LOGO.width+2*pad; ch=LOGO.height+gap+th+2*pad
    card=Image.new("RGBA",(int(cw),int(ch)),(0,0,0,0)); cd=ImageDraw.Draw(card)
    cd.rounded_rectangle([0,0,cw-1,ch-1],radius=36*S,fill=(255,255,255,255),outline=GOLD,width=4*S)
    card.paste(LOGO,(pad,pad))
    cd.text(((cw-tw)/2,pad+LOGO.height+gap-bb[1]),a.city,font=f,fill=NAVY)
    if al<1: card.putalpha(card.getchannel("A").point(lambda v:int(v*al)))
    oy=int((1-al)*30*S)
    im.paste(card,(int(cx-cw/2),int(bottom-ch+oy)),card)
def pill(d,cx,cy,txt,f,al):
    if al<=0: return
    w=d.textlength(txt,font=f); h=f.size+40*S/2*1.4
    col=lambda c:tuple(int(SEA[j]+(c[j]-SEA[j])*al) for j in range(3))
    d.rounded_rectangle([cx-w/2-36*S,cy-h/2,cx+w/2+36*S,cy+h/2],radius=int(h/2),fill=col(CREAM),outline=col(GOLD),width=4*S)
    bb=f.getbbox(txt); d.text((cx-w/2,cy-(bb[1]+bb[3])/2),txt,font=f,fill=col(NAVY))
N=int(round(D*a.fps))
pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(a.fps),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",a.out],stdin=subprocess.PIPE)
for i in range(N): pr.stdin.write(frame(i/a.fps).tobytes())
pr.stdin.close(); pr.wait(); print("done",a.out,N,"frames")
