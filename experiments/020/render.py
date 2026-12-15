import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720; N=12
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",40);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(4)
s=np.stack([np.clip(184+rng.normal(0,9,(H//10,W//10)),160,210),np.clip(150+rng.normal(0,9,(H//10,W//10)),125,175),np.clip(96+rng.normal(0,8,(H//10,W//10)),75,120)],-1)
DRY=Image.fromarray(s.astype(np.uint8)).resize((W,H),Image.BICUBIC); dd=ImageDraw.Draw(DRY)
for _ in range(10):
    x,y=rng.uniform(30,W-30),rng.uniform(30,H-30); dd.line([(x,y),(x,y+22)],fill=(90,70,40),width=4); dd.ellipse([x-30,y-12,x+30,y+6],fill=(120,130,60))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 020 · ELEPHANTS",fS,ACC)
    ctext(d,100,"Why do elephants follow the oldest female?",fT,WH)
    ctext(d,185,"A drought. The waterholes dry up one by one.",ft("DejaVuSans.ttf",34),GRY)
def elephant(d,x,y,a,big,alive):
    c=np.cos(a); sgn=1 if c>=0 else -1
    col=(150,150,158) if alive else (95,90,90)
    w,h=(32,20) if big else (24,15)
    if not alive:
        d.ellipse([x-w,y-h*0.6,x+w,y+h*0.6],fill=col); return
    d.ellipse([x-w,y-h,x+w,y+h],fill=col,outline=(80,80,88),width=2)
    hx=x+sgn*w*0.95; d.ellipse([hx-h*0.8,y-h*1.1,hx+h*0.8,y+h*0.4],fill=col,outline=(80,80,88),width=2)
    d.line([(hx+sgn*h*0.5,y),(hx+sgn*h*0.9,y+h*1.1)],fill=col,width=5)
    d.ellipse([hx-sgn*h*0.9-6,y-h*1.0,hx-sgn*h*0.9+6,y-h*0.1],fill=(170,165,175))
    for lx in (-w*0.6,-w*0.2,w*0.2,w*0.6): d.line([(x+lx,y+h*0.6),(x+lx,y+h*1.25)],fill=col,width=5)
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist,holes=RUNS[k]; C,off,alive,wet,th,goal=fr[st]; y0=PY[k]
        pan=DRY.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        for j,(hx,hy) in enumerate(holes):
            if wet[j]: dp.ellipse([hx-34,hy-20,hx+34,hy+20],fill=(60,140,200),outline=(30,90,140),width=3)
            else:
                dp.ellipse([hx-34,hy-20,hx+34,hy+20],fill=(150,115,75),outline=(110,80,50),width=2)
                for q in range(4): dp.line([(hx-20+q*12,hy-10),(hx-14+q*12,hy+10)],fill=(100,72,45),width=2)
        if goal>=0:
            gx,gy=holes[goal]; dp.line([(C[0],C[1]),(gx,gy)],fill=(255,255,255,70),width=3)
        A=0.0
        if st>0: pc=fr[st-1][0]; A=np.arctan2(C[1]-pc[1],C[0]-pc[0])
        for i in range(N):
            x,y=C+off[i]*1.8; elephant(dp,x,y,A,i==0 and k==1,alive[i])
        if k==1 and alive[0]:
            x,y=C+off[0]*1.8; dp.text((x-14,y-46),"★",font=ft("DejaVuSans.ttf",26),fill=ACC)
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["YOUNG LEADER","OLD MATRIARCH ★"][k],font=fL,fill=WH if k==0 else CY)
        al=int(hist[st]); t=f"alive {al:2d}/12"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=CY if al>6 else RED)
        cy=y0+H+14; m=float(np.max(th[alive])) if alive.any() else 1.0
        d.rectangle([X0,cy,X0+W,cy+30],fill=(20,24,32)); d.rectangle([X0,cy,X0+W*min(1,m),cy+30],fill=RED+(200,))
        d.text((X0+8,cy+40),f"thirst   ·   drought day {st//10+1}   ·   waterholes left {int(wet.sum())}",font=fs,fill=GRY)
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
            ctext(d,330,"RESULT (30 droughts each)",fS,ACC)
            ctext(d,400,"Young leader: herd survived 3 of 30",ft("DejaVuSans-Bold.ttf",44),RED)
            ctext(d,480,"Old matriarch: 8–12 of 12 every time",ft("DejaVuSans-Bold.ttf",44),CY)
        if f>45:
            for n,t in enumerate(["The young leader only finds water","she can see. The old matriarch","remembers the one that never dries."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,950,"Real herds with older matriarchs",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1015,"survive droughts better.",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1150,"Who's the 'old matriarch' in your family?",ft("DejaVuSans-Bold.ttf",42),ACC)
            ctext(d,1220,"Comment below.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1])
    if sys.argv[1]=="still":
        for n in (100,400): frame(n)[0].resize((540,960)).save(f"st{n}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
