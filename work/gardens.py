from atelier import *
import green,life
from wings import outline
from mathutils.geometry import intersect_point_tri_2d
R=random.Random(10101)
gr=P=pbr('坡地  |  秋日生境','grass_ground',5.33,(.71,1.115,.82),.5)
wet=weather('驳岸  |  潮湿花岗石',(.074,.092,.077),.29,.16,1.2)
mud=weather('驳岸  |  苔藓',(.134,.14,.068),.8,0,1.42)
track=flat('田径场  |  氧化铁红',(.28,.065,.039),.74)
rc=[(286,-460),(256,-185),(227,-130),(186,-102),(169,-81),(151,-35),(116,25),(104,60),(101,91),(96,109),(49,186),(15,281),(23,361),(111,448),(148,586)]
lk=[(-205,94),(-124,88),(-130,185),(-150,231),(0,330),(43,430),(-9,435),(-97,350),(-160,340),(-189,365),(-222,330),(-221,262),(-267,175),(-252,130)]
def soften(poly,n=2,loop=False):
    for j in range(n):
        res=[] if loop else [poly[0]]
        for p,q in (ring(poly) if loop else zip(poly,poly[1:])):
            for t in (.25,.75):res.append((p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t))
        if not loop:res.append(poly[-1])
        poly=res
    return poly
def offset(pts,d,loop=False):
    out=[]
    for j,p in enumerate(pts):
        a=pts[j-1] if j or loop else p;b=pts[(j+1)%len(pts)] if j+1<len(pts) or loop else p
        v=(V(b)-V(a)).normalized()
        out.append((p[0]-v.y*d,p[1]+v.x*d))
    return out
def strip(B,m,pts,z,w,lateral=0,loop=False):
    if lateral:pts=offset(pts,lateral,loop)
    aa=offset(pts,-w*.5,loop);bb=offset(pts,w*.5,loop)
    for j in range(len(pts) if loop else len(pts)-1):
        k=(j+1)%len(pts)
        B.face(m,[(*aa[j],z),(*aa[k],z),(*bb[k],z),(*bb[j],z)])
def inside(x,y,poly):
    v=False
    for (a,b),(c,d) in ring(poly):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:v=not v
    return v
def watermat():
    m=flat('水  |  风纹 Zwei',(.012,.029,.025),.139,.38)
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['IOR'].default_value=1.333
    p.inputs['Coat Weight'].default_value=.52;p.inputs['Coat Roughness'].default_value=.119
    ln=m.node_tree.links.new
    g=node(m,'NewGeometry',-1680,260)
    tx=times(m,g.outputs['Position'],(1.2,3.95,.9),-1410,223)
    mp=node(m,'Mapping',-1180,220);ln(tx,mp.inputs[0])
    for k in (-1,1442):
        mp.inputs['Location'].default_value=(k*.004,k*.016,0)
        mp.inputs['Location'].keyframe_insert('default_value',frame=k)
    n=grain(m,mp.outputs[0],2.51,2,-850,130)
    v=grain(m,mp.outputs[0],.46,3,-850,-222)
    part=bump(m,n.outputs[0],.56,.020,-540,120)
    bump(m,v.outputs[0],.55,.03,-302,30,part)
    return m
def waterfront():
    global pond,river
    pond=soften(lk,3,True)
    ctr=soften(rc,3)
    wp=offset(ctr,9.7)
    ep=offset(ctr,-9.7)
    river=wp+ep[::-1]
    B=Batch(5,'溪岸  |  卵石护坡 · 亲水步道')
    B.slab(gr,[(-1400,-1200),(1400,-1200),(1400,1200),(-1400,1200)],-.07,0,[river,pond[::-1]])
    wa=watermat()
    for pts in [river,pond]:
        B.slab(wa,pts,-1.37)
        line(B,wet,pts,-1.32,1.03,.793)
        line(B,mud,pts,-.56,.97,.84)
        line(B,cement,pts,-.102,1.01,.233)
        for p,q in ring(pts):
            if pts is river and -81 < p[1] < 100:continue
            xy,L,a=tf(p,q)
            for j in range(round(L/1.55)):
                t=R.random()*L;r=R.uniform(.18,.68)
                B.tube(R.choice([mud,slate,wet]),(*xy(t,R.uniform(-.96,.96)),-1.43),(*xy(t,R.uniform(-.78,.78)),R.uniform(-1.2,-.68)),r,6,r*.68)
    for j in (-1,1):
        path=offset(ctr,j*12.16)
        strip(B,flagstone,path,.004,3.45)
        for t in (-1,1):line(B,edge,offset(path,1.69*t),.02,.09,.086,False)
        railpts=offset(ctr,j*10.21)
        for a,b in zip(railpts[:-1],railpts[1:]):
            xy,L,alpha=tf(a,b)
            if abs(a[1]-110)<9 or abs(a[1]+104)<12:continue
            for k in range(math.ceil(L/2.32)):
                B.tube(beam,(*xy(k*L/math.ceil(L/2.32),0),-.12),(*xy(k*L/math.ceil(L/2.32),0),1.077),.043,8)
            for h in (.19,.46,.75,1.06):B.seg(beam if h<1 else wood,a,b,h,.048 if h<1 else .108,.032 if h<1 else .076)
    for X,Y,w,ang in [(96,105,9.,-.07),(182,-104,18.5,-.07),(114,437,28,-.11)]:
        B.box(cement,X,Y,-.45,46,w,.762,ang)
        B.box(rd,X,Y,-.035,46,w-.3,.07,ang)
        for k in (-1,1):
            d=k*(w/2-.18)
            for t in range(-22,23,2):
                B.box(shell,X+t*cos(ang)-d*sin(ang),Y+d*cos(ang)+t*sin(ang),.563,.184,.19,1.29,ang)
            for z in (.2,.91,1.14):B.box(shell,X-d*sin(ang),Y+d*cos(ang),z,45,.154,.136,ang)
    B.finish()
    A=Batch(5,'浅湾  |  水杉栈台')
    for j in range(86):
        A.box(wood,-134.5+j*.236,123,.075,.224,4.58,.22)
    for j in (-1,1):
        A.box(beam,-124.46,123+j*1.93,-.126,20.4,.26,.28)
        for i in range(6):A.tube(wood,(-134+i*3.34,123+j*1.93,-2.4),(-134+i*3.34,123+j*1.93,.37),.167,10)
    A.finish()
def campusroads():
    G=Batch(6,'路网  |  喻家湖东路 · 校内环线')
    block=[(-110,-57),(-83,-69),(-15,-46),(18,-46),(108,-81),(122,-76),(110,-31),(80,-4),(85,67),(71,94),(-5,73),(-102,71),(-103,13)]
    G.slab(flagstone,block,-.012,.096)
    for path,width in [([(-580,-50),(500,-126)],14),([(-600,515),(600,383)],24),([(-121,-81),(-101,1),(-113,93),(-91,196),(-112,249)],6),([(-106,87),(-22,102),(153,109)],7),([(-320,-207),(332,-243)],10),([(-329,15),(-197,21),(-125,15)],5.7),([(-14,-88),(-29,-163),(-37,-219)],5.5)]:
        path=soften(path,2)
        strip(G,rd,path,-.001,width)
        for i in (-1,1):
            strip(G,flagstone,path,.002,3.21,(width/2+1.605)*i)
            line(G,cement,offset(path,(width/2+.06)*i),.058,.18,.19,False)
            strip(G,white,path,.004,.087,(width/2-.67)*i)
        if width>8:
            for a,b in zip(path,path[1:]):
                xy,L,ang=tf(a,b)
                for i in range(int(L//6)):
                    G.box(gold,*xy(6*i+1.3,0),.006,2.81,.127,.007,ang)
    for x in (-94,7,104):
        y=-90.8-.07037*x
        for i in range(-7,8):G.box(white,x+i*.063,y+i*.898,.009,4.762,.479,.006,-.07)
    ringroad=soften([(-111,-55),(-98,-69),(-86,-69),(-16,-41),(18,-41),(98,-75),(114,-75),(118,-62),(106,-32),(79,-20),(76,23),(83,81),(74,90),(-9,63),(-100,63),(-104,44),(-94,4),(-115,-37)],2,True)
    strip(G,rd,ringroad,.013,6,0,True)
    for j in (-1,1):
        strip(G,white,ringroad,.016,.071,2.6*j,True)
        line(G,cement,offset(ringroad,3.02*j,True),.06,.146,.14)
    # The main north-south pedestrian spine, paver strips and slot drains.
    G.box(rd,-1.3,10,-.006,9.46,103,.04)
    for j in (-1,1):
        x=-1.3+j*4.79
        G.box(edge,x,10,.023,.132,103,.035)
        G.box(grnt,x+j*2.62,10,.013,5.02,102,.015)
        for k in range(-19,31):
            G.box(beam,x+j*2.621,2*k,.022,5.014,.015,.005)
        for k in range(-6,8):
            G.box(slate,x+j*1.,k*7,.023,.261,1.88,.021)
            for l in range(14):G.box(grilles,x+j*1.,k*7+l*.124-.838,.038,.18,.041,.024)
    for y in [-21,26]:
        pts=[(-5.59,y-13.1),(3.,y-13.1),(3.,y+13.1),(-5.59,y+13.1)]
        line(G,gold,pts,.022,.102,.011)
        for i in (0,1):G.seg(gold,pts[i],pts[i+2],.022,.089,.012)
    # Fan-shaped forecourt lawn framed by granite bands.
    plaza=[(-74,-76),(-13.2,-48),(15.4,-48),(93,-84)]
    G.slab(gr,plaza,.039,.082);line(G,cement,plaza,.087,.16,.24)
    for k,y in [(1,-50.43),(-1,-55)]:
        endx=59 if k==1 else 51
        G.seg(flagstone,(-endx+4,-75),(0,y),.046,2.66,.016)
        G.seg(flagstone,(0,y),(endx+4,-79),.046,2.66,.016)
    G.seg(flagstone,(0,-52),(4,-81),.054,3,.017)
    for j in range(5):
        xx=-95+j*48;yy=-82.3-.07*xx
        G.box(slate,xx,yy,-.035,.524,.932,.082,-.07)
        for i in range(10):G.box(grilles,xx,yy+i*.074-.34,.011,.446,.04,.015,-.07)
    G.finish()
    # Track with individual lanes and two grass pitches.
    A=Batch(6,'东操场  |  跑道')
    for i in range(2):
        chain=[(123+52*cos(j*pi/42),303+40+52*sin(j*pi/42)) for j in range(43)]+[(123+52*cos(pi+j*pi/42),303-40+52*sin(pi+j*pi/42)) for j in range(43)]
        if i==0:
            A.slab(track,chain,.024)
            A.slab(gr,offset(chain,10.1,True),.045)
            for k in range(9):strip(A,white,chain,.049,.083,k*1.22,True)
    A.finish()
def dressing():
    B=Batch(6,'架空层  |  引导 · 入口复合门')
    for g,ind in ((1,2),(1,3),(1,10),(2,0),(2,7),(2,6)):
        pts=outline(g,0);p,q=pts[ind],pts[(ind+1)%len(pts)]
        xy,L,a=tf(p,q);t=L*.54
        def piece(m,u,v,z,w,d,h):B.box(m,*xy(t+u,v),z,w,d,h,a)
        for k in range(3):piece(grnt,0,.469+k*.411,.222-k*.075,7.77,.848+k*.015,.442-k*.148)
        piece(beam,0,1.338,4.21,7.57,2.799,.15)
        for k in range(5):piece(rail,(k-2)*1.48,1.343,4.321,1.429,2.656,.086)
        for k in (-1,1):
            piece(edge,k*3.44,2,.5*4.2,.124,.124,4.2)
            piece(mirr,k*.913,.123,2.272,1.8,.094,3.647)
            piece(satin,k*.196,.244,1.7,.051,.066,1.07)
            piece(led,k*1.646,1.85,4.11,2.26,.059,.03)
        piece(beam,0,.167,3.54,4.26,.15,.682)
    B.finish()
    # A custom ginkgo print, designed for the datum board on the main axis.
    B=Batch(6,'海报  |  计算与自然')
    B.box(beam,-10.,-32.8,1.84,3.441,.146,1.796)
    for xx in (-11.34,-8.66):
        B.box(beam,xx,-32.8,.614,.102,.106,1.29)
        B.box(slate,xx,-32.8, .056,.276,.298,.139)
    B.box(slate,-10.,-32.8,2.791,3.61,.37,.105)
    B.finish(.015);card(6,'poster.png',(-11.649,-32.88),(-8.351,-32.88),1.017,1.649)
    for i in range(13):
        x=-135+23.*i
        life.place('lamp',(x,-81.76-.0704*x,.002),-1.64)
        life.place('lamp',(x+8,-100.6-.0704*(x+8),.002),1.51)
    for i,(x,y,a) in enumerate([(-12,-24,.0),(-12,18,.02),(10,-30,-.16),(8.2,15,.07),(-7.56,41,0),(-42,11,.4),(-70,17,.18),(72,5,-.65)]):
        life.place('bench',(x,y,0 if abs(x)>11 else .021),a,i)
        if i%2==0:life.place('bin',(x+1.86,y,.016),a)
    for i,(x,y,a) in enumerate([(-12,-5,.0),(-48,15,.0),(75,13,.22),(-23,-47,.34),(34,-51,-.34)]):life.place('board',(x,y,.01),a,i)
    for i,(x,y,a) in enumerate([(-37,-54,.35),(-44,-56.55,.35),(-51,-59.14,.35),(46,-57,-.36),(53,-59.64,-.36),(-60,24.6,0),(-67,24.6,0),(-74,24.6,0),(74,-6,1.57)]):
        PK=Batch(6,'车位  |  止车线')
        PK.box(slate,x,y,.014,6.85,3.31,.105,a)
        PK.box(flagstone,x,y,.079,6.718,3.172,.026,a)
        for j in range(-4,5):
            t=j*.727
            PK.box(white,x+cos(a)*t,y+sin(a)*t,.096,.032,2.78,.008,a)
        PK.finish()
        life.parking((x,y,.097),a,R.randint(6,8),i not in (0,2,4,7),45+i)
    for i in range(8):
        life.place('lamp',(-12.95,-36+i*12,.022),.09)
        life.place('lamp',(10.9,-37+i*12,.022),pi)
    for i in range(5):
        for side in (-1,1):life.place('bollard',(-1.3+side*(4.98+i*.96),-38.4,.02))
    for j,(x,y,rot) in enumerate([(-7.9,-25,.7),(-7.3,-24,4.14),(4.66,-10,-.35),(5.8,-10.3,2.76),(-12,1,1.28),(4.53,18,1.46),(-7.5,29,.45),(7.1,34,2.15),(-57,18,.1),(-52,20,1.),(40,-3,.01),(41.1,-3,2.97),(65,2,4.1),(-40,-52,-1.5),(-38,-51,5.1),(-48,-54,4.33),(48,-54,-.5)]):
        life.place('person',(x,y,.021 if abs(x)<12 else .003),rot,j,R.uniform(.938,1.033))
    for j,(x,sy,ey) in enumerate([(-5.04,-37.,39),(-4.16,-36,40),(2.58,55,-31),(.04,-36,39),(-9.32,49,-29),(-1.11,56,-12)]):
        life.walk((x,sy,.022),(x,ey,.022),1,1440,j)
    life.ride((1.28,-38,.016),(1.28,54,.016),130,724)
    life.ride((-2.34,58,.016),(-2.34,-39,.016),690,1302)
    life.walk((-50,-78.9,.003),(28,-84.36,.003),1,1440,5)
    life.walk((-70,22,.01),(-42,21,.01),140,690,6)
    for j in range(12):
        x=R.uniform(-114,114);y=-99.42-.0704*x
        life.place('person',(x,y,.002),R.uniform(-pi,pi),j)

