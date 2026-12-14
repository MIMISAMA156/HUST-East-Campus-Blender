"""East wing · level four · teaching and learning commons, Blender 4.5.

Call build() once after loading the campus. Original construction plates are
untouched. The independent cluster is set on the 14.25 m plate, below the
18.15 m soffit and clear of the outer belt of façade offices. The interior
fit-out, course graphics and numbers are design interpretations, not surveyed
room assignments. Existing animation, render settings and camera are unchanged.
"""
from pathlib import Path
from math import pi,tau,atan2,cos,sin,sqrt,radians
from mathutils import Vector as V,Matrix as M
from array import array
import random,math,bpy

W=Path(__file__).resolve().parent/'studio'
DB=bpy.data
T=M.Translation((4.2825,59.384,14.28))@M.Rotation(atan2(89,239),4,'Z')@M.Translation((24,-21.55,0))
R=random.Random(79109)
C={};U={};P={};VIEW=[]
SIZES=[(0,13),(13,25.8),(25.8,36.20)]
def matrix(x,y,z=0,yaw=0):return T@M.Translation((x,y,z))@M.Rotation(yaw,4,'Z')
def where(x,y,z):return T@V((x,y,z))
def link(obj,key):C[key].objects.link(obj);return obj
def colour(x):
    return tuple(((int(x[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def mat(k,h,rough=.47,metal=.0,coat=.0,light=.0,grain=None,graph=None,glass=False):
    m=P[k]=DB.materials.new('E04 · '+k);m.use_nodes=True;m.diffuse_color=colour(h)
    nt=m.node_tree;ln=nt.links.new;nodes=nt.nodes;bs=nodes.get('Principled BSDF')
    inp=bs.inputs
    inp['Base Color'].default_value=colour(h);inp['Metallic'].default_value=metal
    inp['Coat Weight'].default_value=coat;inp['Coat Roughness'].default_value=.215
    inp['Roughness'].default_value=rough
    def node(t,x,y):
        n=nodes.new('ShaderNode'+t);n.location=(x,y);return n
    if grain:
        freq,mode,factor,depth=grain
        cc=node('TexCoord',-1180,140)
        sc=node('VectorMath',-997,140);sc.operation='MULTIPLY'
        sc.inputs[1].default_value={'oak':(.061,1,1.36),'upright':(1.,1.,.042),'wall':(1,1,1),'slub':(1.,1.,.37),'carpet':(.71,1.,1.),'groove':(1.,1.,.009)}[mode]
        ln(cc.outputs['Object'],sc.inputs[0])
        n=node('TexNoise',-753,155);n.inputs['Scale'].default_value=freq
        n.inputs['Roughness'].default_value=.619;n.inputs['Detail'].default_value=3.1
        n.inputs['Distortion'].default_value=.69 if mode in ('oak','upright') else .155
        ln(sc.outputs[0],n.inputs[0])
        ramp=node('ValToRGB',-488,273)
        a,b=ramp.color_ramp.elements;a.position=.235;b.position=.728
        a.color=tuple(q*(1-factor) for q in colour(h)[:3])+(1,)
        b.color=tuple(min(1,q*(1+factor)) for q in colour(h)[:3])+(1,)
        ln(n.outputs[0],ramp.inputs[0]);ln(ramp.outputs[0],inp['Base Color'])
        if depth:
            bump=node('Bump',-289,-185);bump.inputs['Strength'].default_value=.31;bump.inputs['Distance'].default_value=depth
            ln(n.outputs[0],bump.inputs['Height']);ln(bump.outputs[0],inp['Normal'])
    if graph:
        texture=node('TexImage',-512,88)
        texture.image=DB.images.load(str(W/(graph+'.png')),check_existing=True)
        texture.image.name='E04 · '+graph
        if not texture.image.packed_file:texture.image.pack()
        ln(texture.outputs[0],inp['Base Color'])
    if light:
        m.cycles.emission_sampling='NONE'
        if graph:ln(texture.outputs[0],inp['Emission Color'])
        elif grain:ln(ramp.outputs[0],inp['Emission Color'])
        else:inp['Emission Color'].default_value=colour(h)
        inp['Emission Strength'].default_value=light
    if glass:
        t=node('BsdfTransparent',11,-480);t.inputs[0].default_value=(.945,.981,.982,1)
        mix=node('MixShader',365,-64);mix.inputs[0].default_value=.915
        ln(bs.outputs[0],mix.inputs[1]);ln(t.outputs[0],mix.inputs[2]);ln(mix.outputs[0],nodes.get('Material Output').inputs['Surface'])
        nodes.get('Material Output').location=(593,94)
    return m
def palette():
    mat('铁黑','24292A',.34,.42,.1);mat('凹槽','12191A',.66);mat('石墨','454D4E',.38,.56,.15)
    mat('铝','B5B8B4',.29,.81,.12);mat('青铜','BC9053',.26,.76,.18)
    mat('瓷','DDD6C6',.265,0,.52);mat('茶','47271A',.163,0,.81)
    mat('白墙','E9E5DB',.78,grain=(52,'wall',.107,.0014));mat('暖白','E3DED2',.48)
    mat('吸声','D5D3CB',.86,grain=(161,'wall',.26,.0012))
    mat('松石','20413E',.61,grain=(32,'wall',.136,.0014))
    mat('赤陶','934B35',.62,grain=(12,'wall',.19,.0014))
    mat('卡其','A99B82',.65,grain=(13,'slub',.216,.0011))
    mat('橡木','C29A6B',.431,.0,.17,grain=(46,'oak',.35,.00126))
    mat('竹','B68559',.43,.0,.16,grain=(29,'upright',.369,.00117))
    mat('浅榉','D7B68A',.479,.0,.15,grain=(51,'oak',.354,.00125))
    mat('烟木','835337',.45,.0,.32,grain=(46,'oak',.38,.0011))
    mat('胡桃','6B4635',.43,.0,.24,grain=(48,'upright',.43,.0015))
    mat('暗绿','28483C',.64,grain=(33,'slub',.145,.00065))
    mat('绒灰','516265',.81,grain=(112,'slub',.34,.0014))
    mat('绒棕','B47C52',.76,grain=(102,'slub',.32,.0014))
    mat('绒蓝','394B59',.84,grain=(105,'slub',.38,.0014))
    mat('地毯','5B6667',.865,grain=(66,'carpet',.226,.002))
    mat('地毯 Ⅱ','5F6868',.842,grain=(74,'carpet',.234,.0021))
    mat('石地','AAABA3',.41,.0,.18,grain=(96,'wall',.35,.0012))
    mat('软木','B08661',.785,grain=(60,'wall',.411,.0016))
    mat('灯带','FFF0D2',.211,light=5.1);mat('灯芯','FFDFA2',.23,light=4.92)
    mat('绿罩','184936',.24,.082,.72,light=.145)
    mat('漫射玻璃','CEDFE6',.29,.061,.19,light=1.12,grain=(.36,'slub',.48,.00014))
    mat('压纹玻璃','D4DDD7',.24,.07,.32,light=.91,grain=(46,'groove',.26,.00062))
    mat('净玻','A3B0AC',.104,.78,.21,glass=True)
    mat('屏幕','1C2125',.233,.21,.41);mat('纸页','EAE2CA',.73)
    mat('笔','394B6F',.35,.04,.36);mat('金黄','EFAD4E',.54);mat('警红','B24D34',.48)
    mat('浅蓝','81A6B2',.5);mat('白键','DBE0DC',.35);mat('信号','85D3E6',.28,light=2.74)
    mat('盆土','382F29',.93,grain=(72,'wall',.46,.0021))
    for j,h in enumerate(('455C32','708341','314D34','5B7842')):mat('叶'+str(j),h,.57,grain=(9,'wall',.36,.00054))
    for j,h in enumerate(('9C5249','BF9164','9A8559','DDCCAE','404E5B','335946','7A8F80','5A8391','31455A','674540','6C6251','B2A58A','A3947A')):
        mat('书'+str(j),h,.58)
    for g in ('lecture','display0','display1','display2','display3','print0','print1','print2','notes','sign0','sign1','sign2','reading','whiteboard'):
        is_screen=g.startswith(('lecture','display'))
        mat(g,'A2B4B4',.31 if is_screen else .44,.018,.31 if is_screen else .081,1.38 if is_screen else .0,graph=g)
        sh=P[g].node_tree.nodes.get('Principled BSDF')
        if g=='whiteboard':
            sh.inputs['Specular IOR Level'].default_value=.058
            sh.inputs['Coat Weight'].default_value=.019
        if is_screen:
            sh.inputs['Specular IOR Level'].default_value=.319
            sh.inputs['Coat Weight'].default_value=.177
    mat('caps','232726',.451,.044,.058,graph='caps')

class Shape:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.s=[];self.uv={}
    def face(self,coords,key,s=False,uv=None):
        a=len(self.v);self.v.extend(coords)
        if uv is not None:self.uv[len(self.f)]=uv
        self.add(range(a,a+len(coords)),key,s)
    def add(self,ids,key,s=False):
        self.f.append(tuple(ids));self.m.append(key);self.s.append(s)
    def rings(self,rings,key,smooth=True,caps=True):
        a=len(self.v);n=len(rings[0])
        for ring in rings:self.v.extend(ring)
        for j in range(len(rings)-1):
            k=a+j*n
            for i in range(n):
                t=(i+1)%n;self.add((k+i,k+t,k+t+n,k+i+n),key,smooth)
        if caps:
            self.add(reversed(range(a,a+n)),key)
            k=a+(len(rings)-1)*n;self.add(range(k,k+n),key)
    def box(self,key,x,y,z,w,d,h,b=0,rz=0,rx=0,ry=0):
        a=w*.5;c=d*.5;e=h*.5;b=min(a*.92,c*.92,e*.92,b)
        k=len(self.v)
        if not b and not (rz or rx or ry):
            self.v.extend([(x+s*a,y+t*c,z+u*e) for s,t,u in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))])
            for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
                self.add((k+n for n in f),key)
            return
        rot=M.Rotation(rz,3,'Z')@M.Rotation(rx,3,'X')@M.Rotation(ry,3,'Y')
        center=V((x,y,z))
        def ring(z,w,d,be):
            if be:
                pts=[(-w+be,-d),(w-be,-d),(w,-d+be),(w,d-be),(w-be,d),(-w+be,d),(-w,d-be),(-w,-d+be)]
            else:pts=[(-w,-d),(w,-d),(w,d),(-w,d)]
            return [center+rot@V((xx,yy,z)) for xx,yy in pts]
        if b:self.rings([ring(-e,a-b,c-b,b*.25),ring(-e+b,a,c,b),ring(e-b,a,c,b),ring(e,a-b,c-b,b*.25)],key,False)
        else:self.rings([ring(-e,a,c,0),ring(e,a,c,0)],key,False)
    def rod(self,key,p,q,r,n=9,r2=None,caps=True):
        p=V(p);q=V(q);d=q-p
        if d.length<1e-7:return
        u=d.orthogonal().normalized();v=d.normalized().cross(u)
        a=[u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)]
        self.rings([[p+r*i for i in a],[q+(r if r2 is None else r2)*i for i in a]],key,True,caps)
    def column(self,key,x,y,z,h,r,n=14,r2=None):
        self.rod(key,(x,y,z),(x,y,z+h),r,n,r2)
    def path(self,key,pts,r,n=7):
        for a,b in zip(pts,pts[1:]):self.rod(key,a,b,r,n)
    def ellipse(self,key,x,y,z,w,d,h,n=12):
        self.rings([[(x+w*cos(tau*j/n)*cos(a),y+d*sin(tau*j/n)*cos(a),z+h*sin(a)) for j in range(n)] for a in (-1.48,-1.02,-.52,0,.52,1.02,1.48)],key)
    def art(self,key,x,y,z,w,h,yaw=0,tilt=0):
        # Upright image originally faces -Y, -pi/2 tilt lays the sheet face-up.
        v=V((x,y,z));u=V((cos(yaw),sin(yaw),0))*w*.5
        k=V((sin(yaw)*sin(tilt),-cos(yaw)*sin(tilt),cos(tilt)))*h*.5
        self.face([v-u-k,v+u-k,v+u+k,v-u+k],key,False,[(0,0),(1,0),(1,1),(0,1)])
    def mesh(self,name):
        me=DB.meshes.new('E04 | '+name);me.from_pydata(self.v,[],self.f)
        keys={}
        for key in dict.fromkeys(self.m):
            keys[key]=len(me.materials);me.materials.append(P[key])
        me.polygons.foreach_set('material_index',array('i',(keys[k] for k in self.m)))
        me.polygons.foreach_set('use_smooth',array('b',self.s))
        if self.uv:
            ly=me.uv_layers.new()
            for i,values in self.uv.items():
                for j,k in enumerate(me.polygons[i].loop_indices):ly.data[k].uv=values[j]
        me.update()
        return me
    def place(self,group,name,x=0,y=0,z=0,yaw=0,keep=False):
        me=self.mesh(name)
        if keep:U[name]=me
        return instance(group,name,x,y,z,yaw,me)
def instance(group,name,x,y,z=0,yaw=0,mesh=None):
    obj=link(DB.objects.new('E04 · '+name,mesh if mesh is not None else U[name]),group)
    obj.matrix_world=matrix(x,y,z,yaw)
    return obj
def unit(group,name,maker,x,y,z=0,yaw=0):
    if name not in U:U[name]=maker().mesh(name)
    return instance(group,name,x,y,z,yaw)
def area(label,xyz,target,w,h,power,col=(1,.873,.721),shape='RECTANGLE'):
    data=DB.lights.new('E04 | '+label,'AREA');data.shape=shape;data.size=w
    if shape=='RECTANGLE':data.size_y=h
    data.energy=power;data.color=col
    data.specular_factor=.8
    o=link(DB.objects.new('E04 · '+label,data),'light')
    o.location=where(*xyz);o.rotation_euler=(where(*target)-where(*xyz)).to_track_quat('-Z','Y').to_euler()
    return o
def camera(label,p,q,lens,ap=4.5,focus=None,shift=0):
    d=DB.cameras.new(label);d.clip_start=.035;d.clip_end=112;d.sensor_width=36;d.lens=lens
    d.dof.use_dof=True;d.dof.aperture_fstop=ap;d.dof.aperture_blades=9;d.shift_y=shift
    o=link(DB.objects.new(label,d),'cam');o.location=where(*p)
    o.rotation_euler=(where(*q)-o.location).to_track_quat('-Z','Y').to_euler()
    d.dof.focus_distance=(where(*(q if focus is None else focus))-o.location).length
    o['type']='Exploratory interior view, no timeline binding'
    values=(.34,.21,.02,-.24,.0,.15,.11,-.06)
    o['建议曝光']=float(values[len(VIEW)])
    o['色彩管理']='AgX / Medium High Contrast'
    VIEW.append(o)


def shell():
    a=Shape();b=a.box
    # Floor and ceiling are intentionally below/above the decoration finish.
    b('石墨',18.1,8.1,-.017,36.2,16.2,.022)
    b('吸声',18.1,8.1,3.65,36.2,16.2,.182)
    for x in (0,13,25.8,36.2):
        start=0 if x in (0,36.2) else 3.0
        b('白墙',x,(16.2+start)/2,1.78,.155,16.2-start,3.57)
        for s in [-1,1]:
            b('石墨',x+s*.083,(16.2+start)/2,.051,.018,16.2-start,.1)
    for y in (0,16.2):
        b('白墙',18.1,y,1.78,36.2,.151,3.57)
        b('铁黑',18.1,y+.082*(1 if y==0 else -1),.056,36.14,.016,.111)
    a.place('shell','教学区 · 内隔墙与踢脚')
    for j,(x1,x2) in enumerate([(0,13),(13,25.8),(25.8,36.2),(0,36.2)]):
        y1,y2=(3.08,16.14) if j<3 else (.073,3.06)
        a=Shape();b=a.box
        tile=.615 if j==0 else .889 if j==1 else .98
        n=round((x2-x1-.156)/tile);m=round((y2-y1)/tile)
        w=(x2-x1-.156)/n;d=(y2-y1)/m
        for ix in range(n):
            for iy in range(m):
                key='地毯' if j==0 and R.random()<.64 else '地毯 Ⅱ' if j==0 else '石地'
                b(key,x1+.078+(ix+.5)*w,y1+(iy+.5)*d,-.003,w-.0021,d-.0021,.006)
        n=round((x2-x1)/1.25);m=round((y2-y1)/.651)
        w=(x2-x1)/n;d=(y2-y1)/m
        for ix in range(n+1):b('暖白',x1+ix*w,(y1+y2)*.5,3.553,.019,y2-y1,.016)
        for iy in range(m+1):b('暖白',(x1+x2)*.5,y1+iy*d,3.553,x2-x1,.019,.016)
        # air outlets and shadow line
        for x in (x1+.57,x2-.57):
            b('凹槽',x,(y1+y2)*.5,3.538,.122,y2-y1-.62,.022)
            for k in (-1,0,1):b('铝',x+.029*k,(y1+y2)*.5,3.526,.01,y2-y1-.62,.01)
        for x in (x1+1.76,x2-1.76):
            for y in [y1+1.84,y2-1.95] if j<3 else [1.44]:
                b('暖白',x,y,3.535,.694,.666,.04,.011)
                for k in range(-8,9):b('石墨',x,y+k*.033,3.514,.56,.012,.006)
        a.place('shell','吸声吊顶与地面 • '+str(j+1))
    # Interior-facing, diffusing light panels across the shared circulation spine.
    a=Shape();b=a.box
    for j in range(23):
        x=.78+1.575*j
        b('漫射玻璃',x,.106,1.953,1.526,.047,2.77,.006)
        b('青铜',x-.784,.136,1.96,.045,.088,2.83)
        b('竹',x,.129,.283,1.564,.071,.563)
        b('压纹玻璃',x,.143,1.014,1.524,.035,.836)
        if j%5==2:
            for k in range(11):b('竹',x-.69+.136*k,.191,1.958,.048,.082,2.79)
    b('浅榉',18.1,.169,.565,36.,.18,.068,.008)
    for p in [1.41,3.341]:b('铁黑',18.1,.155,p,36.,.073,.044)
    for x in [i*4.55+2.16 for i in range(8)]:
        for s in (-1,1):
            b('石墨',x+s*1.34,1.62,3.382,.022,.025,.335)
        b('石墨',x,1.62,3.205,3.47,.094,.084,.009)
        b('灯带',x,1.62,3.156,3.415,.067,.016)
    a.place('hall','共享长廊 · 压纹采光墙')
    for j,(lo,hi) in enumerate(SIZES):
        a=Shape();b=a.box
        tone=['松石','竹','赤陶'][j];width=hi-lo
        # Wider open door leaf for each room, glazing is beside the opening.
        b('竹',lo+.322,3.041,1.768,.644,.145,3.521)
        b(tone,lo+3.114,3.041,1.768,1.638,.148,3.521)
        b('白墙',lo+width*.5,3.037,3.203,width,.136,.668)
        b('铁黑',lo+width*.5,3.038,2.821,width,.178,.098)
        b('铁黑',lo+1.475,3.04,2.668,1.72,.167,.232)
        for dx in [.673,2.253]:b('铁黑',lo+dx,3.04,1.28,.084,.166,2.562)
        b('青铜',lo+1.455,3.051,.003,1.513,.182,.007)
        # Pocket door retracted behind the sign wall, handle still visible.
        b('铝',lo+2.114,3.072,1.272,.184,.042,2.543,.006)
        a.rod('青铜',(lo+2.085,2.996,.85),(lo+2.085,2.996,1.478),.017)
        for h in (.862,1.466):a.rod('青铜',(lo+2.085,2.996,h),(lo+2.085,3.066,h),.013)
        b('青铜',lo+3.118,2.947,1.613,1.21,.044,.707,.013)
        a.art('sign'+str(j),lo+3.118,2.921,1.613,1.173,.669)
        x1=lo+3.941;x2=hi-.107
        n=round((x2-x1)/1.41);w=(x2-x1)/n
        for i in range(n):
            x=x1+w*(i+.5)
            b('竹',x,3.036,.296,w,.096,.587)
            a.face([(x-w*.5,3.03,.58),(x+w*.5,3.03,.58),(x+w*.5,3.03,2.816),(x-w*.5,3.03,2.816)],'净玻')
            for k in range(3):b('暖白',x,3.026,1.083+k*.063,w,.005,.016)
            for k in range(8):b('暖白',x-w*.37+.046*k,3.026,1.36,.021,.006,.022)
        for k in range(n+1):b('铁黑',x1+k*w,3.032,1.401,.047,.081,2.818)
        b('石墨',(x1+x2)*.5,3.037,.58,x2-x1,.122,.046)
        a.place('hall','导视与移门 • 04.0'+str(j+1))
        mid=(lo+hi)*.5
        area('长廊 · 天光洗墙',(mid,.343,2.505),(mid+1.68,5.8,.61),8.14,1.76,369,(.794,.897,1.))
        area('长廊 · 阅读灯',(mid,1.72,3.139),(mid,1.72,0),6.14,.42,99)
    a=Shape();b=a.box
    for x in (6.25,18.82,31.04):
        b('烟木',x,.552,.311,3.098,.527,.266,.021)
        b('浅榉',x,.559,.448,3.173,.583,.067,.014)
        for s in (-1,1):b('铁黑',x+1.265*s,.548,.096,.115,.407,.19,.006)
        for k in range(3):b('绒灰' if x<17 else '绒棕',x-.991+.991*k,.573,.503,.965,.499,.059,.023)
    for x in (.141,36.055):
        b('竹',x,1.492,1.311,.132,1.785,2.622)
        for y in [.627,1.496,2.359]:b('铁黑',x, y,1.289,.161,.042,2.574)
    a.place('hall','等候凳 · 两端防火门')
    for x in (9.13,22.25,34.485):plant('hall',x,.607,0,1.39,3)

def plantgeo(size,style):
    a=Shape();b=a.box
    rr=random.Random(style*401+int(size*108))
    height=size*.282
    a.column('瓷',0,0,0,height,size*.103,24,size*.136)
    a.column('青铜',0,0,height*.894,height*.041,size*.137,24)
    a.column('盆土',0,0,height-.002,.006,size*.124,22)
    for j in range(22 if size>.6 else 12):
        phi=j*2.399+rr.random()*.371
        spread=size*rr.uniform(.19,.344)*(1-j/36)
        dz=size*rr.uniform(.365,.795)*(1-.5*spread/size)
        radial=V((cos(phi),sin(phi),0));tangent=V((-sin(phi),cos(phi),0))
        root=radial*(.20*spread)+V((0,0,height))
        start=root+radial*(.24*spread)+V((0,0,dz*.326))
        a.rod('叶2',root,start,size*.004,5)
        key='叶'+str(rr.randrange(4));prev=None
        for k in range(10):
            t=k/9
            center=start+radial*(spread*t**1.4)+V((0,0,dz*(.711*t-.355*t**4)))
            width=size*.047*(sin(pi*t)**.612+.004)
            row=[center+tangent*width*u-V((0,0,abs(u)*width*.31)) for u in (-1,0,1)]
            if prev:
                for m in (0,1):a.face((prev[m],row[m],row[m+1],prev[m+1]),key,True)
            prev=row
    return a
def plant(g,x,y,z,size,style=0):
    return unit(g,'绿植 '+str(style)+' · '+str(size),lambda:plantgeo(size,style),x,y,z,R.random()*pi)

def swivel(tone):
    a=Shape();b=a.box
    a.column('石墨',0,0,.076,.198,.037,14)
    a.column('铝',0,0,.255,.153,.025)
    a.column('铁黑',0,0,.378,.045,.1)
    for j in range(5):
        t=j*tau/5+.21;u=cos(t);v=sin(t)
        a.rod('石墨',(0,0,.152),(.296*u,.296*v,.074),.028,8,.019)
        a.column('铁黑',.296*u,.296*v,.048,.039,.014,8)
        a.rod('凹槽',(.296*u-.023*v,.296*v+.023*u,.033),(.296*u+.023*v,.296*v-.023*u,.033),.033,12)
    b('铁黑',0,.019,.417,.458,.417,.049,.02)
    b(tone,0,.016,.465,.507,.462,.086,.04)
    # Curved, tapered back shell in a twin rail.
    rings=[]
    for z,w,y in [(.49,.205,-.197),(.544,.249,-.221),(.636,.255,-.237),(.849,.254,-.284),(.949,.236,-.315),(.987,.209,-.32)]:
        row=[(w*u,y+.043*u*u,z) for u in [k/5 for k in range(-5,6)]]
        rings.append([(x,y+.022,z) for x,y,z in reversed(row)]+[(x,y-.018,z) for x,y,z in row])
    # Wind positive around the up axis.
    a.rings(rings,tone)
    for s in (-1,1):
        a.path('铁黑',[(s*.15,-.081,.41),(s*.18,-.208,.414),(s*.211,-.258,.636),(s*.204,-.295,.905)],.017,9)
        a.path('石墨',[(s*.176,.012,.412),(s*.282,.012,.453),(s*.282,.02,.642)],.016)
        b('铁黑',s*.282,.011,.661,.062,.253,.042,.015)
    b('石墨',0,-.27,.643,.407,.032,.066,.014,rx=.125)
    return a
def roll(g,x,y,yaw,tone='绒蓝'):
    return unit(g,'转椅 · '+tone,lambda:swivel(tone),x,y,0,yaw)
def sled(tone):
    a=Shape();b=a.box
    for s in (-1,1):
        x=.228*s
        a.path('石墨',[(x,-.248,.014),(x,.19,.014),(x,.219,.058),(x,.183,.393),(x,.158,.424),(x,-.211,.427),(x,-.258,.76)],.014,9)
        for y in [-.204,.159]:b('铁黑',x,y,.012,.044,.05,.024,.008)
    a.rod('石墨',(-.228,-.248,.014),(.228,-.248,.014),.014)
    b('浅榉',0,.003,.438,.491,.451,.028,.013)
    b(tone,0,.005,.473,.474,.439,.063,.028)
    b('橡木',0,-.253,.734,.508,.053,.294,.024,rx=.132)
    b(tone,0,-.221,.73,.481,.027,.266,.012,rx=.132)
    for s in (-1,1):a.rod('青铜',(.177*s,-.292,.74),(.177*s,-.274,.74),.009)
    return a
def chair(g,x,y,yaw,tone='绒棕'):
    return unit(g,'弯木椅 · '+tone,lambda:sled(tone),x,y,0,yaw)
def terminal(variant):
    a=Shape();b=a.box
    b('石墨',0,.137,.012,.259,.201,.024,.009)
    b('石墨',0,.164,.16,.061,.058,.29,.008,rx=-.046)
    b('凹槽',0,.111,.325,.609,.052,.355,.011)
    b('铁黑',0,.083,.316,.61,.018,.355,.008)
    b('石墨',0,.068,.154,.594,.017,.023,.005)
    b('信号',.275,.057,.155,.012,.004,.004)
    a.art('display'+str(variant),0,.072,.326,.579,.325)
    b('铝',0,.056,.157,.039,.003,.004)
    # Edge relief, vent slots and a flexible cable from the monitor.
    for j in range(18):b('铁黑',-.21+j*.025,.138,.449,.012,.008,.023)
    a.path('凹槽',[(.146,.144,.251),(.146,.155,.211),(.125,.202,.103),(.061,.231,.014),(-.092,.259,.008),(-.227,.251,.002)],.005,6)
    b('石墨',-.044,-.159,.012,.433,.146,.024,.007)
    for j in range(6):
        for k in range(19):
            if j==0 and 5<=k<=10:continue
            b('凹槽' if (j+k)%7 else '铁黑',-.239+.0217*k,-.217+.023*j,.026,.0189,.019,.011)
            xx=-.239+.0217*k;yy=-.217+.023*j
            a.face([(xx+.00942*i,yy+.00941*h,.0317) for i,h in ((-1,-1),(1,-1),(1,1),(-1,1))],
                   'caps',False,[((k+s)/19,(j+t)/6) for s,t in ((0,0),(1,0),(1,1),(0,1))])
    b('凹槽',-.076,-.217,.026,.126,.0189,.011)
    b('绒灰',.31,-.128,.002,.212,.243,.004)
    a.ellipse('铁黑',.32,-.135,.022,.036,.061,.024,12)
    a.ellipse('石墨',.32,-.111,.043,.005,.014,.005,8)
    a.path('凹槽',[(.32,-.073,.024),(.334,.005,.012),(.325,.075,.009),(.271,.132,.009),(.223,.234,.009),(.156,.258,.009)],.0024,5)
    return a
def tower():
    a=Shape();b=a.box
    b('铁黑',0,0,.186,.177,.367,.372,.011)
    b('凹槽',0,-.184,.18,.15,.012,.321,.005)
    for j in range(17):b('石墨',0,-.19,.053+.011*j,.123,.002,.004)
    a.rod('信号',(-.048,-.193,.316),(-.048,-.19,.316),.006,10)
    b('铝',.009,-.191,.315,.061,.003,.005)
    return a
def cupgeo(tone):
    a=Shape()
    a.column(tone,0,0,0,.098,.037,18,.044)
    a.column('茶',0,0,.098,.0009,.039,20)
    a.path(tone,[(.037,0,.078),(.059,0,.086),(.075,0,.067),(.069,0,.041),(.044,0,.027),(.036,0,.029)],.006,8)
    return a
def cup(g,x,y,z,k='瓷'):unit(g,'杯 · '+k,lambda:cupgeo(k),x,y,z,R.uniform(-1.19,1.19))
def notes(g,x,y,z,yaw=0):
    def make():
        a=Shape();b=a.box
        b('胡桃',0,0,.006,.388,.279,.012,.005)
        b('纸页',0,0,.016,.378,.27,.016,.003)
        a.art('notes',0,0,.0247,.373,.264,0,-pi/2)
        a.rod('笔',(.207,-.088,.006),(.231,.061,.006),.0057,8)
        a.rod('青铜',(.231,.061,.006),(.233,.076,.006),.0058,8)
        return a
    unit(g,'摊开的讲义 · 光线与曲面',make,x,y,z,yaw)
def books(g,x,y,z,j=0,yaw=0):
    def make():
        a=Shape();b=a.box
        for k in range(j+1):
            q=.029*k
            b('纸页',-.005,.006,q+.014,.191,.263,.023)
            b('书'+str((j*3+k*5)%13),0,0,q+.027,.202,.278,.004)
            b('书'+str((j*3+k*5)%13),0,-.134,q+.014,.202,.012,.029)
            b('青铜',-.032,-.141,q+.014,.075,.002,.003)
        return a
    unit(g,'书堆 '+str(j),make,x,y,z,yaw)


def fixture(a,x,y,w=3.5,z=3.137):
    b=a.box
    b('石墨',x,y,z,w,.145,.076,.012)
    b('灯带',x,y,z-.042,w-.075,.106,.018,.006)
    for s in (-1,1):
        t=x+s*w*.325
        a.column('石墨',t,y,z+.028,3.553-z-.028,.006,6)
        a.column('石墨',t,y,3.529,.018,.04,10)
def cabinetry(a,x,y,w,base='竹'):
    b=a.box
    b('铁黑',x,y,.057,w-.19,.383,.115)
    b('胡桃',x,y,.406,w-.025,.435,.599)
    n=round(w/.49)
    for j in range(n):
        px=x-w*.5+w*(j+.5)/n
        b(base,px,y-.226,.407,w/n-.006,.016,.592,.005)
        b('青铜',px+.147,y-.244,.612,.072,.021,.012,.004)
    b('浅榉',x,y,.726,w,.472,.041,.009)
def poster(g,x,y,z,yaw,j,w=.733):
    def make():
        a=Shape();h=w*960/680
        a.box('铁黑',0,0,0,w+.051,.045,h+.051,.007)
        a.box('纸页',0,-.022,0,w+.027,.011,h+.024)
        a.art('print'+str(j),0,-.029,0,w,h)
        return a
    return unit(g,'专题装帧 '+str((j,w)),make,x,y,z,yaw)
def machine():
    a=Shape();b=a.box
    # Front teaching wall. Recessed display with oak fins.
    b('松石',6.5,16.014,1.769,12.812,.19,3.513)
    for x0 in [1.985,11.015]:
        for j in range(27):
            x=x0+(j-13)*.098
            b('竹' if j%4 else '胡桃',x,15.883,1.74,.051,.111,3.46,.006)
        b('灯芯',x0,15.766,3.36,2.74,.047,.036)
        cabinetry(a,x0,15.555,2.78)
    b('铁黑',6.5,15.835,2.012,6.143,.158,2.572,.036)
    b('铝',6.5,15.745,.763,6.033,.037,.044,.007)
    a.art('lecture',6.5,15.752,2.035,5.97,2.446)
    for j in [-1,1]:
        x=6.5+j*3.287
        b('铁黑',x,15.762,2.617,.266,.241,.546,.035)
        for z,r in [(2.544,.093),(2.752,.049)]:
            a.rod('凹槽',(x,15.633,z),(x,15.651,z),r,16)
            a.rod('石墨',(x,15.629,z),(x,15.639,z),r*.31,16)
    for i in range(10):
        y=3.816+i*1.204
        b('漫射玻璃',.108,y,1.987,.043,1.193,2.377)
        b('石墨',.156,y-.601,1.963,.091,.047,2.541)
        if i in (1,2,5,8):
            for k in range(13):b('竹',.207,y-.55+k*.092,1.964,.089,.026,2.464,.002,rz=-.291)
    for h in (.794,2.765,3.173):b('石墨',.167,9.224,h,.094,12.12,.052)
    b('浅榉',.274,9.224,.759,.397,12.169,.074,.01)
    for k in range(6):
        y=4.353+k*2.019
        b('暖白',.17,y,.389,.188,1.995,.707)
        b('凹槽',.271,y,.611,.036,1.713,.044)
    for k in range(3):poster('lab',12.89,5.94+1.752*k,1.766,-pi/2,k,.949)
    b('石墨',12.877,12.666,1.947,.078,4.263,1.585,.017)
    a.art('whiteboard',12.835,12.666,1.947,4.183,1.45,-pi/2)
    # Repeated paired light strips, cable tray, discrete ventilation.
    for x in (3.398,9.602):
        for k in range(5):
            y=5.14+2.194*k
            fixture(a,x,y,4.186,3.173)
        area('机房 · 线性灯组',(x,9.24,3.098),(x,9.24,.11),3.74,9.92,524,(.968,.968,1))
    for y in (5.823,11.973):
        area('机房 · 借光',(.393,y,2.25),(6.27,y+1.481,.184),4.48,1.807,283,(.79,.891,1.))
    area('机房 · 投屏',(6.48,15.676,2.02),(6.57,9.981,1.04),4.884,1.871,57,(.519,.804,.984))
    a.place('lab','计算机房 · 教学幕墙与灯槽')
    for i in range(4):
        y=6.517+i*2.016
        for row,x in enumerate((3.38,9.62)):
            a=Shape();b=a.box
            b('浅榉',x,y,.739,4.182,.839,.048,.014)
            b('石墨',x,y+.184,.682,4.031,.226,.076,.005)
            b('铁黑',x,y+.314,.45,4.066,.033,.401)
            for s in (-1,1,0):
                dx=x+s*1.969
                for t in (-1,1):
                    b('石墨',dx,y+t*.323,.362,.057,.057,.716,.007)
                    a.column('凹槽',dx,y+t*.323,0,.012,.035,8)
                b('石墨',dx,y,.659,.063,.707,.09)
            for j in range(3):
                dx=x+(j-1)*1.369
                rot=R.uniform(-.051,.051)
                unit('lab','工作站 · '+str((i*2+row+j)%4),lambda:terminal((i*2+row+j)%4),dx,y,.763,rot)
                # Towers suspended under the back brace, outside the knee clearances.
                xx=dx+(.484 if j!=1 else .456)
                unit('lab','主机',tower,xx,y+.043,.173)
                b('石墨',xx,y+.046,.157,.224,.395,.036,.004)
                for s in (-1,1):b('石墨',xx+s*.101,y+.046,.433,.012,.352,.558)
                b('铁黑',dx,y+.318,.764,.504,.078,.009,.003)
                b('铝',dx,y+.318,.768,.413,.047,.006)
                for k in (-1,1):b('凹槽',dx+k*.148,y+.318,.773,.066,.038,.007)
                chair_y=y-.834+R.uniform(-.074,.084)
                roll('lab',dx+R.uniform(-.048,.048),chair_y,R.uniform(-.146,.166),'绒蓝' if R.random()>.28 else '绒灰')
                a.column('铁黑',dx-.247,y+.248,.762,.01,.024)
                if (j+2*i+row)%5==1:cup('lab',dx+.512,y+.091,.763,'瓷')
                if (j+3*i+row)%4==0:books('lab',dx-.467,y-.075,.763,(i+row)%2,.065)
            a.place('lab','配线桌组 '+str(1+2*i+row))
    a=Shape();b=a.box
    b('铁黑',4.053,14.498,.064,1.454,.754,.124,.021)
    b('竹',4.053,14.5,.498,1.47,.734,.761,.022)
    b('烟木',4.053,14.5,.89,1.603,.814,.059,.016)
    b('松石',4.053,14.119,.532,1.32,.033,.494,.009)
    for k in range(15):b('青铜',3.476+k*.082,14.101,.527,.007,.004,.419)
    a.place('lab','教师讲台 · 硬件控制席')
    unit('lab','工作站 · 3',lambda:terminal(3),4.021,14.531,.919,pi)
    cup('lab',3.507,14.584,.919)
    for j,y in enumerate((4.202,7.651,10.259,14.125)):plant('lab',.277,y,.796,.434,j)
    plant('lab',11.345,15.537,.7465,.643)
    books('lab',10.681,15.533,.7465,3)
    plant('lab',12.312,4.333,0,1.63,1)
    plant('lab',1.008,14.252,0,1.629,2)
    camera('教学 01 · 图形计算机房',(1.164,3.973,1.699),(6.237,11.983,1.402),26,5.2)
    camera('教学 02 · 曲面实验',(5.571,5.437,1.346),(4.717,6.555,1.057),46,2.85)


def build():
    """Add the east-wing commons in memory and return unbound cameras."""
    U.clear();P.clear();C.clear();VIEW.clear();R.seed(79109)
    root=DB.collections.new('14  |  东翼四层 · 教学与阅览')
    bpy.context.scene.collection.children.link(root)
    root['status']='Designed fit-out on the existing 14.25 m slab. Unverified room layout.'
    root['bounds']='local floor finish 14.280 m, ceiling 17.839 m, T=(34.2941,47.5642) rot 20.4°'
    for k,n in [('shell','A · 室内饰面'),('hall','B · 共享走廊'),('lab','C · 图形计算机房'),
                ('library','D · 开放阅览室'),('seminar','E · 研讨教室'),('light','F · 室内灯具'),('cam','G · 探索摄影机')]:
        C[k]=DB.collections.new('E04  |  '+n);root.children.link(C[k])
    palette();shell();machine();reading();seminar()
    return list(VIEW)


def stack(height,j):
    """One bookcase. A single mesh retains individually colored, beveled spines."""
    a=Shape();b=a.box
    rand=random.Random(92+131*j+height)
    w=1.599;d=.376;n=height;step=.365;H=.155+step*n
    b('铁黑',0,0,.052,w-.048,d-.038,.104)
    b('胡桃',0,.169,H*.5,w,.031,H)
    for x in [-.781,0,.781]:b('烟木',x,0,H*.5,.037,.373,H,.006)
    for i in range(n+1):
        z=.132+i*step
        b('橡木',0,0,z,w,.38,.038,.005)
        if i==height:continue
        for side in [-1,1]:
            start=side*.391-.355;end=start+.705
            seed=rand.randint(0,12)
            while start<end-.053:
                th=rand.uniform(.023,.063);h=rand.uniform(.215,.301);depth=rand.uniform(.192,.253)
                key='书'+str(seed if rand.random()<.274 else rand.randrange(13))
                y=rand.uniform(-.173,-.149);x=start+th/2
                b(key,x,y+depth/2,z+.019+h/2,th-.00094,depth,h)
                b('纸页',x,y+depth*.5+.005,z+.018+h,th-.004,depth-.015,.0027)
                b(key,x,y-.004,z+.019+h/2,th-.001,.013,h,.003)
                accent=rand.choice(['纸页','青铜','卡其'])
                if rand.random()<.625:
                    for dz in [.053,.064]:b(accent,x,y-.011,z+dz,th-.0018,.0021,.004)
                else:b('纸页',x,y-.011,z+.053,th*.817,.002,.027)
                b(accent,x,y-.011,z+h*.708,th*.22,.002,h*.29)
                start+=th
    return a
def lampgeo():
    a=Shape();b=a.box
    a.column('暗绿',0,0,0,.018,.111,24)
    a.column('青铜',0,0,.015,.027,.099,24,.064)
    a.column('青铜',0,0,.041,.197,.023,16,.013)
    a.column('青铜',0,0,.22,.043,.032,18,.023)
    for s in (-1,1):
        a.path('青铜',[(0,0,.244),(s*.119,0,.251),(s*.169,0,.285),(s*.169,0,.354),(s*.145,0,.354)],.008,10)
        a.rod('青铜',(s*.168,0,.354),(s*.18,0,.354),.018)
    # Emerald hood above the opal diffuser.
    a.ellipse('绿罩',0,0,.357,.16,.105,.07,20)
    b('绿罩',0,0,.337,.292,.188,.055,.025)
    b('灯芯',0,0,.309,.251,.146,.011,.005)
    a.path('青铜',[(.118,.035,.313),(.118,.035,.227)],.0028,5)
    a.ellipse('青铜',.118,.035,.225,.006,.006,.01,7)
    return a
def laptopgeom(k):
    a=Shape();b=a.box
    b('铝',0,0,.008,.335,.222,.016,.006)
    b('石墨',0,.032,.015,.305,.126,.004)
    for j in range(6):
        for i in range(15):
            b('铁黑',-.139+.0198*i,-.017+.0199*j,.019,.0178,.0168,.005)
    b('石墨',0,-.071,.016,.139,.068,.002)
    b('铝',0,-.071,.017,.137,.066,.002)
    angle=-.239
    b('石墨',0,.127,.115,.332,.009,.213,.004,rx=angle)
    a.art('display'+str(k),0,.121,.117,.306,.172,0,angle)
    b('凹槽',0,.146,.210,.006,.004,.004)
    return a
def laptop(g,x,y,z,k,yaw=0):unit(g,'便携电脑 '+str(k),lambda:laptopgeom(k),x,y,z,yaw)
def pendant(g,x,y,z,r):
    a=Shape();a.column('青铜',0,0,0,3.55-z,.005,7);a.column('铁黑',0,0,3.526-z,.026,.065,12)
    a.column('青铜',0,0,r*.712,.08,r*.254)
    a.ellipse('灯带',0,0,0,r,r,r*.8,20)
    a.place(g,'吊灯 · 乳白玻璃',x,y,z)
def reading():
    a=Shape();b=a.box
    # Oak reading wall, bookcases, luminous facade with half-height upholstered seat.
    b('暗绿',19.4,16.034,1.768,12.594,.153,3.522)
    for j in range(9):
        x=19.4+(j-4)*.995
        b('漫射玻璃',x,15.927,1.973,.944,.062,2.484,.011)
        b('竹',x-.493,15.884,1.966,.055,.113,2.614,.006)
        if j%3==1:
            for k in range(15):b('竹',x-.444+k*.063,15.826,1.968,.027,.078,2.507,.003,rz=.26)
    for z in (.735,2.647,3.219):b('烟木',19.4,15.848,z,9.014,.095,.075)
    b('浅榉',19.4,15.711,.699,9.261,.408,.051,.011)
    b('竹',19.4,15.499,.224,9.042,.679,.448,.009)
    b('铁黑',19.4,15.148,.044,8.951,.044,.087)
    for j in range(8):
        x=19.4+(j-3.5)*1.117
        b('绒灰' if j%3 else '绒棕',x,15.43,.494,1.105,.591,.097,.036)
    for x in (13.236,25.56):
        b('胡桃',x,9.483,1.447,.097,12.72,2.881)
        b('灯芯',x,9.481,2.897,.064,12.484,.037)
    for x in [14.166,24.631]:
        for j in range(12):b('竹',x-.53+j*.096,15.901,1.762,.037,.082,3.49)
    for j in range(9):
        x=14.16+j*1.293
        b('橡木',x,9.615,3.383,.079,12.664,.219,.005)
    for j in [0,2,4,6,8]:
        x=14.16+j*1.293
        b('灯芯',x+.071,9.615,3.336,.041,12.474,.041)
    a.place('library','书墙 · 榉木天花与窗台')
    for j in range(7):
        unit('library','通顶书柜 '+str(j%4),lambda:stack(7,j%4),13.486,4.347+1.62*j,0,pi/2)
        if j<6:
            unit('library','通顶书柜 '+str((j+1)%4),lambda:stack(7,(j+1)%4),25.298,4.347+1.62*j,0,-pi/2)
    for j in range(4):
        for sign in (-1,1):
            unit('library','矮柜 '+str((j+sign+1)%3),lambda:stack(3,(j+sign+1)%3),22.486+sign*.191,6.504+j*1.603,0,sign*pi/2)
    b0=Shape();b0.box('橡木',22.486,8.91,1.279,.873,6.53,.071,.015)
    b0.place('library','中央双面书架 · 天板')
    for k in range(3):plant('library',22.466,6.095+2.219*k,1.315,.432,k)
    for x,y in [(24.713,14.598),(14.376,14.669),(20.678,4.263)]:plant('library',x,y,0,1.76,4)
    # Wall-mounted identity plaque and typographic print.
    sign=Shape();sign.box('青铜',0,0,0,3.812,.044,.96,.012)
    sign.art('reading',0,-.025,0,3.757,.914)
    for x in (-1.406,1.406):
        sign.column('青铜',x,0,.473,.938,.011,8)
        sign.column('石墨',x,0,1.372,.046,.047,12)
        sign.rod('青铜',(x,0,.342),(x,.184,.342),.013)
    sign.place('library','阅览室标牌',19.806,3.214,2.135,pi)
    poster('library',25.432,14.236,1.749,-pi/2,1,.985)
    for g,y in enumerate([7.196,11.924]):
        x=18.932
        a=Shape();b=a.box
        b('橡木',x,y,.748,1.718,3.75,.063,.016)
        b('烟木',x,y,.687,1.645,3.68,.062,.007)
        for s in (-1,1):
            for t in (-1,1):
                b('竹',x+s*.694,y+t*1.646,.344,.088,.102,.682,.011)
                b('青铜',x+s*.694,y+t*1.646,.044,.092,.107,.087,.005)
        b('烟木',x,y,.772,.106,3.581,.024,.005)
        for j in range(3):
            yy=y+(j-1)*1.172
            for sign in (-1,1):
                xx=x+sign*.488
                b('暗绿',xx,yy,.782,.58,.872,.005,.002)
                yaw=sign*pi/2
                chair('library',x+sign*(1.203+R.uniform(-.039,.073)),yy,yaw+R.uniform(-.085,.086),'绒棕' if g==0 else '绒灰')
                if (j+g)%3==0 and sign==-1:laptop('library',xx,yy,.785,j%4,yaw)
                elif (j+sign+g)%4!=3:notes('library',xx,yy,.785,yaw+.082*sign)
                if (j+g+(1 if sign>0 else 0))%3==1:cup('library',xx+.066*sign,yy+.33,.785)
                if (j+g+sign)%3==1:books('library',xx-.191*sign,yy-.324,.785,2,yaw)
            b('青铜',x,yy+.344,.786,.116,.182,.012,.005)
            b('铁黑',x,yy+.344,.793,.074,.126,.006)
            unit('library','绿玻璃阅读灯',lampgeo,x,yy,.784,pi/2)
            area('阅读灯 · 照页',(x,yy,1.079),(x,yy,.738),.27,.29,6.7,(1,.691,.388),'DISK')
        a.place('library','双面阅览桌 '+str(g+1))
        for side in (-1,1):pendant('library',x,y+side*.955,2.505,.194)
        area('阅读桌 · 暖光',(x,y,2.236),(x,y,.51),.916,3.002,92.7,(1,.774,.511))
    for i,x in enumerate([15.45,21.63,24.277]):
        area('阅读 · 书架照明',(x,9.441,3.091),(x-.91 if i==0 else x+.98,9.441,1.081),1.387,10.66,307,(1,.837,.665))
    area('阅读室 · 北向天光',(19.283,15.585,2.325),(18.537,6.914,.22),7.216,1.948,455,(.752,.878,1.0))
    # Two easy chairs and a round occasional table in a quiet corner.
    chair('library',23.555,13.528,.388,'绒棕')
    chair('library',24.568,13.628,1.082,'绒灰')
    a=Shape()
    a.column('青铜',23.773,14.199,0,.019,.192,20)
    a.column('石墨',23.773,14.199,.015,.47,.029)
    a.column('烟木',23.773,14.199,.48,.038,.345,27)
    a.place('library','窗前小桌')
    cup('library',23.826,14.122,.518)
    books('library',23.672,14.32,.518,2)
    camera('教学 03 · 开放阅览室',(14.628,4.171,1.531),(19.441,10.589,1.391),26,4.5)
    camera('教学 04 · 翻页声',(16.211,5.417,1.333),(18.692,7.278,.976),53,2.18,focus=(18.612,7.031,.942))
    camera('教学 05 · 书架之间',(21.426,13.992,1.557),(18.04,5.836,1.366),30,3.86)


def seminar():
    g='seminar'
    a=Shape();b=a.box
    # The board spans a writable field; content is a worked graph, not filler text.
    b('赤陶',31,16.028,1.767,10.198,.163,3.52)
    for x in (26.695,35.305):
        for j in range(13):b('胡桃' if j%3 else '竹',x+(j-6)*.12,15.907,1.768,.074,.123,3.516,.005)
    b('铝',31,15.846,1.94,6.741,.208,2.405,.017)
    b('暖白',31,15.734,1.94,6.699,.031,2.364,.009)
    a.art('whiteboard',31,15.716,1.94,6.631,2.296)
    b('铝',31,15.67,.748,6.71,.207,.047,.008)
    b('铁黑',31,15.557,.759,6.713,.026,.041,.007)
    # Pens, eraser and magnetic buttons.
    for j,key in enumerate(['笔','暗绿','警红','铁黑']):
        x=30.881+.202*j
        a.rod(key,(x,15.641,.782),(x+.134,15.647,.782),.012,10)
        a.rod('暖白',(x,15.641,.782),(x+.073,15.644,.782),.0124,10)
    b('笔',30.46,15.646,.799,.181,.069,.041,.009)
    for j,k in enumerate(['警红','青铜','笔']):a.rod(k,(27.816+.125*j,15.706,3.011),(27.816+.125*j,15.72,3.011),.031,12)
    for x in (26.74,35.26):cabinetry(a,x,15.573,1.343)
    # Illuminated, slatted wall to the east; existing outer offices remain outside this space.
    for i in range(7):
        y=4.351+1.64*i
        b('漫射玻璃',36.091,y,1.984,.044,1.598,2.361)
        b('石墨',36.033,y-.806,1.956,.117,.053,2.49)
        for j in range(15):
            yy=y+(j-7)*.106
            b('竹',35.952,yy,1.977,.104,.037,2.353,.003,rz=.289)
    b('石墨',36.023,15.002,1.966,.117,.053,2.49)
    for z in (.79,3.163):b('烟木',36.032,9.274,z,.137,11.499,.073,.008)
    b('浅榉',35.879,9.275,.755,.462,11.618,.071,.013)
    for j in range(10):
        b('竹',35.925,4.049+1.165*j,.372,.397,1.148,.741)
    # Pin-up wall and framed graphics.
    b('软木',25.935,8.067,1.904,.101,5.961,1.907,.008)
    for z in (.945,2.866):b('烟木',25.987,8.067,z,.147,6.026,.047)
    for y in (5.06,11.074):b('烟木',25.987,y,1.907,.147,.058,1.934)
    for k in range(3):poster(g,26.024,6.078+k*1.951,1.911,pi/2,k,.968)
    b('竹',25.986,13.48,1.292,.216,3.29,2.584)
    for j in range(6):
        y=12.145+.523*j
        b('胡桃',26.102,y,1.286,.018,.51,2.564)
        a.rod('青铜',(26.139,y+.156,1.08),(26.139,y+.156,1.513),.009)
        for z in [1.097,1.493]:a.rod('青铜',(26.107,y+.156,z),(26.139,y+.156,z),.009)
    # Height-adjustable lecture stand beside the board.
    b('石墨',33.927,14.382,.034,.799,.602,.068,.011)
    b('竹',33.927,14.382,.538,.659,.394,.962,.016)
    b('烟木',33.927,14.382,1.025,.869,.631,.058,.012)
    b('铁黑',33.927,14.183,.567,.543,.018,.431)
    for k in range(8):b('赤陶',33.927,14.165,.447+.036*k,.463,.021,.018)
    a.path('铁黑',[(34.244,14.183,1.054),(34.244,14.206,1.324),(34.117,14.373,1.424)],.0087)
    a.ellipse('凹槽',34.117,14.373,1.424,.027,.033,.022)
    laptop(g,33.891,14.411,1.054,2,pi)
    a.place(g,'白板教室 · 吸声板与讲台')
    # Three separable double-width tables. 12 seats with individual materials and stationery.
    for k in range(3):
        y=7.126+k*2.212
        a=Shape();b=a.box
        b('橡木',31,y,.733,2.273,2.196,.074,.022)
        b('烟木',31,y,.683,2.179,2.113,.051,.006)
        for t in (-1,1):
            x=31+t*.631
            b('石墨',x,y,.353,.057,2.018,.079)
            for s in (-1,1):
                dy=y+s*.94
                b('石墨',x,dy,.351,.071,.074,.702,.008)
                b('铁黑',x,dy,.028,.306,.096,.049,.011)
        for j in (-1,1):
            yy=y+j*.481
            b('青铜',31,yy,.772,.196,.313,.012,.004)
            b('铁黑',31,yy,.78,.163,.27,.008)
            for i in range(3):b('铝',31,yy+(i-1)*.073,.786,.102,.051,.007)
            for s in (-1,1):
                x=31+s*1.507
                chair(g,x+R.uniform(-.023,.027),yy,s*pi/2+R.uniform(-.103,.13),'绒灰' if (k+s+j)%3 else '绒棕')
                pos=31+.818*s
                if (s,k,j) in [(-1,0,-1),(1,1,-1),(-1,2,1)]:laptop(g,pos,yy,.77,(k+j)%4,s*pi/2+.056)
                elif (s,k,j)!=(1,2,1):notes(g,pos,yy,.77,s*pi/2+R.uniform(-.109,.121))
                if (j+2*k+s)%3==1:cup(g,pos+.016*s,yy+.371,.77,'暗绿')
                if j+s+k==2:books(g,pos-.246*s,yy-.33,.77,2,s*pi/2)
        a.place(g,'模块研讨桌 '+str(k+1))
    for j in range(5):
        y=4.95+j*2.286
        a=Shape();fixture(a,31,y,6.639,3.136);a.place(g,'悬吊线性灯')
    for j in range(4):plant(g,35.873,5.32+2.78*j,.791,.537,j)
    plant(g,26.882,4.517,0,1.549,1)
    plant(g,35.32,15.568,.747,.795,4)
    books(g,26.696,15.57,.747,3,.06)
    area('研讨 · 日光屏',(35.807,10.9,2.237),(28.751,9.186,.41),6.333,1.82,463,(.876,.903,1.))
    area('研讨 · 课桌',(31,9.43,3.047),(31,9.432,.31),3.741,6.381,424,(1,.856,.687))
    area('研讨 · 板面',(30.997,14.369,3.19),(31.03,15.817,1.58),5.978,.36,108,(1,.943,.821))
    area('研讨 · 展示墙',(27.724,8.046,3.053),(25.88,8.081,1.577),3.642,.285,105,(1,.756,.561))
    camera('教学 06 · 白板研讨课',(27.476,4.219,1.587),(31.108,12.09,1.42),25,4.84)
    camera('教学 07 · 最短路问题',(33.568,11.012,1.465),(30.88,15.738,1.836),32,4.1)
    camera('教学 08 · 东翼共享廊',(31.734,.834,1.555),(24.024,2.904,1.514),26,5.75,focus=(26.57,2.669,1.542))

