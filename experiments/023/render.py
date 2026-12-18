import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",46);fL=ft("DejaVuSans-Bold.ttf",36);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(6)
s=np.stack([np.clip(196+rng.normal(0,9,(H//10,W//10)),170,220),np.clip(170+rng.normal(0,9,(H//10,W//10)),145,195),np.clip(100+rng.normal(0,8,(H//10,W//10)),80,125)],-1)
SAV=Image.fromarray(s.astype(np.uint8)).resize((W,H),Image.BICUBIC); ds=ImageDraw.Draw(SAV)
for _ in range(8):
    x,y=rng.uniform(40,W-40),rng.uniform(40,H-40)
    ds.line([(x,y),(x,y+30)],fill=(90,70,40),width=5); ds.ellipse([x-38,y-14,x+38,y+8],fill=(95,125,55))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 023 · VULTURES",fS,ACC)
    ctext(d,100,"How do vultures find food so fast?",fT,WH)
    ctext(d,185,"20 vultures, a few carcasses. Each sees only nearby.",ft("DejaVuSans.ttf",32),GRY)
def vulture(d,x,y,a,st,t,i,fed):
    if st==2:
        d.ellipse([x-12,y-9,x+12,y+9],fill=(55,45,40),outline=(25,20,18),width=2); d.ellipse([x-6,y-16,x+6,y-6],fill=(235,225,210))
        d.ellipse([x-4,y-22,x+4,y-14],fill=(210,140,130))
    else:
        c,s_=np.cos(a),np.sin(a); px,py=-s_,c; k=1.0 if st==0 else 0.8
        fl=np.sin(t*0.12+i)*4
        d.ellipse([x-18*k+10,y-6+28,x+18*k+10,y+6+28],fill=(0,0,0,45))
        wl=[(x,y),(x+38*k*px-6*c,y+38*k*py-6*s_+fl),(x+14*k*px-16*c,y+14*k*py-16*s_)]
        wr=[(x,y),(x-38*k*px-6*c,y-38*k*py-6*s_+fl),(x-14*k*px-16*c,y-14*k*py-16*s_)]
        d.polygon(wl,fill=(55,45,40),outline=(25,20,18)); d.polygon(wr,fill=(55,45,40),outline=(25,20,18))
        d.line([(x+12*c,y+12*s_),(x-12*c,y-12*s_)],fill=(55,45,40),width=10)
        d.ellipse([x+12*c-6,y+12*s_-6,x+12*c+6,y+12*s_+6],fill=(235,225,210))
        if st==1: d.text((x-6,y-40),"↓",font=ft("DejaVuSans-Bold.ttf",26),fill=RED)
    if fed: d.ellipse([x-4+16,y-4-16,x+4+16,y+4-16],fill=CY)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,A,S,CP,act,M,fed=fr[st]; y0=PY[k]
        pan=SAV.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        for (cx,cy),a,m in zip(CP,act,M):
            if a:
                r=8+14*m/40; dp.ellipse([cx-r*1.4,cy-r,cx+r*1.4,cy+r],fill=(140,50,40),outline=(90,30,25),width=2)
                for q in (-1,0,1): dp.line([(cx-r+q*6,cy-3),(cx+r+q*6,cy+3)],fill=(240,230,210),width=2)
        order=np.argsort(S)[::-1]
        for i in order: vulture(dp,P[i,0],P[i,1],A[i],S[i],st,i,fed[i])
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["EACH SEARCHES ALONE","THEY WATCH EACH OTHER"][k],font=fL,fill=WH if k==0 else CY)
        n=int(hist[st,0]); t=f"fed {n}/20"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=CY if n>=10 else ACC)
        cy=y0+H+14; d.rectangle([X0,cy,X0+W,cy+30],fill=(20,24,32)); d.rectangle([X0,cy,X0+W*n/20,cy+30],fill=CY+(200,))
        d.text((X0+8,cy+40),"vultures that found food   (↓ = dropping to food)",font=fs,fill=GRY)
    return im,d
def enc(name,frames):
    tmp=name+".tmp.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","25","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for im in frames: pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.rename(tmp,name)
def main():
    for f in range(NF): yield frame(f)[0]
def outro():
    last=frame(NF-1)[0].convert("RGBA")
    for f in range(180):
        im=Image.alpha_composite(last,Image.new("RGBA",last.size,(14,17,23,min(240,f*12)))); d=ImageDraw.Draw(im); header(d)
        if f>8:
            ctext(d,330,"RESULT (30 runs each)",fS,ACC)
            ctext(d,400,"Searching alone: 4–13 of 20 fed",ft("DejaVuSans-Bold.ttf",46),WH)
            ctext(d,480,"Watching each other: 11–20 of 20",ft("DejaVuSans-Bold.ttf",46),CY)
        if f>45:
            for n,t in enumerate(["A vulture can spot food only nearby,","but it can see another vulture drop","from far away, and follow it down."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"One find becomes a chain reaction",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1015,"across the whole sky.",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1150,"Would you share your find or keep it?",ft("DejaVuSans-Bold.ttf",42),ACC)
            ctext(d,1220,"Comment SHARE or KEEP.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for q in (250,500): frame(q)[0].resize((540,960)).save(f"st{q}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
