import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=int(os.environ.get("SEED","100"))
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",40);fL=ft("DejaVuSans-Bold.ttf",36);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(6)
s=np.stack([np.clip(200+rng.normal(0,9,(H//10,W//10)),175,225),np.clip(176+rng.normal(0,9,(H//10,W//10)),150,200),np.clip(102+rng.normal(0,8,(H//10,W//10)),80,125)],-1)
SAV=Image.fromarray(s.astype(np.uint8)).resize((W,H),Image.BICUBIC); ds=ImageDraw.Draw(SAV)
for _ in range(90):
    x,y=rng.uniform(5,W-5),rng.uniform(5,H-5)
    for q in range(3): ds.line([(x+q*3,y),(x+q*3-2,y-10)],fill=(170,150,70),width=2)
for _ in range(6):
    x,y=rng.uniform(40,W-40),rng.uniform(40,H-40)
    ds.line([(x,y),(x,y+30)],fill=(90,70,40),width=5); ds.ellipse([x-38,y-14,x+38,y+8],fill=(95,125,55))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 024 · CHEETAH",fS,ACC)
    ctext(d,100,"Why do cheetahs sneak before they sprint?",fT,WH)
    ctext(d,185,"A cheetah can only sprint for a few seconds.",ft("DejaVuSans.ttf",34),GRY)
def gazelle(d,x,y,a,fleeing):
    c=np.cos(a); sgn=1 if c>=0 else -1; col=(196,140,80)
    d.ellipse([x-13,y-7,x+13,y+7],fill=col,outline=(90,60,30),width=2); d.line([(x-10,y+1),(x+10,y+1)],fill=(60,40,25),width=2)
    hx,hy=x+sgn*14,y-5; d.ellipse([hx-5,hy-5,hx+5,hy+5],fill=col)
    d.line([(hx,hy-4),(hx-sgn*2,hy-14)],fill=(40,30,20),width=2)
    if fleeing: d.text((x-5,y-34),"!",font=ft("DejaVuSans-Bold.ttf",22),fill=(255,255,255))
def cheetah(d,x,y,a,mode,t):
    c,s_=np.cos(a),np.sin(a); low=mode=='stalk'
    L,Wd=(40,12) if low else (38,16)
    col=(225,180,80) if not low else (190,155,80)
    pts=[(x+L*c-Wd*s_,y+L*s_+Wd*c),(x+L*c+Wd*s_,y+L*s_-Wd*c),(x-L*c+Wd*s_,y-L*s_-Wd*c),(x-L*c-Wd*s_,y-L*s_+Wd*c)]
    d.ellipse([x-L,y-Wd,x+L,y+Wd],fill=col,outline=(110,80,30),width=2)
    for q in (-0.6,-0.2,0.2,0.6):
        sx,sy=x+q*L*c,y+q*L*s_; d.ellipse([sx-3,sy-3,sx+3,sy+3],fill=(40,30,20))
    hx,hy=x+(L+6)*c,y+(L+6)*s_; d.ellipse([hx-9,hy-9,hx+9,hy+9],fill=col,outline=(110,80,30),width=2)
    tx,ty=x-(L+16)*c,y-(L+16)*s_+np.sin(t*0.3)*4; d.line([(x-L*c,y-L*s_),(tx,ty)],fill=col,width=5)
    lab={"stalk":"creeping…","sprint":"SPRINT!","rest":"out of breath","eat":"eating","search":""}[mode]
    if lab: d.text((x-d.textlength(lab,font=ft("DejaVuSans-Bold.ttf",22))/2,y-46),lab,font=ft("DejaVuSans-Bold.ttf",22),fill=RED if mode=='sprint' else (255,255,255))
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; G,alive,flee,C,CA,mode,tgt=fr[st]; y0=PY[k]
        pan=SAV.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        prev=fr[max(0,st-1)][0]
        for i,((x,y),a) in enumerate(zip(G,alive)):
            if not a: continue
            mv=G[i]-prev[i]; ang=np.arctan2(mv[1],mv[0]) if np.hypot(*mv)>0.1 else 0
            gazelle(dp,x,y,ang,flee[i]>0)
            if mode in('stalk','sprint') and i==tgt: dp.ellipse([x-22,y-22,x+22,y+22],outline=RED,width=3)
        cheetah(dp,C[0],C[1],CA,mode,st)
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["SPRINT FROM AFAR","SNEAK, THEN SPRINT"][k],font=fL,fill=WH if k==0 else CY)
        c,tr=hist[st]; t=f"caught {int(c)} · failed {int(tr-c-(mode=='sprint'))}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=ACC)
        cy=y0+H+14; d.text((X0,cy),("sprints at the first gazelle it sees" if k==0 else "creeps low until close, then sprints"),font=fs,fill=GRY)
    return im,d
def enc(name,frames):
    tmp=name+".tmp.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","26","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for im in frames: pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.rename(tmp,name)
def main():
    for f in range(NF): yield frame(f)[0]
def outro():
    last=frame(NF-1)[0].convert("RGBA")
    for f in range(180):
        im=Image.alpha_composite(last,Image.new("RGBA",last.size,(14,17,23,min(240,f*12)))); d=ImageDraw.Draw(im); header(d)
        if f>8:
            ctext(d,330,"RESULT (3 groups of 10 runs)",fS,ACC)
            ctext(d,400,"Sprint from afar: 32–42% of chases work",ft("DejaVuSans-Bold.ttf",42),WH)
            ctext(d,480,"Sneak first: 59–62% of chases work",ft("DejaVuSans-Bold.ttf",42),CY)
        if f>45:
            for n,t in enumerate(["Gazelles spot a running cheetah from far,","but a creeping one only up close.","Every failed sprint costs time to recover."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",42),WH)
        if f>100:
            ctext(d,950,"Half as many failed sprints,",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1015,"and a bit more food (avg 3.4 vs 2.8).",ft("DejaVuSans-Bold.ttf",42),CY)
            ctext(d,1150,"Patient or fast — which are you?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment PATIENT or FAST.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for q in (150,400): frame(q)[0].resize((540,960)).save(f"st{q}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
