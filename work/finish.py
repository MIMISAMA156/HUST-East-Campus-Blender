"""Between Two Wings — full-frame, 16-bit source, floating-point finish. No frame interpolation."""
import sys,os,time,subprocess,math
from pathlib import Path
W=Path(__file__).resolve().parent;OUT=W.parent/'outputs'
sys.path.insert(0,str(W/'libs'))
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
import cv2 as cv
cv.setNumThreads(2)
cuts=np.array([1,145,289,433,577,649,721,793,865,1009,1153,1297,1441])
def smooth(t):
    t=max(0.,min(1.,t));return t*t*(3.-2.*t)
def fade(f,st,up,end,down):
    return smooth((f-st)/(up-st))*smooth((end-f)/(end-down))
def title(f):
    if f<=144:return 'A',fade(f,13,42,137,111)
    if f<=288:return 'B',fade(f,153,175,275,250)
    if f>=1297:return 'C',fade(f,1310,1340,1437,1413)
    return 'X',0.
def label(key):
    a=cv.imread(str(W/'titles'/(key+'.png')),cv.IMREAD_UNCHANGED)
    alpha=np.ascontiguousarray(a[:,:,3]/np.float32(255.))
    return np.ascontiguousarray(a[:,:,:3]/np.float32(255.)),alpha[:,:,None],cv.GaussianBlur(alpha,(0,0),4)[:,:,None]
def gauss(x,r):return cv.GaussianBlur(x,(0,0),r)
def lum(X):return cv.transform(X,np.array([[.0722,.7152,.2126]],np.float32))
def scale(x,size):return cv.resize(x,size,interpolation=cv.INTER_LINEAR)
def vector(*a):return np.array(a,dtype='f').reshape(1,1,-1)
def curve(s,x,y):
    m=0
    table=np.interp(np.linspace(0,1,65536),x,y).astype('f')
    return table[s]
class Lab:
    def __init__(self,w=1920,h=1080,lettering=True):
        self.w=w;self.h=h;self.size=(w,h);self.small=(w//4,h//4);self.medium=(w//2,h//2)
        self.tags={k:label(k) for k in 'ABC'} if lettering else {}
        self.lettering=lettering
        y,x=np.mgrid[0:h,0:w].astype('f');u=2*x/w-1;v=2*y/h-1
        r2=(u*u+.59*v*v)
        self.dark=(1-.088*r2**1.45)[:,:,None]
        self.grad=((.5+.5*v)**2)[:,:,None]
        self.glow=np.exp(-((u+.74)**2/.78+(v+.928)**2/.542))[:,:,None]
        self.west=np.exp(-((u+.04)**2/.324+(v+.76)**2/.639))[:,:,None]
        self.fringe=(x+u*r2*.275,y+v*r2*.178)
        self.noise=np.random.default_rng(1952).normal(size=(h+180,w+160)).astype('f')
        self.seq=[]
        points=[0,.035,.11,.22,.4,.56,.69,.8,.91,1.]
        for j in range(12):
            xs=[.012,.043,.114,.221,.405,.574,.713,.833,.935,.985]
            if j==1:xs=[.012,.039,.086,.177,.361,.577,.721,.842,.94,.986]
            if j==10:xs=[.014,.041,.089,.175,.355,.566,.716,.84,.94,.989]
            if j in (4,5,6,7):xs=[.014,.04,.114,.229,.413,.578,.711,.827,.917,.985]
            if j==11:xs=[.012,.041,.122,.236,.433,.596,.743,.853,.935,.984]
            self.seq.append(np.interp(np.linspace(0.,1.,65536),points,xs).astype('f'))
    def expose(self,im,f):
        j=int(np.searchsorted(cuts,f,side='right')-1)
        if im.dtype==np.uint8:im=im.astype('uint16')*257
        if im.shape[1]!=self.w:im=scale(im,self.size)
        im=self.seq[j][im[:,:,:3]]
        # Neutral density in the sky, fine contrast in the architecture.
        small=cv.resize(im,self.small,interpolation=cv.INTER_AREA)
        luma=lum(small)
        hot=np.clip((luma-.676)*3.08,0.,1.)
        kernel=np.maximum(0.,small-.59)*hot[:,:,None]
        bloom=gauss(kernel,3.38)*.172+gauss(kernel,16.)*.133
        detail=luma-gauss(luma,4.83)
        light=(.059 if j not in (1,10) else .093)*detail
        bloom*=vector(.776,.914,1.094)
        temp=[1.0,.97,1.08,.96,.52,.28,.62,.36,1.14,1.24,.89,.46][j]
        sat=[.975,1.062,.989,1.015,.941,.978,.94,.95,1.014,.963,1.066,.981][j]
        # Gate warm highlights and hold a cool, nearly neutral shadow.
        warm=np.clip((luma-.254)*1.58,0.,1.)[:,:,None]
        tone=(vector(.0092,.0055,-.0028)*(1-warm)+vector(-.032,.0046,.035)*warm)*temp
        tint=scale(bloom+tone+light[:,:,None],self.size)
        if j==11:tint+=vector(.019,.002,-.008)
        im=cv.addWeighted(im,sat,cv.cvtColor(lum(im),cv.COLOR_GRAY2BGR),1-sat,0.)
        im+=tint
        if j in (0,1,3,8,9,10):
            lightspot=self.west if j in (0,8,9) else self.glow
            im+=lightspot*vector(.012,.026,.053)*([1.,1.,0.,.49,0.,0.,0.,0.,.91,1.,.72,0.][j])
        im*=self.dark
        im[:,:,0]=cv.remap(im[:,:,0],*self.fringe,interpolation=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        # Photochemical finish and a little acutance after path-trace denoising.
        im=cv.addWeighted(im,1.113,gauss(im,.91),-.113,0)
        sy=(f*43)%179;sx=(f*71)%159
        im+=self.noise[sy:sy+self.h,sx:sx+self.w,None]*.00288
        if self.lettering:
            k,t=title(f)
            if t>.00001:
                txt,a,b=self.tags[k]
                shade=.82 if k=='B' else (.74 if k=='C' else .565)
                im*=1.-self.grad*(shade*t)
                im*=1.-b*(t*.49)
                im+=a*t*(txt-im)
            im*=smooth((f-1)/17)*smooth((1440-f)/35)
        return np.clip(im,0.,1.)
def negative(f):
    return W/'negative'/f'{f:04d}.png'
def frameset(f):
    p=negative(f)
    if p.exists():return cv.imread(str(p),cv.IMREAD_UNCHANGED)
    folder=W/'proof'
    for k in ('r','f','u','b','v'):
        src=folder/f'{k}{f}.jpg'
        if src.exists():return cv.imread(str(src))
    raise FileNotFoundError(str(p))
def tests():
    lab=Lab();images=[]
    for f in [62,154,201,356,479,597,686,735,848,947,1090,1250,1350,1424]:
        a=lab.expose(frameset(f),f)
        img=np.rint(255*a).astype('uint8')
        cv.imwrite(str(W/'proof'/f'col{f}.jpg'),img,[cv.IMWRITE_JPEG_QUALITY,96])
        part=cv.resize(img,(560,315),interpolation=cv.INTER_AREA);images.append(part)
    data=np.vstack([np.hstack(images[i:i+2]) for i in range(0,len(images),2)])
    cv.imwrite(str(W/'proof'/'grade.jpg'),data,[cv.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':tests()
