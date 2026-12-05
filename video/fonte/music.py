import numpy as np, wave
SR=44100; D=47.0; N=int(SR*D); t=np.arange(N)/SR
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(3)
def add(sig,start,gain=1.0,pan=0.0):
    i=int(start*SR); n=min(len(sig),N-i)
    if n<=0: return
    L[i:i+n]+=sig[:n]*gain*(1-max(0,pan)); R[i:i+n]+=sig[:n]*gain*(1+min(0,pan))
def lp(x,a):
    y=np.zeros_like(x); acc=0.0
    for i in range(len(x)): acc+=a*(x[i]-acc); y[i]=acc
    return y
def kick(dur=0.45,f0=150,f1=45):
    tt=np.arange(int(SR*dur))/SR; f=f1+(f0-f1)*np.exp(-tt*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-tt*7)*1.0 + np.sin(ph*2)*np.exp(-tt*40)*0.2
def hat(dur=0.06):
    tt=np.arange(int(SR*dur))/SR; n=rng.standard_normal(len(tt)); n=n-lp(n,0.6); return n*np.exp(-tt*70)*0.35
def clap():
    tt=np.arange(int(SR*0.25))/SR; n=rng.standard_normal(len(tt)); n=n-lp(n,0.15); env=np.exp(-tt*22)
    return n*env*0.5
def whoosh(dur=0.6,rev=False):
    tt=np.arange(int(SR*dur))/SR; n=rng.standard_normal(len(tt))
    env=np.sin(np.pi*tt/dur)**2
    out=np.zeros_like(n); acc=0.0
    for i in range(len(n)):
        a=0.02+0.25*(tt[i]/dur if not rev else 1-tt[i]/dur); acc+=a*(n[i]-acc); out[i]=acc
    return out*env*1.6
def impact():
    tt=np.arange(int(SR*2.2))/SR; k=kick(2.2,120,32)*1.3
    n=rng.standard_normal(len(tt)); n=lp(n,0.08)*np.exp(-tt*2.5)*1.2
    return k+n
def riser(dur):
    tt=np.arange(int(SR*dur))/SR; f=200*np.power(8,tt/dur); ph=2*np.pi*np.cumsum(f)/SR
    n=rng.standard_normal(len(tt)); n=n-lp(n,0.3)
    return (np.sin(ph)*0.15+n*0.25)*(tt/dur)**2
def tone(freq,dur,kind='saw',att=0.01,rel=0.2):
    tt=np.arange(int(SR*dur))/SR
    if kind=='saw': s=sum(np.sin(2*np.pi*freq*k*tt)/k for k in range(1,9))*0.6
    else: s=np.sin(2*np.pi*freq*tt)
    env=np.minimum(1,tt/att)*np.minimum(1,(dur-tt)/rel).clip(0,1); return s*env

bpm=120; beat=60/bpm
# chord progression per bar (2s): Am F C G
prog=[(55.0,[220,261.6,329.6]),(43.65,[174.6,220,261.6]),(65.41,[196,261.6,329.6]),(49.0,[196,246.9,293.7])]
# HOOK: stabs at text slams
for s in [0.15,0.85,1.55]: add(kick(0.5,180,50),s,0.8); add(clap(),s,0.35)
add(whoosh(0.5),2.3,0.5); add(impact(),2.75,0.7)
# from 3.2 groove; break at 36.2-37
sidechain=np.ones(N)
def music_on(x): return 3.2<=x<36.3 or 37.0<=x<46.0
b=3.2
while b<46:
    if music_on(b):
        add(kick(),b,0.85)
        i=int(b*SR); n=int(0.25*SR); sidechain[i:i+n]=np.minimum(sidechain[i:i+n],0.35+0.65*(np.arange(n)/n))
        if b>=6.4: add(hat(),b+beat/2,0.6,pan=0.3)
        if b>=10 and int(round((b-3.2)/beat))%2==1: add(clap(),b,0.45)
        if b>=16: add(hat(0.03),b+beat/4,0.25,pan=-0.3); add(hat(0.03),b+3*beat/4,0.25,pan=-0.3)
    b+=beat
# bass + pad
bar=3.2; k=0
while bar<46:
    root,ch=prog[k%4]
    if bar>=3.2:
        for j in range(4):
            x=bar+j*beat+beat/2
            if music_on(x): add(tone(root*2,beat*0.45,'saw',0.005,0.08),x,0.18)
        if music_on(bar):
            pad=sum(tone(f,2.0,'sine',0.3,0.5)+tone(f*1.004,2.0,'sine',0.3,0.5) for f in ch)
            add(pad,bar,0.06 if bar<37 else 0.09)
            if bar>=37:
                for j,f in enumerate([ch[0]*2,ch[1]*2,ch[2]*2,ch[1]*2]*2):
                    add(tone(f,0.22,'saw',0.005,0.1)*0.5,bar+j*0.25,0.06,pan=0.2)
    bar+=2; k+=1
L*=sidechain**0.5; R*=sidechain**0.5  # pump (applied to all; kicks reattached below are fine)
# transitions
for x in [6.2,9.9,13.3,15.9,19.9,23.3,26.3,29.3,33.5]: add(whoosh(0.55),x-0.3,0.55,pan=0.0)
add(riser(2.6),34.4,0.9); add(impact(),37.0,1.0)
add(impact(),41.6,0.7); add(whoosh(0.7,True),3.15,0.5)
# click sound in CTA
ck=np.sin(2*np.pi*2200*np.arange(int(SR*0.03))/SR)*np.exp(-np.arange(int(SR*0.03))/SR*200)
add(ck,41.6+2.65,0.6)
# fade out
fade=np.ones(N); fs=int(45.0*SR); fade[fs:]=np.linspace(1,0,N-fs); L*=fade; R*=fade
m=max(np.abs(L).max(),np.abs(R).max()); L=np.tanh(L/m*1.4)/np.tanh(1.4); R=np.tanh(R/m*1.4)/np.tanh(1.4)
data=(np.stack([L,R],1)*0.89*32767).astype(np.int16)
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes()); w.close(); print('ok')
