"""HUST • exposed terraces, glazed rooflights and rooftop equipment.

Call after wings.mainblock(). The initial two combined kit meshes are replaced
by individually supported, editable equipment groups. No external geometry or
textures are required. Architectural interpretation of a north-elevation aerial
and winter overhead imagery, not an engineering drawing.
"""
import math,random
from math import sin,cos,tau,radians,pi
from atelier import Batch,world,ring,cols,db,weather,flat,line
from atelier import edge,slate,shell,beam,rail,ivory,mirr,grilles,reveal,roof
from wings import levels,outline,atrium

_stats={}
_top=35.25
_eps=1e-6
_rng=random.Random(82065)

def _materials():
    global steel,drip,basalt,anodized,plinth,vent,conduit,insulation,plate,paving,rust,powder
    steel=weather('机电  |  镀锌风管',(.39,.425,.429),.37,.49,.72)
    drip=weather('楼顶  |  沥青压条',(.049,.063,.074),.52,.16,1.5)
    basalt=flat('楼顶  |  石墨分格带',(.060,.074,.098),.56,.16)
    anodized=flat('机电  |  折边铝槽',(.62,.616,.573),.35,.53)
    plinth=weather('楼顶  |  基座压浆',(.184,.169,.147),.66,.02,1.2)
    vent=flat('机电  |  消光百叶',(.043,.061,.068),.58,.29)
    conduit=weather('机电  |  铜管氧化',(.178,.246,.219),.57,.43,1.25)
    rust=flat('机电  |  陶红防腐漆',(.276,.064,.031),.44,.46)
    insulation=flat('机电  |  绝热套',(.051,.058,.051),.76,.08)
    powder=weather('楼顶  |  冷白氟碳涂层',(.575,.576,.541),.36,.31,.69)
    plate=flat('机电  |  设备铭牌',(.075,.169,.248),.42,.51)
    paving=[weather('退台  |  浅灰方板 %02d'%i,(x*.927,x*.976,x),.53,.092,.97) for i,x in enumerate((.452,.417,.437,.403,.474))]

def _area(poly):
    return sum(x*v-u*y for (x,y),(u,v) in ring(poly))*.5

def _inside(p,poly):
    x,y=p;flag=False
    for (u,v),(a,b) in ring(poly):
        if (v>y)!=(b>y) and x<(a-u)*(y-v)/(b-v)+u:flag=not flag
    return flag

def _cross(p,q,a,b):
    # Interior intersection of two 2D segments, ignoring common end points.
    dx=q[0]-p[0];dy=q[1]-p[1];vx=b[0]-a[0];vy=b[1]-a[1]
    den=dx*vy-dy*vx
    if abs(den)<1e-8:return
    ex=a[0]-p[0];ey=a[1]-p[1]
    u=(ex*vy-ey*vx)/den
    v=(ex*dy-ey*dx)/den
    if 0<u<1 and 0<v<1:return (p[0]+u*dx,p[1]+u*dy)

def _decompose(bound,cutouts,lo,hi):
    """Trapezoid subdivision of the visible deck, including concave corners.

    Horizontal slice boundaries split at segment intersections as well as
    vertices. This also handles a partially coincident parapet on the next
    storey, without requiring a tolerance-sensitive Boolean modifier.
    """
    lines=[(p,q) for poly in [bound]+cutouts for p,q in ring(poly)]
    ys={lo,hi}
    for i,(p,q) in enumerate(lines):
        for t in (p[1],q[1]):
            if lo<t<hi:ys.add(t)
        for a,b in lines[:i]:
            hit=_cross(p,q,a,b)
            if hit and lo<hit[1]<hi:ys.add(hit[1])
    ys=sorted(ys)
    for ya,yb in zip(ys,ys[1:]):
        if yb-ya<.001:continue
        ym=(ya+yb)*.5
        spans=[]
        for (x,y),(u,v) in lines:
            if (y>ym)!=(v>ym):
                slope=(u-x)/(v-y)
                spans.append((x+slope*(ym-y),x+slope*(ya-y),x+slope*(yb-y)))
        spans.sort()
        for (xl,l0,l1),(xr,r0,r1) in zip(spans,spans[1:]):
            if xr-xl<.001:continue
            p=((xl+xr)*.5,ym)
            if not _inside(p,bound) or any(_inside(p,poly) for poly in cutouts):continue
            yield [(l0,ya),(r0,ya),(r1,yb),(l1,yb)]

def _clip(poly,axis,k,sign):
    if not poly:return []
    out=[]
    p=poly[-1];a=(p[axis]-k)*sign
    for q in poly:
        b=(q[axis]-k)*sign
        if (b>=0)!=(a>=0):
            t=a/(a-b)
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
        if b>=0:out.append(q)
        p=q;a=b
    return out

def _tidy(q):
    if not q:return []
    p=q[-1];out=[]
    for v in q:
        if abs(p[0]-v[0])+abs(p[1]-v[1])>.0008:
            out.append(v)
        p=v
    return out if len(out)>=3 and abs(_area(out))>=.0002 else []

def _grid(g,i):
    # Dark felt lies below individual pale cement panels, as in the real decks.
    B=Batch(g,'第 %d 层  |  退台方格铺装与排水带'%i)
    z=levels[i]
    bound=outline(g,i-1)
    cuts=([outline(g,i)] if i<8 else [])+([atrium] if g==1 else [])
    # The longitudinal axis of each wing is its own setting-out line.
    zones=([(-100,-18.6,20),(-18.6,27.98,0),(27.98,100,0)] if g==1 else
           [(-100,-16.6,-20.65),(-16.6,38.54,7.5),(38.54,100,20.35)])
    if i<8:zones=[(-100,0,20 if g==1 else -20.1),(0,100,0 if g==1 else 20.35)]
    step=3.66 if i<8 else 3.95
    gap=.49 if i<8 else .347
    if i==8 and g==1:gap=.339
    count=0;surface=0.
    for lo,hi,deg in zones:
        ang=radians(deg);c=cos(ang);s=sin(ang)
        def UV(p):return (p[0]*c+p[1]*s,p[1]*c-p[0]*s)
        def XY(p,h):return (p[0]*c-p[1]*s,p[0]*s+p[1]*c,h)
        for region in _decompose(bound,cuts,lo,hi):
            region=_tidy(region)
            if not region:continue
            B.face(basalt if i<8 else drip,[(x,y,z+.009) for x,y in region])
            surface+=abs(_area(region))
            local=[UV(p) for p in region]
            us,vs=zip(*local)
            for u in range(math.floor(min(us)/step),math.floor(max(us)/step)+1):
                left=u*step+gap*.5;right=(u+1)*step-gap*.5
                column=_clip(_clip(local,0,left,1),0,right,-1)
                if not column:continue
                for v in range(math.floor(min(vs)/step),math.floor(max(vs)/step)+1):
                    front=v*step+gap*.5;back=(v+1)*step-gap*.5
                    poly=_tidy(_clip(_clip(column,1,front,1),1,back,-1))
                    if not poly:continue
                    k=(u*73856093^v*19349663^i*83492791^g*793)%43
                    col=paving[k%len(paving)]
                    elev=z+.042+(k%7)*.001
                    B.face(col,[XY(p,elev) for p in poly])
                    # Vertical tile returns on actual edges, never across subdivision cuts.
                    for p,q in ring(poly):
                        if abs(p[0]-q[0])<.0002 and (abs(p[0]-left)<.0002 or abs(p[0]-right)<.0002) or abs(p[1]-q[1])<.0002 and (abs(p[1]-front)<.0002 or abs(p[1]-back)<.0002):
                            B.face(slate,[XY(p,z+.008),XY(q,z+.008),XY(q,elev),XY(p,elev)])
                    count+=1
    ob=B.finish()
    if ob:
        ob['铺装投影面积 m²']=round(surface,2)
        ob['网格节距 m']=step
        ob['楼板标高 m']=z
        _stats['area']+=surface

def _corners(x,y,L,D,a):
    c=cos(a);s=sin(a)
    return [(x+t*c-u*s,y+t*s+u*c) for t,u in [(-L/2,-D/2),(L/2,-D/2),(L/2,D/2),(-L/2,D/2)]]

def _overlap(P,Q):
    for corners in (P,Q):
        for p,q in zip(corners[:2],corners[1:3]):
            x=q[0]-p[0];y=q[1]-p[1]
            a=[u*x+v*y for u,v in P];b=[u*x+v*y for u,v in Q]
            if max(a)<min(b) or max(b)<min(a):return False
    return True

def _admit(g,poly,occupied):
    bound=outline(g,7)
    if any(not _inside(p,bound) for p in poly):return False
    if any(_cross(p,q,u,v) for p,q in ring(poly) for u,v in ring(bound)):return False
    if g==1 and _overlap(poly,atrium):return False
    return not any(_overlap(poly,other) for other in occupied)

def _schedule(g):
    # Equipment footprints in local coordinates (x, y, angle, width, depth),
    # based on the rooftop plant visible on the north-side aerial.
    jobs=[]
    def add(k,x,y,a,w,d):jobs.append((k,x,y,radians(a),w,d))
    def wing(origin,deg):
        c=cos(radians(deg));s=sin(radians(deg))
        def emit(k,t,v,w,d):add(k,origin[0]+t*c-v*s,origin[1]+t*s+v*c,deg,w,d)
        return emit
    if g==1:
        add('lift',-84.8,40.05,0,10.1,8.8)
        add('lift',-36.6,36.79,0,10.6,8.58)
        add('lift',-24.,-4.1,90,8.67,7.49)
        add('lift',-25.3,-29.4,0,9.13,8.36)
        add('rack',-78.4,53.54,0,18.47,4.51)
        add('rack',-62.56,31.95,0,24.13,4.88)
        add('rack',-31.8,8.97,90,27.88,4.86)
        add('rack',-23.12,33.47,90,15.77,5.27)
        add('rack',-31.59,-14.16,90,15.88,4.58)
        add('light',-23.39,15.77,90,18.94,5.4)
        add('light',-45.,45.03,0,12.05,6.69)
        add('short',-85.1,31.46,0,8.9,3.5)
        f=wing((-90.,-63.10),20)
        f('lift',9.77,14.52,9.74,8.53)
        f('rack',18.25,4.54,26.6,5.5)
        f('rack',47.1,4.7,25.48,5.36)
        f('light',37.87,14.35,38.62,6.85)
        f('rack',11.41,22.54,15.89,4.74)
        f('short',16.56,28.61,10.27,3.62)
        f('short',-.74,16.12,6.71,3.44)
    else:
        f=wing((19.43,-36.82),-20.86)
        f('lift',12.81,13.24,10.88,8.09)
        f('lift',79.02,13.55,8.24,8.31)
        f('rack',17.2,4.63,22.9,5.28)
        f('rack',46.16,4.48,26.67,5.12)
        f('rack',74.76,4.54,22.59,5.14)
        f('light',47.41,14.42,42.16,6.47)
        f('rack',71.8,27.54,19.96,5.57)
        f('short',78.44,21.46,16.46,3.59)
        f=wing((19.41,-36.82),97.5)
        f('lift',37.87,-12.06,9.71,8.14)
        f('lift',69.29,-11.53,8.27,8.07)
        f('rack',21.76,-4.11,20.52,4.95)
        f('rack',49.48,-4.22,27.37,5.01)
        f('rack',74.11,-4.02,15.11,4.42)
        f('light',54.79,-12.72,16.71,5.42)
        add('lift',67.77,65.01,20,8.13,7.02)
        add('rack',66.82,76.71,20,9.4,4.35)
        f=wing((26.0,38.55),20.2)
        f('rack',12.71,4.21,23.16,4.75)
        f('light',16.06,10.61,26.41,4.89)
        f('short',34.25,4.15,15.75,3.79)
    occupied=[]
    for kind,x,y,a,w,d in jobs:
        ok=False
        for shrink in ((0,) if kind=='lift' else (0,2.45,5.04)):
            length=w-shrink
            if length<5:break
            for dx,dy in [(0,0),(.6,0),(-.6,0),(0,.74),(0,-.74),(1.3,0),(-1.3,0),(0,1.62),(0,-1.62),(2.7,0),(-2.7,0),(0,2.9),(0,-2.9)]:
                xx=x+cos(a)*dx-sin(a)*dy;yy=y+sin(a)*dx+cos(a)*dy
                poly=_corners(xx,yy,length+1.01,d+1.01,a)
                if _admit(g,poly,occupied):
                    ok=True;occupied.append(poly)
                    yield (kind,xx,yy,a,length,d)
                    break
            if ok:break
        if not ok:print('Roof clearance: omit',g,kind,round(x,1),round(y,1))

class Plant:
    """Module-local axes. All vertical dimensions refer to structural top."""
    def __init__(self,b,x,y,a):
        self.b=b;self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def p(self,t,u,h):
        return (self.x+t*self.c-u*self.s,self.y+t*self.s+u*self.c,_top+h)
    def box(self,m,t,u,h,w,d,z,angle=0):
        self.b.box(m,*self.p(t,u,h+z*.5),w,d,z,self.a+angle)
    def tube(self,m,p,q,r,n=8):
        self.b.tube(m,self.p(*p),self.p(*q),r,n)
    def quad(self,m,v):
        self.b.face(m,[self.p(*p) for p in v])

def _louver(V,t,u,h,w,dz):
    # Small inset metal louvres with a perimeter trim and sloping blade lips.
    B=V.box
    B(vent,t,u,h,w,.075,dz)
    for s in (-1,1):B(edge,t+s*(w-.046)*.5,u-.024,h,.048,.074,dz)
    n=max(3,round(dz/.137))
    for j in range(n+1):
        B(slate,t,u-.047,h+j*(dz-.042)/n,w-.045,.102,.04)

def _lift(V,L,D):
    # Staircase and lift overruns, with capped parapets, access doors,
    # ventilation panels, lightning collectors and a projecting rainhood.
    B=V.box;T=V.tube
    H=_rng.choice((3.09,3.20,3.49,3.74))
    length=L-.82;depth=D-1.21
    B(plinth,0,.24,-.015,length+.36,depth+.29,.252)
    B(shell,0,.24,.19,length,depth,H-.19)
    B(drip,0,.24,H-.08,length+.18,depth+.16,.21)
    B(slate,0,.24,H+.11,length,depth,.08)
    for s in (-1,1):
        # Returning coping around the flat roof.
        B(ivory,s*(length-.108)*.5,.24,H+.08,.155,depth,.35)
        B(anodized,s*(length-.108)*.5,.24,H+.406,.241,depth+.21,.093)
        B(ivory,0,.24+s*(depth-.108)*.5,H+.08,length-.19,.15,.35)
        B(anodized,0,.24+s*(depth-.108)*.5,H+.414,length-.174,.24,.093)
        for j in range(1,4):
            B(slate,s*(length+.008)*.5,.24,.14+j*.686,.026,depth-.065,.018)
        B(conduit,s*(length+.14)*.5,.24+depth*.33,.086,.148,.148,H+.04)
        B(edge,s*(length+.15)*.5,.24+depth*.33,H,.235,.211,.181)
        for k in (.38,1.68,2.86):
            B(slate,s*(length+.104)*.5,.24+depth*.33,k,.28,.206,.049)
    y=.24-depth*.5;x=length*.17
    B(beam,x,y-.031,.207,1.8,.182,2.22)
    for s in (-1,1):
        B(slate,x+s*.401,y-.133,.242,.775,.054,2.072)
        B(steel,x+s*.425,y-.203,1.51,.56,.096,.51)
        B(vent,x+s*.425,y-.259,1.587,.479,.019,.34)
        B(anodized,x+s*.114,y-.217,1.02,.034,.13,.291)
    B(edge,x,y-.31,2.53,2.12,.81,.13)
    for j in range(2):
        B(plinth,x,y-.248-j*.27,.029,1.92,.585,.183-.085*j)
    _louver(V,-length*.22,y-.043,1.18,length*.33,.99)
    for j in range(1,round(length/1.74)):
        t=-length*.5+length*j/round(length/1.74)
        B(slate,t,.249+depth*.5,.16,.031,.026,H-.27)
    # Raised smoke hatch with four panels and a safety upstand.
    B(plinth,-1.,.71,H+.18,2.88,2.07,.32)
    for i in range(4):B(rail,-2.01+i*.68,.71,H+.49,.625,1.97,.09)
    B(edge,-1.,.71,H+.578,2.81,.112,.063)
    if _rng.random()<.68:
        T(edge,(length*.38,depth*.34,H+.1),(length*.38,depth*.34,H+2.37),.031,8)
        B(slate,length*.38,depth*.34,H+.15,.281,.317,.41)
    _stats['shafts']+=1

def _rooflight(V,L,D):
    B=V.box;F=V.quad
    B(plinth,0,0,-.018,L,D,.247)
    B(drip,0,0,.226,L-.16,D-.15,.234)
    B(beam,0,0,.445,L-.24,D-.21,.046)
    n=round(L/1.46);pitch=(L-.2)/n;half=D*.5-.13
    for j in range(n):
        start=-L*.5+.1+pitch*j
        finish=start+pitch-.084
        for sign in (-1,1):
            m=_rng.choice([mirr,mirr,mirr,rail,mirr])
            verts=[(start,0,.787),(finish,0,.787),(finish,sign*half,.494),(start,sign*half,.494)]
            F(m,verts if sign==1 else verts[::-1])
            V.tube(edge,(start-.041,.0,.792),(start-.041,sign*half,.506),.065,6)
            if j==n-1:V.tube(edge,(finish+.05,.0,.792),(finish+.05,sign*half,.506),.065,6)
    for s in (-1,1):
        B(edge,0,s*half,.456,L-.11,.17,.137)
        e=s*(L/2-.096)
        tri=[(e,-half,.484),(e,half,.484),(e,0,.794)]
        F(slate,tri if s==1 else tri[::-1])
        B(steel,e,0,.47,.185,D-.16,.057)
    B(anodized,0,0,.758,L-.11,.18,.107)
    _stats['lights']+=1

def _fan(V,x,y,z):
    T=V.tube;B=V.box
    T(slate,(x,y,z-.018),(x,y,z+.066),.393,16)
    T(reveal,(x,y,z+.065),(x,y,z+.077),.341,16)
    T(vent,(x,y,z+.077),(x,y,z+.101),.092,8)
    for i in range(4):
        B(steel,x,y,z+.1,.760,.021,.023,i*pi*.25)
    for i in range(2):
        B(vent,x-.16+i*.32,y,z+.119,.019,.613,.016)

def _rack(V,L,D,short):
    """Condenser string resting on two rails. Pipe collars, acoustic wall,
    cable tray, secondary branch lines, turnout elbows and visible brackets."""
    B=V.box;T=V.tube
    n=max(2,int((L-1.07)/2.14))
    pitch=(L-.85)/n;left=-(n-1)*pitch*.5
    cy=-D*.5+.84
    wall_y=D*.5-.19;H=1.64 if short else 2.60
    B(plinth,0,0,-.014,L,D,.090)
    B(drip,0,0,.074,L-.11,D-.11,.027)
    B(plinth,0,cy,-.01,L-.43,1.61,.167)
    for s in (-1,1):B(steel,0,cy+s*.53,.151,L-.58,.16,.14)
    # Upstand for the acoustic screen, lighter colour on the outward face.
    B(plinth,0,wall_y,-.012,L,.344,.29)
    B(beam,0,wall_y,.247,L-.05,.104,H-.251)
    posts=round(L/2.42)
    for j in range(posts):
        x=(j-(posts-1)*.5)*L/posts
        B(powder,x,wall_y+.056,.229,L/posts-.031,.12,H-.23)
    for j in range(posts+1):
        B(edge,(j-posts/2)*L/posts,wall_y-.087,.21,.095,.127,H-.21)
    B(anodized,0,wall_y,H-.034,L+.087,.317,.097)
    # Stiffened end returns and a rack of galvanized channel sections.
    for s in (-1,1):
        t=s*(L*.5-.071)
        B(ivory,t,wall_y-.48,.063,.135,.94,H-.068)
        B(edge,t,wall_y-.49,H-.031,.195,.94,.071)
        B(plinth,t,-.62,.019,.104,1.91,.221)
        B(steel,t,wall_y-1.08,.094,.079,.097,H-.076)
        for j in range(5):
            B(slate,t,wall_y-.61,.34+j*(H-.55)/5,.165,.77,.068)
    if not short:
        for j in [-1,1]:
            tx=j*(L*.5-.136)
            T(edge,(tx,wall_y-.109,H-.12),(tx,wall_y-1.08,1.25),.058,7)
    for j in range(n):
        t=left+pitch*j
        Hc=_rng.choice((1.27,1.37,1.45)) if short else _rng.choice((1.39,1.44,1.55))
        B(slate,t,cy,.25,1.98,1.34,.162)
        B(powder,t,cy,.378,1.896,1.228,Hc)
        _louver(V,t-.092,cy-.617,.547,1.493,Hc-.32)
        B(plate,t+.825,cy-.632,.339+Hc-.411,.118,.056,.29)
        B(edge,t,cy,.37+Hc,1.913,1.279,.092)
        for s in (-1,1):
            _fan(V,t+s*.449,cy,.462+Hc)
            B(vent,t+s*.943,cy,.625,.044,.881,.714)
        _stats['condensers']+=1
    # A fixed tee and saddle supporting every branch, mitred vertical return.
    mains=[(insulation,.099),(edge,.072),(conduit,.061)]
    if short:mains=mains[:2]
    for k,(m,r) in enumerate(mains):
        y=cy+.98+k*.31
        h=.39+r
        start=-L*.5+.175;finish=L*.5-.17
        T(m,(start,y,h),(finish,y,h),r,9)
        T(m,(start,y,h+.035),(start,y,.083),r,9)
        T(m,(finish,y,h+.039),(finish,y,.084),r,9)
        for j in range(n):
            t=left+pitch*j
            T(steel,(t-.104,y,h),(t+.082,y,h),r+.021,9)
            # Small branch behind the unit. Height offsets prevent the
            # branch returns from passing through adjacent horizontal lines.
            tx=t+.46-.39*k;tz=h+.31+.148*k
            T(m,(tx,y,h),(tx,y,tz+.041),r*.67,7)
            T(m,(tx,y,tz),(tx,cy+.52,tz),r*.66,7)
            if k==1 and j%3==0:
                T(rust,(tx,y,tz-.18),(tx,y,tz-.11),r*1.12,8)
    for j in range(n+1):
        t=(j-n/2)*pitch
        span=.68+.31*(len(mains)-1)
        u=cy+.94+.155*(len(mains)-1)
        B(plinth,t,u,-.01,.33,span,.23)
        B(steel,t,u,.217,.147,span-.18,.189)
    if not short:
        # Supply duct, segmented into folded sheet-metal lengths. 
        u=wall_y-.81
        if u-.41>cy+1.86:
            B(steel,0,u,.394,L-.28,.803,.68)
            B(slate,0,u,.319,L-.33,.714,.083)
            for j in range(n+1):
                t=(j-n/2)*pitch
                B(edge,t,u,.36,.073,.86,.758)
                B(plinth,t,u,-.01,.291,.946,.358)
            for s in (-1,1):
                B(steel,s*(L*.5-.55),u,.015,.883,.75,.77)
                B(vent,s*(L*.5-.57),u,1.067,.55,.61,.062)
    _stats['banks']+=1

def _plant(g):
    names={'lift':'楼梯间与检修门','light':'双坡采光窗','rack':'空调排与隔声屏','short':'小型机组与阀组'}
    for i,(kind,x,y,a,L,D) in enumerate(_schedule(g)):
        B=Batch(g,'屋面  |  %02d · '%(i+1)+names[kind])
        V=Plant(B,x,y,a)
        if kind=='lift':_lift(V,L,D)
        elif kind=='light':_rooflight(V,L,D)
        else:_rack(V,L,D,kind=='short')
        # Assert every footprint is supported by the actual top plate,
        # excluding the separate west atrium daylight aperture.
        check=outline(g,7)
        for xx,yy,zz in B.v:
            if zz<=_top+.065:
                if not _inside((xx,yy),check) or g==1 and _inside((xx,yy),atrium):
                    raise ValueError(('unsupported roof equipment',kind,g,xx,yy))
                _stats['contacts']+=1
        ob=B.finish()
        if ob:
            ob['屋面支承标高 m']=_top
            ob['参考']='校方竣工航拍，机电布置按可见形态推演'

def build():
    """Replace the two temporary roof-kit meshes built for quick shell checks."""
    global _top
    _top=levels[-1]
    _stats.clear()
    _stats.update(area=0.,contacts=0,condensers=0,banks=0,lights=0,shafts=0)
    _rng.seed(82065)
    _materials()
    for g in (1,2):
        old=[o for o in cols[g].objects if o.name.startswith('屋面  |  冷凝机组 · 通风井 · 镀锌管')]
        for i in range(5,9):_grid(g,i)
        _plant(g)
        # Retain a copy of the initial kit inside the saved project as an
        # unlinked mesh, with no duplicate visible or renderable objects.
        for ob in old:
            ob.data.use_fake_user=True
            cols[g].objects.unlink(ob)
    _stats['area']=round(_stats['area'],2)
    print('Terrace audit',_stats,flush=True)
    return dict(_stats)

