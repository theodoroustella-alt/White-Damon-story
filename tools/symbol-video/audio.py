import numpy as np, random, wave
sr=44100; T=3.5+3.6*17+4.2; n=int(sr*T); x=np.zeros(n); rng=np.random.default_rng(3)
SEG=lambda i:3.5+3.6*i
def add(t0,sig,g=1.0):
    i0=int(t0*sr); e=min(n,i0+len(sig))
    if i0<n and e>i0: x[i0:e]+=sig[:e-i0]*g
def tone(f,d,dec=None,att=.01,vib=0):
    t=np.arange(int(d*sr))/sr; env=np.minimum(1,t/att)*(np.exp(-t/dec) if dec else np.minimum(1,(d-t)/.3).clip(0))
    return np.sin(2*np.pi*f*t+vib*np.sin(2*np.pi*5*t))*env
def noise(d,dec,hp=True):
    t=np.arange(int(d*sr))/sr; z=rng.standard_normal(len(t)); z=np.diff(z,prepend=0) if hp else z; return z*np.exp(-t/dec)
# drone with silence in symbol 9 (index 8)
t=np.arange(n)/sr
drone=.5*np.sin(2*np.pi*55*t)+.25*np.sin(2*np.pi*82.5*t+1)+.1*np.sin(2*np.pi*110*t)
drone*=(.8+.2*np.sin(2*np.pi*.1*t))
g=np.ones(n)*.16; g*=np.minimum(1,t/2.0)*np.minimum(1,(T-t)/2.5)
s9a,s9b=SEG(8),SEG(9)
mask=np.ones(n); m=(t>s9a+.15)&(t<s9b-.15); mask[m]=0
mask=np.convolve(mask,np.ones(2205)/2205,mode='same'); x+=drone*g*mask
# S1 crack ticks (i=0)
for k in range(6): add(SEG(0)+.6+k*.3,noise(.15,.03),.07)
# S3 sparks crackle (i=2)
for k in range(40): add(SEG(2)+rng.uniform(0,2.4),noise(.05,.012),.05)
# S4 vinyl crackle + low melody (i=3)
for k in range(60): add(SEG(3)+rng.uniform(0,3.4),noise(.03,.006),.04)
for j,f in enumerate([220,262,330,262,294,220]): add(SEG(3)+.2+j*.55,tone(f,.5,.4),.06)
# S5 heartbeat lub-dub (i=4)
for k in range(3):
    add(SEG(4)+.0+1.2*k,tone(58,.5,.12),.5); add(SEG(4)+.3+1.2*k,tone(52,.5,.12),.38)
# S6 pendulum tock (i=5): bottom crossing at absolute multiples of 1.2
tt=1.2*np.ceil(SEG(5)/1.2)
while tt<SEG(6)-.1: add(tt,tone(98,.45,.11),.45); add(tt,noise(.04,.006),.05); tt+=1.2
# fire crackle: S7(6), S8(7) from .2*, S10(9)
for i,gain in [(6,.05),(7,.07),(9,.035)]:
    for k in range(70): add(SEG(i)+rng.uniform(0,3.5),noise(.05,.012),gain)
# S9 ticks (i=8): slots hit at u=i*0.4; rests at 3,7 silent
for sl in [0,1,2,4,5,6]:
    add(SEG(8)+sl*.4,tone(880,.2,.05),.22); add(SEG(8)+sl*.4,tone(110,.3,.08),.25)
# S11 label->name (i=10): low hum swell then warm chord at 2.3
add(SEG(10)+2.3,tone(110,1.2,.5)+tone(165,1.2,.5)*.6,.25)
# S12 two lenses (i=11): two tones merge
for f,gn in [(440,.1),(311,.1)]:
    tn=tone(f,3.0,None,.6); add(SEG(11)+.5,tn,gn)
add(SEG(11)+1.8,tone(220,1.6,None,.4),.12)
# S13 chimes ascending (i=12)
pent=[523,587,659,784,880,1047,1175,1319]
for j in range(8): add(SEG(12)+.9+j*.28,tone(pent[j],1.2,.5),.12)
# S14 three voices (i=13)
add(SEG(13)+.1,tone(55,3.2,None,.4),.35)
lead=sum(tone(220*k,3.0,None,.1)/k for k in (1,2,3)); add(SEG(13)+.7,lead,.08)
add(SEG(13)+1.2,tone(440,2.4,None,.3,vib=2),.07)
# S15 candle pings (i=14)
rng2=random.Random(1)
for r in range(8):
    for k in range(7):
        rr=random.Random(r*7+k).uniform(.1,2.9); add(SEG(14)+rr,tone(rng2.choice(pent)*1.5,.7,.25),.025)
# S16 join chime (i=15) at u=1.6
for f in (523,659,784,1047): add(SEG(15)+1.6,tone(f,2.0,.7),.14)
# S17 pad (i=16)
for f in (130.8,164.8,196,261.6): add(SEG(16)+.5,tone(f,3.0,None,1.0),.09)
# title swell + end chord
add(0.6,tone(220,3,None,1.2)*.5+tone(330,3,None,1.2)*.3,.12)
for f in (130.8,196,261.6,329.6): add(SEG(17)+.6,tone(f,3.4,None,.8),.11)
x/=np.abs(x).max()/.85
w=wave.open('audio.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); print(T)
