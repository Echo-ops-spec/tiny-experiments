import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=101
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720; N=60
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",52);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(8)
yy=np.linspace(0,1,H)[:,None,None]
sky=(np.array([12,18,48.])*(1-yy)+np.array([34,40,80.])*yy)*np.ones((1,W,1))
NIGHT=Image.fromarray(sky.astype(np.uint8)); dn=ImageDraw.Draw(NIGHT)
for _ in range(120):
    x,y=rng.uniform(0,W),rng.uniform(0,H*0.8); r=rng.choice([1,1,2]); dn.ellipse([x-r,y-r,x+r,y+r],fill=(230,230,255))
dn.ellipse([760,40,830,110],fill=(245,240,210)); dn.ellipse([780,36,846,102],fill=(16,22,52))
for x in range(0,W,40):
    h=rng.uniform(40,90); dn.polygon([(x-30,H),(x,H-h),(x+30,H)],fill=(8,14,20))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 019 · BATS & MOTHS",fS,ACC)
    ctext(d,100,"Can a moth hear a bat coming?",fT,WH)
    ctext(d,185,"2 bats hunt with sonar. Bottom: the moths have ears.",ft("DejaVuSans.ttf",34),GRY)
def moth(d,x,y,st,i,ev):
    fl=abs(np.sin(st*0.9+i))*9+3
    col=(150,240,230) if ev else (235,225,190)
    d.polygon([(x,y),(x-fl,y-8),(x-fl,y+6)],fill=col); d.polygon([(x,y),(x+fl,y-8),(x+fl,y+6)],fill=col)
    d.ellipse([x-2,y-5,x+2,y+5],fill=(120,100,70))
def bat(d,x,y,a,st):
    fl=np.sin(st*0.7)*14; c,s=np.cos(a),np.sin(a); px,py=-s,c
    body=[(x+16*c,y+16*s),(x-14*c,y-14*s)]
    wl=[(x,y),(x+44*px-8*c,y+44*py-8*s+fl),(x+22*px-20*c,y+22*py-20*s)]
    wr=[(x,y),(x-44*px-8*c,y-44*py-8*s+fl),(x-22*px-20*c,y-22*py-20*s)]
    d.ellipse([x-40,y-40,x+40,y+40],fill=(120,160,255,25))
    d.polygon(wl,fill=(75,62,92),outline=(170,160,200)); d.polygon(wr,fill=(75,62,92),outline=(170,160,200))
    d.line(body,fill=(75,62,92),width=12); d.ellipse([x+14*c-6,y+14*s-6,x+14*c+6,y+14*s+6],fill=(95,80,110)); d.ellipse([x+16*c-2,y+16*s-2,x+16*c+2,y+16*s+2],fill=(255,80,80))
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; M,alive,ev,BP,BA,tg,busy=fr[st]; y0=PY[k]
        pan=NIGHT.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        for b,(x,y) in enumerate(BP):
            if busy[b]>0: continue
            for r0 in (0,1,2):
                r=((st*4+r0*37)%110)+10; a=int(160*(1-r/120))
                dp.arc([x-r,y-r,x+r,y+r],np.degrees(BA[b])-45,np.degrees(BA[b])+45,fill=(120,200,255,a),width=3)
        for i,((x,y),a) in enumerate(zip(M,alive)):
            if a: moth(dp,x,y,st,i,ev[i]>0)
        for b,((x,y),a) in enumerate(zip(BP,BA)):
            bat(dp,x,y,a,st)
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["DEAF MOTHS","MOTHS WITH EARS"][k],font=fL,fill=WH if k==0 else CY)
        e=int(hist[st]); t=f"moths eaten {e}/60"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=RED if e>20 else ACC)
        cy=y0+H+14; d.rectangle([X0,cy,X0+W,cy+30],fill=(20,24,32)); d.rectangle([X0,cy,X0+W*(N-e)/N,cy+30],fill=(235,225,190,220))
        d.text((X0+8,cy+40),"moths still flying" + ("   (cyan = heard the bat, dodging)" if k else ""),font=fs,fill=GRY)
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
            ctext(d,400,"Deaf moths: 34–44 of 60 eaten",ft("DejaVuSans-Bold.ttf",48),RED)
            ctext(d,480,"Moths with ears: 0–11 of 60",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["The moths hear the sonar before","the bat can 'see' them, and dodge","in wild loops and dives."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"Many real moths have ears",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"tuned to bat calls.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"What should the bats do next?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment your counter-move.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for n in (60,300): frame(n)[0].resize((540,960)).save(f"st{n}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
