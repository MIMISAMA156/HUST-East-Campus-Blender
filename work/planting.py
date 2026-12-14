from atelier import *
import gardens as G
import green,life
rng=random.Random(240)
rnd=rng.uniform
def planting(blocks,quick=False):
    def tree(x,y,h,k,l=1,z=0):
        green.tree(x,y,h,k,z,rng.randrange(100000),l)
    rng.seed(1992)
    # Planted islands along the public spine
    B=Batch(6,'微丘  |  树池 · 嵌石压顶')
    def island(x,y,w,d,f=False):
        z=.25
        B.box(cement,x,y,.103,w+.44,d+.44,.253)
        B.box(grnt,x,y,.258,w+.52,d+.52,.113)
        green.lawn(x,y,w,d,.317,rng.randrange(188811),.74 if not quick else .04,flowers=f,leaves=True)
    for x,yy in [(-13.34,[-17.6,7.5,29,48]),(11.48,[-22.6,-4.5,22,39.8])]:
        for j,y in enumerate(yy):
            if x>0 and y>15:continue
            island(x,y,3.02,7.11,j%2==0)
            tree(x,y,rnd(6.,8.35),['ginkgo','maple','camphor','plane'][j],0,.312)
            for k in (-1,1):green.hedge(x,y+k*2.35,2.46,1.3,.54,.316,flowers=j%2==1)
            green.litter(x+(3.53 if x<0 else -3.53),y,3.22,7.4,.022,count=79)
    for j in range(4):
        x=7.9-j*1.66;y=3.8+14.9*j
        if j in (1,2):tree(x,y,6.91,'ginkgo',0,.32);island(x,y,1.56,3)
    # Recessed lawn in the large western court
    island(-63,9.41,40.6,12.78,True)
    for j in range(7):
        tree(-79+j*5.1,9.8+rnd(-2.7,2.7),rnd(6.2,10.4),rng.choice(['maple','camphor','ginkgo']),j%2,.317)
    green.hedge(-66,4.77,31,1.24,.51,.318,flowers=True)
    for x,y in [(-46,-3),(-85,-9),(71,7),(70,18),(-71,20),(-83,22)]:
        island(x,y,2.44,3.12,True);tree(x,y,7.47,'maple' if x<0 else 'ginkgo',1,.315)
    for x,y,w,d in [(-24,-68,15,7),(29,-69.4,19,8),(-7,-63,6,12),(11,-63,6,11),(-62,-73,9,2.7),(65,-79,9,2.8)]:
        green.lawn(x,y,w,d,.047,density=.26 if not quick else 0,base=False)
    for i in range(32):
        x=-132+i*9.24;y=-78.91-.07*x
        if abs(x-6)<6 or abs(x+94)<5 or abs(x-104)<5:continue
        tree(x,y,rnd(6.8,11.9),rng.choice(['plane','camphor','camphor','ginkgo']),1,z=.015 if -72<x<88 else -.045)
    for i in range(35):
        x=-164+i*9.67;y=-103.1-.07*x
        tree(x,y,rnd(9.8,14.9),rng.choice(['plane','camphor','camphor','ginkgo']),1,z=-.07)
    for x in [-75,-59,-30,-24,-6,12,17,34,39,51,75,87]:
        y=-74-.07*x
        tree(x,y,rnd(4.5,7.91),rng.choice(['plane','camphor','ginkgo','maple']),1,.035)
        green.hedge(x,y,3.48,1.69,rnd(.43,.775),.041,flowers=True)
    for j in range(21):
        x=104.4 if j<11 else -111.
        y=(-17+(j%11)*8.96)
        if j<11:x=min(x,78.+(65-y)*.421)
        tree(x+rnd(-1.64,1.65),y,rnd(5.5,10.67),rng.choice(['maple','camphor','ginkgo']),1,-.07)
    for j in range(23):
        x=-94+j*7.34;y=73.8+max(x*.306,0)
        if -11<x<5:continue
        tree(x,y+rnd(-1.9,2.2),rnd(6,11.),rng.choice(['camphor','plane','ginkgo','camphor']),1,-.07)
    B.finish(.015)
    for x,y in [(-8,-17),(7,-21),(-11,9),(-66,19),(-33,-56),(70,6)]:
        green.breeze(x,y,4.,6.4,z=.024,height=6.9,count=10)
        green.litter(x,y,4.2,11,.025,count=125)
    def eligible(x,y):
        if -118<x<119 and -108<y<90:return False
        if abs(y+91+.07*x)<11 or abs(y-449+.11*x)<19 or abs(y+222+.055*x)<9:return False
        if abs(y-102)<6 and -124<x<126 or abs(y-303)<102 and abs(x-123)<59:return False
        if G.inside(x,y,G.river) or G.inside(x,y,G.pond):return False
        for a,b,w,d,h in blocks:
            if abs(x-a)<w*.5+2.6 and abs(y-b)<d*.5+2.6:return False
        return True
    for j in range(0 if quick else 2320):
        x=rnd(-419,421);y=rnd(-342,442)
        if not eligible(x,y):continue
        if rnd(0,1)<.11 and abs(x)<186 and 90<y<256:continue
        tree(x,y,rnd(6.4,17.36),rng.choice(['plane','camphor','camphor','camphor','ginkgo','maple']),2,-.073)
    # More closely spaced mixed canopy between the existing teaching blocks.
    for j in range(3376 if not quick else 0):
        x=rnd(-330,310);y=rnd(-315,-104) if j<1750 else rnd(82,333)
        if not eligible(x,y):continue
        tree(x,y,rnd(8.2,17.43),rng.choice(['plane','camphor','camphor','camphor','ginkgo','plane']),2,-.071)
    for yy in [-111,-116,-170,-173,-196,-233]:
        for j in range(68):
            x=rnd(-268,266);y=yy-.068*x
            if eligible(x,y):tree(x,y,rnd(11,17.54),rng.choice(['camphor','plane','ginkgo','camphor']),2,-.07)
    for j in range(120):
        t=rnd(-75,135)
        x=116.11-.43*(t-25)+rng.choice([-1.,1.])*rnd(15.9,21.45)
        if eligible(x,t):tree(x,t,rnd(6.,12.83),rng.choice(['camphor','camphor','ginkgo','plane']),1,-.073)
    for p,q in ring(G.pond):
        for i in range(3):
            xy,L,a=tf(p,q)
            x,y=xy(rnd(0,L),rnd(-7,11))
            if eligible(x,y) and not (abs(y-123)<5 and abs(x+125)<16):tree(x,y,rnd(6,11.4),rng.choice(['plane','ginkgo','camphor','camphor']),1,-.07)
def hills():
    A=Batch(7,'喻家山  |  林线')
    m=weather('喻家山  |  远林',(.049,.083,.064),.77,0,1.88)
    for k in range(3):
        n=190;d=45;pts=[];faces=[]
        for i in range(d):
            for j in range(n):
                x=-1300+j*14;y=360+i*13+k*187
                z=(.5+.5*sin(i*pi*2/d-pi/2))*(44+8*k+19*cos(j*.135+k*1.43)+12*sin(j*.27)+4*cos(j*.64)+rnd(-3.4,3.4))-.23
                pts.append((x,y,z))
                h=i*n+j
                if i>0 and j>0:faces.append((h-n-1,h-n,h,h-1))
        A.put(m,pts,faces)
    A.finish()
def treesAndBuildings():
    G.waterfront();G.campusroads();G.dressing()
    import atrium,district
    atrium.build()
    blocks=district.build()
    planting(blocks)
    hills()
