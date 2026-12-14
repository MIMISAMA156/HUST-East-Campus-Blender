from atelier import *
levels=[.45,5.55,10.05,14.25,18.45,22.65,26.85,31.05,35.25]
atrium=[(-75,36),(-53,36),(-53,50),(-75,50)]
# Wing contours from the public orientation plan. Clockwise, outside is local +Y.
def outline(g,i):
    k=max(0,i-4)
    if g==1:
        if i<2:
            return plan([(171,319),(214,302),(429,302),(429,611),(221,687),(165,687),(148,642),(194,603),(384,534),(384,388),(191,388)])
        start=[(157,310),(210,293)]
        if k:
            u=436-k*53
            start.extend([(u,293),(u,318),(395,318),(395,343),(438,343)])
        else:start+=[(438,293)]
        # South facade stays aligned with the road, while the courtyard steps away.
        rest=[(438,624),(207,708),(152,706),(132,634),(176,586)]
        if k:
            t=375-48*k
            v=586-(t-176)*.364
            rest += [(t,v),(t+15,v+41),(375,560)]
        else:rest+=[(375,514)]
        rest.extend([(375,397),(181,397)])
        return plan(start+rest)
    if i<2:
        return plan([(524,295),(746,213),(751,289),(584,352),(619,548),(839,631),(852,717),(581,610)])
    ne=[(515,287),(754,198),(762,297)]
    if k:
        t=577+k*43
        v=287-(t-515)*.372
        ne=[(522,330),(t+13,v+43),(t,v),(754,198),(762,297),(591,360)]
    else:ne.append((591,360))
    # south arm
    if k:
        t=611+51*k
        v=504+(t-611)*.364
        ne.extend([(618,553),(t-15,v+40),(t,v)])
    else:ne.append((611,504))
    ne.extend([(881,603),(890,747),(568,624)])
    return plan(ne)
def facade(g,i,poly,z,h,tag='',small=False):
    B=Batch(g,tag+' %02d  |  幕墙与横梃'%(i+1));R=Batch(g,tag+' %02d  |  遮阳与灯带'%(i+1));D=Batch(g,tag+' %02d  |  陶铝挂板'%(i+1))
    rand=random.Random(790*g+13*i)
    for ind,(p,q) in enumerate(ring(poly)):
        xy,L,a=tf(p,q)
        if L<.075:continue
        end=L<13.4 and (i<3 or i>5) and not small
        n=max(1,round(L/1.53));w=L/n
        def box(A,m,t,u,H,W,d,j):A.box(m,*xy(t,u),z+H,W,d,j,a)
        def stripe(A,m,u,H,d,j,extra=0):box(A,m,L*.5,u,H,L+extra,d,j)
        if end:
            stripe(B,cement,-.112,h*.5,.22,h)
            for j in range(n):
                box(D,slate if (j%5 in [0,1]) else shell,(j+.5)*w,.027,h*.5,w-.018,.07,h-.018)
            for j in range(3):
                stripe(B,beam,.075,1.16+j*.131,.028,.058,-L*.52)
            continue
        hbase=.64 if i>0 else .17
        if small:hbase=.22
        top=h-.28;dh=top-hbase
        # A ventilated rainscreen, the floor-edge reveal and projecting two-part drip.
        stripe(B,beam,-.107,hbase*.5,.22,hbase,.08)
        stripe(B,slate,-.16,h-.168,.32,.337,.04)
        if not small:
            stripe(D,ivory,.175,.084,.528,.74,.26)
            stripe(D,edge,.42,.454,.14,.067,.2)
            stripe(D,beam,.251,-.332,.39,.091,.21)
            stripe(D,ivory,.185,-.42,.455,.102,.2)
            stripe(D,slate,.052,.515,.11,.145,.18)
            stripe(D,edge,.177,.614,.387,.039,.18)
            for j in range(1,n,2):box(D,slate,j*w,.442,.085,.012,.009,.713)
            for k in range(min(3,n//5)):
                t=rand.randrange(0,n-4)*w
                box(D,slate,t+2*w,.446,.075,w*4-.035,.012,.225)
                for l in (-1,0,1):box(D,grilles,t+2*w,.458,.075+l*.048,4*w-.05,.016,.023)
        stripe(B,beam,.008,top-.697,.138,.082)
        stripe(B,edge,.025,hbase+.036,.181,.055)
        stripe(B,beam,.015,top-.026,.122,.066)
        for j in range(n):
            if j%4==0:
                curtain=rand.choice([-.3,-.3,-.3,.18,.28,.48,.7,.90])
                warm=rand.random()<.5
                pane=rand.choice(glass)
                backing=rand.choice(blinds)
            pt=j*w
            # No coincident pairs of glass surfaces.
            B.face(pane,[(*xy(pt,-.026),z+hbase),(*xy(pt,-.026),z+top),(*xy(pt+w,-.026),z+top),(*xy(pt+w,-.026),z+hbase)])
            box(B,beam,pt,.009,(top+hbase)*.5,.075 if j%4==0 else .051,.15,dh)
            if j%3==1:
                box(B,beam,pt+w*.5,.024,top-1.445,w,.095,.05)
                box(B,beam,pt+w*.5,.014,top-1.114,.041,.112,.689)
                box(B,edge,pt+w*.5,.075,top-1.485,.17,.043,.025)
            if j%5==2 and w>1:
                box(B,slate,pt+w*.5,-.086,(hbase+top)*.5,.40,.086,dh)
            if curtain>0 and not small and i>=1:
                c=curtain*dh*rand.uniform(.94,1.04)
                box(R,backing,pt+w*.5,-.259,top-.5*c,w-.047,.022,c)
                box(R,slate,pt+w*.5,-.25,top-c,w-.045,.033,.037)
            if small or pt<3.1 or pt>L-3.4:continue
            if g==1 and -84 < xy(pt+3.78,-4.45)[0] < -44 and 27 < xy(pt+3.78,-4.45)[1] < 58: continue
            if j%5==0:
                box(R,wall,pt,-1.98,h*.46,.46,3.6,h*.92)
                if pt+4.3<L-3.4:
                    box(R,wall,pt+3.78,-4.45,h*.46,7.64,.16,h*.92)
                    box(R,led if warm else wall,pt+3.34,-1.66,h-.513,4.25,.158,.046)
                    box(R,wood,pt+3.3,-1.56,.83,3.5,.74,.085)
                    for r in (2.33,4.14):
                        box(R,beam,pt+r,-1.64,1.24,.65,.083,.399)
                        box(R,beam,pt+r,-1.63,.964,.053,.052,.21)
                        box(R,slate,pt+r,-2.21,.83,.53,.16,.741)
        box(B,beam,L,0,(top+hbase)/2,.099,.136,dh)
    B.finish();D.finish();R.finish()
def roofkit(g):
    B=Batch(g,'屋面  |  冷凝机组 · 通风井 · 镀锌管')
    def unit(x,y,a,n=6):
        c=cos(a);d=sin(a)
        def tr(t,b,z):return (x+t*c-b*d,y+t*d+b*c,z+35.25)
        def box(m,t,b,z,w,l,h):B.box(m,*tr(t,b,z),w,l,h,a)
        for j in range(n):
            k=2.16*j
            box(slate,k,0,.134,1.94,1.2,.27)
            box(ivory,k,0,.938,1.78,1.03,1.49)
            box(grilles,k,-.52,.945,1.48,.026,1.204)
            for h in range(8):box(slate,k,-.548,.36+h*.155,1.52,.045,.027)
            for o in (-.425,.425):
                B.tube(beam,tr(k+o,0,1.69),tr(k+o,0,1.743),.392,16)
                B.tube(grilles,tr(k+o,0,1.74),tr(k+o,0,1.756),.322,16)
                for l in range(4):
                    B.box(slate,*tr(k+o,0,1.769),.633,.044,.024,a+l*pi/4)
        for l in range(3):
            v=.834+.244*l
            B.tube(edge,tr(-1,v,.394),tr(n*2.16,v,.394),.086,10)
            for j in range(0,n,2):
                B.tube(edge,tr(2.16*j,v,.394),tr(2.16*j,v,.106),.074,8)
        box(shell,n*2.16*.45,2.34,1.225,n*2.16,.22,2.45)
        box(edge,n*2.16*.45,2.34,2.456,n*2.16,.326,.11)
    for u,v,a,n in ([ (267,676,20,9),(362,640,20,5),(407,564,90,7),(412,416,90,5),(194,322,0,5)] if g==1 else [(591,606,-20,8),(691,640,-20,8),(789,679,-20,7),(584,540,97,6),(566,410,97,5),(699,240,20,5)]):
        unit(*world(u,v),radians(a),n)
    for u,v,a,w,d in ([(205,352,0,10,9),(258,631,20,9,5),(401,555,0,10,7),(390,352,0,11,10)] if g==1 else [(717,261,20,9,8),(626,286,20,14,4),(568,398,97,9,8),(592,546,97,7,7),(710,663,-20,17,5.4),(844,661,-20,10,8)]):
        x,y=world(u,v);a=radians(a)
        B.box(shell,x,y,36.76,w,d,3.02,a);B.box(edge,x,y,38.32,w+.234,d+.24,.13,a)
        B.box(beam,x+sin(a)*d*.5,y-cos(a)*d*.5,36.424,1.32,.19,2.34,a)
        for j in range(4):B.box(slate,x+sin(a)*d*.5,y-cos(a)*d*.5,37.712+j*.069,w*.67,.16,.031,a)
    # Long clerestories on top of the teaching wings.
    for u,v,a,L in ([(274,629,20,37),(403,446,90,15)] if g==1 else [(708,638,-20,37),(650,280,20,23)]):
        x,y=world(u,v);a=radians(a);c=cos(a);d=sin(a)
        B.box(beam,x,y,35.469,L,4.74,.438,a)
        for i in range(round(L/1.6)):
            f=L/round(L/1.6);k=-L*.5+f*(i+.5)
            B.box(mirr,x+c*k,y+d*k,35.73,f-.096,4.53,.112,a)
        B.box(edge,x,y,35.819,L,.119,.072,a)
    B.finish()
def mainblock():
    for g in [1,2]:
        area=0;below=Batch(g,'B1  |  地库与柱网')
        pts=outline(g,0)
        below.slab(cement,pts,-4.15,.37)
        line(below,cement,pts,-1.94,.37,4.48)
        for p,q in ring(pts):
            xy,L,a=tf(p,q)
            for t in range(2,int(L)-2,8):below.box(cement,*xy(t,-2.4),-1.95,.61,.61,4.44,a)
        below.finish()
        for i,z in enumerate(levels):
            pts=outline(g,min(i,7))
            deck=outline(g,min(7,max(0,i-1) if i>4 else i))
            holes=[atrium] if g==1 and i>0 else []
            B=Batch(g,'F%02d  |  楼板 · 退台'% (i+1))
            B.slab(roof if i>=5 else (grnt if i==0 else floor),deck,z,.3,holes)
            if i>=5:
                line(B,ivory,deck,z+.392,.144,.822)
                line(B,edge,deck,z+.852,.2,.093)
                line(B,beam,deck,z+.996,.045,.044)
                for p,q in ring(deck):
                    xy,L,a=tf(p,q)
                    for j in range(round(L/2.4)):B.box(beam,*xy(j*2.4,0),z+.896,.045,.054,.24,a)
            if i==2:
                for p,q in ring(pts):
                    xy,L,a=tf(p,q)
                    if L<11:continue
                    for j in range(3,int(L)-4,9):
                        B.box(cement,*xy(j,-1.31),5,1.,1.1,10,a)
                        B.box(ivory,*xy(j,-.74),5,.78,.049,9.92,a)
            B.finish()
            if i<8:
                area+=abs(sum(x*v-y*u for (x,y),(u,v) in ring(pts)))/2
                facade(g,i,pts,z,levels[i+1]-z)
        print('GROSS FLOOR PLATE',g,area,flush=True)
        roofkit(g)
    linkbridge()
    portal()
def linkbridge():
    p=(-18.4,-7.7);q=(16,5.15);xy,L,a=tf(p,q)
    B=Batch(3,'斜桥  |  玻璃天廊 · 钢桁架')
    for j,z in enumerate([10.05,14.25]):
        B.box(ivory,*xy(L/2,0),z-.235,L,8.8,.47,a)
        B.box(beam,*xy(L/2,0),z-.025,L,8.88,.092,a)
    for h in [-1,1]:
        for i in range(23):
            t=L*i/23;k=h*4.025
            B.box(beam,*xy(t,k),11.99,.095,.154,3.912,a)
            B.box(mirr,*xy(t+.5*L/23,k),11.99,L/23-.05,.059,3.897,a)
            if i%2==0:B.tube(edge,(*xy(t,h*4.18),10.09),(*xy(min(t+3.2,L),h*4.18),13.795),.104,8)
        for k in (10.35,13.5):B.box(edge,*xy(L/2,h*4.131),k,L,.185,.098,a)
    for i in range(23):
        for k in [-1,1]:B.box(mirr,*xy((i+.5)*L/23,k*1.46),14.374,L/23-.087,2.784,.116,a)
    B.finish()
def portal():
    B=Batch(4,'赤铜  |  大阶梯与折板门楣')
    # East courtyard auditorium, looking north.
    x=50;y=-.75;z=3.13
    auditorium=[(33.93,.56),(34,5.2),(66.8,16.6),(66.8,.56)]
    B.slab(cement,auditorium,3.15,3.15)
    B.slab(red,auditorium,12.857,9.76)
    B.slab(roof,auditorium,13.014,.158)
    line(B,edge,auditorium,13.18,.09,.36)
    for j in range(1,14):
        B.seg(beam,(34+2.34*j,.56),(34+2.34*j,4.87+.818*j),13.09,.10,.15)
    for j in range(16):
        B.seg(beam,(66.83,.61+j,3)[:2],(66.83,.65+j),7.94,.017,9.75)
    B.box(reveal,50.43,.41,7.94,32.94,.35,9.8)
    # faceted canted soffit and vertical cassettes
    for j in range(24):
        x=34+(j+.5)*1.37
        for k in range(4):
            if 12<=j<=20 and k<2:continue
            B.box(red,x,.176,3.055+2.438*(k+.5),1.356,.156,2.421)
    for j in range(9):
        x=34+(j+12+.5)*1.37
        B.box(mirr,x,.03,5.551,1.34,.091,4.832)
        B.box(beam,x-.67,-.043,5.54,.078,.184,4.83)
        B.box(edge,x,-.042,6.45,1.37,.119,.084)
    B.box(beam,56.57,-1.27,6.885,8.34,2.83,.184)
    for j in range(6):B.box(rail,53.12+j*1.381,-1.26,6.998,1.35,2.74,.066)
    for j in (-1,1):
        B.tube(edge,(56.58+j*3.68,-1.93,3.1),(56.58+j*3.68,-1.93,6.8),.082,14)
        for k in (-1,1):B.tube(satin,(56.58+1.4*j+.24*k,-.184,4.04),(56.58+1.4*j+.24*k,-.184,5.39),.035)
    B.box(grnt,50,-1.25,1.578,33,3,3.155)
    for j in range(20):
        H=(20-j)*.15+.005;cy=-2.94-j*.405
        B.box(cement,50,cy,.5*H,33,.406,H)
        B.box(grnt,50,cy,H+.022,33.04,.424,.047)
        B.box(edge,50,cy-.197,H+.048,33,.019,.007)
    for x in (33.86,66.14,50.2):
        for j in range(6):
            k=j*3.24;B.tube(beam,(x,-2.94-k*.405,3.024-k*.15),(x,-2.94-k*.405,4.037-k*.15),.031,12)
        B.tube(edge,(x,-2.55,4.18),(x,-10.92,1.062),.052,16)
    B.box(beam,42.1,-.04,5.24,12.5,.053,.021)
    B.tube(satin,(37.45,.10,5.8),(37.45,-.028,5.8),.51,40)
    B.tube(red,(37.45,-.029,5.8),(37.45,-.037,5.8),.437,40)
    B.finish(.006)
    letter('华中科技大学',39.984,.037,5.915,3.641,font='simkai.ttf')
    letter('HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY',39.984,.034,5.449,3.535,font='arial.ttf')
    letter('计算机科学与技术学院',46.31,.034,5.938,5.93)
    letter('School of Computer Science & Technology, HUST',46.31,.034,5.43,5.875,font='arial.ttf')
    letter('华',37.45,-.07,5.79,.626,font='simkai.ttf')
    letter('CS',42.574,.01,5.781,1.,font='arialbd.ttf')
    for o in cols[4].objects:o.location.y+=6.5



