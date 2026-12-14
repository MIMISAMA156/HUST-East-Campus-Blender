"""Huxi river dressing, metres, Blender 4.5.

Run build() after gardens.waterfront and the campus planting. All river
stations are evaluated on the same eased bank and railing polylines as the
retaining wall. Plant species, rock positions and stone courses are design
interpretations. The water surface remains a single continuous reflection.
"""
import math,random
from math import sin,cos,pi,tau
from mathutils import Vector as V
import bpy
import gardens as G
import green,life
from atelier import Batch,weather,beam,edge,satin,tf,link,node,grain,ramp,combine,bump

_water=-1.37
_cache={}
_rand=random.Random(61442)
_z=V((0,0,1))
_mat={}

def _dir(a):
    return V((cos(a),sin(a),0))

def _mat_build():
    _mat['fissure']=weather('水岸 | 植石深缝',(.047,.05,.035),.86,.00,1.41)
    _mat['cap']=weather('水岸 | 风化芝麻灰压顶',(.282,.25,.191),.69,.018,1.24)
    _mat['toe']=weather('水岸 | 湿砌石',(.066,.072,.059),.235,.056,1.54)
    _mat['stain']=weather('水岸 | 常水线藻带',(.035,.053,.022),.341,.013,1.36)
    _mat['moss']=weather('水岸 | 苔毯',(.081,.103,.026),.859,.014,1.8)
    _mat['ledger']=[weather('水岸 | 青石 '+str(i),c,.715,.012,1.33) for i,c in enumerate((
        (.194,.178,.131),(.139,.137,.105),(.143,.159,.124),(.201,.195,.167),(.159,.145,.119)))]
    _mat['rock']=[weather('水岸 | 山石 '+str(i),c,.612,.032,1.21) for i,c in enumerate((
        (.131,.112,.083),(.092,.083,.067),(.105,.102,.078),(.121,.118,.084)))]
    # Wetness follows world height so that rock, lichen and masonry share a
    # capillary fringe even when an instance has been non-uniformly scaled.
    for j,m in enumerate(_mat['rock']):
        ln=m.node_tree.links.new
        bs=m.node_tree.nodes['Principled BSDF']
        pigment=bs.inputs['Base Color'].links[0].from_socket
        normal=bs.inputs['Normal'].links[0].from_socket
        pos=node(m,'NewGeometry',-1602,-669).outputs['Position']
        small=grain(m,pos,13.9,5.2,-1385,-971)
        broad=grain(m,pos,4.84,6.1,-1385,-686)
        veins=ramp(m,broad.outputs[0],(.12,.124,.094),(.023,.04,.007),.488,.584,-1091,-645)
        mossmix=ramp(m,small.outputs[0],(.056,)*3,(.851,)*3,.394,.656,-1091,-909)
        mottled=combine(m,'MIX',pigment,veins,mossmix,-697,-679)
        split=node(m,'SeparateXYZ',-1016,-1244)
        ln(pos,split.inputs[0])
        level=node(m,'Math',-812,-1211)
        level.operation='ADD'
        level.inputs[1].default_value=1.37
        ln(split.outputs[2],level.inputs[0])
        wetness=ramp(m,level.outputs[0],(.34,.405,.335),(.81,.813,.799),.035,.147,-575,-1298)
        result=combine(m,'MULTIPLY',mottled,wetness,1.,-284,-682)
        ln(result,bs.inputs['Base Color'])
        rough=ramp(m,level.outputs[0],(.208,)*3,(.655,)*3,.049,.142,-293,-1041)
        ln(rough,bs.inputs['Roughness'])
        bump(m,small.outputs[0],.417,.029,-261,-451,normal)

def _instance(mesh,p,angle,scale):
    ob=link(bpy.data.objects.new(mesh.name,mesh),5)
    ob.location=p
    ob.rotation_euler.z=angle
    ob.scale=scale
    return ob

def _ribbon(g,p,d,w,c,bend,roll,rng):
    """Folded, curved plant blade. Full root to tip gradient."""
    a=math.atan2(d.y,d.x)
    count=6
    idx=len(g.v)
    for i in range(count+1):
        f=i/count
        center=p+V((d.x*f**1.72,d.y*f**1.72,d.z*f))+_z*bend*sin(f*pi)
        side=(_dir(a+pi/2+roll*f)+_z*.16)*w*max(.006,1-f**1.63)
        pigment=green._mul(c,.449+.85*f)
        g.vert(center-side,pigment)
        g.vert(center+side,green._mul(pigment,.853))
        j=idx+i*2
        if i:g.f.append((j-2,j-1,j+1,j))

def _reed(variant,plume):
    key=('reed',variant,plume)
    if key in _cache: return _cache[key]
    rng=random.Random(798+variant*3481+int(plume)*541)
    u=rng.uniform
    g=green._Mesh()
    # A tuft of low sedge with an uneven outer skirt of dead leaves.
    for j in range(15):
        a=j*2.39996
        root=_dir(a)*u(.036,.237)-_z*.044
        for k in range(13):
            angle=u(-pi,pi)
            r=u(.084,.416)
            h=u(.196,.774)*(1.09-r)
            c=rng.choice(((.123,.161,.027),(.131,.173,.049),(.194,.185,.069),(.27,.219,.093),(.063,.104,.027)))
            if rng.random()<.179:
                c=(.327,.218,.082)
                h*=.36
            _ribbon(g,root,_dir(angle)*r+_z*h,u(.005,.014),c,u(.042,.19),u(-1.,1.),rng)
        if not plume or j%2==0:continue
        h=u(.936,1.583)
        peak=root+V((u(.037,.226),u(-.081,.126),h))
        mid=root.lerp(peak,.671)+V((-.058,0,.093))
        shaft=(.263,.188,.083)
        for b,e in ((root,mid),(mid,peak)):
            off=(e-b).orthogonal().normalized()*.0038
            i=len(g.v)
            for p in (b-off,b+off,e+off,e-off):g.vert(p,shaft)
            g.f.append((i,i+1,i+2,i+3))
        for k in range(4):
            p=root.lerp(mid,.22+.178*k)
            _ribbon(g,p,_dir(a+k*2.4)*u(.17,.356)+_z*u(.021,.161),.012,
                    (.219,.231,.062),.074,.29,rng)
        # A soft, branched plume of short oat-coloured filaments.
        for k in range(33):
            f=k/33
            p=mid.lerp(peak,.441+.558*f)
            stem=_dir(k*2.4)*u(.026,.078)*(1-f*.773)+V((.035,.009,u(.059,.114)))
            tint=rng.choice(((.545,.398,.218),(.73,.56,.369),(.56,.377,.188)))
            g.blade(p,stem,_dir(a+k*2.4+pi/2)*u(.002,.0065),tint)
    me=g.finish('湖溪河 | 芦穗' if plume else '湖溪河 | 水莎草',True)
    _cache[key]=me
    return me

def _ivy(variant):
    key=('vine',variant)
    if key in _cache:return _cache[key]
    rng=random.Random(374+variant*758)
    u=rng.uniform
    g=green._Mesh()
    # Local +X is waterward. Roots are kept in the verge behind the cap.
    for j in range(17):
        y=u(-.62,.62)
        depth=u(.19,1.141)*(1.01-.33*abs(y))
        phase=u(0,tau)
        path=[V((-.298,y,.036)),V((-.083,y,.065)),V((.02,y,.063))]
        for k in range(6):
            f=k/5
            p=V((.07+.05*sin(f*4+phase),y+.091*sin(f*6+phase),.055-depth*f))
            path.append(p)
        for k,(a,b) in enumerate(zip(path,path[1:])):
            off=V((0,.0045,0))
            i=len(g.v)
            for p in (a-off,a+off,b+off,b-off):g.vert(p,(.094,.067,.019))
            g.f.append((i,i+1,i+2,i+3))
            for h in range(4):
                p=a.lerp(b,(h+.45)/4)
                toward=1 if h%2 else -1
                if k<3:
                    d=V((u(-.056,.082),toward*u(.04,.132),u(.019,.1)))
                    side=V((u(.025,.063),0,u(.004,.02)))
                else:
                    d=V((u(.012,.084),toward*u(.041,.139),-u(.015,.112)))
                    side=V((u(.001,.019),.017,.046*toward))
                c=rng.choice(((.051,.111,.021),(.123,.181,.027),(.158,.247,.046),(.049,.074,.013)))
                if j%7==0 and h%3==0:c=(.239,.107,.018)
                g.blade(p,d,side,c,0 if h==2 else 1,'camphor',u(.004,.014))
    me=g.finish('湖溪河 | 垂藤')
    _cache[key]=me
    return me

def _stone(variant):
    key=('stone',variant)
    if key in _cache:return _cache[key]
    rng=random.Random(6824+variant*8711)
    u=rng.uniform
    n=12
    phase=u(0,tau)
    rings=((-1,.54),(-.652,.87),(-.096,1),(.121,.99),(.5,.856),(.71,.742),(.942,.324))
    rays=[u(.82,1.063) for j in range(n)]
    points=[]
    ids=[]
    for i,(z,rad) in enumerate(rings):
        for j in range(n):
            a=tau*j/n+phase+i*.031
            r=rad*rays[j]*u(.9,1.061)
            points.append((cos(a)*r+z*.167,sin(a)*r*.861,z+u(-.126,.082)+.174*r*cos(a+phase)))
            if i>0:
                a=(i-1)*n+j
                k=(i-1)*n+(j+1)%n
                ids.append((a,k,k+n,a+n))
    ids.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    me=bpy.data.meshes.new('湖溪河 | 山石 '+str(variant))
    me.from_pydata(points,[],ids)
    me.materials.append(_mat['rock'][variant%4])
    for j,p in enumerate(me.polygons):
        p.use_smooth=j<len(ids)-1
    me.update()
    _cache[key]=me
    return me

def _stone_cluster(point,angle,scale,rng):
    """An asymmetrical set of stones partially submerged in the toe."""
    for k,(x,y,r) in enumerate(((.0,-.042,.712),(.411,.606,.447),(.561,-.476,.374),(.588,.072,.284))):
        s=scale*r*rng.uniform(.83,1.089)
        p=point+rng.uniform(.883,1.086)*scale*(_dir(angle)*x+_dir(angle+pi/2)*y)
        p.z=_water-s*rng.uniform(.023,.221)
        _instance(_stone(rng.randrange(9)),p,rng.uniform(0,tau),(s,s*rng.uniform(.819,1.392),s*rng.uniform(.38,.77)))

def _make_bed(a,b,side,batch,trim,rng):
    u=rng.uniform
    xy,L,theta=tf(a,b)
    outward=theta-side*pi/2
    def point(t,d,z):return V((*xy(t,-side*d),z))
    # Three distinct courses. Two staggered lengths keep the perpends from lining up.
    for row,(depth,height,z,n) in enumerate(((.537,.395,-1.142,1.133),(.504,.369,-.746,1.38),(.502,.349,-.374,1.137))):
        n=max(1,round(L/n))
        step=L/(n+.409)
        xx=[0]+[min(L,(j+(.36 if row%2==0 else .94))*step) for j in range(n)]+[L]
        for p,q in zip(xx,xx[1:]):
            if q-p<=.037:continue
            mat=rng.choice(_mat['ledger']) if row else _mat['toe']
            k=u(-.006,.007)
            batch.box(mat,*point((p+q)*.5,depth+k,z),q-p-.011,.067,height-.009,theta)
            if row==0:
                width=u(.069,.177)
                batch.box(_mat['stain'],*point((p+q)*.5,depth+.031+k,_water+width*.432),q-p-.014,.023,width,theta)
    n=max(1,round(L/1.166))
    for j in range(n):
        k=(j+.5)*L/n
        batch.box(_mat['cap'],*point(k,.036,-.065),L/n-.011,1.027,.173,theta)
    # A narrow drip reveal and a dark algae line under the parapet.
    batch.box(_mat['fissure'],*point(.5*L,.536,-.169),L-.009,.036,.035,theta)
    # Tufts start on top of the coping or inside the masonry gaps.
    near=-38<(a[1]+b[1])*.5<67
    for j in range(max(1,round(L/(2.037 if near else 4.73)))):
        if rng.random()<.448:continue
        t=u(.27,max(.271,L-.27))
        s=u(.584,1.04)
        _instance(_ivy(rng.randrange(6)),point(t,.555,-.007),outward,(1,s,u(.599,1.02)))
    for j in range(round(L/(2.587 if near else 4.267))):
        t=(j+u(.193,.788))*L/max(1,round(L/(2.587 if near else 4.267)))
        _stone_cluster(point(t,u(.895,1.281),0),outward,u(.485,1.068)*(.84+.244*sin(a[1]+j*.743)),rng)
    # Colonies emerge from shallow wedges between wall stones.
    for j in range(round(L/(3.5 if near else 6.8))):
        if rng.random()>.822:continue
        t=u(.8,max(.801,L-.8))
        base_scale=u(.63,1.072)
        count=rng.randrange(4,10)
        for k in range(count):
            x=t+(k-count*.5)*.201
            d=u(.658,1.138)+.11*sin(k*.78)
            s=base_scale*u(.63,1.166)
            plume=(k%4==0 and near)
            _instance(_reed(rng.randrange(5),plume),point(x,d,_water-.007),u(-pi,pi),(s,s,s*u(.79,1.081)))
    # Small specks of floating foliage trapped close to the stones.
    if near:
        clumps=max(1,round(L*.65))
        for k in range(clumps):
            t=u(0,L)
            for _ in range(rng.randrange(5,15)):
                p=point(t+u(-.221,.221),u(1.12,1.683),_water+u(.001,.003))
                ray=_dir(u(0,tau))*u(.016,.054)
                span=V((-ray.y,ray.x,0))*.394
                c=rng.choice(((.129,.146,.031),(.183,.181,.044),(.084,.141,.016)))
                trim.blade(p,ray,span,c)

def _ripple_mesh(water):
    key=('ring',0)
    if key in _cache:return _cache[key]
    pts=[]
    faces=[]
    n=64
    for j in range(3):
        for k in range(4):
            radius=(1-j*.212)+(k-1.5)*.026
            for i in range(n):
                a=tau*i/n
                r=radius*(1+sin(a*3.1)*.014)
                pts.append((r*cos(a),r*sin(a),(-.0004,.0025,.0061,-.0004)[k]))
                if k:
                    m=(j*4+k-1)*n+i
                    q=(j*4+k-1)*n+(i+1)%n
                    faces.append((m,m+n,q+n,q))
    me=bpy.data.meshes.new('湖溪河 | 漾纹')
    me.from_pydata(pts,[],faces)
    me.materials.append(water)
    me.shade_smooth()
    me.update()
    _cache[key]=me
    return me

def _glints(center,rng):
    water=next((m for m in bpy.data.materials if '风纹' in m.name and m.users),None)
    if not water:return
    # Long-period ripples sit beneath the faster cross-wind texture. A slight
    # directional roughness preserves readable architectural reflections.
    bs=water.node_tree.nodes['Principled BSDF']
    ln=water.node_tree.links.new
    bs.inputs['Roughness'].default_value=.116
    bs.inputs['Coat Roughness'].default_value=.091
    old=bs.inputs['Normal'].links[0].from_socket
    geom=node(water,'NewGeometry',-1441,-691)
    wave=node(water,'TexWave',-894,-627)
    wave.wave_type='BANDS'
    wave.bands_direction='X'
    wave.inputs['Scale'].default_value=1.161
    wave.inputs['Distortion'].default_value=6.012
    wave.inputs['Detail'].default_value=2.303
    wave.inputs['Detail Scale'].default_value=1.829
    ln(geom.outputs['Position'],wave.inputs['Vector'])
    for frame,value in ((-180,-9.45),(1,0.),(1440,72.),(1640,82.)):
        wave.inputs['Phase Offset'].default_value=value
        wave.inputs['Phase Offset'].keyframe_insert('default_value',frame=frame)
    bump(water,wave.outputs['Fac'],.127,.018,-337,-495,old)
    def river_x(y):
        for p,q in zip(center,center[1:]):
            if p[1]<=y<q[1]:
                return p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1])
        return 0
    for i,y in enumerate((11.5,17.2,20.5,24.1,28.8,32.9,41.8,61.4,-20.)):
        x=river_x(y)-rng.uniform(2.33,6.061)
        ob=_instance(_ripple_mesh(water),(x,y,_water),rng.random()*tau,(.001,.001,.001))
        span=rng.randrange(99,174)
        start=-rng.randrange(0,82)
        while start<=1440:
            for t,r,h in ((0,.018,.027),(.12,.169,.913),(.41,.47,.59),(.82,.84,.25),(1,1.081,.0)):
                ob.scale=(r,.894*r,h)
                ob.location.z=_water-.0002 if h else _water-.006
                ob.keyframe_insert('scale',frame=start+round(64*t))
                ob.keyframe_insert('location',index=2,frame=start+round(64*t))
            start+=span
    # Reflections are not composited. The same material shades all concentric crests.
    for j in range(8):
        y=rng.uniform(-18,42) if j>2 else (14.1,24.4,31.2)[j]
        x=river_x(y)-rng.uniform(.521,2.814)
        g=green._Mesh()
        for k in range(12):
            green._litter_shape(g,rng,rng.uniform(-3.01,2.2),rng.uniform(-2.421,2.24),.0015,
                                rng.choice(('plane','maple','ginkgo','plane')))
        ob=_instance(g.finish('湖溪河 | 漂叶',True),(x,y,_water),0,(1,1,.458))
        for frame in (1,152,339,545,701,983,1127,1441):
            f=frame/1440
            ob.location=(x+1.329*f+.119*sin(f*12+j),y-2.974*f,_water+.0006)
            ob.rotation_euler.z=.231*sin(f*7+j)
            ob.keyframe_insert('location',frame=frame)
            ob.keyframe_insert('rotation_euler',index=2,frame=frame)

def _park(center,side,metal,rng,nearby):
    u=rng.uniform
    edgepath=G.offset(center,side*10.21)
    for a,b in zip(edgepath,edgepath[1:]):
        if a[1]<-76 or a[1]>88:continue
        xy,L,angle=tf(a,b)
        count=math.ceil(L/2.32)
        for i in range(count):
            x,y=xy(i*L/count,0)
            metal.box(beam,x,y,.045,.168,.178,.058,angle)
            metal.tube(edge,(x,y,.073),(x,y,.127),.055,10)
            metal.tube(edge,(x,y,.982),(x,y,1.021),.051,10)
            for r in (-1,1):
                for v in (-1,1):
                    xx,yy=xy(i*L/count+.058*r,.064*v)
                    metal.tube(satin,(xx,yy,.074),(xx,yy,.084),.009,6)
    # Planting starts inland of the promenade. The western shore is in the opening shot.
    path=G.offset(center,side*9.7)
    cover=green._Mesh()
    last_tree=-90
    for a,b in zip(path,path[1:]):
        y=(a[1]+b[1])*.5
        if y<-78 or y>90:continue
        xy,L,angle=tf(a,b)
        def pos(t,d):return xy(t,side*d)
        # Keep every planting stem inside the lawn, and clear of the campus loop road.
        def valid(x,y):
            if side==1 and y>45 and x<88:return False
            if side==1 and x<85:return False
            return not (-5<y<6 and side==-1 and x>146)
        # The paving stays fully visible; only a few wind-blown leaves cross it.
        for k in range(round(L*4.52)):
            x,y=pos(u(0,L),rng.choice((u(.883,1.482),u(3.08,3.98),u(.82,4.04))))
            green._litter_shape(cover,rng,x,y,u(.0048,.0069),rng.choice(('ginkgo','plane','plane','maple')))
        for k in range(max(1,round(L/2.313))):
            t=(k+u(.149,.846))*L/max(1,round(L/2.313))
            x,y=pos(t,u(5.284,5.99))
            if not valid(x,y):continue
            s=u(.381,.814)
            if rng.random()<.67:
                plant=green.hedge(x,y,u(.66,1.16),u(.71,1.113),s,-.07,rng.randrange(888111),
                                  flowers=(rng.random()<.27 and side==1))
                for ob in plant:ob.rotation_euler.z+=angle
            for j in range(rng.randrange(2,5)):
                x1,y1=pos(t+u(-.493,.49),u(4.655,5.074))
                scale=u(.437,.816)
                _instance(_reed(rng.randrange(5),False),(x1,y1,-.061),u(-pi,pi),(scale,scale,scale))
        for k in range(max(1,round(L/5.968))):
            t=(k+u(.198,.781))*L/max(1,round(L/5.968))
            x,y=pos(t,u(6.411,8.251))
            if not valid(x,y) or y-last_tree<4.82:continue
            if side==1 and 11<y<24:continue
            if any((x-xx)**2+(y-yy)**2<4.74**2 for xx,yy in nearby):continue
            h=u(6.71,10.428)
            kind=rng.choice(('camphor','plane','camphor','ginkgo','camphor'))
            green.tree(x,y,h,kind,-.07,rng.randrange(888111),0 if 0<y<44 and side==1 else 1)
            nearby.append((x,y))
            last_tree=y
    if cover.v:_instance(cover.finish('湖溪河 | 步道落叶',True),(0,0,0),0,(1,1,1))

def build():
    _cache.clear()
    _rand.seed(61442)
    _mat_build()
    center=G.soften(G.rc,3)
    sidewalls=Batch(5,'湖溪河 | 错缝砌体与潮线')
    metal=Batch(5,'湖溪河 | 栏杆铆接与柱脚')
    floating=green._Mesh()
    trees=bpy.data.collections.get('植栽 01 | 乔木')
    nearby=[(o.location.x,o.location.y) for o in trees.objects if 55<o.location.x<180 and -91<o.location.y<115] if trees else []
    for side in (1,-1):
        path=G.offset(center,9.7*side)
        for a,b in zip(path,path[1:]):
            if -81<a[1]<100:_make_bed(a,b,side,sidewalls,floating,_rand)
        _park(center,side,metal,_rand,nearby)
    sidewalls.finish(.0041)
    metal.finish()
    if floating.v:_instance(floating.finish('湖溪河 | 水面浮萍',True),(0,0,0),0,(1,1,1))
    _glints(center,_rand)
