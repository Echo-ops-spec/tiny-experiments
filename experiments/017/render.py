import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720; N=80
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(2)
tund=np.stack([np.clip(118+rng.normal(0,8,(H//10,W//10)),90,140),np.clip(104+rng.normal(0,8,(H//10,W//10)),80,125),np.clip(78+rng.normal(0,6,(H//10,W//10)),60,95)],-1)
TUNDRA=np.asarray(Image.fromarray(tund.astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)
GREEN=np.array([90,200,80],np.float32)
def world(food,front):
    g=np.asarray(Image.fromarray((np.clip(food/1.2,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float32)[...,None]/255
    a=TUNDRA*(1-g*0.9)+GREEN*g*0.9
    return Image.fromarray(a.astype(np.uint8))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 017 · CARIBOU",fS,ACC)
    ctext(d,100,"Why do caribou never stop walking?",ft("DejaVuSans-Bold.ttf",50),WH)
    ctext(d,185,"Spring moves north. Fresh grass is the best food.",ft("DejaVuSans.ttf",34),GRY)
def caribou(d,x,y,e):
    col=(150,105,65) if e>0.35 else (120,95,75)
    d.ellipse([x-12,y-8,x+12,y+8],fill=col,outline=(70,45,25),width=2)
    d.ellipse([x-5,y-14,x+5,y-6],fill=(230,220,200))
    d.line([(x-4,y-14),(x-9,y-22)],fill=(240,230,210),width=2); d.line([(x+4,y-14),(x+9,y-22)],fill=(240,230,210),width=2)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,E,alive,food,front=fr[st]; y0=PY[k]
        im.paste(world(food,front),(X0,y0))
        if 0<front<H: d.text((X0+W-170,y0+front-34),"spring ↑",font=fs,fill=(255,255,255,200))
        for (x,y),e,a in zip(P,E,alive):
            if a: caribou(d,X0+x,y0+y,e)
            else: d.line([(X0+x-6,y0+y-6),(X0+x+6,y0+y+6)],fill=(90,90,95),width=3); d.line([(X0+x-6,y0+y+6),(X0+x+6,y0+y-6)],fill=(90,90,95),width=3)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["STAY HOME","FOLLOW THE GREEN"][k],font=fL,fill=WH if k==0 else CY)
        al,me=hist[st]; t=f"alive {int(al):2d}/80"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=CY if al>40 else RED)
        cy=y0+H+14; e=np.clip(me/1.5,0,1)
        d.rectangle([X0,cy,X0+W,cy+30],fill=(20,24,32)); d.rectangle([X0,cy,X0+W*e,cy+30],fill=ACC+(200,))
        d.text((X0+8,cy+40),"average energy",font=fs,fill=GRY)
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
            ctext(d,400,"Stay home: 0 of 80 survived",ft("DejaVuSans-Bold.ttf",48),RED)
            ctext(d,480,"Follow the green: 30–69 of 80",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["At home the grass gets old and runs out.","The walkers keep eating fresh grass","right at the edge of spring."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"Real caribou do this too:",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"they 'surf' the green wave north.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"Which animal should migrate next?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment one.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for n in (0,250,500): frame(n)[0].resize((540,960)).save(f"st{n}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
