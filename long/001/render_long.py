import numpy as np, json, sys, os, subprocess, importlib.util
from PIL import Image, ImageDraw, ImageFont
from script import CH
W,H=1920,1080; FPS=30; WW,WH=900,560
T=json.load(open("timing.json"))
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WHt=(235,235,228);RED=(255,80,80);GR=(130,135,145);FOX=(255,120,30);RAB=(240,235,220);HAWKC=(150,175,255)
fSub=ft("DejaVuSans.ttf",42); fCh=ft("DejaVuSans-Bold.ttf",34); fL=ft("DejaVuSans-Bold.ttf",32); fC=ft("DejaVuSansMono-Bold.ttf",28); fs=ft("DejaVuSansMono.ttf",24)
rng=np.random.default_rng(5)
def mk(base,lo,hi,sd):
    return np.clip(base+rng.normal(0,sd,(WH//10,WW//10)),lo,hi)
GRASS=Image.fromarray(np.stack([mk(26,15,40,4),mk(52,35,75,8),mk(34,20,45,4)],-1).astype(np.uint8)).resize((WW,WH),Image.BICUBIC)
SNOW=Image.fromarray(np.stack([mk(78,60,100,7),mk(88,70,110,7),mk(104,85,125,7)],-1).astype(np.uint8)).resize((WW,WH),Image.BICUBIC)
def load(exp):
    spec=importlib.util.spec_from_file_location(f"sim_{exp}",f"/home/claude/kanals/{exp}/sim.py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def runs_for(name):
    if name in ("hook","rules","p1"):
        m=load("exp005"); a=m.run(1.2,1,breed=0.012,gain=20); b=m.run(2.64,1,breed=0.012,gain=20)
        return {"hook":[(b,"SUPER FOXES",FOX,{})],"rules":[(a,"THE WORLD",WHt,{})],"p1":[(a,"NORMAL FOXES",WHt,{}),(b,"SUPER FOXES (2.2x faster)",FOX,{})]}[name]
    if name=="p2":
        m=load("exp006"); return [(m.run(2.64,1,breed=0.012,gain=20),"NORMAL RABBITS",WHt,{}),(m.run(2.64,1,breed=0.012,gain=20,alert=30,flee=1.0),"ALERT RABBITS",CY,{})]
    if name=="p3":
        m=load("exp007"); return [(m.run(1),"FOXES ONLY",WHt,{}),(m.run(1,hawks=True),"+ HAWKS",HAWKC,{})]
    if name=="p4":
        m=load("exp008"); return [(m.run(1),"NO WINTER",WHt,{}),(m.run(1,winter=(600,180)),"WINTER",(190,215,235),{"winter":600})]
    if name=="p5":
        m=load("exp009"); return [(m.run(2,fox_speed=2.64),"OPEN FIELD",WHt,{}),(m.run(2,fox_speed=2.64,refuge=180),"WITH A SAFE ZONE",CY,{"refuge":180})]
    if name in ("p6","outro"):
        m=load("exp010"); a=m.run(1,gain=10); b=m.run(1,gain=40)
        return [(a,"NORMAL FOXES",WHt,{}),(b,"4x EFFICIENT FOXES",FOX,{})] if name=="p6" else [(a,"BALANCE",CY,{})]
def panel(im,d,run,label,col,opt,st,x0,y0,sc):
    frames,hist=run; fr=frames[st]; R,Fp=fr[0],fr[1]; Hp=fr[2] if len(fr)>2 else np.zeros((0,2))
    pw,ph=int(WW*sc),int(WH*sc)
    g=GRASS
    if "winter" in opt and st>=opt["winter"]: g=Image.blend(GRASS,SNOW,min(1,(st-opt["winter"])/120))
    im.paste(g.resize((pw,ph)) if sc!=1 else g,(x0,y0))
    if "refuge" in opt:
        rx=opt["refuge"]*sc; d.rectangle([x0,y0,x0+rx,y0+ph],fill=(120,200,190,28))
        for yy in range(y0,y0+ph,18): d.line([x0+rx,yy,x0+rx,yy+10],fill=(200,190,150,220),width=4)
    r=4*sc**0.5
    for x,y in R: d.ellipse([x0+x*sc-r,y0+y*sc-r,x0+x*sc+r,y0+y*sc+r],fill=RAB)
    for x,y in Fp:
        X,Y=x0+x*sc,y0+y*sc; d.ellipse([X-13*sc,Y-13*sc,X+13*sc,Y+13*sc],fill=FOX+(70,)); d.ellipse([X-8*sc,Y-8*sc,X+8*sc,Y+8*sc],fill=FOX)
    for x,y in Hp:
        X,Y=x0+x*sc,y0+y*sc; d.polygon([(X,Y-16),(X-20,Y+12),(X,Y+4),(X+20,Y+12)],fill=HAWKC)
    d.rectangle([x0-2,y0-2,x0+pw+1,y0+ph+1],outline=(255,255,255,40),width=2)
    d.text((x0,y0-44),label,font=fL,fill=col)
    t=f"rabbits {len(R):3d}  foxes {len(Fp):3d}"+(f"  hawks {len(Hp):2d}" if len(Hp) else ""); d.text((x0+pw-d.textlength(t,font=fC),y0-40),t,font=fC,fill=WHt)
    if len(Fp)==0 and st>0:
        d.rounded_rectangle([x0+pw/2-190,y0+ph/2-36,x0+pw/2+190,y0+ph/2+36],14,fill=(14,17,23,220))
        s="FOXES EXTINCT"; d.text((x0+pw/2-d.textlength(s,font=fL)/2,y0+ph/2-20),s,font=fL,fill=RED)
    cy=y0+ph+10; CHh=90; d.rectangle([x0,cy,x0+pw,cy+CHh],fill=(20,24,32))
    hh=hist[:st+1]
    if len(hh)>1:
        xs=x0+np.arange(len(hh))*pw/len(hist)
        d.line(list(zip(xs,cy+CHh-hh[:,0]/720*CHh)),fill=RAB,width=3)
        d.line(list(zip(xs,cy+CHh-np.minimum(hh[:,1]*4,720)/720*CHh)),fill=FOX,width=3)
        if hist.shape[1]>2 and hist[:,2].max()>0: d.line(list(zip(xs,cy+CHh-np.minimum(hh[:,2]*20,720)/720*CHh)),fill=HAWKC,width=3)
def wrap(t,f,maxw,d):
    ws=t.split(); L=[""]
    for w in ws:
        s=(L[-1]+" "+w).strip()
        if d.textlength(s,font=f)<=maxw: L[-1]=s
        else: L.append(w)
    return L
def subs(d,tim,t):
    for ln in tim:
        if ln["start"]-0.1<=t<=ln["end"]+0.3:
            L=wrap(ln["text"],fSub,1500,d)
            for j,s in enumerate(L):
                y=H-40-len(L)*56+j*56; tw=d.textlength(s,font=fSub)
                d.rounded_rectangle([(W-tw)/2-16,y-6,(W+tw)/2+16,y+50],10,fill=(0,0,0,150))
                d.text(((W-tw)/2,y),s,font=fSub,fill=WHt)
SW=json.load(open("sweep.json")) if os.path.exists("sweep.json") else []
def tip_chart(d,t,dur):
    speeds=sorted(set(r[0] for r in SW)); x0,y0,cw,chh=260,170,1400,600
    d.text((x0,y0-60),"Fox speed vs. survival (3 runs per speed)",font=fL,fill=WHt)
    d.line([x0,y0+chh,x0+cw,y0+chh],fill=GR,width=3); d.line([x0,y0,x0,y0+chh],fill=GR,width=3)
    for k in range(4):
        yy=y0+chh-k*chh/3; d.text((x0-110,yy-16),f"{k}/3",font=fC,fill=GR); d.line([x0,yy,x0+cw,yy],fill=(255,255,255,20),width=1)
    shown=int(min(len(speeds),max(0,(t-1.5)/(dur*0.55))*len(speeds)+1))
    bw=cw/len(speeds)*0.6
    for i,v in enumerate(speeds[:shown]):
        rs=[r for r in SW if r[0]==v]; surv=sum(r[2] is None for r in rs)
        cx=x0+(i+0.5)*cw/len(speeds); h=surv/3*chh
        col=CY if surv==3 else (ACC if surv>0 else RED)
        d.rectangle([cx-bw/2,y0+chh-h,cx+bw/2,y0+chh],fill=col)
        if surv==0: d.text((cx-14,y0+chh-40),"✕",font=fL,fill=RED)
        lab=f"{v:g}"; d.text((cx-d.textlength(lab,font=fC)/2,y0+chh+12),lab,font=fC,fill=WHt)
    d.text((x0+cw/2-140,y0+chh+56),"fox speed",font=fC,fill=GR)
    d.text((x0-200,y0+chh/2-20),"foxes\nsurvived",font=fC,fill=GR)
def render(name):
    title=[c[1] for c in CH if c[0]==name][0]; tim=T[name]["timing"]; vd=T[name]["dur"]
    TT=2.5 if title else 0.0; DUR=TT+vd+2.2; NF=int(DUR*FPS)
    runs=runs_for(name) if name!="tip" else []
    steps=len(runs[0][0][0]) if runs else 1
    st0,st1={"hook":(250,700),"rules":(0,500)}.get(name,(0,steps-1))
    out=f"seg_{name}.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","27","-preset","veryfast","-pix_fmt","yuv420p",out+".tmp.mp4"],stdin=subprocess.PIPE)
    for i in range(NF):
        t=i/FPS; im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im,"RGBA")
        if t<TT:
            a=min(1,t/0.4,(TT-t)/0.4); f=ft("DejaVuSans-Bold.ttf",72)
            d.text(((W-d.textlength(title,font=f))/2,H/2-60),title,font=f,fill=tuple(int(c*a) for c in WHt))
        else:
            tt=t-TT; u=min(1,tt/(vd+1.5))
            if name=="tip": tip_chart(d,tt,vd)
            else:
                st=int(st0+(st1-st0)*u)
                if len(runs)==1: panel(im,d,*runs[0],st,int((W-WW*1.3)/2),110,1.3)
                else:
                    for k,rn in enumerate(runs): panel(im,d,*rn,st,40+k*(WW+40),150,1.0)
            if title: d.text((40,24),title,font=fCh,fill=ACC)
            d.text((W-40-d.textlength("Tiny Experiments",font=fCh),24),"Tiny Experiments",font=fCh,fill=GR)
            subs(d,tim,tt-0.3)
        pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.rename(out+".tmp.mp4",out)
    json.dump({"dur":NF/FPS,"voice_at":TT+0.3},open(f"seg_{name}.json","w")); print(name,NF/FPS)
if __name__=="__main__":
    for n in sys.argv[1:]: render(n)
