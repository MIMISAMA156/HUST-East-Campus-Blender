from pathlib import Path
import sys,math,time
D=Path(__file__).resolve().parent
import cv2 as cv, numpy as np
from PIL import Image,ImageDraw,ImageFont
cv.setNumThreads(3)
W,H=1920,1080
D.joinpath('stars').mkdir(exist_ok=True)
rng=np.random.default_rng(402)
def U(n):return rng.random(n).astype('f')
def N(n):return rng.normal(size=n).astype('f')
def clip(a):return np.clip(a,0.,1.)
def smooth(a):
    x=clip(a)
    return x*x*(3.-2.*x)
def ss(a,b,x):return smooth((x-a)/(b-a))
def glyphs(s,fs,spacing,tw,th):
    f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",fs)
    im=Image.new('L',(fs*6,fs*2))
    p=ImageDraw.Draw(im)
    pos=fs*.25
    for c in s:
        p.text((pos,fs//5),c,font=f,fill=255)
        pos+=f.getlength(c)+spacing
    im=im.crop(im.getbbox()).resize((tw,th),Image.Resampling.LANCZOS)
    return np.array(im,dtype='f')/255
def multinoise():
    neb=np.zeros((H,W),'f')
    for i in range(8):
        s=2<<i
        neb+=cv.resize(N((s,s*2)),(W,H),interpolation=cv.INTER_CUBIC)*(.63**i)
    return neb
def scatter(layer,x,y,m):
    a=x.astype('i');b=y.astype('i')
    x=x-a;y=y-b
    ok=(a>=0)&(a<W-1)&(b>=0)&(b<H-1)&(m>0)
    if not ok.all():a=a[ok];b=b[ok];x=x[ok];y=y[ok];m=m[ok]
    np.add.at(layer,(b,a),m*(1-y)*(1-x))
    np.add.at(layer,(b+1,a),m*y*(1-x))
    np.add.at(layer,(b,a+1),m*(1-y)*x)
    np.add.at(layer,(b+1,a+1),m*y*x)
def bloom(p,sigma,ds):
    sm=cv.resize(p,(W//ds,H//ds),interpolation=cv.INTER_AREA) if ds>1 else p
    sm=cv.GaussianBlur(sm,(0,0),sigma/ds)
    return cv.resize(sm,(W,H),interpolation=cv.INTER_LINEAR) if ds>1 else sm
bgr=np.array([1.4,.91,.67],'f')
y,x=np.ogrid[:H,:W];x=x.astype('f')-W*.5;y=y.astype('f')
n=multinoise()
bg=np.maximum(0.35, (np.exp(-(x/1000)**2-((y-800)/650)**2)*8.5+1.4)*(1+.20*n))
bg=cv.merge([1.98*bg+.75,1.19*bg,.28*bg])
# Star filaments on the edge of the planet
q=80000
u=U(q)*2-1;dx=u*1110;dy=N(q)*N(q)*18+N(q)*9
v=U(q)*6.28;speed=U(q)*10+5
L=(.08+U(q)**6*2+U(q)**140*8.5)*(.35+.65*np.exp(-abs(dy)*.027))*(1+np.cos(.008*dx+1)*.16+np.cos(.028*dx-.4)*.09)
p=850
sx,sy,st,sl=U(p)*W,U(p)*H,U(p)*6.28,(.1+5*U(p)**8+26*U(p)**65)
title=glyphs('GPT-6.3',240,-8,348,71)
astra=glyphs('Astra',510,-29,754,211)
ha,wa=astra.shape
ax=960-wa//2
ay=780
q=46000
yy,xx=np.nonzero(astra>.55);ix=rng.integers(0,len(yy),q)
px=xx[ix]+U(q);py=yy[ix]+U(q)
nx,ny,nz=N(q),N(q),N(q)
rx,ry=U(q),U(q)
sign=U(q);inten=.055+U(q)**4*1.4
uHoriz=np.arange(wa,dtype='f')[None,:]/wa
def render(t):
    ts=t
    F=lambda t0,d:np.exp(-((t-t0)/d)**2)
    arrival=ss(-.15,.31,t)
    out=ss(1.62,2.03,t)
    v1=F(.347,.125)*.52+F(.902,.133)+F(1.463,.161)*.42+F(1.906,.09)*.84
    starY=297-26*ss(.08,1.02,t)+505*ss(1.55,2.32,t)
    starX=55*ss(1.56,2.2,t)
    hght=357-29*arrival+6*np.sin(5*t)+147*ss(1.72,2.18,t)
    opacity=(.33+.67*arrival)*(1-out*.93)
    image=bg.copy()*(.95-out*.56)
    horizon= hght+ .00026*x**2
    diff=y-horizon
    haze=np.exp(-np.abs(diff)/54)*12+22*np.exp(-(diff/25)**2)
    haze*=np.maximum(.12,1+n*.18)*(.86+np.exp(-(x/420)**2)*.14)*opacity
    points=np.zeros((H,W),'f')
    d=1.+.043*(t-.54)+.34*out
    dd=dx*d+v*t+2.8*np.cos(2*t+v)
    Y=hght+.00026*dd*dd+dy*(1+.15*np.sin(3*t+v)+2*out)+3.5*np.sin(dd*.013+2*t)+2*np.cos(dd*.053+v+t*1.23)
    emission=L*(.66+.34*np.sin(v+t*speed))*(.69+.43*np.exp(-((np.abs(dd)-t*1140)/193)**2))*(1+.34*v1)
    scatter(points,dd+960,Y,emission*opacity*155)
    scatter(points,(sx-960)*(1+t*.018)+960,sy+(sy-345)*(.024*t),sl*(.47+.43*np.sin(st+t*3.2))*79*opacity)
    # Condense moving dust into the logotype and lift it to the star.
    start=.395+.526*px/wa+.052*nz
    progress=ss(start-.08,start+.25,t)
    front=ss(start-.31,start+.10,t)
    dep=ss(1.52+.105*rx,1.89+.14*ry,t)
    air=(1-progress)
    cloudX=ax+px+(31*nx+81*sign)*air+(65*nx-(px-wa/2)*.56)*dep
    cloudY=ay+py+air*(56*ny-90*rx-72*np.sin(.005*px+rx*1.3+t*3))+dep*(74*ny-183-90*ry)
    al=((1-ss(.64,1.,progress))+.72*ss(.001,.08,dep))*(1-ss(.33,1.,dep))
    scatter(points,cloudX,cloudY,238*inten*al*front*(1-.58*air))
    S=np.exp(-((t-.516-.53*uHoriz)/.082)**2)
    letterA=ss(.465+uHoriz*.53,.63+uHoriz*.53,t)*(1-ss(1.545,1.706,t))
    letters=astra*letterA
    points[ay:ay+ha,ax:ax+wa]+=letters*(47*S+14)
    # Cold layered halation around fine particles, conserving black levels.
    frame=.69*points+bloom(points,.83,1)*1.54
    frame+=bloom(points,3.9,2)*.79+bloom(points,18,6)*.43+bloom(points,49,12)*.35+haze
    A=np.abs(x-starX);B=np.abs(y-starY)
    r2=A*A+B*B
    strength=(.48+v1*1.025)*(.62+.38*arrival)*(1-ss(1.96,2.16,t))
    rad=1+v1*.63
    flare=408*np.exp(-r2/(56*rad**2)) +168*np.exp(-np.sqrt(r2)/(19*rad))+39*np.exp(-np.sqrt(r2)/(74*rad))
    flare+=295*(np.exp(-A/(1.36*rad)-B/(47*rad))+np.exp(-B/(1.6*rad)-A/(54*rad)))
    flare+=49*np.exp(-B/5.1-A/(131*rad))
    frame+=flare*strength
    image+=cv.merge((frame*1.49,frame*.997,frame*.73))
    image[ay:ay+ha,ax:ax+wa]+=letters[...,None]*np.array([233,230,227],dtype='f')
    h,w=title.shape;top=55
    image[top:top+h,960-w//2:960+w//2]+=title[...,None]*(.24+.76*ss(-.1,.21,t))*(1-ss(1.46,1.8,t))*246
    return np.uint8(np.minimum(image+.5,255))
if __name__=='__main__':
    full=len(sys.argv)>1 and sys.argv[1]=='all'
    t0=time.monotonic()
    frames=range(107) if full else (0,16,31,43,55,67,83,92)
    for i in frames:
        im=render(i/48)
        if full:cv.imwrite(str(D/f'stars/{i:03d}.png'),im,[cv.IMWRITE_PNG_COMPRESSION,1])
        else:cv.imwrite(str(D/f'star{i}.jpg'),cv.resize(im,(720,405),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,95])
        if i%16==0:print(i,round(time.monotonic()-t0,2),flush=True)
