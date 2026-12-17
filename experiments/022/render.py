import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, BURROWS
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",46);fL=ft("DejaVuSans-Bold.ttf",36);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(21)
s=np.stack([np.clip(214+rng.normal(0,8,(H//10,W//10)),190,235),np.clip(168+rng.normal(0,8,(H//10,W//10)),145,190),np.clip(110+rng.normal(0,8,(H//10,W//10)),90,130)],-1)
SAND=Image.fromarray(s.astype(np.uint8)).resize((W,H),Image.BICUBIC); ds=ImageDraw.Draw(SAND)
for _ in range(18):
    x,y=rng.uniform(20,W-20),rng.uniform(20,H-20); ds.ellipse([x-14,y-8,x+14,y+8],fill=(120,140,70))
for bx,by in BURROWS: ds.ellipse([bx-20,by-11,bx+20,by+11],fill=(70,45,25)); ds.ellipse([bx-26,by-15,bx+26,by+15],outline=(150,110,70),width=3)
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 022 · MEERKATS",fS,ACC)
    ctext(d,100,"Is it worth having a lookout?",fT,WH)
    ctext(d,185,"14 meerkats dig for food. An eagle keeps attacking.",ft("DejaVuSans.ttf",32),GRY)
def meerkat(d,x,y,up=False,col=(200,160,105)):
    k=1.7; h=(16 if up else 11)*k
    d.ellipse([x-6*k,y-h,x+6*k,y+h*0.6],fill=col,outline=(110,80,45),width=2)
    d.ellipse([x-5*k,y-h-9*k,x+5*k,y-h+1*k],fill=col,outline=(110,80,45),width=2)
    d.ellipse([x-3*k,y-h-6*k,x-1*k,y-h-4*k],fill=(30,20,10)); d.ellipse([x+1*k,y-h-6*k,x+3*k,y-h-4*k],fill=(30,20,10))
def eagle(d,x,y,a,st):
    c,s_=np.cos(a),np.sin(a); px,py=-s_,c; fl=np.sin(st*0.5)*10
    d.ellipse([x-22,y+26,x+22,y+36],fill=(0,0,0,60))
    wl=[(x,y),(x+46*px-10*c,y+46*py-10*s_+fl),(x+20*px-22*c,y+20*py-22*s_)]
    wr=[(x,y),(x-46*px-10*c,y-46*py-10*s_+fl),(x-20*px-22*c,y-20*py-22*s_)]
    d.polygon(wl,fill=(80,55,35),outline=(40,25,15)); d.polygon(wr,fill=(80,55,35),outline=(40,25,15))
    d.line([(x+18*c,y+18*s_),(x-18*c,y-18*s_)],fill=(80,55,35),width=12)
    d.ellipse([x+16*c-7,y+16*s_-7,x+16*c+7,y+16*s_+7],fill=(240,240,235)); d.ellipse([x+22*c-3,y+22*s_-3,x+22*c+3,y+22*s_+3],fill=(240,190,40))
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,alive,hide,E,EA,alarm=fr[st]; y0=PY[k]
        pan=SAND.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        if k==1:
            mx,my=450,280; dp.ellipse([mx-28,my-6,mx+28,my+16],fill=(170,130,85))
        for i,((x,y),a) in enumerate(zip(P,alive)):
            if not a: continue
            if hide[i]>1: dp.ellipse([x-8,y-13,x+8,y+2],fill=(200,160,105),outline=(110,80,45),width=2); continue
            if k==1 and i==0:
                meerkat(dp,x,y-6,True,(220,175,115)); dp.text((x-8,y-80),"★",font=ft("DejaVuSans.ttf",24),fill=ACC)
                if alarm: dp.text((x+16,y-84),"!",font=ft("DejaVuSans-Bold.ttf",34),fill=RED)
            else: meerkat(dp,x,y,hide[i]==1)
        if E is not None: eagle(dp,E[0],E[1],EA,st)
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["NO LOOKOUT","ONE LOOKOUT ★"][k],font=fL,fill=WH if k==0 else CY)
        kl,fo=hist[st]; t=f"lost {int(kl)}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=RED if kl>0 else WH)
        cy=y0+H+14; d.rectangle([X0,cy,X0+W,cy+30],fill=(20,24,32)); d.rectangle([X0,cy,X0+W*min(1,fo/130),cy+30],fill=(120,190,80,220))
        d.text((X0+8,cy+40),f"food found {fo:.0f}",font=fs,fill=GRY)
    return im,d
def enc(name,frames):
    tmp=name+".tmp.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","25","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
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
            ctext(d,400,"No lookout: 4–5 of 14 lost",ft("DejaVuSans-Bold.ttf",48),RED)
            ctext(d,480,"One lookout: 0–2 of 14 lost",ft("DejaVuSans-Bold.ttf",48),CY)
        if f>45:
            for n,t in enumerate(["The lookout stands high and sees","the eagle early. One alarm call,","and everyone runs for the burrows."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"The price: about 25% less food,",ft("DejaVuSans-Bold.ttf",46),ACC)
            ctext(d,1015,"they hide more, and the lookout never eats.",ft("DejaVuSans-Bold.ttf",40),ACC)
            ctext(d,1150,"Would you take a turn as the lookout?",ft("DejaVuSans-Bold.ttf",42),ACC)
            ctext(d,1220,"Comment YES or NO.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        fr=RUNS[0][0]; n=next(i for i,x in enumerate(fr) if x[3] is not None)
        for q in (int(n*(NF-1)/(STEPS-1))+15,400): frame(q)[0].resize((540,960)).save(f"st{q}.png"); print(q)
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
