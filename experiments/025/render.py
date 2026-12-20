import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, SHORE
SEED=int(os.environ.get("SEED","100"))
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",44);fL=ft("DejaVuSans-Bold.ttf",36);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(3)
s=np.stack([np.clip(196+rng.normal(0,9,(H//10,W//10)),170,220),np.clip(170+rng.normal(0,9,(H//10,W//10)),145,195),np.clip(100+rng.normal(0,8,(H//10,W//10)),80,125)],-1)
a=np.asarray(Image.fromarray(s.astype(np.uint8)).resize((W,H),Image.BICUBIC)).copy()
yy=np.arange(H)[:,None]; xx=np.arange(W)[None,:]
shore=SHORE+6*np.sin(xx/50)
water=yy>shore; depth=np.clip((yy-shore)/200,0,1)
wc=np.stack([70-30*depth,120-40*depth,110-30*depth],-1)
a=np.where(water[...,None],wc,a).astype(np.uint8)
mud=(yy>shore-14)&(yy<=shore); a[mud]=(150,120,80)
BASE=Image.fromarray(a); db=ImageDraw.Draw(BASE)
for _ in range(5):
    x,y=rng.uniform(40,W-40),rng.uniform(30,SHORE-90)
    db.line([(x,y),(x,y+30)],fill=(90,70,40),width=5); db.ellipse([x-38,y-14,x+38,y+8],fill=(95,125,55))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 025 · CROCODILE",fS,ACC)
    ctext(d,100,"Is it safe to drink at the same spot?",fT,WH)
    ctext(d,185,"20 antelopes, 1 crocodile that learns where they drink.",ft("DejaVuSans.ttf",30),GRY)
def antelope(d,x,y,drinking):
    col=(190,135,75)
    d.ellipse([x-14,y-8,x+14,y+8],fill=col,outline=(90,60,30),width=2)
    hx,hy=(x+10,y+12) if drinking else (x+15,y-8)
    d.ellipse([hx-6,hy-5,hx+6,hy+5],fill=col,outline=(90,60,30),width=1)
    d.line([(hx,hy-4),(hx+3,hy-14)],fill=(40,30,20),width=2); d.line([(hx-3,hy-4),(hx-4,hy-14)],fill=(40,30,20),width=2)
    for lx in (-9,-3,4,10): d.line([(x+lx,y+6),(x+lx,y+16)],fill=(90,60,30),width=3)
def croc(d,x,y,lunge):
    col=(70,90,55,230 if lunge else 150)
    d.ellipse([x-46,y-11,x+46,y+11],fill=col); d.polygon([(x+40,y-8),(x+66,y-4),(x+66,y+4),(x+40,y+8)],fill=col)
    d.polygon([(x-44,y-5),(x-80,y),(x-44,y+5)],fill=col)
    d.ellipse([x+36,y-12,x+44,y-4],fill=(230,220,80)); d.ellipse([x+36,y+4,x+44,y+12],fill=(230,220,80))
    for q in range(-30,40,12): d.line([(x+q,y-6),(x+q+4,y-12)],fill=(50,65,40,200),width=2)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,S,alive,C,cool=fr[st]; y0=PY[k]
        pan=BASE.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        for x in range(0,W,70):
            xx=(x+st*0.6)%W; yy=SHORE+40+((x*53)%200); dp.line([(xx,yy),(xx+26,yy)],fill=(255,255,255,40),width=2)
        if k==0: dp.text((450-60,SHORE+60),"drinking spot ↑",font=ft("DejaVuSans-Bold.ttf",20),fill=(255,255,255,200))
        croc(dp,C[0],C[1],cool>60)
        if cool>70: dp.ellipse([C[0]-40,C[1]-36,C[0]+60,C[1]+8],outline=(255,255,255,200),width=3)
        for i,((x,y),s_,a_) in enumerate(zip(P,S,alive)):
            if a_: antelope(dp,x,y,s_==2)
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["ALWAYS THE SAME SPOT","A DIFFERENT SPOT EACH TIME"][k],font=fL,fill=WH if k==0 else CY)
        n=int(hist[st]); t=f"caught {n}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=RED if n else WH)
        cy=y0+H+14; d.text((X0,cy),("everyone drinks at one favourite place" if k==0 else "each antelope picks a random place"),font=fs,fill=GRY)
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
            ctext(d,400,"Same spot: 2.7–3.6 caught per run",ft("DejaVuSans-Bold.ttf",46),RED)
            ctext(d,480,"Random spots: 1.3–1.5 caught per run",ft("DejaVuSans-Bold.ttf",46),CY)
        if f>45:
            for n,t in enumerate(["The crocodile remembers where","animals drink and waits there.","Being predictable is dangerous."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"About twice as many losses",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1015,"at the favourite spot.",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1150,"Do you always sit in the same seat?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment YES or NO.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for q in (200,500): frame(q)[0].resize((540,960)).save(f"st{q}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
