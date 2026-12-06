import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, HIVE, SITES, QUAL, SR
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
STARS=[2,3,1,2,5]
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GR=(130,135,145);BEE=(255,205,40);SCOUT=(255,140,40);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",56);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",32);fs=ft("DejaVuSansMono.ttf",28);fst=ft("DejaVuSans.ttf",26)
X0=90; PY=[320,1110]
rng=np.random.default_rng(7)
g=np.stack([np.clip(34+rng.normal(0,5,(H//10,W//10)),20,50),np.clip(70+rng.normal(0,9,(H//10,W//10)),50,95),np.clip(38+rng.normal(0,5,(H//10,W//10)),25,55)],-1)
meadow=Image.fromarray(g.astype(np.uint8)).resize((W,H),Image.BICUBIC); dm=ImageDraw.Draw(meadow)
for _ in range(160):
    x,y=rng.uniform(0,W),rng.uniform(0,H); c=[(240,240,250),(250,160,200),(200,170,255),(255,230,120)][rng.integers(4)]
    dm.ellipse([x-2,y-2,x+2,y+2],fill=c)
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 012 · BEE SWARM",fS,ACC)
    ctext(d,100,"How does a swarm pick a home?",fT,WH)
    ctext(d,185,"Same bees, same 5 spots. Only one spot is great.",ft("DejaVuSans.ttf",34),GR)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,ch,tgo=RUNS[k]; P,state,site,swarm,chosen,counts=fr[st]; y0=PY[k]
        im.paste(meadow,(X0,y0))
        for j,(sx,sy) in enumerate(SITES):
            best=STARS[j]==5; col=(255,215,80) if best else (150,110,70)
            d.rounded_rectangle([X0+sx-SR,y0+sy-SR,X0+sx+SR,y0+sy+SR],8,fill=(60,40,25,230),outline=col,width=4 if best else 2)
            t="★"*STARS[j]; d.text((X0+sx-d.textlength(t,font=fst)/2,y0+sy-SR-32),t,font=fst,fill=col)
            if k==1 and chosen<0 and counts[j]>0:
                t=f"{counts[j]}"; d.text((X0+sx-d.textlength(t,font=fC)/2,y0+sy-18),t,font=fC,fill=WH)
        for x,y in swarm: d.ellipse([X0+x-3,y0+y-3,X0+x+3,y0+y+3],fill=BEE)
        for (x,y),s in zip(P,state):
            if s==0: continue
            r=5 if s==3 and (f//3)%2 else 4
            d.ellipse([X0+x-r,y0+y-r,X0+x+r,y0+y+r],fill=CY if s==3 else SCOUT)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["FIRST FIND WINS","SCOUTS DEBATE"][k],font=fL,fill=WH if k==0 else CY)
        if chosen<0: t="searching..."; c=GR
        else: t="moving in: "+"★"*STARS[chosen]; c=ACC if STARS[chosen]==5 else RED
        d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=c)
        cy=y0+H+14
        if k==1: d.text((X0,cy),"cyan = dancing scout · number = scouts at spot",font=fs,fill=GR)
        else: d.text((X0,cy),"orange = scout · yellow = swarm",font=fs,fill=GR)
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
            ctext(d,400,"First find: best home 0/30",ft("DejaVuSans-Bold.ttf",48),WH)
            ctext(d,480,"Debate: best home 18/30",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["Scouts dance longer for better spots,","and bad-spot dancers quit sooner.","3 groups of 10 runs: 5, 5 and 8 wins."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH if n<2 else CY)
        if f>100:
            ctext(d,950,"But the debate took",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1015,"about 7x longer.",ft("DejaVuSans-Bold.ttf",48),CY)
            ctext(d,1150,"Would you decide fast or right?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment FAST or RIGHT.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GR)
        yield im.convert("RGB")
if __name__=="__main__":
    print([(r[1],r[2]) for r in RUNS])
    if sys.argv[1]=="still":
        for n in (0,300,620): frame(n)[0].resize((540,960)).save(f"st{n}.png")
        list(outro())[-1].resize((540,960)).save("st_out.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
