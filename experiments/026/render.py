import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=int(os.environ.get("SEED","100"))
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",40);fL=ft("DejaVuSans-Bold.ttf",36);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(4)
s=np.stack([np.clip(188+rng.normal(0,9,(H//10,W//10)),160,212),np.clip(160+rng.normal(0,9,(H//10,W//10)),135,185),np.clip(98+rng.normal(0,8,(H//10,W//10)),75,120)],-1)
SAV=Image.fromarray(s.astype(np.uint8)).resize((W,H),Image.BICUBIC); ds=ImageDraw.Draw(SAV)
for _ in range(7):
    x,y=rng.uniform(40,W-40),rng.uniform(40,H-40)
    ds.line([(x,y),(x,y+30)],fill=(90,70,40),width=5); ds.ellipse([x-38,y-14,x+38,y+8],fill=(95,125,55))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 026 · ELEPHANTS VS LIONS",fS,ACC)
    ctext(d,100,"How do elephants protect their babies?",fT,WH)
    ctext(d,185,"8 adults, 4 calves, 3 hungry lions.",ft("DejaVuSans.ttf",34),GRY)
def elephant(d,x,y,big,sgn=1,alive=True):
    col=(150,150,158) if alive else (95,90,90)
    w,h=(26,17) if big else (15,10)
    if not alive: d.ellipse([x-w,y-h*0.6,x+w,y+h*0.6],fill=col); return
    d.ellipse([x-w,y-h,x+w,y+h],fill=col,outline=(80,80,88),width=2)
    hx=x+sgn*w*0.95; d.ellipse([hx-h*0.8,y-h*1.1,hx+h*0.8,y+h*0.4],fill=col,outline=(80,80,88),width=2)
    d.line([(hx+sgn*h*0.5,y),(hx+sgn*h*0.9,y+h*1.1)],fill=col,width=5 if big else 3)
    d.ellipse([hx-sgn*h*0.9-6,y-h*1.0,hx-sgn*h*0.9+6,y-h*0.1],fill=(170,165,175))
def lion(d,x,y,stunned):
    d.ellipse([x-24,y-13,x+24,y+13],fill=(215,150,60),outline=(120,70,20),width=3)
    d.ellipse([x+8,y-17,x+34,y+9],fill=(140,80,30)); d.ellipse([x+14,y-11,x+28,y+3],fill=(225,165,75))
    if stunned: d.text((x-30,y-44),"chased off",font=ft("DejaVuSans-Bold.ttf",18),fill=(255,255,255))
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; A,Cv,ca,LP,stun,rest=fr[st]; y0=PY[k]
        pan=SAV.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        prev=fr[max(0,st-1)]
        for i,(x,y) in enumerate(A):
            sg=1 if A[i,0]-prev[0][i,0]>=0 else -1
            elephant(dp,x,y,True,sg)
        for c,(x,y) in enumerate(Cv):
            sg=1 if Cv[c,0]-prev[1][c,0]>=0 else -1
            elephant(dp,x,y,False,sg,ca[c])
            if ca[c]: dp.ellipse([x-20,y-18,x+20,y+18],outline=CY+(160,),width=2)
        for l,(x,y) in enumerate(LP): lion(dp,x,y,stun[l]>0)
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["EVERYONE RUNS","ADULTS FORM A RING"][k],font=fL,fill=WH if k==0 else CY)
        n=int(hist[st]); t=f"calves lost {n}/4"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=RED if n else WH)
        cy=y0+H+14; d.text((X0,cy),("the calves are slower and fall behind" if k==0 else "big ones face out, calves in the middle"),font=fs,fill=GRY)
    return im,d
def enc(name,frames):
    tmp=name+".tmp.mp4"
    pr=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","26","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
    for im in frames: pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.rename(tmp,name)
def main():
    for f in range(NF): yield frame(f)[0]
def outro():
    last=frame(NF-1)[0].convert("RGBA")
    for f in range(180):
        im=Image.alpha_composite(last,Image.new("RGBA",last.size,(14,17,23,min(240,f*12)))); d=ImageDraw.Draw(im); header(d)
        if f>8:
            ctext(d,330,"RESULT (3 groups of 10 runs)",fS,ACC)
            ctext(d,400,"Running: 1.6–2.8 calves lost per run",ft("DejaVuSans-Bold.ttf",46),RED)
            ctext(d,480,"Ring: 0 calves lost in all 30 runs",ft("DejaVuSans-Bold.ttf",46),CY)
        if f>45:
            for n,t in enumerate(["Lions go for the calves, not the adults.","In a ring, every way in passes","right next to an angry adult."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"Real elephants (and musk oxen)",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1015,"form rings like this.",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1150,"Which animal has the best defence?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment one.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for q in (100,400): frame(q)[0].resize((540,960)).save(f"st{q}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
