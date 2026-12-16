import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, RY0, RY1, FALLS
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",52);fL=ft("DejaVuSans-Bold.ttf",36);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(12)
g=np.stack([np.clip(50+rng.normal(0,7,(H//10,W//10)),30,70),np.clip(92+rng.normal(0,9,(H//10,W//10)),70,115),np.clip(48+rng.normal(0,6,(H//10,W//10)),30,65)],-1)
BASE=Image.fromarray(g.astype(np.uint8)).resize((W,H),Image.BICUBIC); db=ImageDraw.Draw(BASE)
for _ in range(26):
    x=rng.uniform(10,W-10); y=rng.choice([rng.uniform(10,RY0-40),rng.uniform(RY1+40,H-10)])
    db.polygon([(x,y-34),(x-18,y+10),(x+18,y+10)],fill=(25,70,40)); db.line([(x,y+10),(x,y+18)],fill=(70,50,30),width=4)
db.rectangle([0,RY0,W,RY1],fill=(40,110,170))
db.rectangle([FALLS,RY0,W,RY1],fill=(30,90,150))
db.rectangle([0,RY0-6,W,RY0],fill=(150,130,90)); db.rectangle([0,RY1,W,RY1+6],fill=(150,130,90))
for y in range(RY0,RY1,6): db.line([(FALLS-6,y),(FALLS+4,y+4)],fill=(235,245,255),width=3)
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 021 · BEARS & SALMON",fS,ACC)
    ctext(d,100,"Where should a bear go fishing?",fT,WH)
    ctext(d,185,"150 salmon swim upstream. 3 hungry bears.",ft("DejaVuSans.ttf",34),GRY)
def fish(d,x,y):
    d.ellipse([x-9,y-4,x+9,y+4],fill=(235,95,70),outline=(150,40,30)); d.polygon([(x-9,y),(x-16,y-5),(x-16,y+5)],fill=(235,95,70))
def bear(d,x,y,busy):
    d.ellipse([x-26,y-20,x+26,y+20],fill=(110,70,40),outline=(60,35,20),width=3)
    d.ellipse([x-18,y-30,x-6,y-18],fill=(110,70,40)); d.ellipse([x+6,y-30,x+18,y-18],fill=(110,70,40))
    d.ellipse([x-8,y-4,x+8,y+8],fill=(170,125,85))
    if busy: fish(d,x,y+22)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; S,state,BP,busy,jt=fr[st]; y0=PY[k]
        pan=BASE.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        for x in range(-40,W,60):
            xx=(x-st*1.5)%W; yy=RY0+20+((x*37)%120)
            dp.line([(xx,yy),(xx+22,yy)],fill=(255,255,255,70),width=2)
        for i,((x,y),s) in enumerate(zip(S,state)):
            if s in (1,2,4) and -20<x<W+20: fish(dp,x,y)
            elif s==3:
                h=np.sin(np.pi*jt[i]/20)*36; fish(dp,x,y-h)
                if jt[i]<4: dp.ellipse([x-12,y-4,x+12,y+4],outline=(255,255,255,180),width=2)
        for b,(x,y) in enumerate(BP): bear(dp,x,y,busy[b]>0)
        dp.text((FALLS-46,RY1+12),"waterfall",font=ft("DejaVuSans-Bold.ttf",22),fill=(255,255,255,220))
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["BEARS ROAM THE RIVER","BEARS WAIT AT THE FALLS"][k],font=fL,fill=WH if k==0 else CY)
        c=int(hist[st]); t=f"caught {c}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=ACC)
        cy=y0+H+14; d.rectangle([X0,cy,X0+W,cy+30],fill=(20,24,32)); d.rectangle([X0,cy,X0+W*min(1,c/50),cy+30],fill=(235,95,70,220))
        d.text((X0+8,cy+40),"salmon caught by 3 bears",font=fs,fill=GRY)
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
            ctext(d,400,"Roaming the river: 14–24 salmon",ft("DejaVuSans-Bold.ttf",46),WH)
            ctext(d,480,"Waiting at the falls: 36–43 salmon",ft("DejaVuSans-Bold.ttf",46),CY)
        if f>45:
            for n,t in enumerate(["In open water salmon dodge away.","At the waterfall they pile up and","must jump right past the bear."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"That's why real brown bears",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1015,"line up at waterfalls in summer.",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1150,"Should salmon jump at night instead?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment YES or NO.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for n in (300,): frame(n)[0].resize((540,960)).save(f"st{n}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
