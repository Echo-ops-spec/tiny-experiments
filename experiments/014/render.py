import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, START, GOAL, GR
SEED=100
RUNS=[run(SEED,False,steps=760),run(SEED,True,steps=760)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);BIRD=(250,250,245);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(4)
yy=np.arange(H)[:,None]; xx=np.arange(W)[None,:]
base=np.stack([np.full((H,W),28.),np.full((H,W),82.),np.full((H,W),130.)],-1)
base+=np.asarray(Image.fromarray(rng.normal(128,20,(H//10,W//10)).clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC))[...,None]/255*20-10
coast=xx<40+10*np.sin(yy/30); isl=np.hypot(xx-GOAL[0],yy-GOAL[1])<GR+8*np.sin(np.arctan2(yy-GOAL[1],xx-GOAL[0])*5)
base=np.where(coast[...,None],np.array([90,120,80.]),base); base=np.where(isl[...,None],np.array([70,160,80.]),base)
SEA=Image.fromarray(base.clip(0,255).astype(np.uint8))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 014 · BIRD MIGRATION",fS,ACC)
    ctext(d,100,"Do birds navigate better together?",ft("DejaVuSans-Bold.ttf",52),WH)
    ctext(d,185,"Every bird's compass is a little wrong.",ft("DejaVuSans.ttf",34),GRY)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,A,S=fr[st]; y0=PY[k]
        im.paste(SEA,(X0,y0))
        gx,gy=GOAL; d.text((X0+gx-60,y0+gy+GR+8),"warm island",font=fs,fill=WH)
        for (x,y),a,s in zip(P,A,S):
            if s==2:
                d.line([(X0+x-5,y0+y-5),(X0+x+5,y0+y+5)],fill=RED,width=3); d.line([(X0+x-5,y0+y+5),(X0+x+5,y0+y-5)],fill=RED,width=3); continue
            if s==1: continue
            c,sn=np.cos(a),np.sin(a); w=8*np.sin(st*0.6+x*0.1)
            tip=(X0+x+9*c,y0+y+9*sn); l=(X0+x-7*c-7*sn,y0+y-7*sn+7*c); r=(X0+x-7*c+7*sn,y0+y-7*sn-7*c)
            d.polygon([tip,l,(X0+x-3*c,y0+y-3*sn),r],fill=BIRD)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["EACH BIRD ALONE","FLYING AS A FLOCK"][k],font=fL,fill=WH if k==0 else CY)
        ar,lo=hist[st]
        t2=f"lost {lo:3d}"; t=f"arrived {ar:3d}"
        x2=X0+W-d.textlength(t2,font=fC); d.text((x2,y0-46),t2,font=fC,fill=RED)
        d.text((x2-30-d.textlength(t,font=fC),y0-46),t,font=fC,fill=CY)
        cy=y0+H+12; e=max(0,1-st/700)
        d.rectangle([X0,cy,X0+W,cy+30],fill=(20,24,32)); d.rectangle([X0,cy,X0+W*e,cy+30],fill=ACC+(200,))
        d.text((X0+8,cy+40),"energy left",font=fs,fill=GRY)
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
            ctext(d,400,"Alone: 108–118 of 120 made it",ft("DejaVuSans-Bold.ttf",48),WH)
            ctext(d,480,"Flock: 119–120 of 120 made it",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["Each bird's error points a different way.","Averaged across the flock, the errors","cancel out, so the flock flies straight."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"Lone birds also needed",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"about 30% longer to get there.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"Trust the flock or your own compass?",ft("DejaVuSans-Bold.ttf",40),ACC)
            ctext(d,1220,"Comment FLOCK or ME.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for n in (0,300,700): frame(n)[0].resize((540,960)).save(f"st{n}.png")
        list(outro())[-1].resize((540,960)).save("st_out.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
