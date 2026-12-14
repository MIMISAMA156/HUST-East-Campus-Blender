"""HUST • autumn planting. Metres, Z up. Blender 4.5 / Cycles.

tree(x,y,h=9,kind='camphor',z=0,seed=None,lod=1)
lawn(x,y,w,d,z=0,seed=None,density=1,flowers=False,leaves=True,base=True)
hedge(x,y,w,d,h=.8,z=0,seed=None,flowers=False)
litter(x,y,w,d,z=0,seed=None,count=50)

Coordinates denote the centre of the finished surface. Trees are linked meshes
with three deterministic growth habits per species and per level of detail.
All pigments use scene-linear reflectance, including gradient-tinted leaf tips.
Packable CC0 maps and credits are in green_assets alongside this module.
"""
import bpy
import numpy as np
import random
import math
from math import sin, cos, pi, tau, sqrt, exp
from mathutils import Vector as V
from pathlib import Path
_root=Path(__file__).resolve().parent/'green_assets'
_up=V((0,0,1))
_names={'camphor':'香樟','maple':'鸡爪槭','ginkgo':'银杏','plane':'悬铃木'}
_tones={
    'camphor':((.022,.052,.013),(.072,.154,.024),(.232,.262,.044)),
    'maple':((.14,.013,.006),(.397,.045,.014),(.672,.207,.021)),
    'ginkgo':((.168,.149,.014),(.61,.35,.013),(.97,.683,.061)),
    'plane':((.079,.077,.014),(.293,.164,.029),(.569,.31,.055)),
    'hedge':((.012,.03,.007),(.044,.103,.014),(.213,.264,.042)),
    'grass':((.03,.064,.011),(.087,.155,.024),(.256,.241,.054))}

def _mix(a,b,k):
    return tuple(p+(q-p)*k for p,q in zip(a,b))
def _mul(c,s):
    return (c[0]*s,c[1]*s,c[2]*s)
def _color(kind,t):
    a,b,c=_tones[kind]
    t=max(.005,min(.999,t))
    return _mix(a,b,t*2) if t<.5 else _mix(b,c,t*2-1)
def _dir(a):
    return V((cos(a),sin(a),0))
def _rng(x,y,seed):
    return random.Random(seed if seed is not None else (int(x*57127)^int(y*71419)^120121))
def _new(name,me,pos,group):
    c=bpy.data.collections.get(group)
    if not c:
        c=bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(c)
    ob=bpy.data.objects.new(name,me)
    c.objects.link(ob)
    ob.location=pos
    return ob
def _mat(name):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes,link=m.node_tree.nodes,m.node_tree.links.new
    p=nodes.get('Principled BSDF')
    out=nodes.get('Material Output')
    p.location=(185,50)
    out.location=(790,80)
    def node(typ,x,y):
        n=nodes.new('ShaderNode'+typ)
        n.location=(x,y)
        return n
    p.inputs['Roughness'].default_value=.66
    p.inputs['Specular IOR Level'].default_value=.27
    if name in ('植栽 | 角质层与叶肉','植栽 | 细草和枯叶'):
        m.diffuse_color=(.103,.184,.028,1)
        pigment=node('VertexColor',-690,65)
        pigment.layer_name='Pigment'
        rand=node('ObjectInfo',-690,-240)
        k=node('Math',-450,-140)
        k.operation='MULTIPLY_ADD'
        k.inputs[1].default_value=.26
        k.inputs[2].default_value=.875
        link(rand.outputs['Random'],k.inputs[0])
        tint=node('VectorMath',-160,180)
        tint.operation='SCALE'
        link(k.outputs[0],tint.inputs['Scale'])
        link(pigment.outputs[0],tint.inputs[0])
        link(tint.outputs[0],p.inputs['Base Color'])
        trans=node('BsdfTranslucent',185,280)
        link(tint.outputs[0],trans.inputs['Color'])
        layer=node('MixShader',545,80)
        layer.inputs[0].default_value=.24 if '角质' in name else .125
        link(p.outputs[0],layer.inputs[1])
        link(trans.outputs[0],layer.inputs[2])
        link(layer.outputs[0],out.inputs[0])
    else:
        is_bark='香樟' in name
        key='japanese_camphor_bark' if is_bark else 'grass_ground'
        m.diffuse_color=(.11,.079,.055,1) if is_bark else (.097,.143,.036,1)
        p.inputs['Base Color'].default_value=m.diffuse_color
        if (_root/(key+'_Diffuse.jpg')).exists():
            def tex(s,y):
                n=node('TexImage',-970,y)
                n.image=bpy.data.images.load(str(_root/(key+'_'+s+'.jpg')),check_existing=True)
                if s!='Diffuse': n.image.colorspace_settings.name='Non-Color'
                return n.outputs[0]
            albedo=tex('Diffuse',305)
            if is_bark:
                coord=node('TexCoord',-1038,780)
                split=node('SeparateXYZ',-807,780)
                ramp=node('ValToRGB',-552,715)
                ramp.color_ramp.elements[0].position=.009
                ramp.color_ramp.elements[1].position=.092
                ramp.color_ramp.elements[0].color=(.32,.34,.22,1)
                ramp.color_ramp.elements[1].color=(.68,.66,.63,1)
                link(coord.outputs['Generated'],split.inputs[0])
                link(split.outputs['Z'],ramp.inputs[0])
                mul=node('VectorMath',-226,303)
                mul.operation='MULTIPLY'
                link(albedo,mul.inputs[0])
                link(ramp.outputs[0],mul.inputs[1])
                albedo=mul.outputs[0]
            else:
                # Add site-scale changes in moisture and wear over the photogrammetry.
                coord=node('NewGeometry',-1050,665)
                noise=node('TexNoise',-824,700)
                noise.inputs['Scale'].default_value=.23
                noise.inputs['Detail'].default_value=4.5
                link(coord.outputs['Position'],noise.inputs[0])
                ramp=node('ValToRGB',-559,643)
                ramp.color_ramp.elements[0].position=.28
                ramp.color_ramp.elements[1].position=.72
                ramp.color_ramp.elements[0].color=(.33,.74,.39,1)
                ramp.color_ramp.elements[1].color=(1.03,1.08,.67,1)
                link(noise.outputs['Fac'],ramp.inputs[0])
                mul=node('VectorMath',-226,303)
                mul.operation='MULTIPLY'
                link(albedo,mul.inputs[0])
                link(ramp.outputs[0],mul.inputs[1])
                albedo=mul.outputs[0]
            link(albedo,p.inputs['Base Color'])
            link(tex('Rough',-27),p.inputs['Roughness'])
            nm=node('NormalMap',-154,-264)
            nm.inputs['Strength'].default_value=.63
            link(tex('nor_gl',-354),nm.inputs['Color'])
            link(nm.outputs[0],p.inputs['Normal'])
    return m

class _Mesh:
    """Accumulate all parts in one linked mesh. UVs follow individual growth axes."""
    def __init__(self):
        self.v=[]
        self.f=[]
        self.uv={}
        self.pigment=[]
        self.wood=[]
    def vert(self,pos,c):
        self.v.append(tuple(pos))
        self.pigment.append((*c,1))
    def tube(self,path,radii,sides,rng):
        offset=len(self.v)
        angle=rng.random()*tau
        b=_dir(angle)
        uneven=[rng.uniform(.87,1.12) for _ in range(sides)]
        radius=max(radii[0],.032)
        v0=rng.random()
        u0=rng.random()
        for i,(p,rad) in enumerate(zip(path,radii)):
            t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            a=t.cross(b)
            if a.length<.01: a=t.orthogonal()
            a.normalize()
            b=a.cross(t).normalized()
            for j in range(sides):
                phi=j*tau/sides
                self.vert(p+(a*sin(phi)+b*cos(phi))*(rad*uneven[j]),(.15,.082,.04))
            if i:
                v1=v0+(path[i]-path[i-1]).length/1.8
                for j in range(sides):
                    k=offset+(i-1)*sides
                    n=(j+1)%sides
                    self.wood.append(len(self.f))
                    u=u0+j*tau*radius/(sides*1.8)
                    ub=u0+(j+1)*tau*radius/(sides*1.8)
                    self.uv[len(self.f)]=((u,v0),(ub,v0),(ub,v1),(u,v1))
                    self.f.append((k+j,k+n,k+n+sides,k+j+sides))
                v0=v1
    def blade(self,base,ray,side,c,detail=1,kind='camphor',curl=0):
        i=len(self.v)
        self.vert(base,_mul(c,.68))
        mid=.47 if kind=='camphor' else (.74 if kind=='ginkgo' else .53)
        cen=base+ray*mid
        self.vert(cen-side,c)
        self.vert(base+ray,_mul(c,1.23))
        self.vert(cen+side,_mul(c,.93))
        if detail==0:
            if kind=='ginkgo':
                self.vert(base+ray*.93-side*.64+_up*curl,c)
                self.vert(base+ray*.93+side*.64+_up*curl,c)
                self.v[i+2]=tuple(base+ray*.81)
                self.f.extend(((i,i+1,i+4,i+2),(i,i+2,i+5,i+3)))
            elif kind=='maple' or kind=='plane':
                self.vert(base+ray*.87-side*.64+_up*curl,c)
                self.vert(base+ray*.87+side*.64+_up*curl,c)
                self.vert(base+ray*.57-side*.37,c)
                self.vert(base+ray*.57+side*.37,c)
                self.f.extend(((i,i+1,i+6),(i,i+6,i+4,i+2),(i,i+2,i+5,i+7),(i,i+7,i+3)))
            else:
                self.vert(cen+_up*curl,_mul(c,1.055))
                self.vert(base+ray*.76-side*.66,c)
                self.vert(base+ray*.76+side*.66,c)
                self.f.extend(((i,i+1,i+4),(i+4,i+1,i+5,i+2),(i+4,i+2,i+6,i+3),(i,i+4,i+3)))
        else:
            self.f.append((i,i+1,i+2,i+3))
    def finish(self,name,grass=False):
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.v,[],self.f)
        m.materials.append(_mat('植栽 | 细草和枯叶' if grass else '植栽 | 角质层与叶肉'))
        attr=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        attr.data.foreach_set('color',np.asarray(self.pigment,dtype=np.float32).ravel())
        if self.wood:
            m.materials.append(_mat('植栽 | 香樟纵裂树皮'))
            uvdata=np.zeros((len(m.loops),2),dtype=np.float32)
            for idx in self.wood:
                face=m.polygons[idx]
                face.material_index=1
                face.use_smooth=True
                uvdata[face.loop_start:face.loop_start+4]=self.uv[idx]
            uv=m.uv_layers.new(name='Growth',do_init=False)
            uv.data.foreach_set('uv',uvdata.ravel())
        m.update()
        return m

def _tree_mesh(kind,variant,lod):
    name='树谱 • %s %d / L%d'%(_names[kind],variant+1,lod)
    cached=bpy.data.meshes.get(name)
    if cached: return cached
    rng=random.Random(4134+variant*273+list(_names).index(kind)*521)
    u=rng.uniform
    g=_Mesh()
    narrow=kind=='ginkgo'
    arch=kind=='maple'
    size={'camphor':3.92,'maple':4.24,'ginkgo':2.55,'plane':3.98}[kind]
    girth={'camphor':.21,'maple':.175,'ginkgo':.153,'plane':.242}[kind]*u(.89,1.09)
    first=1.34 if arch else (2.36 if narrow else 2.2)
    # Surface roots partly buried beneath the collar.
    for j in range((8,7,5)[lod]):
        direction=_dir(tau*j/7+u(-.14,.14))
        g.tube([_up*.37+direction*girth*.62,direction*girth*1.12+_up*.078,
                direction*girth*u(2,3.25)-_up*.055],[girth*.45,girth*.5,girth*.088],5,rng)
    trunk=[-_up*.042,_up*.31,_up*1.02]
    lean=_dir(u(0,tau))*u(.011,.037)
    for j in range(19):
        z=first+j*(9.24-first)/18
        trunk.append(_up*z+lean*z+_dir(j*.68)*(.029 if narrow else .08)*z**.45)
    radii=[girth*1.49,girth*1.07,girth]+[girth*(1-j/18)**.78+.012 for j in range(19)]
    g.tube(trunk,radii,(14,10,7)[lod],rng)
    # The skeletal tree is generated independently of the canopy detail level.
    # Keep prime branches broad and tapered, then fork as they reach daylight.
    sprays=[]
    count=18 if narrow else 16
    for i in range(count):
        t=i/(count-1)
        start=trunk[3+round(15*t)]
        az=i*2.399963+u(-.39,.39)
        outward=_dir(az)
        side=_dir(az+pi/2)
        ratio=(1-t*.85)**.65 if narrow else (1-(t-.27)**2*1.38)**.62
        span=size*ratio*u(.65,.87)
        lift=(1-t*.56)*u(.78,1.6) if narrow else (1-t*.66)*u(1.57,3.64)
        if i==0 and arch: lift*=.69
        goal=start+outward*span+_up*lift
        path=[start]
        for j in range(1,6):
            q=j/5
            off=sin(pi*q)
            path.append(start.lerp(goal,q)+side*u(-.41,.41)*off+_up*(u(-.1,.12)+.27*off)-outward*.16*off)
        thickness=max(.032,girth*u(.45,.65)*(1-.69*t))
        g.tube(path,[thickness*f for f in (1,.85,.74,.52,.33,.133)],(8,6,4)[lod],rng)
        for j in range(6):
            branch=path[2+j//2]
            turn=(-1 if j%2 else 1)*u(.48,1.64)
            axis=_dir(az+turn)
            inc=u(.55,1.35)*(1-.45*t)*(.57 if narrow else 1)
            end=branch+axis*inc+_up*u(.1,1.11)
            bend=branch.lerp(end,.55)+side*u(-.175,.175)-_up*u(.02,.21)
            if lod!=2:
                g.tube([branch,bend,end],[thickness*.34,.016,.006],4,rng)
            else:
                g.tube([branch,end],[thickness*.34,.006],3,rng)
            hue_shift=u(-.168,.144)
            for k in range(4):
                p=bend if k==0 else end
                a=az+turn+k*2.39996+u(-.6,.6)
                off=_dir(a)*u(.32,.96)*(.69 if narrow else 1)+_up*u(-.16,.79)
                q=p+off
                if lod<2:
                    g.tube([p,q],[.009,.0028],3,rng)
                sprays.append((p,q,a,hue_shift))
    # Extra shoots hide the terminal trunk and round off the crown.
    for i in range(18):
        p=trunk[-1-i//6]
        a=i*2.39996
        q=p+_dir(a)*u(.21,.86)+_up*u(.05,.55)
        if lod<2: g.tube([p,q],[.009,.0028],3,rng)
        sprays.append((p,q,a,.042))
    # Each terminal spray carries multiple divergent branchlets. Leaf petioles
    # start on their own shared axis, so the silhouette has gaps at many scales.
    n=(6,4,3)[lod]
    leaves=(6,7,3)[lod]
    for p,q,a,hue_shift in sprays:
        shade=.18+.39*(q.z-1.5)/8.5+u(-.083,.072)+hue_shift+(variant-1)*.062
        for j in range(n):
            b=a+2.39996*j+u(-.65,.65)
            r=(q if j>=n-1 else p.lerp(q,u(.39,1)))
            shift=_dir(b)*u(.19,.57)+_up*u(-.32,.46)
            if narrow: shift*=.77
            if lod==0: g.tube([r,r+shift],[.004,.0016],3,rng)
            for k in range(leaves):
                pt=r+shift*((k+u(.16,1.05))/leaves)
                az=b+(-1 if k%2 else 1)*u(.22,1.92)
                s=(.206,.268,.462)[lod]*u(.69,1.28)*(.81 if narrow else 1)
                ray=(_dir(az)+_up*u(-.93,.54)).normalized()*s
                side=(_dir(az+pi/2)+_up*u(-.74,.71)).normalized()*s*u(.25,.424)
                pigment=_mul(_color(kind,shade+u(-.133,.123)),u(.78,1.08))
                detail=0 if lod==0 and (k%2==0 or j==0) else 1
                g.blade(pt,ray,side,pigment,detail,kind,u(.009,.026))
    # Match the advertised footprint and height even for unusually vigorous shoots.
    xy=max(math.hypot(x,y) for x,y,z in g.v)
    zmax=max(z for x,y,z in g.v)
    g.v=[(x*size/xy,y*size/xy,z*10/zmax) for x,y,z in g.v]
    return g.finish(name)

def tree(x,y,h=9,kind='camphor',z=0,seed=None,lod=1):
    """Place one instance. Clear radius: .40 / .26 / .43 / .40 times height."""
    rng=_rng(x,y,seed)
    variant=rng.randrange(3)
    me=_tree_mesh(kind,variant,lod)
    ob=_new(_names[kind]+' • %.1f m'%h,me,(x,y,z),'植栽 01 | 乔木')
    ob.rotation_euler.z=rng.uniform(-pi,pi)
    s=h*.1
    ob.scale=(s*rng.uniform(.9,1.005),s*rng.uniform(.91,1.005),s)
    ob['species']=kind
    ob['detail']=lod
    return ob

def _flower(g,p,rng,scale=1,hot=False):
    """A capitulum of daisy-like ray florets around a golden disc."""
    phi=rng.random()*tau
    q=p+_up*(.058*scale)+_dir(phi)*(.026*scale)
    i=len(g.v)
    stem=(.069,.139,.022)
    g.vert(p,stem)
    g.vert(p+_dir(phi+1.57)*(.003*scale),stem)
    g.vert(q,stem)
    g.f.append((i,i+1,i+2))
    c=rng.choice([(.71,.249,.013),(.75,.441,.037),(.64,.039,.005)] if hot else
                 [(.907,.841,.671),(.92,.45,.029),(.88,.628,.058)])
    n=rng.randint(7,12)
    for j in range(n):
        t=phi+tau*j/n
        ray=_dir(t)*(.024*scale)+_up*(rng.uniform(-.004,.012)*scale)
        side=_dir(t+pi/2)*(.0065*scale)
        g.blade(q,ray,side,c)
    i=len(g.v)
    for j in range(6):
        g.vert(q+_up*.004+_dir(phi+j*tau/6)*.007*scale,(.66,.27,.009))
    g.f.append(tuple(i+j for j in range(6)))

def _hedge_mesh(variant,flowers):
    name='灌木谱 • 冬青 %d%s'%(variant,' 菊' if flowers else '')
    cached=bpy.data.meshes.get(name)
    if cached: return cached
    rng=random.Random(6117+variant*175)
    u=rng.uniform
    g=_Mesh()
    # Crown foliage and vertical side walls grow on individual shoots.
    for k in range(109):
        a=k*2.39996
        p=_dir(a)*u(.035,.37)
        root=p*.74
        if k<42:
            tip=V((u(-.455,.455),u(-.455,.455),u(.879,.975)))
        else:
            tip=V((u(-.45,.45),rng.choice([-.467,.467]),u(.15,.93)))
            if k%4>=2: tip=V((tip.y,tip.x,tip.z))
        m=(root+tip)*.5+p*.08
        g.tube([root,m,tip],[.015,.009,.003],3,rng)
        tint=u(.11,.47)
        for j in range(5):
            b=a+j*2.39996
            branch=m.lerp(tip,.15+j*.195)
            delta=(_dir(b)*u(.062,.174)+_up*u(-.035,.123))
            end=branch+delta
            end=V((min(.487,max(-.487,end.x)),min(.487,max(-.487,end.y)),min(1.002,end.z)))
            for q in range(5):
                az=b+q*2.39996
                leaf=branch.lerp(end,(q+1)/5)
                ray=(_dir(az)+_up*u(-.79,.83)).normalized()*u(.073,.128)
                side=_dir(az+pi/2)*u(.023,.046)+_up*u(-.018,.018)
                c=_color('hedge',tint+leaf.z*.24+u(-.21,.15))
                g.blade(leaf,ray,side,_mul(c,.56+leaf.z*.46),0 if q==4 else 1,'camphor',.008)
        if flowers and k<42 and rng.random()<.5:
            _flower(g,tip,rng,u(1.3,1.9),True)
    return g.finish(name)

def hedge(x,y,w,d,h=.8,z=0,seed=None,flowers=False):
    rng=_rng(x,y,seed)
    nx=max(1,round(w/max(.6,h*1.21)))
    ny=max(1,round(d/max(.6,h*1.21)))
    obs=[]
    for i in range(nx):
        for j in range(ny):
            p=(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),z)
            ob=_new('修剪冬青',_hedge_mesh(rng.randrange(3),flowers),p,'植栽 02 | 绿篱')
            turn=rng.randrange(4)
            ob.rotation_euler.z=pi/2*turn
            sx,sy=.966*w/nx,.966*d/ny
            ob.scale=(sy if turn%2 else sx,sx if turn%2 else sy,h*rng.uniform(.96,1.02))
            obs.append(ob)
    return obs

def _grass_tile(density,variant,flowers):
    # Use shared 4 x 4 m patches. Foot traffic thins and flattens one strip
    # through a subset of patches, while other patches receive a denser sward.
    name='草谱 • %d · %.3f %s'%(variant,density,'野花' if flowers else '')
    cached=bpy.data.meshes.get(name)
    if cached: return cached
    rng=random.Random(131911+variant*1234)
    u=rng.uniform
    g=_Mesh()
    count=max(1,round(16*151*density))
    for j in range(count):
        x,y=u(-1.97,1.97),u(-1.97,1.97)
        patch=.94+.18*sin(4.8*x+2.1*y)+.098*sin(y*9.3-x*4.+variant)
        wear=(1-.62*exp(-16*(x-y*.15-.12*sin(y*2))**2)) if variant==1 else 1.
        if rng.random()>patch*wear and j: continue
        length=u(.04,.104)*patch*wear
        origin=V((x,y,-.002))
        tint=u(.181,.611)+.32*(1-wear)
        for k in range(rng.randint(3,6)):
            a=u(0,tau)
            s=length*u(.65,1.14)
            base=origin+_dir(a)*u(.001,.018)
            tip=base+_up*s+_dir(a)*u(.12,.8)*s+V((s*.13,0,0))
            mid=base.lerp(tip,.54)+_up*(s*.141)
            wid=u(.0017,.0043)
            side=_dir(a+pi/2)*wid
            i=len(g.v)
            c=_color('grass',tint+u(-.072,.078))
            g.vert(base-side,_mul(c,.42))
            g.vert(base+side,_mul(c,.42))
            if density>.49:
                g.vert(mid+side*.75,c)
                g.vert(tip,_mul(c,1.29))
                g.vert(mid-side*.75,c)
                g.f.extend(((i,i+1,i+2,i+4),(i+4,i+2,i+3)))
            else:
                g.vert(tip,_mul(c,1.38))
                g.f.append((i,i+1,i+2))
        if flowers and rng.random()<.02:
            _flower(g,origin,rng,u(1.2,1.8))
    return g.finish(name,True)

def _litter_shape(g,rng,x,y,z,kind):
    u=rng.uniform
    a=u(0,tau)
    ray=_dir(a)*u(.073,.148)+_up*u(.002,.014)
    side=_dir(a+pi/2)*ray.length*u(.25,.459)
    p=V((x,y,z))
    c=_mul(_color(kind,u(.29,.99)),u(.43,.91))
    g.blade(p,ray,side,c,0,kind,u(.003,.013))
    i=len(g.v)
    g.vert(p-side*.031,c)
    g.vert(p+side*.031,c)
    g.vert(p-_dir(a)*u(.019,.034),_mul(c,.6))
    g.f.append((i,i+1,i+2))

def litter(x,y,w,d,z=0,seed=None,count=50):
    rng=_rng(x,y,seed)
    g=_Mesh()
    if count<1: return None
    for k in range(int(count)):
        px=rng.uniform(-.5,.5)*max(.01,w-.23)
        py=rng.uniform(-.5,.5)*max(.01,d-.23)
        _litter_shape(g,rng,px,py,rng.uniform(.001,.003),rng.choice(('ginkgo','plane','maple','plane')))
    return _new('秋叶 • %d'%count,g.finish('落叶散布',True),(x,y,z),'植栽 04 | 落叶')

def lawn(x,y,w,d,z=0,seed=None,density=1,flowers=False,leaves=True,base=True):
    rng=_rng(x,y,seed)
    obs=[]
    if base:
        me=bpy.data.meshes.new('草地 • 实尺度 UV')
        me.from_pydata([(-w*.5,-d*.5,0),(w*.5,-d*.5,0),(w*.5,d*.5,0),(-w*.5,d*.5,0)],[],[(0,1,2,3)])
        uv=me.uv_layers.new(name='Meadow',do_init=False)
        a,b=rng.random(),rng.random()
        uv.data.foreach_set('uv',np.asarray([a,b,a+w/2.51,b,a+w/2.51,b+d/2.51,a,b+d/2.51],dtype=np.float32))
        me.materials.append(_mat('植栽 | 草地'))
        me.update()
        obs.append(_new('草地 • 表土',me,(x,y,z),'植栽 03 | 草坪'))
    if density>0:
        nx=max(1,round(w/4))
        ny=max(1,round(d/4))
        for i in range(nx):
            for j in range(ny):
                p=(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),z)
                me=_grass_tile(round(density,3),rng.randrange(4),flowers)
                ob=_new('草地 • 草叶',me,p,'植栽 03 | 草坪')
                turn=rng.randrange(4)
                ob.rotation_euler.z=pi/2*turn
                sx,sy=w/(4*nx),d/(4*ny)
                ob.scale=(sy if turn%2 else sx,sx if turn%2 else sy,rng.uniform(.83,1.11))
                obs.append(ob)
    if leaves:
        obs.append(litter(x,y,w,d,z+.002,rng.randrange(1000000),min(2000,max(1,int(w*d*1.33)))))
    return obs

def breeze(x,y,w,d,z=0,height=5,count=12,seed=None,start=1,end=1440):
    """Animate a sparse group of tumbling leaves. Leave ~2.5 m of downwind space (+X)."""
    rng=_rng(x,y,seed)
    obs=[]
    for k in range(count):
        g=_Mesh()
        kind=rng.choice(('ginkgo','plane','maple'))
        _litter_shape(g,rng,0,0,0,kind)
        ob=_new('随风 • '+_names[kind],g.finish('秋叶 • 翻转',True),(0,0,0),'植栽 05 | 风')
        px,py=x+rng.uniform(-.5,.5)*w,y+rng.uniform(-.5,.5)*d
        phase=rng.random()*tau
        fall=height*rng.uniform(.75,1.06)
        dur=max(36,round(fall*rng.uniform(17,28)))
        # The cyclic seam is hidden inside the canopy or beneath the ground.
        begin=start-rng.randint(0,dur)
        while begin<=end:
            for i in range(21):
                f=begin+round(i*dur/20)
                t=i/20
                a=t*tau*2.2+phase
                ob.location=(px+2.03*t+.38*sin(a),py+.35*cos(a*1.27),z+fall*(1-t)-.15+.09*sin(a*.88))
                ob.rotation_euler=(.73*sin(a*1.63),a*1.8,.62*cos(a)+4*t)
                ob.keyframe_insert(data_path='location',frame=f)
                ob.keyframe_insert(data_path='rotation_euler',frame=f)
            begin+=dur+1
        obs.append(ob)
    return obs

def verge(start,end,width=1.82,z=.039,density=.84,seed=1154):
    """A strip of grass geometry aligned to two points on an existing lawn."""
    sx,sy=start
    ex,ey=end
    angle=math.atan2(ey-sy,ex-sx)
    length=math.hypot(ex-sx,ey-sy)
    items=lawn(0,0,length,width,z,seed,density,flowers=False,leaves=True,base=False)
    for ob in items:
        x,y=ob.location.x,ob.location.y
        ob.location.x=(sx+ex)*.5+x*cos(angle)-y*sin(angle)
        ob.location.y=(sy+ey)*.5+x*sin(angle)+y*cos(angle)
        ob.rotation_euler.z+=angle
    return items
