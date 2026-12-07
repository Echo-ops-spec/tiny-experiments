import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, SEA, NEST
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GR=(130,135,145);TUR=(60,140,70);RED=(255,90,90);GULL=(245,245,245)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(3)
def beach(t):
    a=np.zeros((H//8,W//8,3))
    a[...]= [214,190,140]; a+=rng.normal(0,0,(1,1,1))
    sand=np.asarray(Image.fromarray(np.clip(a+np.random.default_rng(1).normal(0,7,a.shape),0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).copy()
    return sand
SAND=beach(0)
yy=np.arange(H)[:,None]; xx=np.arange(W)[None,:]
def world(t):
    a=SAND.copy().astype(np.float32)
    wave=SEA+6*np.sin(xx/45+t*0.08)+4*np.sin(xx/17-t*0.05)
    water=yy>=wave
    depth=np.clip((yy-wave)/120,0,1)
    col=np.stack([40-20*depth,150-60*depth,190-40*depth],-1)
    a=np.where(water[...,None],col,a)
    foam=(np.abs(yy-wave)<3)
    a=np.where(foam[...,None],np.array([245,245,240.]),a)
    return Image.fromarray(a.astype(np.uint8))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 013 · SEA TURTLES",fS,ACC)
    ctext(d,100,"Is it safer to hatch together?",fT,WH)
    ctext(d,185,"120 baby turtles, 4 hungry gulls. Run to the sea!",ft("DejaVuSans.ttf",34),GR)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,S,GP,GA,busy=fr[st]; y0=PY[k]
        im.paste(world(st),(X0,y0))
        nx,ny=NEST; d.ellipse([X0+nx-34,y0+ny-20,X0+nx+34,y0+ny+20],fill=(150,120,80,200))
        for (x,y),s in zip(P,S):
            if s==1 or (s==2 and y<SEA+40):
                d.ellipse([X0+x-6,y0+y-5,X0+x+6,y0+y+5],fill=TUR); d.ellipse([X0+x-2,y0+y+3,X0+x+2,y0+y+8],fill=(90,170,90))
        for (x,y),a,b in zip(GP,GA,busy):
            d.ellipse([X0+x-14,y0+y+18,X0+x+14,y0+y+26],fill=(0,0,0,50))
            fl=8*np.sin(st*0.5)
            d.line([(X0+x-22,y0+y-6-fl),(X0+x,y0+y+2),(X0+x+22,y0+y-6-fl)],fill=GULL,width=6)
            d.ellipse([X0+x-5,y0+y-3,X0+x+5,y0+y+7],fill=GULL)
            if b>0: d.ellipse([X0+x-5,y0+y+6,X0+x+5,y0+y+14],fill=TUR)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["ONE BY ONE","ALL AT ONCE"][k],font=fL,fill=WH if k==0 else CY)
        sf,ea=hist[st]
        t=f"safe {sf:3d}"; t2=f"eaten {ea:3d}"
        x2=X0+W-d.textlength(t2,font=fC); d.text((x2,y0-46),t2,font=fC,fill=RED)
        d.text((x2-30-d.textlength(t,font=fC),y0-46),t,font=fC,fill=CY)
        cy=y0+H+12; d.rectangle([X0,cy,X0+W,cy+40],fill=(20,24,32))
        d.rectangle([X0,cy,X0+W*sf/120,cy+40],fill=CY+(200,)); d.rectangle([X0+W-W*ea/120,cy,X0+W,cy+40],fill=RED+(200,))
        d.text((X0+8,cy+52),["turtles leave the nest over 15 seconds","all turtles leave in the first 2 seconds"][k],font=fs,fill=GR)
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
            ctext(d,400,"One by one: 75–81 of 120 safe",ft("DejaVuSans-Bold.ttf",48),WH)
            ctext(d,480,"All at once: 105–108 of 120 safe",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["A gull needs time to eat each catch.","When everyone runs at once, the gulls","are still busy while the rest escape."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"Eaten: about 42 vs 13.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"3x fewer, same gulls.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"Would you run first, or wait for the crowd?",ft("DejaVuSans-Bold.ttf",40),ACC)
            ctext(d,1220,"Comment FIRST or CROWD.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GR)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for n in (0,200,500): frame(n)[0].resize((540,960)).save(f"st{n}.png")
        list(outro())[-1].resize((540,960)).save("st_out.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
