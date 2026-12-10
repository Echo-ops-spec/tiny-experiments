import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, BG
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BGC=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]; CH=100
LEAF=Image.fromarray(BG.astype(np.uint8))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 016 · CAMOUFLAGE",fS,ACC)
    ctext(d,100,"Can you watch evolution happen?",fT,WH)
    ctext(d,185,"120 bugs, random colours. Babies look like parents.",ft("DejaVuSans.ttf",34),GRY)
def bird(d,x,y,a):
    c,s=np.cos(a),np.sin(a); px=-s; py=c
    d.ellipse([x-14+6,y-8+24,x+14+6,y+8+24],fill=(0,0,0,70))
    pts=[(x+18*c,y+18*s),(x+26*px-6*c,y+26*py-6*s),(x-10*c,y-10*s),(x-26*px-6*c,y-26*py-6*s)]
    d.polygon(pts,fill=(35,30,30)); d.ellipse([x+12*c-4,y+12*s-4,x+12*c+4,y+12*s+4],fill=(250,190,40))
def frame(f):
    im=Image.new("RGB",(1080,1920),BGC); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist,_=RUNS[k]; P,G,born,bpos,t=fr[st]; y0=PY[k]
        im.paste(LEAF,(X0,y0))
        for (x,y),g,b in zip(P,G,born):
            al=int(255*min(1,(t-b)/8+0.15)) if t>=b else 255
            c=tuple(int(v) for v in g); o=tuple(int(v*0.75) for v in g)
            d.ellipse([X0+x-9,y0+y-7,X0+x+9,y0+y+7],fill=c+(al,),outline=o+(al,),width=2)
            d.ellipse([X0+x+6,y0+y-3,X0+x+11,y0+y+3],fill=o+(al,))
        for (bx,by),tg in bpos:
            tx,ty=P[tg]; a=np.arctan2(ty-by,tx-bx); bird(d,X0+bx,y0+by,a)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["NO BIRDS","HUNGRY BIRDS"][k],font=fL,fill=WH if k==0 else CY)
        gen=(st+1)/2/120; t2=f"generation {gen:.1f}"; d.text((X0+W-d.textlength(t2,font=fC),y0-46),t2,font=fC,fill=ACC)
        cy=y0+H+12; d.rectangle([X0,cy,X0+W,cy+CH],fill=(20,24,32))
        hh=100*hist[:st+1]/hist[0]; xs=X0+np.arange(len(hh))*W/STEPS
        if len(hh)>1:
            if k==1:
                ho=100*RUNS[0][1][:st+1]/RUNS[0][1][0]; d.line(list(zip(xs,cy+CH-np.clip(ho,0,130)/130*CH)),fill=WH+(90,),width=2)
            d.line(list(zip(xs,cy+CH-np.clip(hh,0,130)/130*CH)),fill=CY if k else WH,width=4)
        d.text((X0,cy+CH+8),f"how easy to spot: {hh[-1]:.0f}%",font=ft("DejaVuSansMono-Bold.ttf",30),fill=CY if k else WH)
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
            ctext(d,330,"RESULT (30 runs each, ~4.5 generations)",ft("DejaVuSansMono-Bold.ttf",32),ACC)
            ctext(d,400,"No birds: 84–124% as easy to spot",ft("DejaVuSans-Bold.ttf",46),WH)
            ctext(d,480,"Hungry birds: only 27–40%",ft("DejaVuSans-Bold.ttf",46),CY)
        if f>45:
            for n,t in enumerate(["Nobody designed the green bugs.","Birds just ate the bright ones first,","and the survivors had the babies."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"That's natural selection",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"in 24 seconds.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"How many bugs did you spot at the end?",ft("DejaVuSans-Bold.ttf",42),ACC)
            ctext(d,1220,"Comment a number.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1]/RUNS[0][1][0],RUNS[1][1][-1]/RUNS[1][1][0])
    if sys.argv[1]=="still":
        for n in (0,700): frame(n)[0].resize((540,960)).save(f"st{n}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
