"""East campus neighbours. Units are metres, +X east and +Y north.

This is a scenic reconstruction. See survey/Survey.md for reference photographs,
plan registration, measurements, approximations and image source information.
The six procedural facade maps are authored at build time and packed.
"""
import bpy
import math
import random
from pathlib import Path
import numpy as np
from math import sin, cos, pi, tau

_seed=71109
R=random.Random(_seed)
M={}
_groups={}
_count=0
_inventory=[]
def group(label, parent=None):
    if label in _groups:return _groups[label]
    g=bpy.data.collections.get(label)
    if g is None:
        g=bpy.data.collections.new(label)
        (bpy.context.scene.collection if parent is None else parent).children.link(g)
    _groups[label]=g
    return g
def mat(key,col,rough=.68,metal=.03,light=0,weather=0):
    m=bpy.data.materials.new('街区 · '+key)
    m.use_nodes=True
    m.diffuse_color=(*col,1)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if light:
        p.inputs['Emission Color'].default_value=(1,.665,.36,1)
        p.inputs['Emission Strength'].default_value=light
        m.cycles.emission_sampling='NONE'
    if weather:
        node=m.node_tree.nodes.new;link=m.node_tree.links.new
        tc=node('ShaderNodeTexCoord');tc.location=(-1030,110)
        vec=node('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.location=(-800,110)
        vec.inputs[1].default_value=(1.6,1.6,.22)
        tex=node('ShaderNodeTexNoise');tex.location=(-580,110)
        tex.inputs['Scale'].default_value=.82
        tex.inputs['Detail'].default_value=3.0
        tex.inputs['Roughness'].default_value=.69
        ramp=node('ShaderNodeValToRGB');ramp.location=(-340,180)
        a,b=ramp.color_ramp.elements
        a.position=.22;a.color=(*(x*(1-weather) for x in col),1)
        b.position=.72;b.color=(*(x*(1+.26*weather) for x in col),1)
        link(tc.outputs['Object'],vec.inputs[0]);link(vec.outputs[0],tex.inputs['Vector'])
        link(tex.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
    M[key]=m
    return m
def materials():
    mat('石灰岩',(.57,.506,.429),weather=.19)
    mat('浅砂岩',(.465,.390,.301),weather=.16)
    mat('石材压顶',(.639,.594,.525))
    mat('灰花岗岩',(.186,.161,.139),weather=.32)
    mat('墙裙',(.120,.110,.103),weather=.20)
    mat('钛灰',(.16,.168,.177),.39,.55)
    mat('深铜板',(.063,.041,.032),.47,.55)
    mat('铝板',(.59,.60,.59),.36,.4)
    mat('浅陶板',(.51,.488,.428),weather=.17)
    mat('檐底',(.11,.094,.078))
    mat('老抹灰',(.345,.333,.294),weather=.43)
    mat('乳胶漆',(.59,.589,.542),weather=.27)
    mat('屋面沥青',(.084,.085,.086),weather=.55)
    mat('混凝土',(.24,.23,.216),weather=.37)
    mat('陶瓦',(.198,.077,.036),.81)
    mat('瓦片',(.093,.101,.113))
    mat('黛青',(.061,.11,.123),.43,.21)
    mat('铁皮屋面',(.252,.348,.425),.39,.36)
    mat('格栅',(.072,.073,.072),.47,.4)
    mat('风口',(.022,.025,.029))
    mat('槛墙',(.134,.104,.089),.48,.12,weather=.19)
    mat('暖灰装饰条',(.289,.239,.192),.36,.18)
    mat('深暖灰装饰条',(.109,.091,.074),.51,.13)
    mat('阳台铝框',(.321,.318,.307),.24,.54)
    mat('陶土外窗',(.102,.091,.079),.31,.61)
    mat('石材缝',(.257,.237,.212),.67)
    mat('楼道玻璃',(.048,.067,.061),.34,.36)
    mat('银灰百叶',(.325,.308,.298),.39,.51)
    mat('屋面铜板',(.124,.099,.075),.48,.41)
    mat('电梯机房',(.309,.198,.159),.60,.12,weather=.22)
    mat('窄框',(.045,.04,.038),.32,.47)
    mat('暗墙',(.069,.056,.050),.64,.18)
    mat('红色烤漆',(.41,.021,.023),.34,.26)
    mat('声屏障',(.067,.095,.093),.36,.23)
    mat('橡胶',(.027,.026,.024))
    mat('白漆',(.69,.682,.608))
    mat('钢幕',(.152,.155,.151),.46,.25)
    mat('路面',(.09,.091,.089))
    mat('灯光',(.37,.254,.12),.34,.069,1.38)
    for i,co in enumerate([(.032,.041,.050),(.018,.022,.026),(.051,.059,.067),
                             (.026,.035,.043),(.063,.055,.049),(.11,.12,.112),
                             (.143,.128,.11),(.18,.187,.17)]):
        mat('中空玻璃'+str(i),co,.20+i*.021,.31 if i<5 else .13)
    for i,c in enumerate([(.62,.592,.54),(.328,.311,.302),(.444,.446,.413),
                          (.413,.345,.299),(.201,.183,.172),(.25,.312,.34)]):
        make_atlas(i,c)

def make_atlas(i,col):
    # Each tile holds 16 floors and 16 individually shaded facade panels.
    m=mat('窗墙'+str(i),col,.57,.06)
    rng=np.random.default_rng(49001+i)
    side=32;dim=side*16
    a=np.empty((dim,dim,4),np.float32)
    a[...,3]=1
    wall=np.array(col)
    for j in range(16):
        for k in range(16):
            d=a[j*side:(j+1)*side,k*side:(k+1)*side,:3]
            d[:]=wall*rng.uniform(.81,1)
            d[:3]*=.74
            d[29:]*=.82
            d[:,0]*=.79
            w=[4,6,5,4,4,1][i]
            y=[8,7,7,6,6,3][i]
            if k%5==0 and i in (1,2):w=10
            if k%6==0 and i==4:w=8
            d[y-1:28,w-1:33-w]=(.043,.043,.049)
            d[y:27,w:32-w]=np.array([.051,.070,.087])*rng.uniform(.39,1.55)
            d[24:27,w:32-w]*=.75
            if rng.random()<.32:
                d[y+1:24,w+1:rng.integers(w+2,32-w)]=wall*rng.uniform(.20,.51)
            if rng.random()<.09:
                d[y+2:20,17:30-w]=(.27,.196,.096)
            d[y:28,15:17]=wall*.46
            d[22:23,w:32-w]=wall*.33
            d[y-3:y-1,w-1:33-w]=wall*1.05
            d[y-5:y-3,w:32-w]*=.52
            if i!=5 and rng.random()<.33:
                d[1:8,1:10]=(.19,.166,.15);d[3:8,2:10]=wall*1.06;d[4:7,4:9]=wall*.28
            if i==3:
                d[:3]=wall*1.12;d[3:6]=wall*.46
    # Granular plaster, water staining at bay boundaries and slow discolouration.
    a[:,:,:3]*=np.clip(rng.normal(1,.048,(dim,dim,1)),.72,1.27)
    rain=np.repeat(rng.normal(1.,.037,(12,dim,1)),43,axis=0)[:dim]
    a[:,:,:3]*=(rain+np.roll(rain,-6,axis=0))*.5
    a[:,:,:3]*=np.tile(rng.uniform(.83,1.03,(1,dim,1)),(dim,1,1))
    # Use a packed non-color image with values explicitly in linear space.
    im=bpy.data.images.new('街区图集 · '+str(i),width=dim,height=dim,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.clip(a,0,1).ravel())
    im.update();im.pack()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.location=(-460,90);tex.image=im
    p=m.node_tree.nodes.get('Principled BSDF')
    m.node_tree.links.new(tex.outputs['Color'],p.inputs['Base Color'])

class Assembly:
    def __init__(self,label,x,y,theta,group):
        self.label,self.x,self.y,self.a,self.group=label,x,y,theta,group
        self.v=[];self.f=[];self.mi=[];self.uv=[]
        self.slots={};self.pattern=False
    def face(self,ids,k,uv=None):
        self.f.append(ids)
        self.mi.append(self.slots.setdefault(k,len(self.slots)))
        if uv:
            self.uv.extend(uv);self.pattern=True
        else:
            self.uv.extend([(0.,0.)]*len(ids))
    def quad(self,v,k):
        n=len(self.v);self.v.extend(v)
        self.face((n,n+1,n+2,n+3),k)
    def box(self,x,y,z,w,d,h,k,r=0,panes=0):
        n=len(self.v)
        p,q=w*.5,d*.5
        if r:
            cs,sn=cos(r),sin(r)
            xy=[(x+u*cs-v*sn,y+u*sn+v*cs) for u,v in ((-p,-q),(p,-q),(p,q),(-p,q))]
        else:xy=((x-p,y-q),(x+p,y-q),(x+p,y+q),(x-p,y+q))
        self.v.extend((u,v,t) for t in (z-h*.5,z+h*.5) for u,v in xy)
        for t in range(4):
            a=n+t;b=n+(t+1)%4
            uv=None
            if panes:
                u=R.randrange(16)/16;v=R.randrange(16)/16
                dx=max(1,round((w if t%2==0 else d)/3.15))/16;dy=panes/16
                uv=[(u,v),(u+dx,v),(u+dx,v+dy),(u,v+dy)]
            self.face((a,b,b+4,a+4),k,uv)
        self.face((n+3,n+2,n+1,n),'混凝土' if panes else k)
        self.face((n+4,n+5,n+6,n+7),'屋面沥青' if panes else k)
    def zbox(self,x,y,z,w,d,height,k,r=0,panes=0):
        self.box(x,y,z+height*.5,w,d,height,k,r,panes)
    def panel(self,x,y,z,w,h,side,k):
        # North, east, south, west; outward face orientation.
        ax,ay=((1,0),(0,-1),(-1,0),(0,1))[side]
        dx,dy=w*.5*ax,w*.5*ay
        a=(x-dx,y-dy);b=(x+dx,y+dy)
        self.quad([(*b,z),(*a,z),(*a,z+h),(*b,z+h)],k)
    def end(self):
        global _count
        if not self.f:return
        mesh=bpy.data.meshes.new(self.label)
        mesh.from_pydata(self.v,[],self.f)
        for k in self.slots:mesh.materials.append(M[k])
        mesh.polygons.foreach_set('material_index',np.asarray(self.mi,dtype=np.int32))
        if self.pattern:
            u=mesh.uv_layers.new(name='清水窗格')
            u.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32).ravel())
        mesh.update()
        ob=bpy.data.objects.new(self.label,mesh)
        self.group.objects.link(ob);ob.location=(self.x,self.y,0)
        ob.rotation_euler.z=self.a
        _count+=sum(len(f)-2 for f in self.f)
        return ob

def glass(force=False):
    if R.random()<(.072 if force else .021):return '灯光'
    return '中空玻璃'+str(R.choice([0,0,1,1,2,2,3,3,4,5,6,7]))

def trim(a,x,y,z,w,d,h,t,k):
    for s in (-1,1):
        a.zbox(x+s*(w-t)/2,y,z,t,d,h,k)
        a.zbox(x,y+s*(d-t)/2,z,w-2*t,t,h,k)

def air(a,x,y,z,w=1.2):
    a.zbox(x,y,z,w,.76,1.,'铝板')
    a.zbox(x,y,z+1,w*.68,.61,.04,'风口')
    for s in (-1,1):
        a.zbox(x,y+.383*s,z+.22,w*.82,.02,.66,'格栅')
    a.zbox(x,y,z+1.032,.15,.63,.042,'钛灰')

def residence(idx,x,y,fl=33,angle=-.075):
    # Stepped ivory shafts, stone plinth and bronze inset window bays.
    g=_groups['07a  西侧住宅  |  Court']
    a=Assembly('西侧住宅  ·  '+str(idx),x,y,angle,g)
    z=a.zbox;pan=a.panel
    W=34.;D=15.;base=9.8;fh=3.;H=base+(fl-3)*fh
    local=random.Random(5821+idx)
    _inventory.append((x,y,W+1.2,D+3.2,H+5.8))
    z(0,0,-.45,W+.72,D+1.35,base+.45,'灰花岗岩')
    z(0,0,base,W,D,H-base,'槛墙')
    z(0,0,H-.05,W,D,.15,'屋面沥青')
    trim(a,0,0,H,W,D,1.45,.38,'浅砂岩')
    trim(a,0,0,H+1.45,W+.42,D+.42,.28,.7,'石灰岩')
    belt=H-6*fh
    for s in [1,-1]:
        fac=0 if s==1 else 2
        z(0,s*8.33,.07,6.2,1.85,.34,'浅砂岩')
        z(0,s*8.27,.42,4.15,.29,3.42,'中空玻璃0')
        z(0,s*8.89,3.86,6.5,2.9,.42,'灰花岗岩')
        z(0,s*8.89,4.28,6.69,3.06,.13,'石材压顶')
        z(0,s*8.45,3.31,4.40,.27,.20,'深铜板')
        z(0,s*9.17,.04,6.47,2.93,.17,'石材压顶')
        for i in range(-2,3):z(i*.97,s*8.45,.43,.079,.084,2.89,'铝板')
        for side in (-1,1):
            z(side*2.60,s*9.56,.12,.37,.37,3.75,'浅砂岩')
            z(side*2.60,s*9.56,.12,.57,.61,.55,'墙裙')
            z(side*2.60,s*9.56,3.48,.57,.57,.39,'石材压顶')
            z(side*3.59,s*8.22,2.42,.26,.26,.66,'灯光')
        for j in range(3):
            for t in range(14):
                xx=(t-6.5)*2.37
                if j==0 and abs(xx)<2.5:continue
                pan(xx,s*8.192,j*3.2+1,1.33,1.55,fac,glass())
                pan(xx,s*8.195,j*3.2+1,.088,1.56,fac,'陶土外窗')
                z(xx,s*8.24,j*3.2+.92,1.43,.19,.112,'石材缝')
            z(0,s*8.196,j*3.2+.61,W+.71,.083,.12,'墙裙')
            for k in [1,2,3]:
                pan(0,s*8.18,j*3.2+.56+k*.73,W+.66,.026,fac,'墙裙')
        for xx in [-16.57,-13.31,-11.65,-9.43,-7.31,-5.16,-3.04,3.04,5.16,7.31,9.43,11.65,13.31,16.57]:
            wid=.59 if abs(xx)<15 else .84
            if 10<abs(xx)<13:wid=.32
            z(xx,s*7.78,base,wid,.71,H-base,'石灰岩')
            z(xx,s*7.82,H-.12,wid+.11,.77,1.69,'浅陶板')
        z(0,s*7.83,base,3.31,.89,H-base+4.18,'石灰岩')
        centers=(-15,-12.49,-10.52,-8.39,-6.25,-4.1,-2.24,2.24,4.1,6.25,8.39,10.52,12.49,15)
        for j in range(fl-3):
            zz=base+j*fh
            for xx in centers:
                w=2.43 if abs(xx)==15 else (1.04 if abs(xx)<3 else 1.53)
                if abs(xx)==12.49:w=1.21
                pan(xx,s*7.52,zz+1.13,w,1.63,fac,glass())
                pan(xx,s*7.54,zz+2.42,w,.063,fac,'陶土外窗')
                pan(xx+.08*(1 if xx>0 else -1),s*7.548,zz+1.13,.055,1.63,fac,'阳台铝框' if abs(xx)>13 else '陶土外窗')
                if local.random()<.21:
                    pan(xx-w*.27,s*7.535,zz+1.14,w*.4,1.57,fac,'中空玻璃'+str(local.choice([2,4,5,6])))
                if abs(xx)>13 or abs(xx)==4.1:
                    pan(xx,s*7.56,zz+.19,w,.69,fac,'深暖灰装饰条')
                    pan(xx,s*7.564,zz+.19,.081,.69,fac,'阳台铝框')
                if abs(xx)==8.39 and j>=4:
                    pan(xx,s*7.555,zz+.21,w-.09,.61,fac,'深暖灰装饰条')
                    for i in range(3):pan(xx,s*7.56,zz+.26+i*.19,w-.14,.042,fac,'银灰百叶')
            pan(0,s*7.53,zz+2.74,33.91,.23,fac,'暗墙')
            pan(0,s*7.54,zz+.97,33.73,.077,fac,'暖灰装饰条')
            pan(0,s*8.283,zz+.07,3.25,.044,fac,'石材缝')
            for ss in (-1,1):
                pan(15*s*ss,s*7.58,zz+1.11,2.42,.082,fac,'铝板')
                pan(14.99*ss,s*7.57,zz+1.47,2.43,.039,fac,'阳台铝框')
            if j%3==0:
                z(0,s*7.56,zz+.05,33.92,.18,.081,'灰花岗岩')
        for xx in (-16.6,-9.4,-3.,3.,9.4,16.6):
            z(xx,s*7.91,base+.34,.123,.20,H-base-.62,'石材压顶')
        for side in (-1,1):
            z(3.1*side,s*7.93,belt,.69,.86,H-belt+4.1,'石材压顶')
            z(14.88*side,s*7.94,H-7.3,3.57,.84,.72,'石材压顶')
            z(14.88*side,s*7.99,H-.08,3.6,.97,.6,'石材压顶')
            z(14.88*side,s*7.87,H-6.59,2.35,.65,6.49,'中空玻璃2')
            for r in range(3):
                z(14.88*side,s*8.19,H-6.1+2*r,2.55,.12,.16,'铝板')
        for xx in (-7.31,7.31):
            z(xx,s*7.73,belt,.77,.93,H-belt+1.79,'石材压顶')
        for i in range(3):
            z(0,s*(8.06+.08*i),belt-.49+i*.21,34.7+i*.14,.72,.235,'浅砂岩' if i==1 else '石材压顶')
        z(0,s*8.11,base-.3,34.92,.49,.49,'墙裙')
        z(0,s*8.12,base+.17,35.11,.57,.14,'浅砂岩')
        # Projecting lift overrun.
        z(0,s*5.23,H,6.45,5.45,4.22,'电梯机房')
        z(0,s*5.24,H+3.99,7.19,6.11,.46,'石材压顶')
        z(0,s*5.26,H+4.45,6.60,5.75,.23,'墙裙')
        for u in (-1,1):
            z(2.24*u,7.99*s,H,1.07,.17,3.97,'格栅')
        for u in range(3):
            air(a,-9.6+u*1.58,s*5.78,H+.11)
        z(0,s*5.23,H+4.64,6.15,5.41,.14,'屋面铜板')
        z(-.85,s*5.43,H+4.78,1.75,2.21,.81,'铝板')
        z(-.85,s*5.43,H+5.59,1.51,1.84,.13,'风口')
        for uu in [-1,1]:
            z(uu*2.53,s*5.22,H+4.78,.041,.041,2.38,'铝板')
            z(uu*7.61,s*7.23,H+1.41,.065,.064,2.75,'铝板')
            for j in range(2):
                z(uu*11.43,s*(7.68+j*.18),H+1.49,7.73,.094,.092,'铝板')
    for s in (-1,1):
        side=1 if s==1 else 3
        for q in (-1,1):
            z(17.13*s,4.74*q,base,.68,5.07,H-base+1.31,'石灰岩')
            z(17.18*s,1.62*q,base,.61,.43,H-base+1.15,'石灰岩')
        z(17.22*s,0,belt-.27,1.04,16.73,.49,'石材压顶')
        z(17.27*s,0,base-.28,.92,16.86,.5,'浅砂岩')
        for j in range(fl):
            zz=1.12+j*3.0 if j<3 else base+(j-3)*3.0+1.16
            for v in ([-4,0,4] if j<3 else [0]):
                pan((17.39 if j<3 else 17.033)*s,v,zz,2.33,1.76,side,glass())
                pan((17.41 if j<3 else 17.045)*s,v,zz,.108,1.76,side,'陶土外窗')
            if j>=3:
                for q in (-1,1):
                    pan(17.484*s,4.74*q,zz-1.11,4.96,.051,side,'石材缝')
                    pan(17.48*s,4.74*q,zz-.96,.036,2.87,side,'石材缝')
                    pan(17.48*s,5.96*q,zz-.96,.044,2.87,side,'石材缝')
        for v in (-7.07,-2.63,2.63,7.07):
            z(17.55*s,v,base,.22,.37,H-base+1.44,'浅砂岩')
    for ix in range(7):z(8.1,ix*1.6-5.1,H+.1,4.36,.21,.42,'钛灰')
    z(8.1,0,H+.1,.45,13.75,.31,'钛灰')
    o=a.end()
    o['估计层数']=fl
    o['参照']='竣工航拍及卫星图，顶部设备与未见立面为推演'

def namesign(a,name,y,z,height):
    # Convert text to local mesh so the delivered file needs no external font.
    src=Path('C:/Windows/Fonts/msyhbd.ttc')
    if not src.exists():return
    cv=bpy.data.curves.new(name,'FONT');cv.body=name
    cv.size=height;cv.align_x='CENTER';cv.align_y='CENTER'
    cv.space_character=1.45
    cv.resolution_u=2;cv.extrude=.057
    try:
        cv.font=bpy.data.fonts.load(str(src),check_existing=True)
        tx=bpy.data.objects.new(name,cv)
        a.group.objects.link(tx)
        tx.location=(a.x-y*sin(a.a),a.y+y*cos(a.a),z)
        tx.rotation_euler=(pi/2,0,a.a+pi)
        tx.data.materials.append(M['红色烤漆'])
        dg=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(tx.evaluated_get(dg))
        new=bpy.data.objects.new('楼顶 · '+name,me)
        a.group.objects.link(new)
        new.location=tx.location;new.rotation_euler=tx.rotation_euler
        bpy.data.objects.remove(tx,do_unlink=True)
        bpy.data.curves.remove(cv)
    except Exception as ex:print('楼顶字',ex)

def twin(label,x,y):
    g=_groups['07b  街南双楼  |  Qiming']
    a=Assembly(label,x,y,-.076,g)
    z=a.zbox;pan=a.panel
    W,D=28.9,27.6
    fh=3.86;H=5.1+11*fh
    _inventory.append((x,y,W+1.3,D+1.56,H+5.17))
    z(0,0,-.24,W+5.,D+5.,.49,'混凝土')
    z(0,0,.17,W,D,H-.17,'暗墙')
    z(0,0,H-.04,W,D,.16,'屋面沥青')
    trim(a,0,0,H,W,D,1.16,.33,'老抹灰')
    for s in (-1,1):
        d=D/2
        for j in range(12):
            h=(5.1 if j==0 else fh)
            zz=.21 if j==0 else 5.1+(j-1)*fh
            for ix in range(14):
                xx=(ix-6.5)*1.71
                pan(xx,s*(d+.02),zz+.23,1.68,h-.68,0 if s==1 else 2,glass(False))
                pan(xx,s*(d+.041),zz+h-.9,1.68,.11,0 if s==1 else 2,'钛灰')
                pan(xx+.41,s*(d+.045),zz+.25,.068,h-.70,0 if s==1 else 2,'钛灰')
                pan(xx,s*(d+.058),zz+.61,1.68,.117,0 if s==1 else 2,'阳台铝框')
                pan(xx,s*(d+.071),zz+.25,1.68,.35,0 if s==1 else 2,'楼道玻璃')
                pan(xx-.41,s*(d+.068),zz+.25,.032,h-.70,0 if s==1 else 2,'阳台铝框')
            z(0,s*(d+.14),zz+h-.36,W-.7,.23,.34,'老抹灰')
            z(0,s*(d+.32),zz+h-.24,W-.88,.31,.095,'铝板')
            for i in range(8):
                vy=(i-3.5)*2.60
                if j!=0:
                    pan(s*14.473,vy,zz+.91,1.5,2.44,1 if s==1 else 3,glass())
        for j in range(-7,8):
            strong=(j%2==1)
            z(j*1.71,s*(d+.42),.2 if strong else 5.1,.26 if strong else .153,1.07 if strong else .72,H+(4.12 if strong else -8.4),'乳胶漆')
        for j in range(-4,5):
            z(s*(W*.5+.1),j*2.60,.12,.54,.74,H-.12,'浅陶板')
            z(s*(W*.5+.37),j*2.60,.12,.11,.47,H-.12,'乳胶漆')
        for q in [1,-1]:
            z(13.28*q,s*(d-.98),.17,2.5,3.14,H-.1,'乳胶漆')
            z(14.47*q,s*11.66,.2,.26,2.37,H-.18,'乳胶漆')
        for j in range(6):z(0,s*(d+.9),H+1.08+j*.541,24.40,.25,.29,'铝板')
        z(0,s*(d+.92),H+4.12,24.77,.38,.31,'乳胶漆')
        z(0,s*(d+.81),H-.04,24.81,.35,.26,'乳胶漆')
        z(14.40*s,0,H,.34,D-1.86,4.35,'乳胶漆')
        for k in range(8):z(14.59*s,(k-3.5)*2.63,H+.45,.085,1.42,1.24,'格栅')
        z(0,s*15.18,4.15,10.18,4.53,.27,'钛灰')
        z(0,s*14.12,.16,8.47,.8,4.03,'中空玻璃2')
        for i in range(-4,5):z(i*1.0,s*14.61,.15,.126,.24,3.99,'铝板')
        for i in range(4):
            air(a,-8.0+2.24*i,7.55*s,H+.08,1.97)
            z(-8.0+2.24*i,s*6.27,H+.08,.179,2.27,.33,'钛灰')
        z(-4.64,s*5.26,H+.09,7.05,.287,.38,'钛灰')
    z(0,0,H+.1,11.55,8.39,3.13,'乳胶漆')
    z(0,0,H+3.23,12.22,8.72,.32,'混凝土')
    for i in range(4):z(-4.8+i*2.76,4.24,H+1.06,1.02,.17,1.53,'格栅')
    for i in range(3):
        z(8.5,4.3*i-3,H+.09,3.,3.,1.71,'钛灰')
        trim(a,8.5,4.3*i-3,H+1.75,3.,3.,.28,.224,'铝板')
        z(8.5,4.3*i-3,H+1.79,2.58,2.58,.13,'风口')
    a.end()
    namesign(a,label.split(' · ')[0],15.24,H+2.62,2.78)

def twin_base():
    a=Assembly('双楼之间 · 连廊与裙楼',51.5,-148,-.076,_groups['07b  街南双楼  |  Qiming'])
    z=a.zbox
    z(0,-3.95,-.14,31.25,31.4,9.31,'窗墙0',panes=2)
    z(0,-3.95,9.15,31.45,31.60,.39,'混凝土')
    trim(a,0,-3.95,9.47,31.35,31.66,.85,.41,'浅陶板')
    for i in range(14):z((i-6.5)*2.22,11.95,.04,.38,1.64,9.36,'石灰岩')
    z(0,12.41,4.49,31.86,2.02,.39,'乳胶漆')
    z(0,13.42,4.02,10.87,5.34,.35,'钛灰')
    z(0,12.24,.28,9.55,.96,3.69,'中空玻璃1')
    a.end()

def ring_building():
    # Two-level circular waterside annex by the eastern head of the bridge.
    a=Assembly('沿河 · 圆厅',188,-143,0,_groups['07c  邻近楼群  |  Campus'])
    r=9.25;sides=28
    _inventory.append((188,-143,20,20,15.75))
    def ring(h,H,r,k,cap=False):
        n=len(a.v)
        a.v.extend([(r*cos(tau*j/sides),r*sin(tau*j/sides),v) for v in (h,H) for j in range(sides)])
        for j in range(sides):
            p=n+j;q=n+(j+1)%sides
            a.face((p,q,q+sides,p+sides),k)
        if cap:a.face(tuple(n+i+sides for i in range(sides)),k)
    ring(-.76,9.88,r,'中空玻璃3',True)
    for j in range(3):ring(3.23*j,3.23*j+1.06,r+.27,'乳胶漆')
    for j in range(sides):
        angle=tau*j/sides
        a.zbox(9.25*cos(angle),9.25*sin(angle),.01,.55,.34,10.02,'乳胶漆',r=angle)
    ring(9.90,10.45,r+.36,'乳胶漆',True)
    ring(10.46,12.7,r*.76,'中空玻璃1',True)
    ring(12.63,13.14,r*.83,'乳胶漆',True)
    n=len(a.v);a.v.append((0,0,15.75))
    for j in range(sides):
        theta=tau*j/sides
        a.v.append((r*.82*cos(theta),r*.82*sin(theta),13.07))
    for j in range(sides):a.face((n,n+1+j,n+1+(j+1)%sides),'浅陶板' if j%2 else '铝板')
    a.end()

def campus(label,x,y,w,d,n,theta=-.071,style=0,kind=None,detail=1):
    g=_groups['07c  邻近楼群  |  Campus']
    a=Assembly(label,x,y,theta,g)
    z=a.zbox
    H=(3.25 if style in (1,2,3,4) else 3.8)*n+.56
    local=random.Random(int(10109*x+797*y+211*H))
    _inventory.append((x,y,w,d,H+2.47))
    z(0,0,-.16,w,d,H+.16,'窗墙'+str(style),panes=n)
    z(0,0,-.22,w+.38,d+.31,.81,'灰花岗岩')
    k='浅陶板' if style in (0,5) else '老抹灰'
    z(0,0,H-.21,w+.81,d+.64,.28,k)
    if kind in ('瓦片','陶瓦','铁皮屋面','黛青'):
        h=H+.05
        u=w*.5+.53;v=d*.5+.43;ridge=max(.09,u-v*.62)
        t=min(3.07,max(1.4,d*.187))
        z(0,0,h,w+.96,d+.86,.17,'檐底')
        for side in [1,-1]:
            a.quad([(-u*side,-v*side,h+.16),(u*side,-v*side,h+.16),(ridge*side,0,h+t),(-ridge*side,0,h+t)],kind)
            a.quad([(u*side,-v*side,h+.16),(u*side,v*side,h+.16),(ridge*side,0,h+t)],kind)
            z(0,side*(v-.16),h+.12,w+.91,.21,.12,'钛灰')
            if detail:
                for m in (-1,1):
                    z(m*(w*.5-.67),side*(d*.5+.13),.22,.14,.19,H+.15,'钛灰')
                    z(m*(w*.5-.67),side*(d*.5+.22),h+.012,.18,.57,.21,'钛灰')
                count=round(ridge/.84)
                for j in range(-count,count+1):
                    u0=j*.84
                    a.quad([(u0+.035*side,side*v,h+.167),(u0-.035*side,side*v,h+.167),
                            (u0-.035*side,0,h+t+.007),(u0+.035*side,0,h+t+.007)],'钛灰')
        z(0,0,h+t-.085,ridge*2+.43,.33,.21,kind)
    else:
        z(0,0,H+.04,w,d,.146,'屋面沥青')
        trim(a,0,0,H+.12,w+.29,d+.23,.68,.28,k)
        z(w*.26,0,H+.16,min(7.49,w*.26),min(4.82,d*.45),2.74,k)
        z(w*.26,0,H+2.9,min(7.49,w*.26)+.5,min(4.82,d*.45)+.5,.23,'混凝土')
        if detail:
            for v in range(max(1,int(w/12))):
                air(a,-w*.37+v*2.4,d*.24,H+.17,1.62)
            z(-w*.245,d*.13,H+.17,w*.35,.29,.24,'钛灰')
        else:
            z(-w*.28,-.19*d,H+.16,min(8,w*.24),d*.37,.82,'灰花岗岩')
        if w>26:
            for i in range(local.randrange(2,5)):
                xslot=-w*.37+i*2.41
                z(xslot,-d*.31,H+.16,1.98,1.44,.84,'铝板')
                z(xslot,-d*.31,H+.98,1.66,1.29,.12,'格栅')
                z(xslot,-d*.35,H+1.08,.13,1.33,.04,'钛灰')
            z(-w*.054,-d*.2,H+.17,w*.74,.29,.184,'铝板')
            z(.21*w,-d*.1,H+.17,.35,.34*d,.179,'钛灰')
            z(.23*w,-.2*d,H+.388,1.4,.093,1.62,'格栅')
            z(.31*w,-.2*d,H+.388,1.4,.103,1.62,'格栅')
            if n>=5:
                z(w*.26,0,H+3.11,.09,.12,3.08,'铝板')
                z(w*.26,0,H+5.93,1.68,.05,.09,'铝板')
                z(w*.26,0,H+5.32,1.39,.05,.09,'铝板')
    for side in (-1,1):
        for j in range(1,n):
            if style in (0,5) or j%3==0:
                z(0,side*(d*.5+.16),H*j/n-.36,w+.27,.49,.31,k)
        if detail:
            z(0,side*(d*.5+.27),.21,4.,.59,3.09,'中空玻璃1')
            z(0,side*(d*.5+.96),3.12,5.2,2.4,.31,'浅陶板')
            z(0,side*(d*.5+.82),.02,5.04,1.79,.23,'混凝土')
        if style in (0,5):
            for j in range(1+int(w/6.3)):
                z(w*(j/int(w/6.3)-.5),side*(d*.5+.17),.14,.55,.54,H-.14,'浅陶板')
        elif style in (1,2,3,4) and detail:
            for j in range(int(w/13.)):
                xx=(j-(int(w/13.)-1)*.5)*13.0
                z(xx,side*(d*.5+.21),.13,1.62,.66,H-.13,k)
                z(xx-.73,side*(d*.5+.61),.13,.113,.113,H+.13,'格栅')
                for f in range(1,n):
                    z(xx,side*(d*.5+.55),.56+f*(H/n),.897,.079,1.67,glass())
                    if R.random()<.63:
                        z(xx+1.54,side*(d*.5+.27),f*(H/n)+.19,1.02,.66,.74,'铝板')
                        z(xx+1.54,side*(d*.5+.62),f*(H/n)+.31,.67,.073,.48,'格栅')
            if n>=5:
                for m in (-1,1):
                    # Small projecting service balconies, railings and canopies.
                    xx=m*(w*.5-4.01)
                    for f in range(1,n):
                        h=f*H/n
                        z(xx,side*(d*.5+.57),h-.05,5.01,1.47,.22,'老抹灰')
                        z(xx,side*(d*.5+1.23),h+.11,4.98,.104,.84,'灰花岗岩')
                        z(xx,side*(d*.5+1.25),h+.98,4.98,.14,.088,'铝板')
                        for j in (-1,1):
                            z(xx+j*2.38,side*(d*.5+.65),h+.11,.15,1.24,.91,'老抹灰')
                            z(xx+j*2.38,side*(d*.5+1.12),h+.11,.16,.16,2.98,'老抹灰')
                        if local.random()<.39:
                            z(xx+.64,side*(d*.5+.72),h+.18,1.27,.81,1.04,'铁皮屋面')
                    z(xx,side*(d*.5+.73),H-.19,5.16,1.88,.19,'瓦片')
    a.end()

def precinct():
    # Key footprints digitized on a local metric reference.  The additional
    # low wings follow the bank and road alignment, not a radial city pattern.
    for index,(x,y) in enumerate([(-129,-5),(-161,34),(-170,-44),(-220,-40),(-283,-1)]):
        residence(index+1,x,y,33,-.077)
    twin('创新研究院 · 恩明楼',22,-143)
    twin('启明学院 · 亮胜楼',81,-147)
    twin_base()
    ring_building()
    campus('启明以东 · 门诊楼',129,-165,43,19,5,-.075,0)
    campus('临街配楼',132,-141,42,13,4,-.07,2,'瓦片')
    for i in range(2):
        campus('路南 · 周转用房',-85+i*34,-150-i*2.15,27,9,2,-.07,0,'铁皮屋面')
    campus('路南 · 周转用房',-6,-151,17,9,2,-.07,0,'铁皮屋面')
    for i in range(2):
        campus('路南 · 工房',-95,-133-i*37,27,9,1,-.067,2,'瓦片')
    for i in range(3):
        campus('路南 · 教学辅助',-56,-166-i*12.7,31,9,2,-.074,0,'铁皮屋面')
    campus('河东低楼 · 1',165,53,32,11,2,-.073,0,'瓦片')
    campus('河东低楼 · 2',167,71,29,13,3,-.073,0,'瓦片')
    campus('河东低楼 · 3',146,89,14,9,2,-.076,2,'铁皮屋面')
    campus('河东低楼 · 4',172,29,23,12,2,-.073,0,'瓦片')
    campus('沿岸辅助楼',161,147,45,18,4,1.496,2)
    campus('沿岸低层',119,171,37,17,3,-.071,1,'瓦片')
    campus('沿岸低层',122,193,38,15,4,-.071,2)
    campus('沿岸低层',135,134,23,15,2,-.071,1,'铁皮屋面')
    for i in range(3):
        campus('河东内院 · 长廊',228,-14-i*18,62,14,5,-.086,[0,2,1][i])
    for i in range(3):
        campus('东区教学 · 乙',223,131+i*44,40,14,5,-.079,[2,1,0][i])
        campus('东区教学 · 甲',269,139+i*44,42,17,5,-.078,[0,2,2][i])
    campus('东区教学 · 北楼',265,272,76,17,5,-.076,3)
    campus('东区教学 · 南楼',306,69,99,20,6,-.076,1)
    campus('东区教学 · 侧翼',382,144,59,28,6,1.472,4)
    campus('东区 · 垂直交通厅',373,210,100,27,6,-.076,5)
    campus('东区 · 曲尺楼南段',335,-142,62,20,5,.033,1)
    campus('东区 · 曲尺楼北段',399,-61,100,24,5,pi*.25,2)
    for i in range(4):
        campus('研究所 · 主楼',393+i*8.,-197-i*38,74,20,6,.35-i*.139,0)
    for i in range(6):
        for j in range(2):
            campus('南侧老区 · 六层住宅',36+j*79-i*2.8,-209-i*27-j*5-(10 if i else 0),
                   R.uniform(51,62),14,6,-.072,R.choice((1,2,3,4)),None,detail=i<4)
            campus('老住宅 · 南',-96-j*69-i*3.,-236-i*25+j*6,
                   R.uniform(48,56),13,6,-.071,R.choice((1,2,3)),R.choice([None,'陶瓦','瓦片']),detail=i<4)
            if j==1:
                campus('南侧老区 · 河畔',202-i*1.3,-208-i*29-(17 if i else 0),38,13,6,-.065,2,None,detail=0)
    for i in range(3):
        for j in range(2):
            campus('西侧家属区 · 塔楼',-246-65*i,-123-56*j+4.2*i,38,19,18,-.06+.19*j,3,detail=0)
    for i in range(3):
        campus('家属区 · 沿街多层',-222-54*i,-94+4.3*i,49,13,7,-.083,2,detail=0)
    for i in range(4):
        campus('西校舍 · '+str(i+1),-356-i*8,412-i*45,121 if i in (0,3) else 74,18,
               6,-.148,0,detail=0)
    for i in range(5):
        campus('西侧研究楼 '+str(i+1),-369,171-i*42,67,29,6,.009,5,detail=0)
    for i in range(2):
        for j in range(4):
            campus('北侧 · 宿舍',286+i*94-j*9,446+j*38-i*12,71,17,7,-.1,1+i,detail=0)
    for i in range(3):
        campus('喻家山南麓 · 宿舍',183+i*5,488+i*40,55,16,6,-.1,4,detail=0)

def far_mesh():
    # Wuhan's southern skyline; preserve the low wooded northern horizon.
    g=_groups['07d  城市背景  |  Wuhan']
    local=random.Random(1148502)
    placed=[]
    def admit(x,y,w,d,s):
        hx=abs(cos(s))*w*.5+abs(sin(s))*d*.5
        hy=abs(sin(s))*w*.5+abs(cos(s))*d*.5
        if any(abs(x-u)<hx+a+2.6 and abs(y-v)<hy+b+2.6 for u,v,a,b in placed):return False
        placed.append((x,y,hx,hy))
        return True
    for region in range(4):
        a=Assembly(['光谷 · 街区','南向 · 中远景','西向 · 高层群','东向 · 远景'][region],0,0,0,g)
        z=a.zbox
        for i in range(-12,13):
            for j in range(5):
                if region==0:
                    x=i*61+R.uniform(-6,6);y=-448-j*43-i*4.1
                    if (abs(x)<550 and y>-410) or abs(x+563)<36:continue
                    n=R.choice((6,7,8,8,12,18))
                    w=R.uniform(31,51);d=R.uniform(13,21);s=-.075
                elif region==1:
                    x=109*i+R.uniform(-16,16);y=-775-j*109-6.7*i+R.uniform(-14,14)
                    if R.random()<.22:continue
                    n=R.choice((12,22,25,32,34,36,38,42));s=-.072+R.uniform(-.12,.08)
                    if x<0 and x>-620 and j==2:n=R.choice((35,43,46))
                    w=R.uniform(30,68);d=R.uniform(19,38)
                    if R.random()<.055:n=R.randrange(45,57)
                elif region==2:
                    x=-684-j*91+min(i,0)*4+R.uniform(-7,7);y=63*i
                    if i>=7:continue
                    n=R.choice((6,7,8,12,17)) if j<2 else R.choice((18,26,31,34))
                    w=R.uniform(27,49);d=R.uniform(16,28);s=-.09+R.uniform(-.1,.12)
                else:
                    x=565+j*112+R.uniform(-19,19);y=64*i+R.uniform(-7,7)
                    if i>6 or (i<0 and i<-6 and abs(x)<750):continue
                    n=R.choice((7,10,13,19,21,29)) if i<0 else R.choice((5,6,8))
                    w=R.uniform(34,64);d=R.uniform(18,28);s=-.08+R.uniform(-.10,.1)
                h=n*3.16
                tint=R.randint(0,5) if n>=17 else R.randint(0,4)
                skin='窗墙'+str(tint)
                if not admit(x,y,w,d,s):continue
                z(x,y,-1.1,w,d,h+1.1,skin,r=s,panes=n)
                roof=R.choice(['老抹灰','混凝土','钛灰','浅陶板'])
                z(x,y,h-.21,w+1.4,d+1.4,.62,roof,r=s)
                z(x+.13*w,y,h+.37,.41*w,.74*d,2.3+.24*math.sqrt(h),roof,r=s)
                if n>=14:
                    z(x-.23*w,y,h+.36,.15*w,.56*d,2.61,'灰花岗岩',r=s)
                    for sign in [-1,1]:
                        for q in [-1,1]:
                            u=sign*.41*w;v=q*d*.5
                            z(x+u*cos(s)-v*sin(s),y+u*sin(s)+v*cos(s),
                              -.41,1.9,.81,h+1.43,roof,s)
                    z(x,y,h-7.68,w+1.05,d+1.05,.57,roof,s)
                    if n>=32 and R.random()<.35:z(x,y,h+2.,.41,.41,10.,'钛灰')
                    if tint!=5:
                        for sign in (-1,1):
                            u=0;v=d*.5*sign
                            cx=x-v*sin(s);cy=y+v*cos(s)
                            if local.random()<.65:
                                z(cx,cy,0,2.86,2.43,h+2.41,'混凝土',s)
                                z(cx,cy,h+2.35,3.51,2.74,.31,'老抹灰',s)
                            for j in range(2,n,3):
                                z(cx,cy,j*3.16,w+.64,.68,.33,'老抹灰',s)
                        if local.random()<.42:
                            z(x,y,h+.44,w*.65,d*.78,6.15,'窗墙4',s,panes=2)
                            z(x,y,h+6.55,w*.69,d*.84,.45,'灰花岗岩',s)
                    else:
                        for q in range(4,n,5):
                            z(x,y,q*3.16,w+.71,d+.71,.51,'钛灰',s)
                        z(x,y,h+.35,w*.545,d*.89,8.34,'窗墙5',s,panes=2)
                        z(x,y,h+8.65,w*.55,d*.94,.48,'铝板',s)
                if local.random()<.64:
                    for u in range(4):
                        xx=x+(.35*w-u*1.17)*cos(s)-.21*d*sin(s)
                        yy=y+(.35*w-u*1.17)*sin(s)+.21*d*cos(s)
                        z(xx,yy,h+.38,1.01,1.62,1.54,'铝板',s)
        a.end()
    a=Assembly('老城区 · 低密房屋',0,0,0,g)
    for i in range(5):
        for j in range(17):
            x=-610+24*i+R.uniform(-1.8,1.8)+.18*(j*25)
            y=-306+38*j
            if x>min(-458+.175*y,-566+.202*y):continue
            w=R.uniform(13,19);d=R.uniform(17,25);n=R.randint(2,6);h=n*3.32
            if not admit(x,y,w,d,-.16):continue
            a.zbox(x,y,-.35,w,d,h+.35,'窗墙'+str(R.randint(0,3)),-.16,n)
            a.zbox(x,y,h,w+.65,d+.85,.53,R.choice(['铁皮屋面','老抹灰','瓦片','陶瓦']),-.16)
    a.end()

def viaduct():
    a=Assembly('光谷 · 高架与隔音屏',0,0,0,_groups['07d  城市背景  |  Wuhan'])
    z=a.zbox
    # Approximate centreline, sampled from the background corridor.
    pts=[(-587,-660),(-570,-379),(-551,-103),(-529,12),(-458,216),(-382,444),(-268,766)]
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        L=math.hypot(x2-x1,y2-y1)
        theta=math.atan2(y2-y1,x2-x1);cs=cos(theta);sn=sin(theta)
        def lane(u,v,H,w,d,h,k):
            z(x1+u*cs-v*sn,y1+u*sn+v*cs,H,w,d,h,k,theta)
        lane(L*.5,0,10.7,L+.32,21.68,1.6,'混凝土')
        lane(L*.5,0,12.28,L+.32,21.32,.24,'路面')
        lane(L*.5,0,12.49,L+.32,.55,.69,'混凝土')
        for s in [-1,1]:
            lane(L*.5,s*10.46,12.42,L+.32,.8,.74,'浅陶板')
            lane(L*.5,s*10.44,13.15,L+.32,.18,4.37,'声屏障')
            lane(L*.5,s*6.11,17.51,L+.32,8.36,.23,'声屏障')
            lane(L*.5,s*10.47,17.48,L+.36,.48,.53,'铝板')
            for i in range(int(L/5.29)+1):
                lane(i*5.29,s*10.49,12.81,.28,.41,5.06,'铝板')
        for i in range(int(L/5.29)+1):lane(i*5.29,0,17.72,.28,21.71,.28,'铝板')
        count=round(L/32.)
        for i in range(count):
            u=L/count*(i+.5)
            lane(u,0,9.07,2.91,18.62,1.63,'混凝土')
            for side in (-1,1):
                lane(u,5.6*side,-.8,2.64,2.64,10.1,'混凝土')
    a.end()

def build():
    """Construct all district meshes; returns (x,y,width,depth,height) estimates."""
    global _count
    _count=0;_inventory.clear();_groups.clear();M.clear();R.seed(_seed)
    root=group('07  街区  DISTRICT')
    for name in ['07a  西侧住宅  |  Court','07b  街南双楼  |  Qiming',
                 '07c  邻近楼群  |  Campus','07d  城市背景  |  Wuhan']:
        group(name,root)
    materials()
    precinct()
    far_mesh()
    viaduct()
    print('HUST district |',len(_inventory),'nearby footprints |',_count,'triangles + signs',flush=True)
    return list(_inventory)
