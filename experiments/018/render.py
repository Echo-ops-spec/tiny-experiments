import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H
SEED=100
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
def chases(fr):
    out=[];c=0;prev=None
    for f in fr:
        m,tg=f[5],f[6]
        if m=='chase' and tg!=prev and 0<=tg<20: c+=1
        prev=tg if m=='chase' else None
        out.append(c)
    return out
CH=[chases(r[0]) for r in RUNS]
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",46);fL=ft("DejaVuSans-Bold.ttf",38);fC=ft("DejaVuSansMono-Bold.ttf",30);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(6)
s=np.stack([np.clip(196+rng.normal(0,9,(H//10,W//10)),170,220),np.clip(170+rng.normal(0,9,(H//10,W//10)),145,195),np.clip(100+rng.normal(0,8,(H//10,W//10)),80,125)],-1)
SAV=Image.fromarray(s.astype(np.uint8)).resize((W,H),Image.BICUBIC); ds=ImageDraw.Draw(SAV)
for _ in range(7):
    x,y=rng.uniform(40,W-40),rng.uniform(40,H-40)
    ds.line([(x,y),(x,y+30)],fill=(90,70,40),width=5); ds.ellipse([x-38,y-14,x+38,y+8],fill=(95,125,55))
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 018 · GAZELLES",fS,ACC)
    ctext(d,100,"Why do gazelles jump in front of lions?",fT,WH)
    ctext(d,185,"Half are fast, half are slow. Bottom: the fast ones jump.",ft("DejaVuSans.ttf",32),GRY)
def gazelle(d,x,y,a,strong,jump,st):
    h=abs(np.sin(st*0.35+x*0.05))*22 if jump else 0
    if h: d.ellipse([x-11,y+4,x+11,y+10],fill=(0,0,0,60))
    y=y-h; c,s_=np.cos(a),np.sin(a); L=13 if strong else 11
    col=(196,140,80) if strong else (170,130,90)
    d.ellipse([x-L,y-7,x+L,y+7],fill=col,outline=(90,60,30),width=2)
    d.line([(x-L+3,y+1),(x+L-3,y+1)],fill=(60,40,25),width=2)
    hx,hy=x+(L+2)*c,y-4; d.ellipse([hx-5,hy-5,hx+5,hy+5],fill=col)
    d.line([(hx,hy-4),(hx-2,hy-14)],fill=(40,30,20),width=2); d.line([(hx+2,hy-4),(hx+3,hy-14)],fill=(40,30,20),width=2)
    if jump: d.text((x-5,y-38),"!",font=ft("DejaVuSans-Bold.ttf",26),fill=(255,255,255))
def lion(d,x,y,a):
    c,s_=np.cos(a),np.sin(a)
    d.ellipse([x-30,y-16,x+30,y+16],fill=(215,150,60),outline=(120,70,20),width=3)
    hx,hy=x+28*c,y+28*s_
    d.ellipse([hx-21,hy-21,hx+21,hy+21],fill=(140,80,30)); d.ellipse([hx-12,hy-12,hx+12,hy+12],fill=(225,165,75))
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,hist=RUNS[k]; P,alive,stot,L,LA,mode,tgt=fr[st]; y0=PY[k]
        im.paste(SAV,(X0,y0))
        for i,((x,y),a) in enumerate(zip(P,alive)):
            if not a: d.ellipse([X0+x-10,y0+y-5,X0+x+10,y0+y+5],fill=(130,40,30,200)); continue
            ang=0.0
            gazelle(d,X0+x,y0+y,ang,i<20,bool(stot[i]),st)
            if mode=='chase' and i==tgt: d.ellipse([X0+x-22,y0+y-22,X0+x+22,y0+y+22],outline=RED,width=4)
        lion(d,X0+L[0],y0+L[1],LA)
        if mode=='rest': d.text((X0+L[0]-30,y0+L[1]-50),"tired",font=fs,fill=WH)
        if mode=='eat': d.text((X0+L[0]-30,y0+L[1]-50),"eating",font=fs,fill=WH)
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["NO JUMPING","FAST ONES JUMP"][k],font=fL,fill=WH if k==0 else CY)
        meals=int(hist[st,0]+hist[st,1]); t=f"lion's meals {meals}"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=ACC)
        cy=y0+H+14; t=f"fast gazelles chased: {CH[k][st]}"
        d.text((X0,cy),t,font=ft("DejaVuSansMono-Bold.ttf",32),fill=WH if k==0 else CY)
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
            ctext(d,400,"Fast gazelles chased: 1–5 vs 0–1",ft("DejaVuSans-Bold.ttf",46),WH)
            ctext(d,480,"Lion's meals: 1–4 vs 2–5",ft("DejaVuSans-Bold.ttf",46),CY)
        if f>45:
            for n,t in enumerate(["The jump means: \"I'm too fast, don't bother.\"","The lion stops wasting energy on them","and catches more of the slow ones."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",42),WH)
        if f>100:
            ctext(d,950,"The signal helps the fast gazelle",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1015,"AND the lion. The slow ones pay.",ft("DejaVuSans-Bold.ttf",46),RED)
            ctext(d,1150,"Should a slow gazelle fake the jump?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1220,"Comment YES or NO.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1350,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][-1],RUNS[1][1][-1],CH[0][-1],CH[1][-1])
    if sys.argv[1]=="still":
        for n in (40,200,450): frame(n)[0].resize((540,960)).save(f"st{n}.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
