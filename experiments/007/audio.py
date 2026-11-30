import numpy as np, wave
from render import RUNS, STEPS, NF
sr=44100; T=30.0; n=int(sr*T); out=np.zeros(n); t=np.arange(n)/sr
def note(f): return 440*2**((f-69)/12)
ch=[[52,59,64],[48,55,60],[50,57,62],[47,54,59]]  # Em C D Bm
for i in range(8):
    s=int(i*4*sr)
    if s>=n: break
    e=min(n,s+int(4.4*sr)); tt=t[s:e]-t[s]; env=np.minimum(1,tt/0.5)*np.minimum(1,(4.4-tt)/0.8)
    for m in ch[i%4]:
        f=note(m-12); out[s:e]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2.003*f*tt))
for k in np.arange(0,24,60/104):
    s=int(k*sr); L=int(0.2*sr); tt=np.arange(L)/sr
    out[s:s+L]+=0.12*np.sin(2*np.pi*52*tt*np.exp(-tt*8))*np.exp(-tt*16)
def blip(at,f,vol,dec=25):
    s=int(at*sr); L=int(0.3*sr)
    if s+L>n: return
    tt=np.arange(L)/sr; out[s:s+L]+=vol*np.sin(2*np.pi*f*tt*(1-0.3*tt))*np.exp(-tt*dec)
# catch sounds: when rabbits drop in super-fox world (rate limited)
H=RUNS[1][1]; last=-1
for f in range(1,NF):
    a=int((f-1)*STEPS/NF); b=int(f*STEPS/NF)
    eaten=max(0,H[a,0]-H[b,0])
    if eaten and f-last>=2: blip(f/30,600+40*min(eaten,10),0.08,35); last=f
# low thud when super foxes go extinct
H1=RUNS[1][1]; ext=int(np.argmax(H1[:,2]==0)) if (H1[:,2]==0).any() else None
if ext: blip(ext*NF/STEPS/30,110,0.35,5)
for fr,f in ((8,523),(45,659),(100,784)): blip(24+fr/30,f,0.22,6); blip(24+fr/30,f*1.5,0.1,6)
out[:int(0.05*sr)]*=np.linspace(0,1,int(0.05*sr)); out[-int(1.5*sr):]*=np.linspace(1,0,int(1.5*sr))
out=out/np.abs(out).max()*0.85
pcm=(np.repeat(out[:,None],2,1)*32767).astype(np.int16)
w=wave.open("audio.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()
