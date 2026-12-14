"""Render the original Between Two Wings cue from score.json.
No external synth or plugin is required. All reverb responses are generated.
Sampling rate 48000 Hz. Output 24-bit stereo WAV, precisely one minute.
"""
from pathlib import Path
import sys, json, math, random
from functools import lru_cache
import numpy as np
from scipy import signal as sig
import soundfile as sf
D=Path(__file__).resolve().parent
SR=48000
LENGTH=60*SR
CUE=json.loads((D/'score.json').read_text(encoding='utf-8'))
META=json.loads((D/'calibration.json').read_text(encoding='utf-8'))
BANK=D/'bank'
T=np.arange(LENGTH,dtype='float32')/SR
INDEX={}
USED=set()
SEED=30636
rng=random.Random(SEED)
noise=np.random.default_rng(SEED)
for item in json.loads((D/'samples.json').read_text(encoding='utf-8')):
    if item['file'] not in META:continue
    k=item['key']-(12 if item['inst']=='hp' else 0)
    INDEX.setdefault((item['inst'],item['layer']),{})[k]=item['file']
def db(n):return 10**(n/20)
def log(x):return 20*math.log10(max(float(x),1.e-11))
def rms(x):return np.sqrt(np.mean(x*x))
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def curve(knots,t=T):
    x,y=zip(*knots)
    return np.interp(t,x,y).astype('float32')
def filt(a,hp=0,lp=0,n=2):
    if hp:
        sos=sig.butter(n,hp,fs=SR,btype='highpass',output='sos').astype('float32')
        a=sig.sosfilt(sos,a,axis=0)
    if lp:
        sos=sig.butter(n,lp,fs=SR,btype='lowpass',output='sos').astype('float32')
        a=sig.sosfilt(sos,a,axis=0)
    return a
def space(a,pan,width):
    if a.ndim==1:a=a[:,None]
    mid=a.mean(axis=1)
    side=(a[:,0]-a[:,-1])*(width*.5)
    pan=max(-.83,min(.83,pan))
    return np.column_stack([(mid+side)*math.sqrt(1-pan),(mid-side)*math.sqrt(1+pan)])
def colour(a,presence=2.7,dip=-1.4,body=1.2,air=1.8):
    """Broad cuts keep the cabinet's low mids clear under the bowed choir."""
    a=a.copy()
    for hz,gain in [(113,body),(365,dip),(2150,presence),(6225,air)]:
        w=2*math.pi*hz/SR
        g=10**(gain/40)
        alpha=math.sin(w)/(2*.63)
        b=[1+alpha*g,-2*math.cos(w),1-alpha*g]
        c=[1+alpha/g,-2*math.cos(w),1-alpha/g]
        a=sig.lfilter(np.array(b,dtype='float32'),np.array(c,dtype='float32'),a,axis=0)
    return a
@lru_cache(20)
def sample(f):
    x,sr=sf.read(BANK/f,dtype='float32',always_2d=True)
    return x,sr
def select(inst,n,layer=1):
    src=INDEX[(inst,layer)]
    key=min(src,key=lambda k:abs(n-k))
    name=src[key];info=META[name];USED.add(name)
    center=info['pitch']
    if abs(center-key)>.4:
        center=key+((center-key+6)%12-6)
        if abs(center-key)>.4:center=key
    if inst=='key':center=key+(center-key)*.55
    return name,center,info
def read_region(f,offset,duration,pitch_change):
    """Band-limited resampling with a bounded rational conversion ratio."""
    from fractions import Fraction
    x,sr=sample(f)
    ratio=Fraction(SR/(sr*2**(pitch_change/12))).limit_denominator(400)
    start=max(0,int(sr*offset));frames=round(duration*SR)
    stop=start+int(frames/float(ratio))+3
    y=x[start:stop]
    if ratio.numerator!=ratio.denominator:
        y=sig.resample_poly(y,ratio.numerator,ratio.denominator,axis=0)
    return y[:frames].copy()
def stretch(a,target):
    # When a bass note outlasts the recorded bow, crossfade into its inner sustain.
    while len(a)<target:
        xfade=min(int(.21*SR),len(a)//5)
        b=a[round(len(a)*.334):]
        if xfade<2:break
        u=np.linspace(0,math.pi/2,xfade,dtype='float32')[:,None]
        mix=a[-xfade:]*np.cos(u)+b[:xfade]*np.sin(u)
        a=np.concatenate([a[:-xfade],mix,b[xfade:]])
    return a[:target]
def times(a):return np.arange(len(a),dtype='float32')/SR
def norm_short(a,sec=.24):
    return max(rms(a[:round(sec*SR)]),.000008)
def gain_level(base,v,slope=1.41):
    return base*(v/50)**slope*db(rng.gauss(0,.29))
def strike(inst,n,v,duration,tm):
    piano=inst in ('key','left')
    vel=1
    if piano:
        # Independent pp and mp hammer layers, with restrained forte for the last aerial.
        vel=1 if v<38 or (v<45 and rng.random()<.42) else 2
        if v>=59 and n in INDEX[('key',3)] and not 30<=tm<36:vel=3
    f,center,info=select('key' if piano else inst,n,vel)
    detune=rng.uniform(-.008,.008) if piano else rng.uniform(-.025,.025)
    speed=n-center+detune
    release={'key':1.12,'left':.83,'hp':1.07,'pizz':.33,'glock':1.45}[inst]
    pre=max(0,info['onset']-.007)
    a=read_region(f,pre,duration+release,speed)
    lead=(info['onset']-pre)/2**(speed/12)
    if piano:
        close=30<=tm<36
        cutoff=min(10400,(3830 if not close else 3790)+v*55+(n-63)*32)
        a=filt(a,34 if n<49 else 74,cutoff)
        p=-.034+min(1,max(-1,(n-62)/25))*(.39 if close else .255)
        a=space(a,p+rng.uniform(-.023,.024),.74)
        target=gain_level(.0247 if inst=='key' else .0151,v)
        if n<46:target*=1.14
        if n>78:target*=.868
        a*=target/norm_short(a,.32)
        t=times(a)
        a*=np.exp(-np.maximum(0,t-duration)*4.6/release)[:,None]
    else:
        pan,width,hp,lp,base={
            'hp':(-.36,.66,90,8200,.0158),'pizz':(-.205,.7,133,7750,.0157),
            'glock':(.27,.52,500,7950,.00457)}[inst]
        a=space(filt(a,hp,lp),pan+rng.uniform(-.05,.05),width)
        t=times(a)
        a*=gain_level(base,v)/norm_short(a,.218)
        a*=np.exp(-np.maximum(0,t-duration)*3.45/release)[:,None]
    a*=smooth((t[-1]-t)/.029)[:,None]
    a*=smooth(t/.0019)[:,None]
    return a,lead
# First chair seating, sampler offset, attack, release, gain.
ART={
    'vn':(-.322,.85,128,6850,1.39,.29,.46,.0113),
    'va':(-.135,.74,107,5800,.93,.28,.42,.0118),
    'vc':(.274,.80,47,4950,.75,.265,.41,.0158),
    'cb':(.118,.41,31,2440,.57,.29,.48,.0146),
    'fl':(.132,.63,209,7760,.28,.158,.246,.0147),
    'cl':(-.095,.57,135,5960,.239,.122,.208,.0161)}
def sustain(inst,n,v,duration,tm):
    pan,w,hp,lp,seek,attack,release,base=ART[inst]
    winds=inst in ('fl','cl')
    f,center,info=select(inst,n)
    shift=n-center+rng.gauss(0,.019)
    attack=min(attack,duration*.49)
    if winds:
        lead=min(.071,attack*.54)
        seek=max(.004,info['onset']+.016)+rng.uniform(.0,.046)
    else:
        lead=attack*.44
        seek+=rng.uniform(-.134,.238)
        if tm>=47.7:attack*=.89
    d=duration+lead+.77*release
    a=read_region(f,seek,d,shift)
    a=stretch(a,round(d*SR))
    a=filt(a,hp,lp)
    a=space(a,pan+rng.uniform(-.019,.019),w)
    hop=int(.026*SR)
    blocks=len(a)//hop
    envelope=np.sqrt(np.mean(a[:blocks*hop].reshape(blocks,hop*2)**2,1)+1e-11)
    kernel=13 if blocks>=13 else 5
    levels=np.convolve(np.pad(envelope,(kernel//2,)*2,'edge'),np.ones(kernel)/kernel,'valid')
    t=times(a)
    dyn=np.interp(t,(np.arange(blocks)+.5)*hop/SR,levels).astype('float32')
    a*=((np.median(levels)/np.maximum(dyn,np.median(levels)*.36))**.63)[:,None]
    a*=gain_level(base,v,1.49)/rms(a)
    phase=t/t[-1]
    contour=.726+.29*np.maximum(0,np.sin(math.pi*phase))**1.18
    if tm>53:contour*=1-.27*phase
    if not winds and 42<tm<48:contour*=.81+.44*phase
    if winds:contour*=1.08-.23*phase
    a*= (smooth(t/attack)*smooth((t[-1]-t)/release)*contour)[:,None]
    return a,lead
def add(bus,a,t):
    pos=round(t*SR);start=max(0,pos);skip=max(0,-pos)
    n=min(len(a)-skip,len(bus)-start)
    if n>0:bus[start:start+n]+=a[skip:skip+n]
def room_impulse(rt,wide=True):
    """Decorrelated chamber response with a low-passed diffuse field."""
    k=round(SR*rt*1.12)
    t=np.arange(k,dtype='float32')/SR
    h=np.zeros((k,2),dtype='float32')
    size=1 if wide else .59
    for ms,gain,pan in [(11,.26,-.54),(16,.22,.51),(21,-.17,-.29),(27,.12,.37),(29,.105,-.79),(37,-.097,.62),(41,.084,.24),(51,-.067,-.52),(64,.061,.15)]:
        idx=round(SR*ms*size*.001)
        h[idx,0]+=gain*(1-pan)
        h[idx+int(pan*24),1]+=gain*(1+pan)
    late=np.zeros_like(h)
    for length,low,high,g in [(rt*1.17,112,500,.56),(rt,415,2460,.74),(rt*.65,2160,7300,.43)]:
        src=noise.standard_normal(size=(k,2)).astype('float32')
        src=filt(src,low,high)
        src*=np.exp(-6.91*t/length)[:,None]
        src*=smooth((t-.022*size)/(.047*size))[:,None]
        src/=np.sqrt(np.mean(np.sum(src**2,0)))
        late+=src*g
    h=filt(h,122,7500)+late
    h/=np.mean(np.sqrt(np.sum(h*h,0)))
    # Set return level at musical frequencies, not white-noise broadband power.
    f=np.fft.rfftfreq(len(h),1/SR)
    response=np.fft.rfft(h,axis=0)
    band=(f>167)&(f<1630)
    norms=np.sqrt(np.mean(abs(response[band,:])**2,axis=0))
    h/=norms[None,:]
    return h.astype('float32')
def reverb(a,h):
    out=np.zeros_like(a)
    for j in range(2):
        dry=.68*a[:,j]+.32*a[:,1-j]
        out[:,j]=sig.oaconvolve(dry,h[:,j],mode='full')[:len(a)]
    return out
def moving_halo():
    a=np.zeros((LENGTH,2),dtype='float32')
    for end,d,n,g,pan in [(5.99,2.15,69,.002,-.32),(17.99,2.41,76,.0024,.31),
                          (35.94,1.29,66,.0021,-.14),(47.93,3.11,69,.0034,.26),
                          (47.95,2.24,62,.0036,-.21)]:
        f,center,info=select('key',n,2)
        wave=read_region(f,.073,d,n-center)[::-1]
        y=space(filt(wave,185,2850),pan,.6);t=times(y)
        y*=g/norm_short(y,d)
        y*= (smooth(t/(d*.64))*smooth((t[-1]-t)/.14))[:,None]
        add(a,y,end-d)
    return a
def lufs(a):
    coeffs=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],
                     [1,-2,1,1,-1.99004745483398,.99007225036621]],dtype='float64')
    y=sig.sosfilt(coeffs,a,axis=0)
    power=(y**2).sum(1).reshape(-1,4800).mean(1)
    p=np.convolve(power,np.ones(4)/4,'valid')
    level=lambda v:-.691+10*np.log10(np.maximum(v,1e-13))
    first=p[level(p)>-70]
    gate=level(first.mean())-10
    filt=p[(level(p)>-70)&(level(p)>gate)]
    return float(level(filt.mean())),[round(float(x),1) for x in level(power.reshape(-1,30).mean(1))]
def truepeak(a):
    peak=0
    for j in range(0,len(a),SR*3):
        x=a[max(0,j-64):j+SR*3+64]
        peak=max(peak,float(np.max(np.abs(sig.resample_poly(x,4,1,axis=0)))))
    return log(peak)
def render(stems=False):
    hall=room_impulse(2.44)
    room=room_impulse(1.06,False)
    mix=np.zeros((LENGTH,2),dtype='float32')
    sit=smooth((T-29.41)/.81)*smooth((36.16-T)/.86)
    groups={'01_Piano':('key','left'),'02_Pluck':('hp','pizz','glock'),'03_Bowed':('vc','va','vn','cb'),'04_Woodwinds':('cl','fl'),'05_Halo':()}
    if stems:(D/'stems').mkdir(exist_ok=True)
    for group,insts in groups.items():
        bus=np.zeros_like(mix)
        for e in CUE['notes']:
            if e['inst'] not in insts:continue
            args=e['inst'],e['n'],e['v'],e['duration'],e['t']
            a,lead=(sustain if e['inst'] in ART else strike)(*args)
            add(bus,a,e['t']-lead)
        if group=='01_Piano':
            bus*= (1+.118*sit)[:,None]
            direct=bus.copy()
            bus+=reverb(direct*(.248+.01*sit)[:,None],room)
            bus+=reverb(direct*(.444-.244*sit)[:,None],hall)
            bus=colour(bus,3.88,-1.28,.8,2.62)
        elif group=='02_Pluck':
            bus+=reverb(bus,hall)*.537
            bus=colour(bus,3.52,-1.3,0,2.1)
        elif group=='03_Bowed':
            bus+=reverb(bus,hall)*.493
            bus=colour(bus,1.62,-1.4,1.53,1.66)*db(-1.94)
        elif group=='04_Woodwinds':
            bus+=reverb(bus,hall)*.54
            bus=colour(bus,1.9,-1.05,0,1.81)
        else:
            bus=moving_halo();bus+=reverb(bus,hall)*.82
        bus=filt(bus,31,15800)
        bus[:,0]*=db(.39)
        bus[:,1]*=db(-.39)
        contour=curve([(0,.96),(5.8,1),(11.7,1.04),(16.2,.97),(18,1.015),
                       (24,1.01),(29.9,.98),(30.15,1.045),(34.1,.99),(36,1.01),
                       (44,1),(47.8,.992),(48.36,.969),(50.83,1.016),(54,1.063),
                       (57.3,1.101),(59.72,1)])
        bus*=contour[:,None]
        bus*=smooth((60-T)/1.44)[:,None]
        bus*=smooth(T/.036)[:,None]
        print(group,'RMS',round(log(rms(bus)),2),'peak',round(log(abs(bus).max()),2),flush=True)
        mix+=bus
        if stems:sf.write(D/'stems'/(group+'.wav'),bus,SR,'FLOAT')
    gain=db(-19.1-lufs(mix)[0])
    mix*=gain
    peak=truepeak(mix)
    if peak>-3.6:mix*=db(-3.6-peak);gain*=db(-3.6-peak)
    lu,short=lufs(mix)
    stats={'seconds':len(mix)/SR,'samplerate':SR,'channels':2,'format':'PCM_24','integrated_LUFS':round(lu,2),'bars_3s_LUFS':short,
           'true_peak_dBTP':round(truepeak(mix),2),'stem_master_linear_gain':round(gain,8),'notes':len(CUE['notes']),'sample_count':len(USED)}
    print(stats)
    (D/'mix.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    (D/'used.json').write_text(json.dumps(sorted(USED),indent=2),encoding='utf-8')
    mix+=(noise.random(mix.shape,dtype='float32')-noise.random(mix.shape,dtype='float32'))*(2**-23)
    mix[0]=0;mix[-1]=0
    with sf.SoundFile(D/'music.wav',mode='w',samplerate=SR,channels=2,subtype='PCM_24') as out:
        out.title=CUE['title']
        out.artist=CUE['artist']
        out.comment='Original chamber score. 20 bars at 80 bpm. Stereo master.'
        out.write(mix)
if __name__=='__main__':render('--stems' in sys.argv)
