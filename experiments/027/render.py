import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
from sim import run, W, H, RT, RB
SEED=int(os.environ.get("SEED","100"))
RUNS=[run(SEED,False),run(SEED,True)]
STEPS=len(RUNS[0][0]); NF=720
F="/usr/share/fonts/truetype/dejavu/"
def ft(n,s): return ImageFont.truetype(F+n,s)
BG=(14,17,23);ACC=(255,184,0);CY=(64,224,208);WH=(235,235,228);GRY=(130,135,145);RED=(255,90,90)
fS=ft("DejaVuSansMono-Bold.ttf",38);fT=ft("DejaVuSans-Bold.ttf",44);fL=ft("DejaVuSans-Bold.ttf",36);fC=ft("DejaVuSansMono-Bold.ttf",28);fs=ft("DejaVuSansMono.ttf",28)
X0=90; PY=[320,1110]
rng=np.random.default_rng(4)
def noise(base,sd): return np.clip(np.array(base)[None,None,:]+rng.normal(0,sd,(H//10,W//10,1)),0,255)
land=noise((180,160,100),9); 
img=Image.fromarray(land.astype(np.uint8)).resize((W,H),Image.BICUBIC)
riv=Image.fromarray(noise((60,110,140),7).astype(np.uint8)).resize((W,RB-RT),Image.BICUBIC)
img.paste(riv,(0,RT)); BASE=img; d0=ImageDraw.Draw(BASE)
for y in (RT,RB): d0.line([(0,y),(W,y)],fill=(120,100,60),width=6)
for _ in range(40):
    x=rng.uniform(0,W); y=rng.uniform(RT+15,RB-15); d0.line([(x,y),(x+rng.uniform(20,50),y)],fill=(110,160,185),width=2)
def ctext(d,y,t,f,c): d.text(((1080-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def header(d):
    ctext(d,40,"EXPERIMENT 027 · RIVER CROSSING",fS,ACC)
    ctext(d,100,"Should wildebeest cross together?",fT,WH)
    ctext(d,185,"24 wildebeest, 3 crocodiles in the river.",ft("DejaVuSans.ttf",34),GRY)
def gnu(d,x,y,inw):
    col=(70,62,55)
    if inw: d.ellipse([x-17,y-7,x+17,y+9],fill=(140,185,205))
    d.ellipse([x-9,y-14,x+9,y+12],fill=col,outline=(35,30,28),width=2)
    d.ellipse([x-6,y+6,x+6,y+20],fill=(50,44,40))
    d.line([(x-6,y+9),(x-13,y+4)],fill=(220,215,200),width=3); d.line([(x+6,y+9),(x+13,y+4)],fill=(220,215,200),width=3)
def croc(d,x,y,eat):
    c=(60,95,45)
    d.ellipse([x-30,y-8,x+30,y+8],fill=c,outline=(30,50,25),width=2)
    d.polygon([(x+28,y-5),(x+48,y-2),(x+48,y+2),(x+28,y+5)],fill=c)
    d.polygon([(x-28,y-5),(x-50,y),(x-28,y+5)],fill=c)
    d.ellipse([x+26,y-9,x+32,y-3],fill=(230,220,90))
    if eat: d.text((x-30,y-36),"eating",font=ft("DejaVuSans-Bold.ttf",20),fill=(255,255,255))
def frame(f):
    im=Image.new("RGB",(1080,1920),BG); d=ImageDraw.Draw(im,"RGBA"); header(d)
    st=min(int(round(f*(STEPS-1)/(NF-1))),STEPS-1)
    for k in range(2):
        fr,(hist,hc)=RUNS[k]; P,alive,CP,cr,act=fr[st]; y0=PY[k]
        pan=BASE.copy(); dp=ImageDraw.Draw(pan,"RGBA")
        for i,(x,y) in enumerate(P):
            if alive[i]: gnu(dp,x,y,RT<y<RB)
        for c,(x,y) in enumerate(CP): croc(dp,x+(c-1)*28,y+(c-1)*24,cr[c]>0)
        im.paste(pan,(X0,y0))
        d.rectangle([X0-2,y0-2,X0+W+1,y0+H+1],outline=(255,255,255,40),width=2)
        d.text((X0,y0-50),["ONE AT A TIME","ALL TOGETHER"][k],font=fL,fill=WH if k==0 else CY)
        n=int(hist[st]); t=f"lost {n} · safe {hc[st]}/24"; d.text((X0+W-d.textlength(t,font=fC),y0-46),t,font=fC,fill=RED if n else WH)
        d.text((X0,y0+H+14),("crocodiles finish eating, then hunt again" if k==0 else "a crocodile can only eat one at a time"),font=fs,fill=GRY)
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
            ctext(d,400,"One at a time: 7.0–7.3 of 24 lost",ft("DejaVuSans-Bold.ttf",46),RED)
            ctext(d,480,"All together: 3 of 24 lost, every run",ft("DejaVuSans-Bold.ttf",44),CY)
        if f>45:
            for n,t in enumerate(["Each crocodile grabs one, then it is","busy eating while the rest get across."]):
                ctext(d,650+n*72,t,ft("DejaVuSans.ttf",44),WH)
        if f>100:
            ctext(d,900,"Real wildebeest herds plunge in",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,965,"all at once at the Mara River.",ft("DejaVuSans-Bold.ttf",46),CY)
            ctext(d,1110,"Would you jump first, middle or last?",ft("DejaVuSans-Bold.ttf",44),ACC)
            ctext(d,1180,"Comment one.",ft("DejaVuSans.ttf",50),WH)
            ctext(d,1310,"Subscribe for tomorrow's experiment",ft("DejaVuSans-Bold.ttf",44),GRY)
        yield im.convert("RGB")
if __name__=="__main__":
    print(RUNS[0][1][0][-1],RUNS[1][1][0][-1])
    if sys.argv[1]=="still":
        for q in (150,400): frame(q)[0].resize((540,960)).save(f"st{q}.png")
        list(outro())[-1].resize((540,960)).save("st_out.png")
    else:
        enc("s2.mp4",main()); enc("s3.mp4",outro())
