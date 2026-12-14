import sys,json
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
def band(x,lo,hi):
    return signal.sosfilt(signal.butter(3,[lo,hi],fs=s,btype='bandpass',output='sos'),x)

def UI(out):
    def put(start,x,amp,pan=0):
        x=norm(x)*amp
        if x.ndim==1:x=np.stack([x*(1-pan)**.5,x*(1+pan)**.5],axis=1)
        i=st(start)
        out[i:i+len(x)]+=x[:len(out)-i]
    def hit(at,pitch=51,amp=.036,T=.57):
        x=timeline(T)
        f=(pitch*x+2.1*(1-np.exp(-x/.028)))
        layer=np.sin(2*pi*f)+.18*np.sin(4*pi*f)
        put(at,layer*np.exp(-x*6.7)*smooth(x,.008)*soft((T-x)/.07),amp)
    def air(at,pre,post,amp,freq=6500):
        # independent left and right sweep tails
        x=timeline(pre+post)
        l=band(rng.normal(size=len(x)),255,freq)
        r=band(rng.normal(size=len(x)),205,freq)
        env=smooth(x,pre)**2*soft((pre+post-x)/post)**2.8
        z=band(rng.normal(size=len(x)),70,1240)
        fx=np.stack([(l+.76*z)*env,(r+.76*z)*env],axis=-1)
        put(at-pre,fx,amp)
    def click(at,amp=.038,rate=1,pan=0,key=False):
        ts=timeline(.079)
        ob=np.zeros(len(ts))
        for delay,strength,mod in [(0,1,1),(.036 if key else .054,.42,1.5)]:
            f=np.maximum(0,ts-delay)
            noise=band(rng.normal(size=len(ts)),1030,9200)
            h=330 if key else 537
            friction=band(rng.normal(size=len(ts)),180,1020)
            ring=.6*np.sin(2*pi*h*mod*rate*f)+.3*np.sin(2*pi*h*2.2*rate*f)
            kick=noise*np.exp(-f*335)+.63*friction*np.exp(-f*120)+.56*ring*np.exp(-f*174)
            ob+=strength*kick*soft(f/.00061)*soft((.079-ts)/.008)
        put(at,ob,amp,pan)
    def shimmer(at,length,amp,frm,to):
        x=timeline(length)
        envelope=soft(x/.05)*soft((length-x)/.17)
        noise=band(rng.normal(size=len(x)),2700,10300)
        phase=(frm*x+(to-frm)*x*x/length/2)*2*pi
        f=(.48*np.sin(phase)+.29*np.sin(phase*1.503)+noise*.95)*envelope
        put(at,f,amp)
    air(.91,.67,.46,.024,8400)
    air(2.295,.45,.38,.049,4710)
    for at in k['keys']:
        r=rng.uniform(.86,1.31)
        click(at,rng.uniform(.034,.063),r,rng.uniform(-.19,.17),True)
    for nm in ('focus','pill','menu','model','drag','fast','close','send'):
        click(k[nm],.055 if nm in ['model','fast','send'] else .041,1.32 if nm in ['fast','menu','send'] else 1.07,.17)
    air(6.46,.28,.19,.018,5300)
    air(7.125,.25,.22,.018,5700)
    air(8.478,.21,.19,.019)
    shimmer(8.89,1.49,.012,254,1014)
    air(10.32,1.19,.22,.028,8400)
    for i,t in enumerate([9.215,9.50,9.75,10.056]):click(t,.029,1.1+i*.31,(i-1.5)/7)
    hit(10.835,63.35,.037,.48)
    air(11.63,.28,.24,.027,5110)
    # cut to exterior
    hit(12.25,71,.049)
    air(12.425,.14,.215,.035,6700)
    air(13.073+add,.42,.52,.071,5540)
    hit(13.10+add,47.48,.074,.98)
    air(13.153,.227,.236,.024,6550)
    air(14.326,.294,.185,.015,6790)
    click(14.395,.016,.86,-.24,True)
    click(14.784,.014,.92,-.14,True)
    air(15.41,.201,.19,.031,5960)
    click(16.033,.063,1.21,-.14)

k=json.loads(Path('times.json').read_text(encoding='utf8'))
pi=np.pi;s=48000;add=161/48
def st(t):return int(round(s*t))
def timeline(T):return np.arange(st(T))/s
def soft(x):
 x=np.clip(x,0,1)
 return x*x*(3-2*x)
def smooth(x,T,delay=0):return soft((x-delay)/T)
def norm(x):return x/(np.max(np.abs(x))+1e-12)
def rms(x):return np.mean(x*x)**.5
import subprocess
custom = len(sys.argv) > 1
audio = sys.argv[1] if custom else '../score/music.wav'
pcm = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',audio,'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','pipe:1'])
song = np.frombuffer(pcm,'<f4').reshape(-1,2).astype('d')
if len(song)<st(70 if custom else 60):
    raise SystemExit('Custom input needs 70 s, or use the complete 60 s original score.')
f0=791
beat=.59585
origin=st(24.513)-791000
def ring(out,i,seconds,amt):
    z=out[i-st(.45):i].copy(); z*=soft(np.linspace(0,1,len(z)))[:,None]
    ts=timeline(seconds);ir=band(rng.normal(size=(2,len(ts))),105,9210)*np.exp(-ts*4.15)*smooth(ts,.028)
    for j in range(2):
        y=signal.fftconvolve(z[:,j],ir[j])
        y=y[st(.45)-st(.188):][:len(out)-i+st(.188)]
        out[i-st(.188):i-st(.188)+len(y),j]+=y*amt/rms(y[:st(.19)])
for name,marks,length in [('fast',[0,4,6,8,12,14,16,18,20,22,24,26,30],1739),('long',[0,8,12,18,26,30,34,38,42,46,50,56,64],2880)]:
    rng=np.random.default_rng(22819)
    times=[f0+round(v*beat*48) for v in marks]+[length]
    Path(name+'.json').write_text(json.dumps(times))
    dur=length/48;N=length*1000
    print(name,times)
    out=song[origin:origin+N].copy()
    if not custom:
        out=song[:N].copy()
        out[-st(1.6):]*=soft(np.linspace(1,0,st(1.6)))[:,None]
    elif name=='long':
        # Slip one full bass/snare pair in the repeated instrumental ostinato.
        best=(-1,0,0)
        for pos in np.arange(31.25,36,.15):
            x=st(pos);m=st(.095); d=st(beat*2)
            c=signal.correlate(song[x+d-m-159:x+d+m+159].mean(1),song[x-m:x+m].mean(1),mode='valid')
            j=np.argmax(c);lag=d+j-159
            y=song[x+lag-m:x+lag+m];z=song[x-m:x+m]
            val=(z*y).mean()/(rms(z)*rms(y))
            if val>best[0]:best=val,x,lag
        co,x,lag=best
        print('join',x/s,lag/s,co)
        i=x-origin
        v=soft(np.linspace(0,1,2*m))[:,None]
        out[i-m:i+m]=((1-v)*song[x-m:x+m]+v*song[x-m+lag:x+m+lag])/np.sqrt(1-2*v*(1-v)*(1-co))
        out[i+m:]=song[x+m+lag:origin+N+lag]
        out[-st(1.21):]*=soft(np.linspace(1,0,st(1.21)))[:,None]
    else:
        end=st(43.184)-origin
        out[end-st(.088):end]*=soft(np.linspace(1,0,st(.088)))[:,None]
        out[end:]=0
        ring(out,end,1.65,.084)
    effects=np.zeros_like(out)
    UI(effects)
    for j in [2,4,6,8,10,12]:
        at=times[j]/48;t=timeline(.445)
        for ch in range(2):
            n=band(rng.normal(size=len(t)),165,4850)
            w=n*soft(t/.27)**2*soft((.445-t)/.175)**2
            effects[st(at-.27):st(at-.27)+len(t),ch]+=norm(w)*(.029 if j in (4,8,12) else .016)
    out+=effects*1.48
    out[:st(.185)]*=smooth(timeline(.185),.185)[:,None]
    out[-st(.32):]*=soft(np.linspace(1,0,st(.32)))[:,None]
    out=signal.sosfilt(signal.butter(2,23,fs=s,btype='highpass',output='sos'),out,axis=0)
    out*=.922/np.max(np.abs(out))
    wavfile.write(name+'.wav',s,out.astype('f'))
    print(rms(out),np.max(np.abs(out)))

