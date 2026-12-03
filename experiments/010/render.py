import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=1; SP=[1.2,1.2*2.2]
WIN=10**9; REF=0
RUNS=[run(SEED,gain=10),run(SEED,gain=40)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);HAWKC=(150,175,255);SNOWC=(190,215,235);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);RED=(255,80,80);GR=(130,135,145);FOX=(255,120,30);RAB=(240,235,220)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]; CH=110
rng=np.random.default_rng(5)
grass=Image.fromarray(np.stack([np.clip(26+rng.normal(0,4,(H//10,W//10)),15,40),np.clip(52+rng.normal(0,8,(H//10,W//10)),35,75),np.clip(34+rng.normal(0,4,(H//10,W//10)),20,45)],-1).astype(np.uint8)).resize((W,H),Image.BICUBIC)
snow=Image.fromarray(np.stack([np.clip(78+rng.normal(0,7,(H//10,W//10)),60,100),np.clip(88+rng.normal(0,7,(H//10,W//10)),70,110),np.clip(104+rng.normal(0,7,(H//10,W//10)),85,125)],-1).astype(np.uint8)).resize((W,H),Image.BICUBIC)
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 010 · PREDATOR vs PREY 6",fS,ACC)
    ctext(d,100,"What if foxes wasted nothing?",fT,WH)
    ctext(d,185,"Bottom foxes get 4x more energy per rabbit.",ft("DejaVuSans.ttf",34),GR)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(f*STEPS/NF),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; R,Fp,Hp=fr[st]; y0=PY[k]
        im.paste(grass,(X0,y0))
        if k==1 and REF:
            d.rectangle([X0,y0,X0+REF,y0+H],fill=(120,200,190,28))
            for yy in range(y0,y0+H,18): d.line([X0+REF,yy,X0+REF,yy+10],fill=(200,190,150,220),width=4)
            d.text((X0+10,y0+10),"SAFE",font=fC,fill=CY)
        for x,y in R: d.ellipse([X0+x-4,y0+y-4,X0+x+4,y0+y+4],fill=RAB)
        for x,y in Fp:
            d.ellipse([X0+x-13,y0+y-13,X0+x+13,y0+y+13],fill=FOX+(70,)); d.ellipse([X0+x-8,y0+y-8,X0+x+8,y0+y+8],fill=FOX)
        for x,y in Hp:
            d.polygon([(X0+x,y0+y-16),(X0+x-20,y0+y+12),(X0+x,y0+y+4),(X0+x+20,y0+y+12)],fill=HAWKC)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["NORMAL FOXES","4x EFFICIENT FOXES"][k],font=fL,fill=WH if k==0 else FOX)
        t=f"rabbits {len(R):3d}  foxes {len(Fp):3d}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=WH)
        if len(Fp)==0:
            d.rounded_rectangle([X0+W/2-210,y0+H/2-40,X0+W/2+210,y0+H/2+40],14,fill=(14,17,23,220))
            t="FOXES EXTINCT"; d.text((X0+W/2-d.textlength(t,font=fL)/2,y0+H/2-24),t,font=fL,fill=RED)
        # population chart
        cy=y0+H+12; d.rectangle([X0,cy,X0+W,cy+CH],fill=(20,24,32))
        hh=hist[:st+1]
        if len(hh)>1:
            xs=X0+np.arange(len(hh))*W/STEPS
            d.line(list(zip(xs,cy+CH-hh[:,0]/720*CH)),fill=RAB,width=3)
            d.line(list(zip(xs,cy+CH-np.minimum(hh[:,1]*4,720)/720*CH)),fill=FOX,width=3)
        d.text((X0+8,cy+4),"population",font=fs,fill=GR)
    return im,d
def enc(name,frames):
    tmp=name+".tmp.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","23","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for im in frames: pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.rename(tmp,name)
def main():
    for f in range(NF): yield frame(f)[0]
HA,HB=RUNS[0][1],RUNS[1][1]
def outro():
    for f in range(180):
        im,d=frame(NF-1)
        im=Image.alpha_composite(im.convert("RGBA"),Image.new("RGBA",im.size,(14,17,23,min(240,f*12)))); d=ImageDraw.Draw(im); header(d)
        if f>8:
            ctext(d,330,"RESULT",fS,ACC)
            ctext(d,400,f"Normal: both survive",ft("DejaVuSans-Bold.ttf",48),WH)
            ctext(d,480,f"Efficient: everyone died",ft("DejaVuSans-Bold.ttf",48),FOX)
        if f>45:
            for n,t in enumerate(["Efficient foxes multiplied fast and ate","every last rabbit. Then they starved.","Wasting energy keeps hunters in check."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH if n<2 else CY)
        if f>100:
            ctext(d,950,"That's why there are always",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"fewer foxes than rabbits.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"Would you want to be the efficient fox?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment YES or NO.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Full story tomorrow → subscribe",ft("DejaVuSans-Bold.ttf",44),GR)
        yield im.convert("RGB")
if __name__=="__main__":
    print(HA[-1],HB[-1],HA[400:].mean(0),HB[:,0].min(),int(np.argmax(HB[:,1]==0)))
    if sys.argv[1]=="still":
        frame(0)[0].save("st0.png"); frame(300)[0].save("st1.png"); list(outro())[-1].save("st_out.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
