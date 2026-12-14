import bpy,os,sys,random,math,time,json
from pathlib import Path
from mathutils import Vector as V, Matrix as M, geometry
from math import sin,cos,pi,tau,atan2,sqrt,radians
import numpy as np
W=Path(__file__).resolve().parent
OUT=W.parent/'outputs'
s=bpy.context.scene
db=bpy.data
cols={int(c.name[:2]):c for c in s.collection.children if c.name[:2].isdigit()}
rng=random.Random(1412)
def link(o,group):
    cols[group].objects.link(o)
    return o
def flat(name,col,rough=.47,metal=.0,light=0):
    m=db.materials.new(name)
    m.diffuse_color=(*col,1)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if light:
        p.inputs['Emission Color'].default_value=(*col,1)
        p.inputs['Emission Strength'].default_value=light
        m.cycles.emission_sampling='NONE'
    return m
def node(m,t,x,y):
    n=m.node_tree.nodes.new('ShaderNode'+t);n.location=(x,y);return n
def combine(m,mode,a,b,f,x,y):
    n=node(m,'MixRGB',x,y);n.blend_type=mode
    for j,v in enumerate((f,a,b)):
        if type(v) in (float,int,tuple,list):n.inputs[j].default_value=v
        else:m.node_tree.links.new(v,n.inputs[j])
    return n.outputs[0]
def times(m,v,scale,x,y):
    n=node(m,'VectorMath',x,y);n.operation='MULTIPLY'
    m.node_tree.links.new(v,n.inputs[0]);n.inputs[1].default_value=scale
    return n.outputs[0]
def grain(m,v,scale,detail,x,y):
    n=node(m,'TexNoise',x,y);m.node_tree.links.new(v,n.inputs[0])
    n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    return n
def ramp(m,a,c1,c2,low,high,x,y):
    n=node(m,'ValToRGB',x,y)
    m.node_tree.links.new(a,n.inputs[0])
    for e,c,t in zip(n.color_ramp.elements,(c1,c2),(low,high)):e.color=(*c,1);e.position=t
    return n.outputs[0]
def bump(m,signal,amt,dist,x,y,pre=None):
    n=node(m,'Bump',x,y);ln=m.node_tree.links.new
    n.inputs['Distance'].default_value=dist;n.inputs['Strength'].default_value=amt;ln(signal,n.inputs['Height'])
    if pre:ln(pre,n.inputs['Normal'])
    ln(n.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Normal'])
    return n.outputs[0]
def imagefile(name,cs='sRGB'):
    im=db.images.load(str(W/'textures'/name),check_existing=True)
    im.colorspace_settings.name=cs
    return im
def pbr(name,src,meters=4,tint=(1,1,1),strength=.8,box=False):
    m=flat(name,tint);p=m.node_tree.nodes['Principled BSDF'];ln=m.node_tree.links.new
    pos=node(m,'NewGeometry',-1600,215).outputs['Position']
    vec=times(m,pos,(1/meters,)*3,-1380,200)
    def tex(kind,h):
        tx=node(m,'TexImage',-1120,h);tx.image=imagefile(src+'_'+kind+'.jpg','sRGB' if kind=='Diffuse' else 'Non-Color')
        if box:tx.projection='BOX';tx.projection_blend=.1
        ln(vec,tx.inputs[0]);return tx.outputs[0]
    base=tex('Diffuse',730)
    noise=grain(m,pos,.184,4,-1070,1100).outputs[0]
    mask=ramp(m,noise,(.62,.585,.52),(1.11,1.12,1.13),.23,.77,-745,1060)
    base=combine(m,'MULTIPLY',base,(*tint,1),1.,-725,716)
    ln(combine(m,'MULTIPLY',base,mask,.77,-355,605),p.inputs['Base Color'])
    ln(tex('Rough',365),p.inputs['Roughness'])
    hm=tex('nor_gl',-55)
    sep=node(m,'SeparateXYZ',-777,-64);ln(hm,sep.inputs[0])
    if not box:
        nm=node(m,'NormalMap',-435,-39);nm.space='OBJECT';nm.inputs['Strength'].default_value=strength
        ln(hm,nm.inputs['Color']);ln(nm.outputs[0],p.inputs['Normal'])
    else:bump(m,sep.outputs[1],strength*.29,.007,-500,-76)
    return m
def weather(name,col,r=.48,metal=.12,aging=1):
    m=flat(name,col,r,metal);ln=m.node_tree.links.new
    p=m.node_tree.nodes['Principled BSDF']
    pos=node(m,'NewGeometry',-1600,0).outputs['Position']
    vec=times(m,pos,(3.1,3.1,.183),-1370,590)
    rain=grain(m,vec,2,3,-1120,630).outputs[0]
    tone=grain(m,pos,.46,4,-1120,230).outputs[0]
    grit=grain(m,pos,94,2,-1110,-216).outputs[0]
    low=tuple(i*(1-.26*aging) for i in col)
    high=tuple(i*(1+.12*aging) for i in col)
    surf=ramp(m,tone,low,high,.17,.82,-806,226)
    dirt=ramp(m,rain,(.38,.355,.34),(1.,1.,1.),.273,.443,-775,640)
    result=combine(m,'MULTIPLY',surf,dirt,.33*aging,-368,528)
    ln(result,p.inputs['Base Color'])
    ln(ramp(m,rain,(r+.13,)*3,(r-.06,)*3,.28,.8,-386,175),p.inputs['Roughness'])
    bump(m,grit,.24,.0014*aging,-376,-211)
    return m
def glazing(k):
    # Single laminated pane optically modelled as thin glass, in front of rooms.
    col=[(.032,.063,.091),(.043,.072,.095),(.055,.088,.115),(.045,.082,.089)][k]
    m=flat('Low-E  |  '+str(k),col,.088+k*.012,.54)
    p=m.node_tree.nodes['Principled BSDF'];ln=m.node_tree.links.new
    p.inputs['IOR'].default_value=1.59
    pos=node(m,'NewGeometry',-1650,40).outputs['Position']
    d=times(m,pos,(.46,.46,.66),-1440,90)
    warp=grain(m,d,1.3,3,-1220,55)
    bump(m,warp.outputs[0],.55,.017,-790,185)
    n=node(m,'BsdfTransparent',-28,-390)
    n.inputs[0].default_value=(.65,.82,.91,1)
    mix=node(m,'MixShader',370,124)
    f=node(m,'LayerWeight',-420,514)
    edge=ramp(m,f.outputs[1],(.48,.48,.48),(.025,.025,.025),.0,.87,-75,615)
    ln(edge,mix.inputs[0]);ln(p.outputs[0],mix.inputs[1]);ln(n.outputs[0],mix.inputs[2])
    out=m.node_tree.nodes['Material Output'];out.location=(657,100)
    ln(mix.outputs[0],out.inputs[0])
    return m
ivory=weather('铝板  |  云母白 · 微雨痕',(.57,.537,.48),.32,.27,.54)
shell=weather('预制  |  石灰白',(.59,.59,.573),.56,.01,.68)
edge=weather('压顶  |  拉丝阳极氧化银',(.47,.49,.496),.29,.61,.49)
slate=weather('防火板  |  暖灰',(.225,.225,.216),.44,.29,.82)
red=weather('门楣  |  紫铜红铝板',(.278,.094,.082),.375,.39,.6)
beam=weather('边框  |  氟碳喷涂铁灰',(.048,.053,.058),.32,.59,.55)
reveal=flat('缝  |  EPDM',(.013,.016,.018),.58)
wall=flat('房间  |  亚麻白',(.62,.594,.538),.68)
floor=flat('房间  |  深色地胶',(.174,.152,.13),.56)
wood=weather('橡木 · 清漆',(.27,.144,.054),.44,0,.84)
led=flat('灯  |  3500K', (1,.69,.38),.4,.0,6.3)
satin=flat('标识  |  拉丝钢白',(.85,.833,.773),.29,.44,.25)
grilles=flat('孔板  |  石墨',(.022,.027,.031),.57,.28)
glass=[glazing(i) for i in range(4)]
mirr=flat('釉玻  |  烟蓝',(.05,.088,.116),.148,.76)
rail=flat('栏片  |  冷灰',(.145,.199,.211),.175,.39)
blinds=[flat('室内  |  帘 '+str(i),c,.72) for i,c in enumerate([(.40,.39,.36),(.274,.279,.26),(.35,.332,.30)])]
grnt=pbr('花岗石  |  铺地','granite_tile',5.4,(.81,.86,.93),.63)
rd=pbr('沥青  |  骨料','asphalt_02',4.8,(.82,.84,.88),.7)
roof=pbr('防水  |  分格混凝土','concrete_tiles_02',6.4,(1.02,1.0,.98),.51)
cement=pbr('清水  |  模板','concrete_wall_004',4,(1,1,1),.38,True)
flagstone=pbr('广场  |  水洗地砖','concrete_pavement_02',4.8,(.96,.97,1.),.54)
gold=flat('交通  |  反光路漆',(.8,.578,.084),.55)
white=flat('交通  |  白线',(.69,.68,.606),.55)
class Batch:
    def __init__(self,group,title):
        self.group=group;self.title=title;self.v=[];self.f=[];self.mi=[];self.mats={}
    def put(self,mat,vert,faces):
        i=len(self.v);self.v.extend(vert)
        self.f.extend(tuple(i+a for a in fa) for fa in faces)
        self.mi.extend([self.mats.setdefault(mat,len(self.mats))]*len(faces))
    def face(self,m,v):
        self.put(m,v,[tuple(range(len(v)))])
    def box(self,m,x,y,z,w,d,h,a=0):
        si=sin(a);co=cos(a);u=w*.5*co;v=w*.5*si;b=-d*.5*si;c=d*.5*co
        pts=[(x-u-b,y-v-c),(x+u-b,y+v-c),(x+u+b,y+v+c),(x-u+b,y-v+c)]
        self.put(m,[(i,j,z+k) for k in (-h*.5,h*.5) for i,j in pts],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def seg(self,m,p,q,z,d,h,shift=0,extra=0):
        x,y=p;xx,yy=q;l=math.hypot(xx-x,yy-y);a=atan2(yy-y,xx-x)
        self.box(m,(x+xx)*.5-sin(a)*shift,(y+yy)*.5+cos(a)*shift,z,l+extra,d,h,a)
    def tube(self,m,p,q,r,n=10,r2=None):
        a=V(p);b=V(q);d=(b-a).normalized();u=d.orthogonal().normalized();v=d.cross(u)
        pts=[tuple(i+t*(u*cos(j*tau/n)+v*sin(j*tau/n))) for (i,t) in ((a,r),(b,r if r2 is None else r2)) for j in range(n)]
        self.put(m,pts,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)])
    def slab(self,m,pts,z,thick=0,holes=[]):
        rings=[pts]+holes
        verts=[V((x,y,z)) for poly in rings for x,y in poly]
        rvs=[[V((x,y,z)) for x,y in poly] for poly in rings]
        surf=geometry.tessellate_polygon(rvs)
        ids=[]
        for a,b,c in surf:
            if (verts[b]-verts[a]).cross(verts[c]-verts[a]).z<0:b,c=c,b
            ids.append((a,b,c))
        if thick:
            n=len(verts);verts.extend([V((x,y,z-thick)) for x,y,t in verts[:n]])
            ids.extend([(a+n,c+n,b+n) for a,b,c in ids[:]])
            j=0
            for i,poly in enumerate(rings):
                for k in range(len(poly)):
                    p=j+k;q=j+(k+1)%len(poly)
                    ids.append((q,p,p+n,q+n))
                j+=len(poly)
        self.put(m,[tuple(i) for i in verts],ids)
    def finish(self,bevel=0):
        if not self.v:return
        me=db.meshes.new(self.title);me.from_pydata(self.v,[],self.f);me.update()
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(self.mi,'i'))
        ob=link(db.objects.new(self.title,me),self.group)
        if bevel:
            md=ob.modifiers.new('倒角  |  mm','BEVEL');md.width=bevel;md.segments=2;md.harden_normals=True
        self.v.clear();self.f.clear();self.mi.clear()
        return ob
def ring(q):return zip(q,q[1:]+q[:1])
def line(B,m,path,z,d,h,loop=True):
    for p,q in (ring(path) if loop else zip(path,path[1:])):B.seg(m,p,q,z,d,h,extra=.012)
def tf(p,q):
    a=atan2(q[1]-p[1],q[0]-p[0]);ca=cos(a);sa=sin(a)
    def xy(t,u):return (p[0]+t*ca-u*sa,p[1]+t*sa+u*ca)
    return xy,math.dist(p,q),a
def world(u,v):return (round((u-500)*.2855,4),round((495-v)*.2855,4))
def plan(pts):return [world(*pt) for pt in pts]
def letter(text,x,y,z,width,group=4,m=satin,font='msyhbd.ttc',rot=0,depth=.016):
    cu=db.curves.new(text,'FONT');cu.body=text;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=6;cu.extrude=depth
    cu.bevel_depth=.003;cu.bevel_resolution=2
    if font:cu.font=db.fonts.load('C:/Windows/Fonts/'+font,check_existing=True)
    cu.materials.append(m)
    ob=link(db.objects.new(text,cu),group)
    ob.location=(x,y,z);ob.rotation_euler=(pi/2,0,rot)
    bpy.context.view_layer.update()
    k=width/max(.01,ob.dimensions.x);ob.scale=(k,k,k)
    return ob
def card(group,src,p,q,z,h):
    m=flat('印刷  |  '+src,(1,1,1),.42);tx=node(m,'TexImage',-500,123)
    tx.image=imagefile(src);m.node_tree.links.new(tx.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0])
    b=Batch(group,src);b.face(m,[(*p,z),(*q,z),(*q,z+h),(*p,z+h)]);ob=b.finish()
    uv=ob.data.uv_layers.new()
    for j,v in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[j].uv=v
    return ob
