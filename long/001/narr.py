import numpy as np, wave, subprocess, sys, json, os
from scipy.signal import butter, sosfilt
SR=22050; rng=np.random.default_rng(5)
def synth(text):
    p=subprocess.run([sys.executable,"-m","piper","-m","en_US-ryan-high.onnx","--length-scale","1.06","--noise-scale","0.7","--noise-w","0.85","--output-raw"],input=text.encode(),capture_output=True)
    a=np.frombuffer(p.stdout,np.int16).astype(np.float32)/32768
    nz=np.where(np.abs(a)>0.01)[0]; return a[max(nz[0]-200,0):nz[-1]+600]
def breath():
    n=int(SR*rng.uniform(0.35,0.5)); x=np.cumsum(rng.normal(0,1,n)); x-=np.convolve(x,np.ones(400)/400,"same"); y=np.zeros(n)
    for fc,bw,g in ((500,300,1.0),(1500,500,0.6),(2600,700,0.35)): y+=g*sosfilt(butter(2,[fc-bw/2,fc+bw/2],btype="band",fs=SR,output="sos"),x)
    t=np.linspace(0,1,n); env=np.where(t<0.75,(t/0.75)**2,np.cos((t-0.75)/0.25*np.pi/2)**2); y*=env; return y/np.abs(y).max()*0.012
def make(name,lines):
    parts=[np.zeros(int(SR*0.3))]; pos=len(parts[0]); tim=[]
    for i,ln in enumerate(lines):
        if i>0 and rng.random()<0.35:
            b=breath(); parts+= [b,np.zeros(int(SR*0.06))]; pos+=len(b)+int(SR*0.06)
        seg=synth(ln); f=int(SR*0.08); seg[-f:]*=np.linspace(1,0,f)
        tim.append({"text":ln,"start":pos/SR,"end":(pos+len(seg))/SR}); parts.append(seg); pos+=len(seg)
        z=np.zeros(int(SR*rng.uniform(0.45,0.7))); parts.append(z); pos+=len(z)
    y=np.concatenate(parts); y/=np.abs(y).max()*1.12
    raw=f"v_{name}_raw.wav"; w=wave.open(raw,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",raw,"-af","highpass=f=70,lowpass=f=9000,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=200,aecho=0.8:0.3:25|55:0.06|0.03","-ar","44100","-ac","1",f"v_{name}.wav"],check=True)
    return {"timing":tim,"dur":len(y)/SR}
if __name__=="__main__":
    from script import CH
    T=json.load(open("timing.json")) if os.path.exists("timing.json") else {}
    only=sys.argv[1:]
    for name,title,lines in CH:
        if lines is None or (only and name not in only): continue
        T[name]=make(name,lines); print(name,round(T[name]["dur"],1))
    json.dump(T,open("timing.json","w"),indent=1)
