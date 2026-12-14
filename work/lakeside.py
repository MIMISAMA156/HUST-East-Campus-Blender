"""听荷 · 设计补景 | Independent boardwalk and wetland for the northwest pond.

Usage inside Blender 4.5, after opening campus.blend:
    import lakeside
    extra_camera = lakeside.build()

Only new objects are added, all below a single collection. Four supplementary
camera views are unbound and do not replace the active scene camera.
Deck geometry joins the existing pier at its measured elevation of 0.185 m.
The deck, habitat planting, signs and bronze egrets are original design
interpretations, not claims about the university's as-built landscape.
"""
import bpy,math,random
import numpy as np
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,atan2
from mathutils import Matrix as M,Vector as V

_title='18  听荷  |  西北水塘 · 设计补景'
_water=-1.37
_walk=.185
_up=V((0,0,1))
_I=M.Identity(4)
_geo={}
_mats={}
_groups={}
_meshes={}
_labels=[]
_fontcache={}
_seed=random.Random(7163)
_boxfaces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
_main='01 木平台'
_ramp='02 望湖栈道'
_seat='03 观景座椅'
_art='04 铜雕 · 栖鹭'
_sign='05 湿地解说'
_bank='06 生态岸带'
_lily='07 睡莲与荷叶'
_view='08 取景参考'

def _T(x=0,y=0,z=0):return M.Translation((x,y,z))
def _Z(a):return M.Rotation(a,4,'Z')
def _X(a):return M.Rotation(a,4,'X')
def _Y(a):return M.Rotation(a,4,'Y')
def _dir(a):return V((cos(a),sin(a),0))
def _rgb(c,k):return(c[0]*k,c[1]*k,c[2]*k)
def _group(key):
    if key not in _groups:
        c=bpy.data.collections.new(_title if key=='*' else '听荷 | '+key)
        _groups[key]=c
        if key=='*':bpy.context.scene.collection.children.link(c)
        else:_group('*').children.link(c)
    return _groups[key]

def _material(name,c,r=.43,metal=0,style='',glow=0.):
    m=bpy.data.materials.new('听荷 | '+name)
    m.use_nodes=True
    m.diffuse_color=(*c,1)
    _mats[name]=m
    p=m.node_tree.nodes['Principled BSDF']
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    def n(typ,x,y):
        obj=nodes.new('ShaderNode'+typ)
        obj.location=x,y
        return obj
    def tex(coord,scale,detail,x,y,rough=.62):
        t=n('TexNoise',x,y)
        t.inputs['Scale'].default_value=scale
        t.inputs['Detail'].default_value=detail
        t.inputs['Roughness'].default_value=rough
        link(coord,t.inputs[0])
        return t.outputs[0]
    def ramp(signal,a,b,u,v,x,y):
        node=n('ValToRGB',x,y)
        for point,co,pos in zip(node.color_ramp.elements,(a,b),(u,v)):
            point.position=pos
            point.color=(*co,1)
        link(signal,node.inputs[0])
        return node.outputs[0]
    def mul(one,two,x,y):
        node=n('VectorMath',x,y);node.operation='MULTIPLY'
        link(one,node.inputs[0]);link(two,node.inputs[1])
        return node.outputs[0]
    def bump(v,amount,dist,x,y):
        node=n('Bump',x,y)
        node.inputs['Strength'].default_value=amount
        node.inputs['Distance'].default_value=dist
        link(v,node.inputs['Height'])
        link(node.outputs[0],p.inputs['Normal'])
    p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=r
    p.inputs['Specular IOR Level'].default_value=.368
    if glow:
        p.inputs['Emission Color'].default_value=(*c,1)
        p.inputs['Emission Strength'].default_value=glow
        if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    if style=='wood':
        coord=n('Attribute',-1610,479)
        coord.attribute_name='Fibre'
        grain=tex(coord.outputs['Vector'],2.4,5.3,-1300,521)
        splinters=tex(coord.outputs['Vector'],17.1,2.83,-1300,43,.75)
        base=ramp(grain,_rgb(c,.403),_rgb(c,1.321),.311,.731,-933,541)
        pores=ramp(splinters,(.476,.438,.413),(1.07,1.049,1.052),.214,.514,-953,214)
        stain=n('NewGeometry',-1282,-374)
        wear=tex(stain.outputs[0],.792,3.5,-1054,-251)
        tone=ramp(wear,(.646,.662,.613),(1.09,1.047,.918),.29,.74,-751,-147)
        link(mul(mul(base,pores,-579,435),tone,-323,357),p.inputs['Base Color'])
        bump(splinters,.354,.00254,-326,-341)
        rough=ramp(grain,(.334,)*3,(.611,)*3,.235,.719,-656,-491)
        link(rough,p.inputs['Roughness'])
    elif style in ('stone','bronze','rock','iron'):
        coord=n('NewGeometry',-1520,457)
        pos=coord.outputs['Position']
        broad=tex(pos,5.1 if style=='bronze' else 2.74,5.48,-1231,472)
        grain=tex(pos,87 if style!='iron' else 134,3.7,-1231,28)
        if style=='bronze':
            age=ramp(broad,(.025,.081,.069),(.344,.153,.047),.389,.666,-944,532)
            spec=ramp(broad,(.491,)*3,(.219,)*3,.38,.72,-708,-234)
            link(spec,p.inputs['Roughness'])
        else:age=ramp(broad,_rgb(c,.68),_rgb(c,1.31),.283,.732,-966,519)
        micro=ramp(grain,(.56,.586,.56),(1.27,1.26,1.22),.269,.772,-954,163)
        albedo=mul(age,micro,-637,389)
        if style=='rock':
            split=n('SeparateXYZ',-1247,-368)
            link(pos,split.inputs[0])
            level=n('Math',-996,-312)
            level.operation='ADD'
            level.inputs[1].default_value=1.37
            link(split.outputs['Z'],level.inputs[0])
            band=ramp(level.outputs[0],(.178,.316,.188),(.944,.952,.811),.052,.209,-712,-271)
            albedo=mul(albedo,band,-364,382)
            spec=ramp(level.outputs[0],(.192,)*3,(.773,)*3,.039,.139,-716,-574)
            link(spec,p.inputs['Roughness'])
        link(albedo,p.inputs['Base Color'])
        bump(grain,.34,.0021 if style!='rock' else .012,-338,-77)
    elif style in ('leaf','petal'):
        attr=n('VertexColor',-568,265)
        attr.layer_name='Pigment'
        tone=attr.outputs['Color']
        if style=='petal':
            # The noise follows the petal's long axis, from its anther to its tip.
            uv=n('Attribute',-1464,443)
            uv.attribute_name='Fibre'
            ribs=tex(uv.outputs['Vector'],8.8,3.39,-1161,414,.635)
            fibres=ramp(ribs,(.671,.609,.591),(1.022,.997,.965),.279,.677,-938,303)
            tone=mul(tone,fibres,-308,327)
            bump(ribs,.233,.000378,-324,-166)
            p.inputs['Coat Weight'].default_value=.078
            p.inputs['Coat Roughness'].default_value=.263
        link(tone,p.inputs['Base Color'])
        trans=n('BsdfTranslucent',38,437)
        link(tone,trans.inputs['Color'])
        mix=n('MixShader',391,277)
        mix.inputs[0].default_value=.23 if style=='leaf' else .296
        link(p.outputs[0],mix.inputs[1]);link(trans.outputs[0],mix.inputs[2])
        out=nodes.get('Material Output')
        out.location=(684,236)
        link(mix.outputs[0],out.inputs[0])
        if style=='leaf':
            p.inputs['Coat Weight'].default_value=.087
            p.inputs['Coat Roughness'].default_value=.219
    return m

def _palette():
    for j,c in enumerate(((.217,.107,.043),(.246,.131,.058),(.281,.146,.059),(.243,.136,.077),(.188,.092,.036))):
        _material('菠萝格 '+str(j),c,.48,0,'wood')
    _material('暖木',(.319,.152,.051),.413,0,'wood')
    _material('枕木',(.077,.036,.015),.68,0,'wood')
    _material('深灰氟碳',(.028,.039,.044),.371,.52,'iron')
    _material('银灰拉丝钢',(.508,.547,.544),.274,.824,'iron')
    _material('铜丝',(.579,.282,.089),.237,.849)
    _material('青铜',(.141,.113,.052),.374,.766,'bronze')
    _material('茶铜',(.14,.064,.021),.363,.799)
    _material('釉黑',(.007,.009,.009),.142,.47)
    _material('芝麻灰',(.289,.271,.237),.584,.036,'stone')
    _material('微褐石灰岩',(.182,.153,.115),.681,.016,'stone')
    _material('雨花青',(.159,.161,.132),.652,.012,'stone')
    _material('石苔绿',(.104,.123,.082),.741,.009,'stone')
    _material('墨玉',(.023,.029,.028),.295,.169,'stone')
    _material('瓷白',(.784,.781,.734),.41,.114)
    _material('墨绿',(.014,.065,.058),.478,.13)
    _material('水绿',(.105,.268,.215),.531,.032)
    _material('浅金',(.844,.636,.328),.363,.273)
    _material('琥珀',(.922,.511,.207),.255,0,glow=.84)
    _material('籽实',(.561,.281,.038),.538)
    _material('苔石',(.092,.119,.047),.781,.017,'rock')
    _material('水石',(.175,.173,.128),.641,.023,'rock')
    _material('花青',(.063,.156,.039),.583,0,'leaf')
    _material('荷粉',(.733,.521,.426),.546,0,'petal')
    dew=_material('露珠',(.917,.957,.972),.053,.0)
    bs=dew.node_tree.nodes['Principled BSDF']
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Transmission Weight'].default_value=.858
    bs.inputs['Coat Weight'].default_value=.143

class _Mesh:
    __slots__=('v','f','c','uv')
    def __init__(self):
        self.v=[]; self.f=[]; self.c=[]; self.uv=[]
    def vertex(self,p,c=None):
        self.v.append(tuple(p))
        if c is not None:self.c.append((*c,1.))
    def island(self,points,faces,transform=_I,uv=None,color=None):
        idx=len(self.v)
        self.v.extend(tuple(transform@V(p)) for p in points)
        self.f.extend(tuple(i+idx for i in face) for face in faces)
        if uv:self.uv.extend(uv)
        if color is not None:self.c.extend([(*color,1.)]*len(points))
    def finish(self,name,material,smooth=False):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        mesh.materials.append(_mats[material])
        if smooth:mesh.shade_smooth()
        if self.c:
            assert len(self.c)==len(self.v),(len(self.c),len(self.v),name)
            prop=mesh.color_attributes.new(name='Pigment',domain='POINT',type='BYTE_COLOR')
            prop.data.foreach_set('color',np.asarray(self.c,dtype=np.float32).ravel())
        if self.uv:
            assert len(self.uv)==len(self.v),(len(self.uv),len(self.v),name)
            prop=mesh.attributes.new(name='Fibre',domain='POINT',type='FLOAT_VECTOR')
            prop.data.foreach_set('vector',np.asarray(self.uv,dtype=np.float32).ravel())
        mesh.update()
        return mesh

def _batch(key,mat,bevel=0,smooth=False):
    return _geo.setdefault((key,mat,bevel,smooth),_Mesh())
def _link(key,mesh,p=(0,0,0),a=0,scale=(1,1,1)):
    ob=bpy.data.objects.new(mesh.name,mesh)
    _group(key).objects.link(ob)
    ob.location=p;ob.rotation_euler.z=a;ob.scale=scale
    return ob
def _commit():
    for (key,mat,bevel,smooth),data in _geo.items():
        if not data.v:continue
        mesh=data.finish('听荷 · '+key+' · '+mat,mat,smooth)
        ob=_link(key,mesh)
        if bevel:
            mod=ob.modifiers.new('柔化边缘','BEVEL')
            mod.segments=3 if bevel>.005 else 2
            mod.width=bevel
            mod.harden_normals=True
            mod.use_clamp_overlap=False
    _geo.clear()

def _wood(mat):
    return mat.startswith('菠萝格') or mat in ('暖木','枕木')

def _box(g,mat,p,size,tr=_I,bevel=0):
    x,y,z=p
    u,v,w=(d*.5 for d in size)
    points=[(x+i*u,y+j*v,z+k*w) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    attr=None
    if _wood(mat):
        dx,dy,dz=(_seed.uniform(-10,10) for i in range(3))
        attr=[(i*.83+dx,j*9.63+dy,h*13.71+dz) for i,j,h in points]
    _batch(g,mat,bevel).island(points,_boxfaces,tr,attr)

def _beam(g,mat,p,q,width,height,bevel=.002):
    p=V(p);q=V(q)
    tangent=q-p
    tr=M.Translation((p+q)*.5)@_Z(atan2(tangent.y,tangent.x))@_Y(-math.asin(tangent.z/tangent.length))
    _box(g,mat,(0,0,0),(tangent.length,width,height),tr,bevel)

def _tube(g,mat,start,end,r,tr=_I,n=12,r2=None):
    p=V(start);q=V(end)
    axis=(q-p).normalized()
    a=axis.orthogonal().normalized()
    b=axis.cross(a)
    if r2 is None:r2=r
    ring=[a*cos(tau*i/n)+b*sin(tau*i/n) for i in range(n)]
    pts=[p+r*v for v in ring]+[q+r2*v for v in ring]
    sides=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    _batch(g,mat,smooth=True).island(pts,sides,tr)
    _batch(g,mat).island(pts,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],tr)

def _ellipsoid(g,mat,p,sz,tr=_I,n=20,rings=10):
    points=[]
    faces=[]
    for k in range(rings+1):
        u=(k/rings-.5)*pi*.998
        for j in range(n):
            ang=tau*j/n
            points.append((p[0]+sz[0]*cos(ang)*cos(u),p[1]+sz[1]*sin(ang)*cos(u),p[2]+sz[2]*sin(u)))
            if k:
                a=(k-1)*n+j;b=(k-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(n*rings,n*(rings+1)))))
    _batch(g,mat,smooth=True).island(points,faces,tr)

def _sweep(g,mat,path,radii,tr=_I,n=10):
    points=[];faces=[]
    normal=V((0,1,0))
    path=[V(p) for p in path]
    for i,(p,r) in enumerate(zip(path,radii)):
        tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        x=tangent.cross(normal)
        if x.length<.01:x=tangent.orthogonal()
        x.normalize()
        normal=x.cross(tangent).normalized()
        for j in range(n):
            a=tau*j/n
            points.append(p+(x*sin(a)+normal*cos(a))*r)
            if i:
                k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
                faces.append((k,l,l+n,k+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(n*(len(path)-1),n*len(path)))))
    _batch(g,mat,smooth=True).island(points,faces,tr)

def _text(g,mat,msg,p,h,w,tr=_I,face='msyhbd.ttc',depth=.001):
    path=Path('C:/Windows/Fonts')/face
    if face not in _fontcache and path.exists():
        _fontcache[face]=bpy.data.fonts.load(str(path),check_existing=True)
    cu=bpy.data.curves.new('听荷 · 字形','FONT')
    if face in _fontcache:cu.font=_fontcache[face]
    cu.body=msg
    cu.size=1.
    cu.align_x='CENTER';cu.align_y='CENTER'
    cu.extrude=depth/h
    cu.resolution_u=5
    cu.materials.append(_mats[mat])
    o=_link(g,cu)
    o.matrix_world=tr@_T(*p)@_X(pi/2)
    _labels.append((o,h,w))

def _outlines():
    # Convert the new signs to editable outlines without storing system fonts.
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    for obj,h,w in _labels:
        mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(graph))
        mesh.name='听荷 · '+obj.data.body
        neo=bpy.data.objects.new(mesh.name,mesh)
        obj.users_collection[0].objects.link(neo)
        neo.matrix_world=obj.matrix_world.copy()
        neo.scale=(w/max(.001,obj.dimensions.x),h/max(.001,obj.dimensions.y),h)
    for obj,h,w in _labels:
        cu=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        if not cu.users:bpy.data.curves.remove(cu)
    _labels.clear()

def _timber():
    return '菠萝格 '+str(_seed.randrange(5))

def _pile(g,x,y):
    z=_walk
    _tube(g,'深灰氟碳',(x,y,-3.11),(x,y,z-.287),.118,n=16)
    _tube(g,'墨玉',(x,y,-1.54),(x,y,-1.133),.131,n=16)
    _tube(g,'银灰拉丝钢',(x,y,z-.363),(x,y,z-.324),.129,n=16)
    _box(g,'深灰氟碳',(x,y,z-.303),(.344,.344,.034),bevel=.005)
    for i in (-1,1):
        for j in (-1,1):
            _tube(g,'银灰拉丝钢',(x+i*.136,y+j*.135,z-.287),(x+i*.136,y+j*.135,z-.269),.011,n=6)

def _post(g,p,old=False):
    x,y=p[:2]
    base=.37 if old else _walk
    # Old pier piles are proud of the deck. Their collars carry the rail.
    _box(g,'深灰氟碳',(x,y,base+.016),(.136,.136,.032),bevel=.004)
    for i in (-1,1):
        for j in (-1,1):
            _tube(g,'银灰拉丝钢',(x+i*.048,y+j*.048,base+.032),(x+i*.048,y+j*.048,base+.043),.008,n=6)
    _tube(g,'深灰氟碳',(x,y,base+.03),(x,y,_walk+1.054),.0264,n=12)
    _tube(g,'银灰拉丝钢',(x,y,base+.031),(x,y,base+.089),.0351,n=12)
    _tube(g,'银灰拉丝钢',(x,y,_walk+.989),(x,y,_walk+1.032),.0319,n=12)
    _box(g,'深灰氟碳',(x,y,_walk+1.032),(.073,.072,.021),bevel=.002)

def _safety(g,points,legacy=(),aperture=1.72,post_start=True,post_end=True):
    samples=[]
    for a,b in zip(points,points[1:]):
        a=V(a);b=V(b)
        n=max(1,math.ceil((b-a).length/aperture))
        samples.extend(a.lerp(b,j/n) for j in range(n))
    samples.append(V(points[-1]))
    for i,p in enumerate(samples):
        if (i==0 and not post_start) or (i==len(samples)-1 and not post_end):continue
        _post(g,p,any(abs(p.x-x)<.002 for x in legacy))
    for a,b in zip(samples,samples[1:]):
        _beam(g,'暖木',(*a,_walk+1.067),(*b,_walk+1.067),.088,.061,.006)
        _beam(g,'深灰氟碳',(*a,_walk+.203),(*b,_walk+.203),.038,.037,.002)
        for h in (.353,.503,.652,.802,.952):
            _tube(g,'银灰拉丝钢',(*a,_walk+h),(*b,_walk+h),.0046,n=6)

def _platform(g,x0,x1,y0,y1,cut=0.):
    # Staggered transverse anti-slip boards, each with its own grain coordinates.
    n=round((y1-y0)/.146)
    dy=(y1-y0)/n
    def bounds(y):
        bevel=max(0.,cut-min(y-y0,y1-y))
        return x0+bevel,x1-bevel
    for i in range(n):
        a=y0+i*dy+.0027
        b=a+dy-.0054
        lo,hi=bounds(a)
        lo2,hi2=bounds(b)
        xmid=(x0+x1)*.5+(.722 if i%2 else -.722)
        for xleft,xright,left2,right2 in ((lo,xmid-.0028,lo2,xmid-.0028),(xmid+.0028,hi,xmid+.0028,hi2)):
            pts=[(x,y,z) for z in (_walk-.078,_walk) for x,y in ((xleft,a),(xright,a),(right2,b),(left2,b))]
            du,dv=_seed.uniform(-21,21),_seed.uniform(-21,21)
            fibre=[(x*.73+du,(y-a)*11.36+dv,z*13.8) for x,y,z in pts]
            _batch(g,_timber(),.0027).island(pts,_boxfaces,uv=fibre)
            for x in (max(xleft,left2)+.083,min(xright,right2)-.083):
                for y in (a+.031,b-.031):
                    _tube(g,'银灰拉丝钢',(x,y,_walk-.001),(x,y,_walk+.00084),.00475,n=7)
    # Steel pile caps, crossheads and dark edge fascia.
    for i in range(4):
        y=y0+.46+i*(y1-y0-.92)/3
        lo,hi=bounds(y)
        _beam(g,'深灰氟碳',(lo+.123,y,_walk-.223),(hi-.123,y,_walk-.223),.197,.128)
        for x in (lo+.391,(x0+x1)/2,hi-.391):
            _pile(g,x,y)
    for i in range(10):
        x=x0+.171+i*(x1-x0-.342)/9
        gap=.084+max(0.,cut-min(x-x0,x1-x))
        _beam(g,'枕木',(x,y0+gap,_walk-.119),(x,y1-gap,_walk-.119),.076,.081)
    edges=[(x0+cut,y0),(x1-cut,y0),(x1,y0+cut),(x1,y1-cut),
           (x1-cut,y1),(x0+cut,y1),(x0,y1-cut),(x0,y0+cut)]
    for p,q in zip(edges,edges[1:]+edges[:1]):
        if math.dist(p,q)<.01:continue
        _beam(g,'枕木',(*p,_walk-.141),(*q,_walk-.141),.09,.124,.003)

def _curve(t,d=0):
    x=-138.55+1.125*(1-cos(2*pi*t))-.45*(1-cos(pi*t))
    y=127.212+25.776*t
    dx=2.25*pi*sin(2*pi*t)-.45*pi*sin(pi*t)
    dy=25.776
    length=math.hypot(dx,dy)
    return (x+d*dy/length,y-d*dx/length)

def _curve_deck():
    g=_ramp
    n=178
    for i in range(n):
        t0=(i+.021)/n
        t1=(i+.979)/n
        plan=[_curve(t0,-1.33),_curve(t0,1.33),_curve(t1,1.33),_curve(t1,-1.33)]
        points=[(x,y,z) for z in (_walk-.078,_walk) for x,y in plan]
        su,sv=_seed.uniform(-12,12),_seed.uniform(-12,12)
        fibre=[(x+su,y+sv,z*13) for z in (_walk-.078,_walk) for x,y in ((-1.33,0),(1.33,0),(1.33,1.47),(-1.33,1.47))]
        _batch(g,_timber(),.0025).island(points,_boxfaces,uv=fibre)
        for j in (-1,1):
            for k in (.281,.719):
                x,y=_curve((i+k)/n,1.159*j)
                _tube(g,'银灰拉丝钢',(x,y,_walk-.001),(x,y,_walk+.001),.0053,n=7)
    for j in range(10):
        t=(j+.218)/9.436
        _beam(g,'深灰氟碳',(*_curve(t,-1.272),_walk-.223),(*_curve(t,1.272),_walk-.223),.184,.128)
        for v in (-.959,.959):_pile(g,*_curve(t,v))
    for i in range(38):
        for v in (-1.281,-.649,0,.649,1.281):
            _beam(g,'枕木',(*_curve(i/38,v),_walk-.119),(*_curve((i+1)/38,v),_walk-.119),.091,.082)
    for sign in (-1,1):
        _safety(g,[_curve(i/18,1.214*sign) for i in range(19)])
        for i in range(38):
            _beam(g,'枕木',(*_curve(i/38,1.302*sign),_walk-.172),(*_curve((i+1)/38,1.302*sign),_walk-.172),.064,.169)

def _boardwalk():
    # Coordinate tie to the existing 86-plank timber pier.
    _platform(_main,-142.44,-134.625,118.8,127.2)
    _platform(_main,-143.05,-135.85,153.,159.478,.819)
    _curve_deck()
    _safety(_main,[(-134.721,121.07),(-134.721,118.915),(-142.323,118.915),
                   (-142.323,127.084),(-139.764,127.084)])
    _safety(_main,[(-137.336,127.084),(-134.731,127.084),(-134.731,124.93)])
    for x in (-139.764,-137.336):
        _beam(_main,'暖木',(x,127.084,_walk+1.067),(x,127.212,_walk+1.067),.088,.061)
    # Chamfered end deck. Clear opening aligns with the path rails.
    _safety(_main,[(-140.664,153.106),(-142.174,153.106),(-142.94,153.874),
                   (-142.94,158.598),(-142.176,159.368),(-136.724,159.368),
                   (-135.96,158.59),(-135.96,153.874),(-136.724,153.106),(-138.236,153.106)])
    for x in (-140.664,-138.236):
        _beam(_main,'暖木',(x,152.988,_walk+1.067),(x,153.106,_walk+1.067),.088,.061)
    for sign in (-1,1):
        y=123+sign*1.93
        studs=[-134,-130.66,-127.32,-123.98,-120.64,-117.30]
        _safety(_main,[(-134.721 if sign==-1 else -134.731,y)]+[(x,y) for x in studs]+[(-114.51,y)],
                legacy=studs,post_start=False)
    # Sloped granite pavement continues the centre strip to the existing sidewalk.
    for i in range(10):
        x1=-114.321+.261*i
        x2=x1+.258
        z1=_walk-i*.01811
        z2=z1-.01802
        y0=120.758;y1=125.242
        points=[(x,y,h) for x,y,h in ((x1,y0,-.08),(x2,y0,-.08),(x2,y1,-.08),(x1,y1,-.08),
                 (x1,y0,z1),(x2,y0,z2),(x2,y1,z2),(x1,y1,z1))]
        _batch(_main,'芝麻灰',.003).island(points,_boxfaces)
    for y in (120.786,125.214):
        _beam(_main,'深灰氟碳',(-114.316,y,.21),(-111.714,y,.028),.059,.057,.004)
    # Slim guide lights in the rail line. No new scene light sources are needed.
    for t in (2/18,6/18,10/18,14/18):
        x,y=_curve(t,1.214)
        _tube(_ramp,'深灰氟碳',(x,y,_walk+1.099),(x,y,_walk+1.153),.054,n=14)
        _tube(_ramp,'琥珀',(x,y,_walk+1.153),(x,y,_walk+1.243),.043,n=14)
        _tube(_ramp,'深灰氟碳',(x,y,_walk+1.243),(x,y,_walk+1.284),.056,n=14,r2=.047)

def _bench(x,y,yaw,wide=1.85):
    g=_seat;t=_T(x,y,_walk)@_Z(yaw)
    # Seat slats transition into a gently raked back rest.
    for j in range(7):
        yy=(j-3)*.069
        zz=.438+.023*(j/6-.36)**2
        _box(g,'暖木',(0,yy,zz),(wide,.061,.036),t,.006)
        for a in (-.38,.38):_tube(g,'银灰拉丝钢',(wide*a,yy,zz+.016),(wide*a,yy,zz+.019),.005,t,7)
    for j in range(6):
        zz=.536+.076*j
        yy=.244+.168*(zz-.53)
        _box(g,'暖木',(0,0,0),(wide,.037,.068),t@_T(0,yy,zz)@_X(-.166),.006)
        for a in (-.38,.38):_tube(g,'银灰拉丝钢',(wide*a,yy-.018,zz),(wide*a,yy-.021,zz),.0049,t,7)
    _box(g,'深灰氟碳',(0,.065,.344),(wide*.788,.059,.078),t,.005)
    for a in (-.38,.38):
        x=wide*a
        for yy in (-.153,.159):
            _box(g,'深灰氟碳',(x,yy,.019),(.136,.123,.038),t,.005)
            _tube(g,'深灰氟碳',(x,yy,.028),(x,yy*.61,.401),.032,t,11)
            for d in (-1,1):_tube(g,'银灰拉丝钢',(x+d*.042,yy,.036),(x+d*.042,yy,.046),.007,t,6)
        _box(g,'深灰氟碳',(x,.012,.392),(.069,.466,.059),t,.008)
        _tube(g,'深灰氟碳',(x,.188,.381),(x,.278,.543),.024,t)
        _tube(g,'深灰氟碳',(x,.278,.538),(x,.346,.932),.025,t)
        _tube(g,'深灰氟碳',(x,-.126,.453),(x,-.122,.647),.017,t)
        _tube(g,'深灰氟碳',(x,.168,.453),(x,.151,.647),.017,t)
        _box(g,'暖木',(0,0,0),(.372,.061,.048),t@_T(x,.015,.671)@_Z(pi/2),.011)

def _interpretation():
    g=_sign;t=_T(-140.91,126.301,_walk)@_Z(.243)
    for x in (-.619,.619):
        _box(g,'深灰氟碳',(x,0,.021),(.164,.203,.042),t,.005)
        _box(g,'深灰氟碳',(x,0,.487),(.063,.094,.946),t,.005)
        for a in (-1,1):_tube(g,'银灰拉丝钢',(x+a*.058,0,.041),(x+a*.058,0,.054),.009,t,6)
    panel=t@_T(0,-.052,1.109)@_X(-.282)
    _box(g,'深灰氟碳',(0,0,0),(1.662,.085,.863),panel,.017)
    _box(g,'墨绿',(0,-.045,0),(1.618,.016,.814),panel,.006)
    _box(g,'浅金',(-.204,-.057,.004),(.006,.002,.668),panel)
    _text(g,'浅金','听荷',(-.509,-.059,.132),.185,.411,panel,face='STKAITI.TTF')
    _text(g,'瓷白','LOTUS WALK',(-.512,-.06,-.038),.034,.391,panel,face='arialbd.ttf')
    _text(g,'瓷白','浅水生境',(-.518,-.06,-.246),.045,.254,panel)
    back=panel@_Z(pi)
    _box(g,'墨绿',(0,-.045,0),(1.612,.013,.806),back,.003)
    _text(g,'浅金','听 荷',(0,-.056,.095),.167,.427,back,face='STKAITI.TTF')
    _text(g,'瓷白','L O T U S   W A L K',(0,-.056,-.071),.031,.456,back,face='arialbd.ttf')
    for j in range(4):
        def wave(k):
            return (-.736+k*.046,-.054,-.321+.026*j+.028*sin(k*.403+j*.768))
        for k in range(32):_tube(g,'水绿',wave(k),wave(k+1),.0018,back,6)
    for a in (-1,1):
        for b in (-1,1):
            for face in (panel,back):_tube(g,'浅金',(a*.758,-.051,b*.361),(a*.758,-.057,b*.361),.007,face,9)
    for i,(zh,en) in enumerate((('芦苇','REED'),('睡莲','WATER LILY'),('荷','LOTUS'))):
        x=.011+.306*i
        _text(g,'瓷白',zh,(x,-.059,-.141),.056,.062*len(zh),panel)
        _text(g,'浅金',en,(x,-.059,-.241),.022,.0148*len(en),panel,face='arialbd.ttf')
        if i==0:
            for k in (-1,0,1):
                _tube(g,'浅金',(x,-.059,.021),(x+k*.062,-.059,.204-abs(k)*.04),.002,panel,6)
                _ellipsoid(g,'浅金',(x+k*.067,-.06,.242-abs(k)*.04),(.011,.003,.046),panel,9,5)
        else:
            for j in range(11):
                f=j*2.39996
                mx=panel@_T(x+.05*sin(f),-.059-j*.00044,.133+.05*cos(f))@_Y(f)
                _ellipsoid(g,'浅金' if i==1 else '水绿',(0,0,0),(.018,.001,.063),mx,9,5)
            _ellipsoid(g,'浅金',(x,-.066,.133),(.032,.003,.032),panel,12,7)

def _heron(t,bent=False):
    """Cast bronze egret, including articulated legs and etched primaries."""
    g=_art
    def curve(points,r0,r1):
        pts=[V(p) for p in points]
        path=[]
        for i in range(len(pts)-1):
            a=pts[max(0,i-1)];b=pts[i];c=pts[i+1];d=pts[min(i+2,len(pts)-1)]
            for k in range(5):
                u=k/5
                path.append((2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3)*.5)
        path.append(pts[-1])
        _sweep(g,'青铜',path,[r0+(r1-r0)*j/(len(path)-1) for j in range(len(path))],t,17)
    for side in (-1,1):
        x=side*.062
        y=.069*side
        foot=(x*1.16,y-.018,.032)
        joint=(x,.036+y,.341)
        shoulder=(x*.92,-.078+y*.56,.754)
        _tube(g,'青铜',foot,joint,.016,t,10,.019)
        _ellipsoid(g,'青铜',joint,(.024,.028,.024),t,12,7)
        _tube(g,'青铜',joint,shoulder,.017,t,10,.031)
        _ellipsoid(g,'青铜',(x*.92,-.06+y*.7,.677),(.034,.052,.086),t,16,9)
        for a in (-.83,-.12,.64,pi):
            _sweep(g,'青铜',[foot,(x*1.211+.075*sin(a),y-.082*cos(a),.019),
                                   (x*1.196+.143*sin(a),y-.163*cos(a),.007)],[.016,.009,.005],t,8)
    _ellipsoid(g,'青铜',(0,.027,.854),(.153,.376,.164),t,34,17)
    _ellipsoid(g,'青铜',(0,-.191,.872),(.131,.171,.161),t,26,13)
    for a in (-1,1):
        wing=t@_T(.083*a,.071,.874)@_Z(a*.073)@_X(-.19)
        _ellipsoid(g,'青铜',(0,0,0),(.093,.359,.151),wing,30,16)
        # Inlaid bronze pinstripes follow the secondary flight feathers.
        for j in range(9):
            angle=(j-4)/4
            z=angle*.105
            points=[]
            for k in range(13):
                y=-.141+.417*k/12
                h=z+.024*sin(k*pi/12)
                x=a*.093*sqrt(max(.002,1-(y/.359)**2-(h/.151)**2))
                points.append((x,y,h))
            _sweep(g,'茶铜',points,[.0016+.0035*sin(k*pi/12) for k in range(13)],wing,6)
        for j in range(4):
            _ellipsoid(g,'青铜',(0,0,0),(.021,.198,.047),
                       t@_T(a*(.047+j*.014),.265,.837-j*.031)@_Z(a*.174)@_X(-.22-j*.04),16,9)
    if bent:
        neck=[(0,-.24,.858),(0,-.354,.817),(0,-.448,.828),(.009,-.39,.979),
              (.017,-.459,1.033),(.019,-.616,.991),(.021,-.694,.958)]
        head=t@_T(.021,-.721,.948)@_X(.505)
    else:
        neck=[(0,-.225,.878),(0,-.319,.971),(.029,-.28,1.116),(.055,-.143,1.258),
              (.061,-.151,1.385),(.058,-.239,1.449),(.037,-.312,1.463)]
        head=t@_T(.034,-.341,1.461)@_X(.054)
    curve(neck,.099,.044)
    _ellipsoid(g,'青铜',(0,0,0),(.057,.107,.055),head,24,12)
    _tube(g,'铜丝',(0,-.078,-.014),(0,-.357,-.021),.024,head,12,.0012)
    _tube(g,'茶铜',(0,-.077,-.002),(0,-.356,-.021),.015,head,10,.00082)
    for a in (-1,1):
        _ellipsoid(g,'铜丝',(a*.052,-.037,.009),(.009,.014,.013),head,12,7)
        _ellipsoid(g,'釉黑',(a*.06,-.038,.009),(.004,.008,.008),head,12,7)
        _sweep(g,'青铜',[(a*.021,.058,.041),(a*.024,.146,.049),(a*.038,.248,.018)],
               [.012,.006,.0011],head,7)

def _bronze():
    g=_art
    base=_T(-140.295,120.71,_walk)
    _tube(g,'墨玉',(0,0,0),(0,0,.094),.894,base,64)
    _tube(g,'铜丝',(0,0,.094),(0,0,.113),.868,base,64)
    _tube(g,'芝麻灰',(0,0,.113),(0,0,.426),.828,base,64,.809)
    _tube(g,'墨玉',(0,0,.426),(0,0,.474),.839,base,64)
    _heron(base@_T(.245,.019,.467)@_Z(-.69)@M.Diagonal((1.143,1.143,1.143,1.)))
    _heron(base@_T(-.311,-.017,.467)@_Z(-.374)@M.Diagonal((.781,.781,.781,1.)),True)
    for phi in (-1.31,-.39,.41,1.56,1.983,2.31):
        x=.562*cos(phi);y=.562*sin(phi)
        for i in range(4):
            a=phi+2.39996*i
            h=.183+.048*(i+sin(a))
            _sweep(g,'青铜',[(x,y,.464),(x+.041*cos(a),y+.041*sin(a),.467+h*.621),
                            (x+.137*cos(a),y+.137*sin(a),.489+h)],[.017,.009,.002],base,7)
    plaque=base@_Z(1.23)@_T(0,-.814,.277)
    _box(g,'茶铜',(0,0,0),(.433,.039,.221),plaque,.009)
    _text(g,'浅金','栖 鹭',(0,-.023,.029),.076,.209,plaque,face='STKAITI.TTF')
    _text(g,'浅金','E G R E T S',(0,-.023,-.047),.019,.167,plaque,face='arial.ttf')

def _lake():
    # Sample the original shoreline path with the same quadratic subdivision
    # used by the campus terrain. The existing surface is never rebuilt.
    path=[(-205,94),(-124,88),(-130,185),(-150,231),(0,330),(43,430),(-9,435),
          (-97,350),(-160,340),(-189,365),(-222,330),(-221,262),(-267,175),(-252,130)]
    for i in range(3):
        path=[((1-t)*a[0]+t*b[0],(1-t)*a[1]+t*b[1])
              for a,b in zip(path,path[1:]+path[:1]) for t in (.25,.75)]
    return path

def _clear_deck(x,y,r):
    # Reject plant footprints that approach the deck, piles or access ramp.
    if 118.784-r<y<127.217+r and -142.471-r<x<-134.593+r:return False
    if 120.66-r<y<125.34+r and -134.64-r<x<-111.61+r:return False
    if 152.979-r<y<159.522+r and -143.108-r<x<-135.804+r:return False
    if 127.18-r<y<153.026+r:
        t=max(0.,min(1.,(y-127.212)/25.776))
        if abs(x-_curve(t)[0])<1.486+1.04*r:return False
    return True

def _point_segment(x,y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    t=max(0.,min(1.,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)

def _inside(path,x,y,r):
    flag=False
    for a,b in zip(path,path[1:]+path[:1]):
        if (a[1]>y)!=(b[1]>y):
            if x<a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]):flag=not flag
        if min(a[0],b[0])-r<x<max(a[0],b[0])+r and min(a[1],b[1])-r<y<max(a[1],b[1])+r:
            if _point_segment(x,y,a,b)<r:return False
    return flag

def _blade(data,start,az,length,height,width,color,arch,twist,n=6):
    idx=len(data.v)
    for j in range(n+1):
        t=j/n
        center=start+_dir(az)*length*t**1.72+_up*(height*t+arch*sin(t*pi))
        u=width*max(.002,1-t**1.39)
        side=(_dir(az+pi/2+twist*t)+_up*(.25*sin(t*2.7)))*u
        c=_rgb(color,.401+.774*t)
        data.vertex(center-side,c)
        data.vertex(center+side,_rgb(c,.837))
        if j:
            k=idx+j*2
            data.f.append((k-2,k-1,k+1,k))

def _stem(data,p,q,r1,r2,c,n=5):
    tangent=(q-p).normalized()
    u=tangent.orthogonal().normalized()
    v=tangent.cross(u)
    idx=len(data.v)
    for point,r in ((p,r1),(q,r2)):
        for j in range(n):
            a=tau*j/n
            data.vertex(point+(u*cos(a)+v*sin(a))*r,c)
    for j in range(n):
        a=idx+j;b=idx+(j+1)%n
        data.f.append((a,b,b+n,a+n))
    data.f.append(tuple(idx+n+k for k in range(n)))

def _sedge(variant,tall):
    key=('reed',variant,tall)
    if key in _meshes:return _meshes[key]
    rng=random.Random(195281+variant*9832+int(tall)*1298)
    u=rng.uniform
    mesh=_Mesh()
    palette=[(.075,.158,.037),(.127,.182,.038),(.178,.161,.044),(.217,.186,.072),(.107,.128,.024)]
    if tall:palette.extend(((.32,.211,.074),(.386,.249,.087)))
    for j in range(22):
        start=_dir(j*2.39996)*u(.023,.274)-_up*.052
        for k in range(7):
            a=2.39996*k+u(-1,1)
            s=u(.089,.426)
            h=u(.312,.812)*(1.08-s)
            _blade(mesh,start,a,s,h,u(.005,.016),rng.choice(palette),u(.041,.169),u(-1.2,1.2),6)
        if not tall or j%2:continue
        peak=start+V((u(.079,.241),u(-.144,.094),u(1.131,1.847)))
        mid=start.lerp(peak,.693)+V((-.068,0,.041))
        c=rng.choice(((.295,.207,.068),(.41,.339,.146),(.235,.162,.052)))
        _stem(mesh,start,mid,.005,.0034,c)
        _stem(mesh,mid,peak,.0036,.0018,c)
        for k in range(4):
            base=start.lerp(mid,.261+.181*k)
            _blade(mesh,base,j+k*2.39996,u(.106,.315),u(.094,.272),u(.009,.017),rng.choice(palette),
                   .099,.561)
        if variant==2 and j%4==0:
            _stem(mesh,mid.lerp(peak,.512),mid.lerp(peak,.961),.017,.014,(.158,.053,.011),8)
        else:
            for k in range(42):
                f=k/42
                base=mid.lerp(peak,.346+.654*f)
                a=k*2.39996
                q=base+_dir(a)*u(.018,.083)*(1.01-f*.813)+V((.019,0,u(.043,.119)))
                side=_dir(a+pi/2)*u(.0023,.0064)
                tint=rng.choice(((.576,.446,.271),(.708,.557,.312),(.502,.347,.172)))
                i=len(mesh.v)
                mesh.vertex(base,_rgb(tint,.72))
                mesh.vertex(base.lerp(q,.567)-side,tint)
                mesh.vertex(q,_rgb(tint,1.237))
                mesh.vertex(base.lerp(q,.567)+side,tint)
                mesh.f.append((i,i+1,i+2,i+3))
    me=mesh.finish('听荷 · 秋芦' if tall else '听荷 · 莎草','花青')
    _meshes[key]=me
    return me

def _cobble(variant):
    key=('rock',variant)
    if key in _meshes:return _meshes[key]
    rng=random.Random(2180+variant*25)
    u=rng.uniform
    mesh=_Mesh()
    tilt=u(-.143,.179)
    phase=u(-pi,pi)
    n=14
    rays=[u(.819,1.051) for i in range(n)]
    for i,(z,r) in enumerate(((-1.,.38),(-.413,.932),(-.078,1.),(.24,.989),(.563,.843),(.787,.643),(.943,.394))):
        for j in range(n):
            a=tau*j/n+phase+i*.046
            d=r*u(.927,1.055)*rays[j]
            mesh.vertex((d*cos(a)+tilt*z,d*.793*sin(a),z+u(-.103,.083)+d*.153*cos(a+phase)))
            if i:
                p=(i-1)*n+j;q=(i-1)*n+(j+1)%n
                mesh.f.append((p,q,q+n,p+n))
    mesh.f.append(tuple(range(len(mesh.v)-n,len(mesh.v))))
    me=mesh.finish('听荷 · 潮线卵石','水石' if variant%3 else '苔石',True)
    _meshes[key]=me
    return me

def _shore(path):
    rng=random.Random(218544)
    u=rng.uniform
    existing=next((o for o in bpy.context.scene.objects if o.type=='MESH' and '溪岸' in o.name),None)
    old=[]
    if existing:
        verts=existing.data.vertices
        for p in existing.data.polygons:
            # Hexagonal tops identify the pre-existing waterline boulders.
            if len(p.vertices)!=6 or p.center.x>-107 or p.center.z< -1.27:continue
            x,y=p.center.x,p.center.y
            if -90>x>-226 and 86<y<230:
                r=max((verts[j].co-p.center).length for j in p.vertices)
                old.append((x,y,r*1.34))
    def available(x,y,r):
        return _clear_deck(x,y,r) and not any((x-i)**2+(y-j)**2<(r+s)**2 for i,j,s in old if abs(x-i)<3 and abs(y-j)<3)
    occupancy=[]
    for a,b in zip(path,path[1:]+path[:1]):
        mid=((a[0]+b[0])*.5,(a[1]+b[1])*.5)
        length=math.dist(a,b)
        ang=atan2(b[1]-a[1],b[0]-a[0])
        close=mid[0]>-192 and mid[1]<187
        if not close and mid[1]>239:continue
        def xy(t,d):return (a[0]+t*cos(ang)-d*sin(ang),a[1]+t*sin(ang)+d*cos(ang))
        # Irregular shoals. The second course is broken by patches of reed beds.
        n=max(1,round(length/(1.691 if close else 4.382)))
        for j in range(n):
            mark=length*(j+u(.146,.843))/n
            is_rock=rng.random()<(.575 if close else .386)
            density=rng.randrange(3,9) if close else rng.randrange(2,6)
            for k in range(density):
                t=mark+u(-.89,.84)
                d=u(.921,2.119)+(k%3)*u(.02,.298)
                x,y=xy(t,d)
                if is_rock and k%3!=1:
                    r=u(.226,.708)
                    if not available(x,y,r*.731) or not _clear_deck(x,y,r*1.204):continue
                    if any((x-i)**2+(y-j)**2<(.731*r+s)**2 for i,j,s in occupancy):continue
                    sc=(r,r*u(.759,1.261),r*u(.417,.834))
                    _link(_bank,_cobble(rng.randrange(8)),(x,y,_water-u(.026,.108)),u(-pi,pi),sc)
                    occupancy.append((x,y,.612*r))
                else:
                    if not available(x,y,.121) or not _clear_deck(x,y,.703):continue
                    if any((x-i)**2+(y-j)**2<(.123+s)**2 for i,j,s in occupancy):continue
                    scale=u(.612,1.15)
                    _link(_bank,_sedge(rng.randrange(4),k%3!=1),(x,y,_water-.008),u(-pi,pi),
                          (scale,scale,scale*u(.759,1.132)))
                    occupancy.append((x,y,.121))
    return occupancy

def _vine(variant):
    key=('vine',variant)
    if key in _meshes:return _meshes[key]
    mesh=_Mesh()
    rng=random.Random(96303+variant*201)
    u=rng.uniform
    for i in range(18):
        off=u(-.59,.59)
        phase=u(0,tau)
        h=u(.36,1.12)*(1-.327*abs(off))
        # Local +Y faces the water. The vine grows over the coping from land.
        pts=[V((off,-.763,-.076)),V((off,-.531,.042)),V((off,.201,.083)),V((off,.529,.052))]
        for k in range(7):
            f=(k+1)/7
            pts.append(V((off+.084*sin(f*6+phase),.592+.023*sin(f*8+phase),.043-f*h)))
        for k,(a,b) in enumerate(zip(pts,pts[1:])):
            _stem(mesh,a,b,.0027,.0022,(.073,.059,.014),3)
            count=4 if k>2 else 6
            for j in range(count):
                p=a.lerp(b,(j+.093)/count)
                side=1 if j%2 else -1
                if k>2:
                    axis=V((side*u(.049,.117),u(.012,.084),u(-.104,.003)))
                    breadth=V((.021,.012,.041*side))
                else:
                    axis=V((side*u(.054,.148),u(.015,.129),u(.046,.134)))
                    breadth=V((.007,.043,.011))
                tone=rng.choice(((.03,.072,.012),(.047,.095,.021),(.078,.147,.025),(.127,.143,.041)))
                if i%8==0:tone=(.166,.061,.019)
                idx=len(mesh.v)
                mesh.vertex(p,_rgb(tone,.423))
                mesh.vertex(p+axis*.42-breadth,tone)
                mesh.vertex(p+axis*.821-breadth*.683,_rgb(tone,1.061))
                mesh.vertex(p+axis,_rgb(tone,1.164))
                mesh.vertex(p+axis*.778+breadth*.685,_rgb(tone,1.011))
                mesh.vertex(p+axis*.44+breadth,_rgb(tone,.946))
                mesh.f.extend(((idx,idx+1,idx+2,idx+3),(idx,idx+3,idx+4,idx+5)))
    me=mesh.finish('听荷 · 络石藤','花青')
    _meshes[key]=me
    return me

def _revetment(path):
    rng=random.Random(5531)
    u=rng.uniform
    trees=[tuple(o.location) for o in bpy.context.scene.objects if o.type=='MESH'
           and -206<o.location.x<-116 and 83<o.location.y<211 and any('乔木' in c.name for c in o.users_collection)]
    for a,b in zip(path,path[1:]+path[:1]):
        if max(a[1],b[1])>191 or min(a[0],b[0])< -197:continue
        length=math.dist(a,b)
        az=atan2(b[1]-a[1],b[0]-a[0])
        def point(t,d):return (a[0]+t*cos(az)-d*sin(az),a[1]+t*sin(az)+d*cos(az))
        n=max(1,round(length/1.29))
        for k in range(n):
            t=(k+.5)*length/n
            x,y=point(t,.101)
            if not _clear_deck(x,y,.88):continue
            tr=_T(*point(t,0))@_Z(az)
            m=rng.choice(('雨花青','微褐石灰岩','雨花青','微褐石灰岩','石苔绿'))
            _box(_bank,m,(0,.504+u(-.004,.006),-.566),(length/n-.014,.059,.697),tr,.003)
            _box(_bank,'芝麻灰',(0,0,.022),(length/n-.007,1.019,.019),tr,.003)
            _box(_bank,'苔石',(0,.523,-1.069),(length/n-.013,.046,.286),tr,.002)
            _box(_bank,'水石',(0,.524,-1.29),(length/n-.014,.064,.146),tr,.002)
            if rng.random()<.213:
                _link(_bank,_vine(rng.randrange(4)),(*point(t,0),0),az,(u(.638,.979),1,u(.773,1.14)))
        for k in range(round(length/1.741)):
            if rng.random()<.26:continue
            t=u(.21,length-.21)
            for j in range(rng.randrange(3,9)):
                x,y=point(t+u(-.594,.591),-u(.923,1.919))
                if not _clear_deck(x,y,.917) or any((x-i)**2+(y-j)**2<.593**2 for i,j,z in trees):continue
                size=u(.53,1.11)
                _link(_bank,_sedge(rng.randrange(4),j%5==0),(x,y,-.059),u(0,tau),
                      (size,size,size*u(.713,1.034)))

def _autumn_scatter(path):
    rng=random.Random(6427)
    u=rng.uniform
    leaves=_Mesh()
    def make(x,y,z,size,wet):
        tone=rng.choice(((.378,.213,.019),(.16,.054,.006),(.446,.119,.017),
                         (.174,.121,.033),(.514,.34,.072),(.144,.077,.014)))
        a=u(0,tau)
        base=V((x,y,z))
        delta=_dir(a)*size
        side=_dir(a+pi/2)*size*u(.226,.422)
        lift=_up*size*(.047 if wet else .136)
        idx=len(leaves.v)
        for p,k in ((base,.7),(base+delta*.453-side,.932),
                    (base+delta*.827-side*.644,1.071),(base+delta+lift*.319,1.051),
                    (base+delta*.766+side*.769,1.066),(base+delta*.462+side,.889),(base+delta*.51+lift,.988)):
            leaves.vertex(p,_rgb(tone,k))
        leaves.f.extend(((idx,idx+1,idx+6),(idx+1,idx+2,idx+3,idx+6),
                         (idx+6,idx+3,idx+4,idx+5),(idx+6,idx+5,idx)))
    for j in range(116):
        x=u(-142.21,-134.812)
        y=u(119.014,127.001)
        if math.hypot(x+140.295,y-120.71)<1.017:continue
        if -136.951<x<-135.546 and (y<121.348 or y>124.554):continue
        if y>125.798 and x< -139.761:continue
        make(x,y,_walk+.0014,u(.049,.118),False)
    for j in range(83):
        x,y=_curve(u(.007,.996),u(-1.086,1.086))
        make(x,y,_walk+.0014,u(.045,.116),False)
    for j in range(328):
        x=u(-158,-130);y=u(110,162)
        if not _clear_deck(x,y,.182) or not _inside(path,x,y,1.85):continue
        make(x,y,_water+.0007,u(.052,.143),True)
    _link(_bank,leaves.finish('听荷 · 浮叶与秋叶','花青'))

def _pad(variant,lotus):
    key=('pad',variant,lotus)
    if key in _meshes:return _meshes[key]
    rng=random.Random(421791+variant*206)
    u=rng.uniform
    data=_Mesh()
    tones=((.048,.127,.022),(.083,.196,.061),(.073,.151,.034),(.143,.178,.032),
           (.122,.17,.048),(.262,.153,.039),(.089,.144,.039),(.091,.211,.081))
    c=tones[variant]
    gap=.009 if lotus else u(.116,.253)
    n=48
    ring=(.003,.177,.427,.671,.91,1.)
    frill=[u(-.018,.027) for _ in range(n)]
    for i,d in enumerate(ring):
        for j in range(n+1):
            a=gap+(tau-2*gap)*j/n
            r=d*(1+.036*sin(a*5+variant)+.022*cos(a*9)+frill[j%n]*d)
            q=.039+.017*sin(a*5)*d*d+.022*sin(a*4+.7)*d
            if lotus:q+=.242*d*d+.091*r*cos(a*2+variant)
            else:q+=.013*d**4-.0436*math.exp(-33*d*d)
            color=_rgb(c,(.936+.29*d+.062*sin(a*11))*(1.234 if j%4==0 else 1))
            if i==5 and (j+variant)%7==0:color=(.28,.18,.039)
            data.vertex((r*cos(a),r*sin(a)*.946,q),color)
            if i and j:
                k=(i-1)*(n+1)+j-1
                data.f.append((k,k+n+1,k+n+2,k+1))
    for j in range(0,n,4):
        for i in range(4):
            p=V(data.v[j+i*(n+1)])+_up*.0033
            q=V(data.v[j+(i+1)*(n+1)])+_up*.0033
            _stem(data,p,q,.0068-i*.0009,.0059-i*.0009,_rgb(c,1.679),4)
    if lotus:
        _stem(data,V((-.237,.046,-2.644)),V((0,0,.036)),.021,.017,(.157,.193,.043),7)
    me=data.finish('听荷 · 荷叶' if lotus else '听荷 · 睡莲叶','花青',True)
    _meshes[key]=me
    return me

def _blossom(variant,lotus=False):
    key=('flower',variant,lotus)
    if key in _meshes:return _meshes[key]
    rng=random.Random(9015+variant*381)
    u=rng.uniform
    data=_Mesh()
    # Rosette of recurved, pointed petals with the deepest pigment at the roots.
    tone=((.834,.681,.621),(.819,.364,.423),(.774,.157,.274),(.836,.756,.674))[variant]
    dew=[]
    for tier,qty in enumerate((11,9,7)):
        for j in range(qty):
            angle=tau*j/qty+tier*.411+u(-.101,.101)
            length=u(.827,1.037)*(1-.227*tier)
            h=u(.256,.432)+tier*.206+(.084 if lotus else 0)
            width=u(.186,.271)
            twist=u(-.201,.201)
            curl=u(-.058,.079)
            bias=u(.897,1.02)
            idx=len(data.v)
            for k in range(13):
                f=k/12
                az=angle+twist*(f-.6)**2
                cen=_dir(az)*(.036+length*(.69*f+.31*f*f))+_up*(.068+h*(1.29*f*f-.29*f**5)+curl*f**4)
                span=width*(sin(pi*f)**.64 if 0<f<1 else .013)*(.982+.064*sin(3*pi*f+angle))
                for l in range(9):
                    d=(l-4)*.25
                    p=cen+_dir(az+pi/2)*(span*d)+_up*((abs(d)**1.96*.445+twist*d)*span)
                    p+=_up*(.0076*d*d*sin(az*7+f*9))
                    tip=(.716,.303,.382) if variant<3 else (.811,.572,.472)
                    color=tuple((v*(.51+.534*f)+b*(1-f)*.408)*(1+.032*cos(d*17))*bias for v,b in zip(tone,tip))
                    data.vertex(p,color)
                    data.uv.append((d*1.018+.04*sin(f*pi),.358*f,angle))
                    if k in (6,9) and l in (2,5) and tier!=2 and rng.random()<.191:
                        dew.append((p,u(.007,.018)))
                    if k and l:
                        a=idx+(k-1)*9+l-1
                        data.f.append((a,a+9,a+10,a+1))
    for j in range(43):
        a=j*2.39996
        d=u(.036,.216)
        p=_dir(a)*d*.55+_up*.077
        q=p+_up*u(.172,.283)+_dir(a)*d*.532
        _stem(data,p,q,.011,.009,(.833,.43,.016),6)
        _stem(data,q,q+_up*.057+_dir(a)*.014,.018,.011,(.981,.557,.025),7)
    _stem(data,V((0,0,-4.76)),V((0,0,.099)),.032,.021,(.096,.171,.027))
    for j in range(5):
        a=tau*j/5
        _blade(data,_up*.018,a,.631,.074,.119,(.114,.187,.036),.028,.132,8)
    first_drop=len(data.f)
    for center,r in dew:
        idx=len(data.v)
        for j in range(6):
            a=-.841+2.399*j/5
            for k in range(9):
                p=center+_dir(tau*k/9)*r*cos(a)+_up*r*(.422+.749*sin(a))
                data.vertex(p,(.932,.981,.94))
                if j:
                    x=idx+(j-1)*9+k
                    y=idx+(j-1)*9+(k+1)%9
                    data.f.append((x,y,y+9,x+9))
    data.uv.extend(data.v[len(data.uv):])
    me=data.finish('听荷 · 莲花' if lotus else '听荷 · 白睡莲','荷粉',True)
    me.materials.append(_mats['露珠'])
    for k in range(first_drop,len(me.polygons)):me.polygons[k].material_index=1
    _meshes[key]=me
    return me

def _seedhead():
    key=('pod',0)
    if key in _meshes:return _meshes[key]
    mesh=_Mesh()
    _stem(mesh,V((-.016,-.052,-.71)),V((0,0,0)),.006,.004,(.193,.131,.028),8)
    _stem(mesh,V((0,0,0)),V((.006,.002,.056)),.019,.056,(.192,.113,.031),14)
    for i in range(17):
        p=V((.006,.002,.0557))+_dir(i*2.39996)*(.011*sqrt(i))
        _stem(mesh,p,p+_up*.0047,.0044,.0037,(.041,.025,.009),5)
    me=mesh.finish('听荷 · 莲蓬','花青',False)
    _meshes[key]=me
    return me

def _waterlilies(path,occupied):
    rng=random.Random(122717)
    u=rng.uniform
    centered=[(-144.17,118.9),(-145.04,124.53),(-144.66,128.4),(-141.4,132.34),(-140.6,139.49),
              (-141.23,147.9),(-145.6,154.3),(-145.17,159.9),(-138.7,161.6),(-133.99,165.3),
              (-134.2,151.92),(-132.66,139.1),(-132.37,130.14),(-132.76,117.2),(-137.6,114.43),
              (-141.13,104.4),(-147.2,101.2),(-150.75,97.8),(-159.1,95.11),(-171.6,97.6)]
    for i,(cx,cy) in enumerate(centered):
        n=rng.randrange(16,35)
        for j in range(n):
            kind=rng.random()
            lotus=kind<.0914
            flower=.165<kind<.212
            pod=.241<kind<.277 and i%3==0
            radius=.099 if pod else (u(.077,.139) if flower else (u(.187,.329) if lotus else u(.096,.19)))
            clear=radius*1.084+.021
            for attempt in range(23):
                x=cx+rng.gauss(0,.891)
                y=cy+rng.gauss(0,.93)
                if not _clear_deck(x,y,clear+.114) or not _inside(path,x,y,2.17+clear):continue
                if any((x-a)**2+(y-b)**2 < (clear+r)**2 for a,b,r in occupied):continue
                if pod:
                    h=u(.29,.55)
                    mesh=_seedhead()
                    scale=(1,1,1)
                elif flower:
                    h=u(.008,.032)
                    mesh=_blossom(rng.choice((0,0,1,2,3)))
                    scale=(radius,radius,radius*u(.83,1.22))
                else:
                    h=u(.097,.364) if lotus else .0002
                    mesh=_pad(rng.choice((0,1,2,3,4,5,6,7)),lotus)
                    scale=(radius,radius,radius)
                _link(_lily,mesh,(x,y,_water+h),u(-pi,pi),scale)
                occupied.append((x,y,clear))
                break

def _camera(title,p,q,lens,exposure,aperture):
    data=bpy.data.cameras.new('听荷 | '+title)
    data.lens=lens
    data.sensor_width=36
    data.clip_start=.061
    data.clip_end=2200
    data.dof.use_dof=True
    data.dof.aperture_fstop=aperture
    data.dof.aperture_blades=9
    p=V(p)
    q=V(q)
    cam=_link(_view,data,p)
    cam.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler()
    data.dof.focus_distance=(q-p).length
    cam['建议曝光']=float(exposure)
    cam['参考帧']=194
    cam['色彩管理']='AgX · Medium High Contrast'
    cam['备注']='可选静帧机位，不参与原宣传片镜头切换'
    cam['取景目标']=[float(x) for x in q]
    return cam

def build():
    """Add the boardwalk. Return the aerial camera and preserve all shot bindings."""
    if _title in bpy.data.collections:
        c=bpy.data.collections[_title]
        return next((o for o in c.all_objects if o.type=='CAMERA' and '栈道全景' in o.name),None)
    _groups.clear();_mats.clear();_geo.clear();_meshes.clear()
    _labels.clear();_fontcache.clear();_seed.seed(7163)
    preexisting_fonts={f.as_pointer() for f in bpy.data.fonts}
    primary=_group('*')
    primary['来源']='西北水塘自主设计。沿原场地岸线及木栈台续接。'
    primary['water_z_m']=_water
    primary['deck_z_m']=_walk
    primary['原栈台西端 X']=-134.612
    _palette()
    _boardwalk()
    _bench(-136.412,120.07,-pi/2,1.754)
    _bench(-136.173,125.821,-pi/2,1.713)
    _bench(-137.082,156.227,-pi/2,2.021)
    _bench(-140.206,158.21,0,1.951)
    _interpretation()
    _bronze()
    path=_lake()
    _revetment(path)
    _autumn_scatter(path)
    _commit()
    _outlines()
    for font in list(_fontcache.values()):
        if font.as_pointer() not in preexisting_fonts and not font.users:
            bpy.data.fonts.remove(font)
    _fontcache.clear()
    rocks=_shore(path)
    _waterlilies(path,rocks)
    cam=_camera('01 栈道全景',(-171.66,154.99,22.7),(-136.616,137.912,.49),26,.62,8.)
    _camera('02 栖鹭铜雕',(-142.023,124.211,1.743),(-140.248,120.736,1.53),32,.62,4.)
    lily=min((o.location.copy() for o in _group(_lily).objects if '白睡莲' in o.name),
             key=lambda v:(v-V((-143.8,125.,-1.37))).length)
    _camera('03 睡莲微距',lily+V((-.415,-.574,.635)),lily+V((0,0,.058)),53,.48,6.3)
    _camera('04 浅水生境',(-138.742,123.298,1.657),(-140.91,126.301,1.28),61,.721,5.6)
    return cam
