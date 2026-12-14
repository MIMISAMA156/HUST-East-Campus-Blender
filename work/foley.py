"""Between Two Wings — binaural cues & stereo foley. All events synthesised in place."""
from pathlib import Path
import random,sys,os
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W/'libs'))
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy import signal
import soundfile as sf
from math import pi,exp,log10
dst=W/'sound';dst.mkdir(exist_ok=True)
fs=48000
N=fs*60
t=np.arange(N)/fs
tau=2*pi
rng=np.random.default_rng(7702)
R=random.Random(987)
u=R.uniform
def span(d):return np.arange(round(fs*d))/fs
def curve(x,knots):
    a,b=zip(*knots);return np.interp(x,a,b)
def unit(y):return y/np.sqrt(np.mean(y*y)+1.e-14)
def air(a,lo,hi,o=2):
    return unit(signal.sosfilt(signal.butter(o,(lo,hi),'bandpass',fs=fs,output='sos'),rng.standard_normal(len(a))))
def soft(w,a,d):
    return np.sin(.5*pi*np.clip(np.minimum(w/a,(w[-1]-w)/d),0.,1.))**2
def track():return np.zeros((N,2),'f')
def place(out,s,v,pan=0.):
    # Signed delay below 0.55 ms, plus equal-power stereo pan
    off=round(fs*s)
    pan=np.asarray(pan)
    for j,sign in enumerate((-1,1)):
        x=v*np.sqrt(1+sign*pan)
        shift=off+round(max(0.,-float(np.mean(pan))*sign)*.00052*fs)
        a=max(0,shift);b=max(0,-shift);k=min(len(x)-b,N-a)
        if k>0:out[a:a+k,j]+=x[b:b+k]
def delay(a,echoes):
    out=a.copy()
    for sec,level in echoes:
        offset=round(sec*fs)
        out[offset:]+=a[:-offset,::-1]*level
    return out
def space(x,rt60,amt,hz):
    y=x.copy();a=span(rt60*1.2)
    for j in range(2):
        ir=air(a,164,hz,3)*np.exp(-6.91*a/rt60)*soft(a,.045,.061)
        ir[a<.018+j*.005]=0
        ir/=np.linalg.norm(ir)
        y[:,j]+=signal.oaconvolve(x[:,j]*.73+x[:,1-j]*.27,ir)[:N]*amt
    return y
def write(name,a):
    sf.write(dst/(name+'.wav'),a,fs,subtype='PCM_24')
    print(name,'rms',round(20*np.log10(np.mean(a**2)**.5),2),'peak',round(20*log10(np.max(abs(a))),2),flush=True)
weather=track()
street=track()
room=track()
water=track()
birds=track()
exterior=curve(t,[(0,.8),(.7,1.),(4.5,1.),(6.45,.6),(11.77,.42),(12.17,.85),(17.4,1),(19,.8),(24,.9),(26.82,.66),(27.38,.033),(35.47,.035),(36.29,.61),(41.48,.7),(42.14,1.),(47.3,.78),(48.5,.42),(53,.53),(55,.67),(58.72,.68),(59.965,0)])
wind=curve(t,[(0,.28),(1.8,.61),(3.5,.45),(5.86,.89),(6.4,.95),(11.6,.75),(12.39,.41),(17.71,.64),(22.81,.38),(26.95,.53),(29,.24),(36,1),(41.52,.84),(43.25,.36),(45.56,.77),(50.56,.86),(54.66,.5),(60,.28)])
for az in [-.89,.126,.81]:
    gust=np.interp(t,np.arange(0,60.3,.3),rng.uniform(.4,1.34,201))
    v=air(t,79,515)*.0047+air(t,490,1830)*.00227+air(t,2319,6804)*.00188*gust
    place(weather,0.,v*wind*exterior,az)
place(weather,0,(.0037*air(t,36,134)+.00182*air(t,152,364))*exterior)
# Leaves rustling in clusters, with intermittent dry taps.
for k in range(67):
    s=R.choice((u(0,4.8),u(12,17.7),u(17.4,23.6),u(41.6,47.55),u(54,58)))
    a=span(u(.21,1.44));pan=u(-.97,.97)
    env=soft(a,.12,.3)*(0.65+.35*np.sin(tau*u(4,9.5)*a+u(0,6)))
    place(weather,s,u(.00088,.0026)*air(a,1640,u(5500,9600))*env,pan)
    for i in range(R.randint(2,13)):
        b=span(u(.011,.108))
        place(weather,s+u(0,a[-1]),u(.00072,.0031)*soft(b,.002,b[-1]*.91)*air(b,u(900,2900),u(5500,13400)),pan)
# Streamlet at the granite edge, two microphones with different near-water arrivals.
a=span(7.1)
for pan in (-.91,.68,-.07):
    st=np.interp(a,np.arange(0.,7.3,.1),rng.uniform(.42,1.22,73))
    plash=air(a,218,1485)*.00462+air(a,1690,4190)*.00241+air(a,54,174)*.00394
    place(water,0,plash*st*soft(a,.26,2.2),pan)
for k in range(560):
    s=u(.04,6.28);a=span(u(.013,.14));f=exp(u(np.log(354),np.log(4768)))
    r=u(.023,.134)
    v=np.sin(tau*f*(a+.5*r*a*a/a[-1]))+.156*np.sin(tau*f*1.98*a)
    gain=min(1.,(6.35-s)/1.21)*u(.00061,.00425)
    place(water,s,gain*soft(a,.0015,.005)*np.exp(-a*5/a[-1])*v,u(-.92,.92))
for s,g,p in [(.815,.013,-.45),(2.11,.006,.15),(3.29,.009,.34),(4.98,.006,-.79)]:
    for k in range(19):
        a=span(u(.049,.154));f=u(375,1920)
        x=air(a,780,4601)*.33+np.sin(tau*f*(a+a*a*1.24))
        place(water,s+u(.001,.21),x*g*u(.16,.78)*soft(a,.004,.012)*np.exp(-a*67),p+u(-.112,.112))
water=space(delay(water,[(.045,.15),(.114,.061)]),.51,.154,4812)
# Bird calls drawn as independent frequency curves, each with a little turbulence.
def song(start,scale,gain,pan,kind):
    score=[[(0,.169,[2.44,2.76,2.716,2.244]),(.235,.122,[2.53,2.94,2.56]),(.42,.26,[2.42,2.19,2.43,2.6,2.18,1.88])],
           [(0,.1,[3.3,4.,4.39,4.24]),(.151,.165,[4.35,3.9,3.1]),(.38,.1,[3.2,4.29,4.3])],
           [(0,.124,[1.41,1.62,1.41]),(.24,.23,[1.84,1.954,1.87,1.65]),(.54,.13,[1.44,1.66,1.47]),(.74,.24,[1.95,1.76,1.38])]][kind]
    for s,d,keys in score:
        a=span(d*u(.84,1.1))
        f=np.interp(a,np.linspace(0,a[-1],len(keys)),keys)*1e3*scale
        f+=np.sin(a*114)*u(14,65)+air(a,3,146)*7
        phase=np.cumsum(f)*tau/fs
        v=(np.sin(phase)+.11*np.sin(2*phase+.1)+.04*np.sin(3*phase)+.039*air(a,1755,6410))*soft(a,.032,.061)
        place(birds,start+s,gain*v*u(.68,1.12),pan)
for mark in [(.385,.91,.0112,-.58,0),(1.791,.85,.0094,-.54,0),(3.113,.95,.0054,.78,1),(5.065,.89,.0053,-.31,2),(8.45,1.28,.0021,.02,0),(11.653,1.05,.0044,.58,2),(13.282,.914,.0064,.39,0),(15.92,1.21,.0043,-.748,1),(20.22,.98,.0043,.7,0),(23.35,.817,.0066,-.54,2),(38.362,.915,.00486,.65,0),(42.386,.934,.0108,-.67,2),(43.784,.924,.0083,-.63,2),(45.109,.918,.00695,.73,1),(46.146,1.22,.011,-.47,0),(54.55,.79,.00543,.723,0),(57.22,.79,.00425,.66,0)]:song(*mark)
birds=space(delay(birds,[(.061,.17),(.118,.087),(.174,.072)]),.83,.288,5010)
def steps(out,s,count,period,p1,p2,g,material=0):
    for j in range(count):
        a=span(.283);b=j/max(count-1,1);pan=p1*(1-b)+p2*b
        hit=air(a,69,228)*.73+air(a,510,1070)*.31+air(a,2078,5555)*.155
        toe=air(a,472,1788)*.38+air(a,2141,4807)*.27
        v=hit*np.exp(-a*44)*soft(a,.004,.061)+toe*np.exp(-np.maximum(a-.079,0)*36)*soft(np.maximum(a-.079,0),.009,.041)
        if material:
            v+=.322*np.sin(2*pi*423*a)*np.exp(-a*29)*soft(a,.004,.052)
        else:
            v+=.176*air(a,2860,7500)*soft(a,.015,.217)
        place(out,s+j*period+u(-.024,.028),v*g*(.48+.52*np.sin(pi*b))*(.88 if j%2 else 1)*u(.79,1.203),pan)
steps(street,12.35,11,.473,.66,-.73,.021)
steps(street,18.47,12,.481,-.3,-.694,.022)
steps(street,20.104,8,.552,.51,.15,.011)
steps(street,24.15,6,.446,-.52,.11,.021,1)
steps(room,27.18,5,.592,-.41,-.69,.013,1)
steps(street,42.26,8,.522,-.68,-.24,.012)
# Aluminium bicycle bell, clapper, tyre noise and freewheel ratchet.
for s,g,pan in [(13.41,.028,-.473),(13.594,.019,-.391),(21.96,.011,.31)]:
    a=span(1.576)
    w=air(a,992,4153)*.59*np.exp(-a*253)
    for f,m,d in [(1341,1.,.297),(1343,.56,.259),(2825,.414,.188),(4141,.325,.112),(5357,.204,.102),(8931,.077,.046)]:
        w+=m*np.sin(tau*a*f+u(0,6.2))*np.exp(-a/d)
    place(street,s,g*w*soft(a,.001,.08),pan)
for s,g,d,p in [(12.37,.011,3.94,1),(18.52,.009,4.19,-1),(22.12,.0053,2.73,1)]:
    a=span(d);v=(a-d*.47)*1.575;atten=1/np.sqrt(1+v*v*3.72)
    bicycle=g*atten*soft(a,.61,.78)*(air(a,140,771)*.7+air(a,1355,5354)*.44)
    place(street,s,bicycle,p*.89*np.tanh(v))
    for off in np.arange(.063,d-.076,.0287):
        b=span(.031)
        h=air(b,1770,6320)*.53+np.sin(tau*b*3260)*.35
        power=.012*np.exp(-b*170)*soft(b,.0013,.009)
        place(street,s+off+u(-.0022,.0022),h*power*atten[int(off*fs)]*u(.41,.98),p*.88*np.tanh((off-d*.52)*1.52))
for s,g,d in [(6.23,.0032,6),(13.41,.0042,5.68),(37.34,.0038,5.55),(49.1,.003,5.4),(53.71,.004,5.59)]:
    a=span(d);v=1.6*(a-d*.5)
    motor=np.cumsum(101.-13*np.tanh(v))*tau/fs
    h=air(a,110,821)+.38*air(a,880,4880)+.37*np.sin(motor)+.21*np.sin(2*motor+.61)
    place(street,s,g*h*soft(a,1.,1.)/np.sqrt(1+v*v),.8*np.tanh(v))
street=space(delay(street,[(.037,.17),(.081,.111)]),.711,.195,5600)
# Room tone with ventilation, page movement and a low key action.
a=span(9.68)
for pan in (-.75,.72):place(room,26.62,(air(a,62,224)*.00339+air(a,243,3180)*.00131)*soft(a,.794,.631),pan)
for s in (28.37,28.61,31.78,31.89,32.96):
    a=span(u(.105,.375))
    place(room,s,air(a,918,4590)*.00476*soft(a,.109,.204),u(-.48,.16))
for s in (29.94,30.688,31.431,32.201,32.943):
    a=span(.111)
    place(room,s,.00731*soft(a,.005,.08)*np.exp(-a*38)*air(a,133,1222),u(-.43,.46))
room=space(delay(room,[(.034,.22),(.069,.174)]),1.63,.429,5250)
# At 36 s the lens pulls away from a monitor to reveal rows of desks.
lab=track()
outside=curve(t,[(0,1),(35.81,1),(36.06,.096),(38.79,.109),(39.25,1),(60,1)])
for field in (street,weather,birds):field*=outside[:,None]
a=span(3.58)
for pan in (-.79,.66):
    fans=air(a,88,381)*.00295+air(a,449,1802)*.00161+np.sin(tau*188.61*a)*.00074
    place(lab,35.75,fans*soft(a,.41,.468),pan)
for k,s in enumerate([36.14,36.225,36.393,36.515,36.77,36.847,37.18,37.217,37.36,37.68,38.163,38.28,38.46]):
    a=span(.079)
    f=u(515,730)
    env=soft(a,.0018,.008)*np.exp(-a*91.)
    key=(air(a,700,3310)*.48+np.sin(tau*a*f)*.63+.33*np.sin(tau*a*f*2.78)+air(a,1840,5803)*.276)*env
    p=-.43+.29*(s-36.)
    place(lab,s,key*u(.009,.0149),p)
    place(lab,s+u(.028,.044),key*.00339,p)
room+=space(lab,.611,.246,4934)
for k in range(90):
    s=u(54.11,59.25);a=span(u(.14,.395));freq=u(3760,4860)
    x=soft(a,.042,.085)*np.sin(a*freq*tau)*(.5+.5*np.cos(a*tau*37.6))**2
    place(weather,s,x*u(.00051,.00152),u(-.95,.95))
fade=soft(t,.14,.93)[:,None]
layers=[]
for key,buf,coef in [('01_Wind',weather,1.135),('02_Water',water,1.13),('03_Birds',birds,1.21),('04_Campus',street,1.24),('05_Atrium',room,1.44)]:
    buf*=fade*coef
    write(key,buf);layers.append(buf)
fx=sum(layers)
write('Ambience',fx)
music,rate=sf.read(W/'score'/'music.wav',dtype='float32')
assert music.shape==(N,2) and rate==fs
mix=music+fx
from scipy.ndimage import maximum_filter1d,uniform_filter1d
# Short look-ahead safety limiter. No automatic gain control.
pre=1.342
x=mix*pre
localmax=maximum_filter1d(np.max(np.abs(x),axis=1),size=1501)
reduction=np.minimum(1.,.827/(localmax+.000001))
smooth=uniform_filter1d(reduction,size=693)
x*=smooth[:,None]
write('Between_Two_Wings_Mix',x)
