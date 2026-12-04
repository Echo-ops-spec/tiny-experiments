import json, numpy as np, wave, subprocess
ORDER=["hook","rules","p1","p2","p3","p4","p5","p6","tip","outro"]
sr=44100; segs=[json.load(open(f"seg_{n}.json")) for n in ORDER]
total=sum(s["dur"] for s in segs); n=int(total*sr)+sr
voice=np.zeros(n); off=0.0; marks=[]
def readwav(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; return a
for name,s in zip(ORDER,segs):
    marks.append((name,off))
    v=readwav(f"v_{name}.wav"); st=int((off+s["voice_at"])*sr); voice[st:st+len(v)]+=v[:max(0,n-st)]
    off+=s["dur"]
# music bed
t=np.arange(n)/sr; mus=np.zeros(n); rng=np.random.default_rng(9)
note=lambda m:440*2**((m-69)/12)
ch=[[45,52,57,60],[41,48,53,57],[48,55,60,64],[43,50,55,59]]
for i in range(int(total/6)+1):
    s0=int(i*6*sr); e=min(n,s0+int(6.6*sr))
    if s0>=n: break
    tt=t[s0:e]-t[s0]; env=np.minimum(1,tt/1.2)*np.minimum(1,(6.6-tt)/1.2)
    for m in ch[i%4]: mus[s0:e]+=0.03*env*(np.sin(2*np.pi*note(m-12)*tt)+0.25*np.sin(2*np.pi*2.003*note(m-12)*tt))
for k in np.arange(0.5,total,1.5):
    m=int(rng.choice([69,72,74,76,79])); s0=int(k*sr); L=min(int(2.5*sr),n-s0)
    if L<=0: continue
    tt=np.arange(L)/sr; mus[s0:s0+L]+=0.025*np.exp(-tt*1.8)*np.sin(2*np.pi*note(m)*tt)
# duck music under voice
envv=np.convolve(np.abs(voice),np.ones(int(0.3*sr))/(0.3*sr),"same"); duck=1/(1+envv*25)
mix=voice*1.0+mus*duck*1.2; mix[-2*sr:]*=np.linspace(1,0,2*sr); mix/=np.abs(mix).max()*1.08
w=wave.open("long_audio.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
open("list.txt","w").write("".join(f"file seg_{n}.mp4\n" for n in ORDER))
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-i","list.txt","-c","copy","video_long.mp4"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","video_long.mp4","-i","long_audio.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart","Predator_vs_Prey_full_story.mp4"],check=True)
titles={"hook":"Intro","rules":"The rules","p1":"Part 1: Too good at hunting","p2":"Part 2: The rabbits fight back","p3":"Part 3: The enemy of my enemy","p4":"Part 4: Winter","p5":"Part 5: Hide or run","p6":"Part 6: Wasting energy","tip":"New: The tipping point","outro":"So who wins?"}
json.dump([(f"{int(o//60)}:{int(o%60):02d}",titles[nm]) for nm,o in marks],open("chapters.json","w"))
print(total, open("chapters.json").read())
