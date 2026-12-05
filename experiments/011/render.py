import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, NEST, FOODS, FR, C
SEED=1
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GR=(130,135,145);ANT=(245,225,200);CAR=(255,210,40);FOOD=(120,220,90);NESTC=(150,95,55)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]; CH=110; YMAX=520
rng=np.random.default_rng(5)
soil=np.stack([np.clip(48+rng.normal(0,6,(H//8,W//8)),30,70),np.clip(36+rng.normal(0,5,(H//8,W//8)),22,55),np.clip(26+rng.normal(0,4,(H//8,W//8)),14,40)],-1)
soil=np.asarray(Image.fromarray(soil.astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)
def world(ph):
    a=soil.copy()
    if ph is not None:
        g=np.clip(ph/2.5,0,1)**0.6
        g=np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float32)[...,None]/255
        a=a*(1-g*0.85)+np.array(CY,np.float32)*g*0.85
    return Image.fromarray(a.astype(np.uint8))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 011 · ANT COLONY",fS,ACC)
    ctext(d,100,"Can ants find food with no map?",fT,WH)
    ctext(d,185,"Same 260 ants. Bottom ones leave a scent trail.",ft("DejaVuSans.ttf",34),GR)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,car,stock,ph=fr[st]; y0=PY[k]
        im.paste(world(ph),(X0,y0))
        for (fx,fy),s in zip(FOODS,stock):
            r=FR*np.sqrt(max(s,0)/300)
            if r>1: d.ellipse([X0+fx-r,y0+fy-r,X0+fx+r,y0+fy+r],fill=FOOD+(230,))
            d.ellipse([X0+fx-FR,y0+fy-FR,X0+fx+FR,y0+fy+FR],outline=FOOD+(90,),width=2)
        nx,ny=NEST; d.ellipse([X0+nx-22,y0+ny-22,X0+nx+22,y0+ny+22],fill=NESTC,outline=(200,140,90),width=3)
        for (x,y),c in zip(P,car):
            if c: d.ellipse([X0+x-4,y0+y-4,X0+x+4,y0+y+4],fill=CAR)
            else: d.ellipse([X0+x-3,y0+y-3,X0+x+3,y0+y+3],fill=ANT)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["NO TRAILS","SCENT TRAILS"][k],font=fL,fill=WH if k==0 else CY)
        t=f"food home {hist[st]:3d}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=CAR)
        cy=y0+H+12; d.rectangle([X0,cy,X0+W,cy+CH],fill=(20,24,32))
        hh=hist[:st+1]
        if len(hh)>1:
            xs=X0+np.arange(len(hh))*W/STEPS
            if k==1:
                ho=RUNS[0][1][:st+1]; d.line(list(zip(xs,cy+CH-ho/YMAX*CH)),fill=WH+(90,),width=2)
            d.line(list(zip(xs,cy+CH-hh/YMAX*CH)),fill=CAR,width=4)
        d.text((X0+8,cy+4),"food collected",font=fs,fill=GR)
    return im,d
def enc(name,frames):
    tmp=name+".tmp.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","23","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for im in frames: pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.rename(tmp,name)
def main():
    for f in range(NF): yield frame(f)[0]
A,B=RUNS[0][1][-1],RUNS[1][1][-1]
def outro():
    last=frame(NF-1)[0].convert("RGBA")
    for f in range(180):
        im=Image.alpha_composite(last,Image.new("RGBA",last.size,(14,17,23,min(240,f*12)))); d=ImageDraw.Draw(im); header(d)
        if f>8:
            ctext(d,330,"RESULT",fS,ACC)
            ctext(d,400,f"No trails: {A} food",ft("DejaVuSans-Bold.ttf",48),WH)
            ctext(d,480,f"Scent trails: {B} food ({B/A:.1f}x)",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["No leader. No map. Each ant just","follows the strongest smell ahead.","Tested 3 random worlds: 3.2–3.4x every time."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH if n<2 else CY)
        if f>100:
            ctext(d,950,"The trail fades, so empty",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"food sources get forgotten.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"Should the scent fade faster or slower?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment FAST or SLOW.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GR)
        yield im.convert("RGB")
if __name__=="__main__":
    print(A,B)
    if sys.argv[1]=="still":
        frame(0)[0].save("st0.png"); frame(450)[0].save("st1.png"); list(outro())[-1].save("st_out.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
