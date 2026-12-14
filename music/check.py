from pathlib import Path
from scipy import signal as sig
import numpy as np,soundfile as sf
D=Path(__file__).resolve().parent
def level(x):return np.round(10*np.log10(np.maximum(1e-15,x)),1)
for p in [D/'music.wav',*sorted((D/'stems').glob('*.wav'))]:
 a,sr=sf.read(p,dtype='float32')
 mid=(a[:,0]+a[:,1])*.5; side=(a[:,0]-a[:,1])*.5
 f,pow=sig.welch(mid,fs=sr,nperseg=16384)
 edges=[30,60,120,240,480,960,1920,3840,7680,15360,24000]
 tot=[np.sum(pow[(f>=b)&(f<c)])*(f[1]-f[0]) for b,c in zip(edges,edges[1:])]
 print(p.name,'rms',level((a**2).mean()),'pan L/R',round(level((a[:,0]**2).mean())-level((a[:,1]**2).mean()),2),'side dB',level(np.sum(side**2)/np.sum(mid**2)),'cor',round(np.corrcoef(a.T)[0,1],3),'bass to treble',level(tot))
 for i in range(0,60,6) if p.name=='music.wav' else []:
  x=a[sr*i:sr*(i+6)]
  print(i,round(float(np.corrcoef(x.T)[0,1]),3),level((x**2).mean()), level((x**2).max()))
