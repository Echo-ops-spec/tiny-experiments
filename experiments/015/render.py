import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=100
RUNS=[run(SEED,1),run(SEED,4)]
NW=[1,4]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90);DEER=(190,130,70);WOLF=(170,175,185)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(9)
g=np.stack([np.clip(52+rng.normal(0,7,(H//10,W//10)),30,75),np.clip(88+rng.normal(0,10,(H//10,W//10)),60,115),np.clip(44+rng.normal(0,6,(H//10,W//10)),25,65)],-1)
FIELD=Image.fromarray(g.astype(np.uint8)).resize((W,H),Image.BICUBIC); dm=ImageDraw.Draw(FIELD)
for _ in range(14):
    x,y=rng.uniform(30,W-30),rng.uniform(30,H-30); r=rng.uniform(14,26); dm.ellipse([x-r,y-r,x+r,y+r],fill=(30,70,35))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 015 · WOLF PACK",fS,ACC)
    ctext(d,100,"Is a wolf pack a better hunter?",fT,WH)
    ctext(d,185,"30 deer. Top: 1 wolf. Bottom: a pack of 4.",ft("DejaVuSans.ttf",34),GRY)
def animal(d,x,y,a,col,L,Wd):
    c,s=np.cos(a),np.sin(a)
    pts=[(x+L*c,y+L*s),(x-Wd*s,y+Wd*c),(x-L*c,y-L*s),(x+Wd*s,y-Wd*c)]
    d.polygon(pts,fill=col)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; D,alive,stam,WP,WA,busy,tgt=fr[st]; y0=PY[k]
        im.paste(FIELD,(X0,y0))
        for j,(x,y) in enumerate(D):
            if not alive[j]:
                d.ellipse([X0+x-11,y0+y-6,X0+x+11,y0+y+6],fill=(130,35,25,220)); continue
            col=DEER if stam[j]>0 else (150,100,60)
            d.ellipse([X0+x-12,y0+y-9,X0+x+12,y0+y+9],fill=col,outline=(60,35,15),width=2); d.ellipse([X0+x-4,y0+y-3,X0+x+4,y0+y+3],fill=(245,235,220))
            if j==tgt and busy==0: d.ellipse([X0+x-20,y0+y-20,X0+x+20,y0+y+20],outline=RED,width=4)
        for (x,y),a in zip(WP,WA):
            animal(d,X0+x,y0+y,a,(40,40,45),22,11); animal(d,X0+x,y0+y,a,WOLF,19,8); d.ellipse([X0+x+16*np.cos(a)-6,y0+y+16*np.sin(a)-6,X0+x+16*np.cos(a)+6,y0+y+16*np.sin(a)+6],fill=(205,210,215))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["LONE WOLF","PACK OF 4"][k],font=fL,fill=WH if k==0 else CY)
        c=hist[st]; t=f"deer caught {c}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=ACC)
        cy=y0+H+14
        t=f"food per wolf: {c/NW[k]:.1f} deer"
        d.text((X0,cy),t,font=ft("DejaVuSansMono-Bold.ttf",34),fill=WH if k==0 else CY)
        if busy>0: d.text((X0+W-d.textlength("eating...",font=fs),cy+4),"eating...",font=fs,fill=GRY)
    return im,d
def enc(name,frames):
    tmp=name+".tmp.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","23","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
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
            ctext(d,400,"1 wolf: 4–6 deer caught",ft("DejaVuSans-Bold.ttf",48),WH)
            ctext(d,480,"Pack of 4: 5–7 deer caught",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["The pack hunts a bit faster,","but it has to share every deer.","Food per wolf: about 5.2 vs 1.6."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH if n<2 else CY)
        if f>100:
            ctext(d,950,"Each pack wolf eats",ft("DejaVuSans-Bold.ttf",48),RED)
            ctext(d,1015,"3x less than the loner.",ft("DejaVuSans-Bold.ttf",48),RED)
            ctext(d,1150,"So why do real wolves live in packs?",ft("DejaVuSans-Bold.ttf",42),ACC)
            ctext(d,1220,"Comment your guess.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for n in (0,200,500): frame(n)[0].resize((540,960)).save(f"st{n}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
