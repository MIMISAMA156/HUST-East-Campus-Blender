"""Interior supplement for the HUST campus art scene, in model-space metres.

Apply once after reading the campus scene. This module performs no filesystem
or render operations. It adds no handlers and depends only on Blender. The
interiors and B1 parking layouts are original visual designs, not as-built data.
"""
import math
from math import pi, sin, cos, tau, radians
import bpy
from mathutils import Vector, geometry

name='13  竖向交通  |  南翼 · 地库'
heights=(-4.15,.45,5.55,10.05,14.25,18.45,22.65,26.85,31.05,35.25)
stations={'W':(-85.78,-46.11,20.0),'E':(36.74,-27.32,-20.86)}
# Local coordinates in the frame shared by all floors of one wing.
voids=((-2.416,-1.362,-.110,1.34),(.110,-1.362,2.416,1.34),
       (4.24,-1.63,10.18,1.63))
M={}
stats={}

def loop(seq):
    return zip(seq,seq[1:]+seq[:1])
def signed(poly):
    return sum(x*v-y*u for (x,y),(u,v) in loop(poly))*.5
def inside(x,y,poly):
    hit=False
    for (u,v),(a,b) in loop(poly):
        if (v>y)!=(b>y) and x<(a-u)*(y-v)/(b-v)+u:hit=not hit
    return hit

class Frame:
    def __init__(self,k):
        self.k=k
        self.x,self.y,ang=stations[k]
        self.ang=radians(ang);self.c=cos(self.ang);self.s=sin(self.ang)
        self.label='西' if k=='W' else '东'
    def xy(self,u,v):
        return (self.x+u*self.c-v*self.s,self.y+u*self.s+v*self.c)
    def inverse(self,x,y):
        u=x-self.x;v=y-self.y
        return (u*self.c+v*self.s,v*self.c-u*self.s)
    def holes(self,world=True):
        convert=self.xy if world else lambda x,y:(x,y)
        return [[convert(x,y) for x,y in ((u,v),(u,b),(a,b),(a,v))] for u,v,a,b in voids]

def section(title,parent):
    c=bpy.data.collections.new(title)
    parent.children.link(c)
    return c

def pigments():
    def m(key,title,rgb,rough=.56,metal=.0,emission=.0,noise=0):
        mat=bpy.data.materials.new('南翼 · '+title)
        M[key]=mat
        mat.diffuse_color=(*rgb,1)
        mat.use_nodes=True
        nt=mat.node_tree
        p=nt.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value=(*rgb,1)
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=rough
        if emission:
            p.inputs['Emission Color'].default_value=(*rgb,1)
            p.inputs['Emission Strength'].default_value=emission
            mat.cycles.emission_sampling='NONE'
        if noise:
            tx=nt.nodes.new('ShaderNodeTexCoord');tx.location=(-950,125)
            tex=nt.nodes.new('ShaderNodeTexNoise');tex.location=(-710,130)
            tex.inputs['Scale'].default_value=noise
            tex.inputs['Detail'].default_value=3.8
            tex.inputs['Roughness'].default_value=.72
            nt.links.new(tx.outputs['Object'],tex.inputs['Vector'])
            ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-424,185)
            lo,hi=ramp.color_ramp.elements
            lo.color=(*(q*.73 for q in rgb),1);lo.position=.205
            hi.color=(*(q*1.08 for q in rgb),1);hi.position=.784
            nt.links.new(tex.outputs['Fac'],ramp.inputs[0])
            nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
            bump=nt.nodes.new('ShaderNodeBump');bump.location=(-310,-160)
            bump.inputs['Distance'].default_value=.00162
            bump.inputs['Strength'].default_value=.3
            nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
            nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    m('limestone','洞石板',(.51,.477,.423),.4,noise=3.8)
    m('wall','暖白涂料',(.697,.673,.626),.68,noise=37)
    m('grey','水泥磨石',(.276,.261,.235),.47,noise=16)
    m('concrete','细石混凝土',(.295,.31,.327),.76,noise=1.86)
    m('charcoal','石墨搪瓷',(.034,.048,.057),.33,.21)
    m('rubber','止滑条',(.023,.024,.024),.86)
    m('bronze','青铜压线',(.319,.168,.084),.34,.71)
    m('wood','浅榆木',(.481,.236,.106),.38,noise=8)
    m('rail','拉丝钢',(.414,.456,.49),.27,.68)
    m('inox','不锈钢门板',(.302,.33,.342),.31,.67)
    m('lamp','乳白柔光片',(1.,.822,.61),.43,emission=3.3)
    m('hall','白光灯条',(.775,.899,1.),.37,emission=3.8)
    m('green','导向绿',(.019,.438,.249),.37,emission=.54)
    m('type','楼层字',(.93,.926,.874),.4,emission=.38)
    m('amber','暖黄数字',(1,.49,.101),.41,emission=1.07)
    m('tile','珍珠灰花岗岩',(.384,.388,.385),.34,noise=59.)
    m('garage','环氧灰地坪',(.144,.163,.169),.34,noise=2.4)
    m('marks','标线',(.693,.682,.588),.51,noise=28)
    m('ochre','安全黄',(.806,.446,.043),.48,noise=23)
    m('W','西翼 · 红铜',(.373,.089,.061),.38,.18,noise=3)
    m('E','东翼 · 松蓝',(.032,.194,.208),.42,.19,noise=3)
    m('redlens','尾灯片',(.33,.011,.004),.2,.29,.069)
    m('tint','烟灰车窗',(.014,.028,.037),.14,.51)
    m('lens','反光杯',(.55,.621,.645),.15,.69)
    m('blue','色卡蓝',(.015,.069,.216),.49)
    for index,col in enumerate([(.561,.586,.612),(.032,.064,.107),(.062,.073,.084),
                                (.359,.368,.387),(.307,.026,.022),(.032,.118,.095)]):
        m('auto'+str(index),'云母漆 '+str(index+1),col,.235,.36)
        p=M['auto'+str(index)].node_tree.nodes['Principled BSDF']
        p.inputs['Coat Weight'].default_value=.38
        p.inputs['Coat Roughness'].default_value=.157

def triangulate(rings,z):
    vertices=[Vector((x,y,z)) for poly in rings for x,y in poly]
    triangles=geometry.tessellate_polygon([[Vector((x,y,z)) for x,y in poly] for poly in rings])
    f=[]
    for i,j,k in triangles:
        if (vertices[j]-vertices[i]).cross(vertices[k]-vertices[i]).z<0:j,k=k,j
        f.append((i,j,k))
    return vertices,f

def _boundaries(tris,v):
    # Recover the original free-edge loops from the actual horizontal mesh,
    # including the atrium, pond and stream. Keep the original contour indices.
    edges={}
    for tri in tris:
        for u,w in loop(list(tri)):
            key=tuple(sorted((u,w)))
            if key in edges:del edges[key]
            else:edges[key]=(u,w)
    out={}
    for a,b in edges.values():
        if a in out:raise ValueError('Ambiguous deck outline')
        out[a]=b
    cycles=[]
    while out:
        t=next(iter(out));u=t;q=[]
        while True:
            q.append(u);u=out.pop(u)
            if u==t:break
        cycles.append(q)
    cycles.sort(key=lambda q:-abs(signed([v[i][:2] for i in q])))
    return cycles

def _pierce(ob,level,depth,openings):
    """Retriangulate the initial surface component and leave the rest untouched.

    Reusing the original lining vertices preserves the existing, irregular
    contour. Triangles are made in the source object's own coordinate frame.
    """
    src=ob.data
    v=[tuple(p.co) for p in src.vertices]
    faces=[];mi=[]
    top=[]
    for f in src.polygons:
        ids=tuple(f.vertices)
        if len(ids)!=3 or f.material_index!=0 or any(abs(v[i][2]-level)>.0003 for i in ids):break
        top.append(ids)
    if not top:raise ValueError(('Deck not located',ob.name))
    loops=_boundaries(top,v)
    rings=[[v[i][:2] for i in seq] for seq in loops]
    ids=[i for seq in loops for i in seq]
    n0=max(ids)+1
    solid=depth>.0001
    if solid:
        if any(abs(v[i+n0][2]-(level-depth))>.0003 for i in ids):
            raise ValueError(('Unexpected slab',ob.name))
    for q in openings:
        if any(not inside(x,y,rings[0]) or any(inside(x,y,cut) for cut in rings[1:]) for x,y in q):
            raise ValueError(('Aperture not fully in plate',ob.name))
    original_area=abs(signed(rings[0]))-sum(abs(signed(q)) for q in rings[1:])
    expected=original_area-sum(abs(signed(p)) for p in openings)
    for q in openings:
        ids.extend(range(len(v),len(v)+len(q)))
        v.extend((x,y,level) for x,y in q)
    rings+=openings
    out_v,out_f=triangulate(rings,level)
    got=sum(abs(signed([out_v[k][:2] for k in f])) for f in out_f)
    if abs(got-expected)>max(.015,original_area*.0000001):
        raise ValueError(('Deck area mismatch',ob.name,expected,got))
    faces.extend(tuple(ids[i] for i in f) for f in out_f)
    if solid:
        bot=[i+n0 for p in loops for i in p]
        for q in openings:
            bot.extend(range(len(v),len(v)+len(q)))
            v.extend((x,y,level-depth) for x,y in q)
        faces.extend(tuple(bot[i] for i in reversed(f)) for f in out_f)
        count=0
        for index,p in enumerate(rings):
            seq=list(range(count,count+len(p)));count+=len(p)
            if (signed(p)>0)!=(index==0):seq.reverse()
            for a,b in loop(seq):faces.append((ids[a],bot[a],bot[b],ids[b]))
    mi.extend([0]*len(faces))
    # All trims and piers were authored in separate primitive blocks.
    boundary=set(i for t in top for i in t)
    if solid:boundary|={i+n0 for i in tuple(boundary)}
    for i,p in enumerate(src.polygons):
        if all(k in boundary for k in p.vertices):continue
        faces.append(tuple(p.vertices));mi.append(p.material_index)
    me=bpy.data.meshes.new(src.name+' · 实孔')
    me.from_pydata(v,[],faces)
    for m in src.materials:me.materials.append(m)
    if src.materials:me.polygons.foreach_set('material_index',mi)
    me.update()
    if me.validate(verbose=False):raise ValueError(('Mesh validation changed',ob.name))
    ob.data=me
    ob['新增贯通孔数']=len(openings)
    ob['孔净面积 m²']=round(original_area-expected,4)
    stats['cuts']+=len(openings)
    return rings[0]

class Model:
    def __init__(self,frame,collection,label):
        self.frame=frame;self.collection=collection;self.label=label
        self.v=[];self.f=[];self.materials={};self.idx=[]
    def put(self,k,points,faces):
        n=len(self.v);self.v.extend(points)
        self.f.extend(tuple(n+i for i in tri) for tri in faces)
        self.idx.extend([self.materials.setdefault(k,len(self.materials))]*len(faces))
    def quad(self,k,points):
        self.put(k,points,[tuple(range(len(points)))])
    def box(self,k,x,y,z,w,d,h,a=0):
        # z always refers to the lowest face.
        c=cos(a);s=sin(a)
        rect=[(x+u*c-v*s,y+u*s+v*c) for u,v in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        pts=[(u,v,j) for j in (z,z+h) for u,v in rect]
        self.put(k,pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def tube(self,k,p,q,r,n=8):
        a=Vector(p);b=Vector(q);v=(b-a).normalized()
        x=v.orthogonal().normalized();y=v.cross(x)
        pts=[tuple(c+r*(cos(i*tau/n)*x+sin(i*tau/n)*y)) for c in (a,b) for i in range(n)]
        self.put(k,pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    def slab(self,k,rings,z,depth):
        v,f=triangulate(rings,z)
        n=len(v)
        v=[tuple(p) for p in v]+[(p[0],p[1],z-depth) for p in v]
        f+=[tuple(i+n for i in reversed(face)) for face in f[:]]
        start=0
        for j,poly in enumerate(rings):
            seq=list(range(start,start+len(poly)));start+=len(poly)
            if (signed(poly)>0)!=(j==0):seq.reverse()
            for i,t in loop(seq):f.append((i,i+n,t+n,t))
        self.put(k,v,f)
    def finish(self):
        if not self.v:return
        me=bpy.data.meshes.new(self.label)
        me.from_pydata(self.v,[],self.f)
        for key in self.materials:me.materials.append(M[key])
        me.polygons.foreach_set('material_index',self.idx)
        me.update()
        ob=bpy.data.objects.new(self.label,me)
        self.collection.objects.link(ob)
        ob.location=(self.frame.x,self.frame.y,0)
        ob.rotation_euler[2]=self.frame.ang
        stats['triangles']+=sum(len(q)-2 for q in self.f)
        stats['meshes']+=1
        return ob

def word(frame,c,title,text,x,y,z,h,m='type',angle=0):
    data=bpy.data.curves.new(title,'FONT')
    data.body=text;data.size=h;data.align_x='CENTER';data.align_y='CENTER'
    data.extrude=.0032;data.resolution_u=10;data.materials.append(M[m])
    if h>.6:
        data.bevel_depth=.0011;data.bevel_resolution=1
    ob=bpy.data.objects.new(title,data);c.objects.link(ob)
    ob.location=(*frame.xy(x,y),z);ob.rotation_euler=(pi/2,0,frame.ang+angle)
    return ob

def area(frame,collection,title,x,y,z,size,power,white=False):
    data=bpy.data.lights.new(title,'AREA')
    data.shape='RECTANGLE';data.size=size;data.size_y=.65
    data.color=(.827,.916,1.) if white else (1.,.813,.604)
    data.energy=power
    ob=bpy.data.objects.new(title,data);collection.objects.link(ob)
    ob.location=(*frame.xy(x,y),z)
    ob.rotation_euler.z=frame.ang
    stats['lights']+=1
    return ob

def _plates(west,east):
    # The footprint of the grass/road underlay is independent of the buildings.
    # Cut both underlying meshes too, so B1 flights are genuinely traversable.
    def one(group,fragment):
        c=next(q for q in bpy.context.scene.collection.children if q.name.startswith(group+'  '))
        return next(q for q in c.objects if fragment in q.name and q.type=='MESH')
    for k,frame in (('01',west),('02',east)):
        for number,h in enumerate(heights[1:-1],1):
            ob=one(k,'F%02d  |  楼板'%number)
            q=_pierce(ob,h,.30,frame.holes())
            if number==1:frame.floor=[frame.inverse(x,y) for x,y in q]
        old=one(k,'地库与柱网').data
        frame.rim=[]
        for i in range(10*len(frame.floor),len(old.vertices),8):
            pts=[v.co for v in old.vertices[i:i+8]]
            if len(pts)==8:
                cx=sum(p.x for p in pts)/8;cy=sum(p.y for p in pts)/8
                frame.rim.append(frame.inverse(cx,cy))
    holes=west.holes()+east.holes()
    _pierce(one('06','路网  |  喻家湖东路'),-.012,.096,holes)
    _pierce(one('05','溪岸  |  卵石护坡'),-.07,0.,holes)

def level_tag(i):
    return 'B1' if i==0 else '%02d'%i

def _guard(m,p,q,h=.995):
    # Vertical infill bars, welded shoe, steel rail and a continuous wood cap.
    x,y,z=p;u,v,b=q
    assert abs(b-z)<.002
    width=math.hypot(u-x,v-y)
    T=m.tube
    T('charcoal',(x,y,z+.108),(u,v,z+.108),.023)
    T('charcoal',(x,y,z+h-.13),(u,v,z+h-.13),.021)
    T('wood',(x,y,z+h),(u,v,z+h),.041,10)
    n=max(2,math.ceil(width/.112))
    for j in range(n+1):
        t=j/n;px=x+t*(u-x);py=y+t*(v-y)
        strong=j in (0,n) or j%7==0
        T('charcoal',(px,py,z+(.0 if strong else .096)),(px,py,z+h-(0 if strong else .12)),.025 if strong else .012,6)

def _flight(m,z0,z1,n,up):
    """One concrete folded plate with explicit treads, risers and nosings."""
    front,rear=4.24,8.445
    x=rear if up else front
    direction=-1 if up else 1
    y=.851 if up else -.851
    edge=.773
    run=rear-front;rise=(z1-z0)/n;step=run/(n-1)
    B=m.box;T=m.tube
    # A sealed folded section. The two strings terminate on the landings.
    section=[(x,z0-.142 if z0>heights[0]+.01 else z0)]
    for j in range(n-1):
        h=z0+(j+1)*rise
        tx=x+direction*j*step
        section.extend([(tx,h-.022),(tx+direction*step,h-.022)])
        B('tile',tx+direction*step*.5,y,h-.022,step,1.546,.022)
        B('rubber',tx+direction*.05,y,h+.0003,.049,1.481,.0023)
        B('bronze' if j%6 else 'ochre',tx+direction*.005,y,h-.024,.015,1.538,.026)
    section.append((x+direction*run,z1-.289))
    nr=len(section)
    pts=[(q,b,h) for b in (y-edge,y+edge) for q,h in section]
    # Cap each side with triangles; keep the sloping soffit planar.
    tris=geometry.tessellate_polygon([[Vector((a,b,0)) for a,b in section]])
    f=[]
    for a,b,c in tris:
        if signed([section[a],section[b],section[c]])<0:b,c=c,b
        f.extend([(a,b,c),(a+nr,c+nr,b+nr)])
    for a,b in loop(list(range(nr))):
        f.append((a,b,b+nr,a+nr) if direction==1 else (b,a,a+nr,b+nr))
    m.put('grey',pts,f)
    # Handrail height follows the pitch line measured at the nosing.
    y_inner=.135 if up else -.135
    y_outer=1.524 if up else -1.524
    def railheight(t):return z0+rise+t*(z1-z0-rise)+.986
    for v in [y_inner,y_outer]:
        for offset,r,mkey in [(0,.041,'wood'),(-.109,.019,'rail')]:
            T(mkey,(x,v,railheight(0)+offset),(x+direction*run,v,railheight(1)+offset),r,10)
        if v==y_inner:
            T('charcoal',(x,v,railheight(0)-.86),(x+direction*run,v,railheight(1)-.86),.017,7)
            for j in range(n-1):
                for k in range(3):
                    t=(j+(k+.5)/3)/(n-1);tx=x+t*run*direction
                    strong=k==0 and (j%2==0 or j==n-2)
                    if strong:
                        z=z0+(j+1)*rise
                        B('rail',tx,v,z,.094,.095,.015)
                    else:z=railheight(t)-.875
                    T('charcoal',(tx,v,z),(tx,v,railheight(t)-(0 if strong else .102)),.024 if strong else .012,7)
        else:
            for k in range(5):
                t=(k+.5)/5;tx=x+t*run*direction;h=railheight(t)
                T('rail',(tx,v,h-.19),(tx,v,h),.023)
                T('rail',(tx,v,h-.18),(tx,math.copysign(1.646,v),h-.18),.023)
    stats['risers']+=n
    return rise

def _stair(frame,collection,i,z,top):
    tag=frame.label+' · '+level_tag(i)
    m=Model(frame,collection,tag+'  |  折返楼梯 · 栏杆与休息台')
    B=m.box;T=m.tube
    if i<8:
        half=(z+top)*.5
        n=max(12,round((top-z)/.33))
        B('grey',9.3125,0.,half-.272,1.735,3.26,.248)
        B('tile',9.3125,0.,half-.024,1.735,3.26,.024)
        r=_flight(m,z,half,n,False)
        _flight(m,half,top,n,True)
        T('wood',(8.445,-.135,half+.986),(8.445,.135,half+.986+r),.041,10)
        # Corner returns along the enclosed side of the intermediate landing.
        for s in (-1,1):
            h=half+.986+(r if s>0 else 0.)
            T('wood',(8.445,s*1.524,h),(10.049,s*1.524,h),.041,10)
            T('rail',(9.822,1.638*s,h-.11),(9.822,1.524*s,h-.11),.023)
            T('rail',(9.822,1.524*s,h-.11),(9.822,1.524*s,h),.023)
        T('wood',(10.049,-1.524,half+.986),(10.049,1.524,half+.986+r),.041,10)
        # No overhead obstruction on the first tread of the next flight.
        B('charcoal',10.135,.0,half+1.84,.084,1.92,.159)
        B('lamp',10.085,.0,half+1.855,.027,1.73,.123)
        stats['flights']+=2
        if i>0:T('wood',(4.24,.135,z+.986),(4.24,-.135,z+.986+r),.041,10)
        else:
            B('wall',6.35,.847,z,4.22,1.568,1.77)
            B('charcoal',4.201,.848,z+.07,.075,1.56,1.72)
            for j in range(9):B('wood',4.158,.185+j*.166,z+.12,.037,.064,1.58)
    else:
        _guard(m,(4.188,-1.594,z),(4.188,.048,z),1.123)
        T('wood',(4.188,.048,z+1.123),(4.24,.135,z+.986),.039,10)
    m.finish()

def _shaft(frame,collection,i,z,top):
    # The upper slab is 0.30 m thick, while the basement ceiling has its
    # own underside at -0.26 m. Shaft returns follow the void boundary.
    ceiling=top-.30 if i>0 else -.260
    h=ceiling-z
    tag=frame.label+' · '+level_tag(i)
    m=Model(frame,collection,tag+'  |  电梯井道 · 防护门套')
    B=m.box
    # Shaft shell and divider, abutting the slab with no face through an opening.
    B('wall',-2.531,-.012,z,.23,2.705,h)
    B('wall',2.531,-.012,z,.23,2.705,h)
    B('concrete',0,-.012,z,.22,2.705,h)
    B('wall',0,1.447,z,5.294,.214,h)
    B('grey',0,1.58,z,5.291,.063,.13)
    B('bronze',0,1.561,z+1.17,5.292,.044,.031)
    # Both shaft entries have a structural lintel and closed landing doors
    # except where an actual cabin floor meets the sill.
    B('wall',0,-1.478,z+2.41,5.292,.232,h-2.41)
    for x,w in [(-2.258,.776),(0.,1.31),(2.258,.776)]:
        B('wall',x,-1.477,z,w,.23,2.41)
    for s in (-1,1):
        center=s*1.263
        parked=(s==-1 and i==1) or (s==1 and i==4)
        B('charcoal',center,-1.495,z+2.303,1.326,.249,.122)
        B('rail',center,-1.514,z,1.326,.25,.027)
        B('rubber',center,-1.536,z+.026,1.264,.032,.004)
        for side in (-1,1):
            B('inox',center+side*.626,-1.546,z,.107,.189,2.345)
            B('rail',center+side*.678,-1.642,z,.056,.058,2.4)
            B('rail',center+side*.554,-1.486,z+.024,.034,.144,2.30)
            if not parked:
                B('inox',center+side*.273,-1.509,z+.026,.544,.052,2.292)
                B('charcoal',center+side*.009,-1.539,z+.028,.016,.039,2.266)
                B('rail',center+side*.522,-1.537,z+.046,.021,.026,2.252)
            else:
                B('inox',center+side*.815,-1.314,z+.045,.532,.057,2.251)
        B('rail',center,-1.618,z+2.325,1.42,.124,.085)
        B('limestone',center,-1.61,z+2.413,1.766,.068,.455)
        B('charcoal',center,-1.661,z+2.498,.552,.049,.232)
        word(frame,collection,tag+' · 到层数字',level_tag(i),center,-1.694,z+2.618,.222,'amber')
        for q in range(2):
            B('bronze',center,-1.658,z+2.414+q*.43,1.758,.059,.026)
        B('rail',center,-1.235,z+.016,1.124,.27,.015)
        for side in (-1,1):
            B('charcoal',center+1.077*side,.211,z,.089,.156,h)
            B('rail',center+1.04*side,.211,z,.053,.078,h)
        if parked:
            cab=Model(frame,collection,tag+'  |  停靠轿厢 '+str(1 if s<0 else 2))
            cb=cab.box
            cb('charcoal',center,.008,z-.149,1.988,2.303,.172)
            cb('tile',center,.008,z+.023,1.941,2.269,.018)
            for side in (-1,1):
                cb('rail',center+side*.948,0,z+.032,.086,2.307,2.49)
                cb('wood',center+side*.897,0,z+.182,.024,2.12,.988)
                cb('bronze',center+side*.844,.06,z+.934,.074,1.98,.055)
                cb('rail',center+side*.757,-1.133,z+.038,.411,.082,2.487)
                cb('charcoal',center+side*.672,-1.077,z+1.006,.163,.064,.813)
                for k in range(9):
                    cb('lamp' if k==i else 'inox',center+side*.672,-1.041,z+1.044+k*.08,.059,.018,.044)
            cb('inox',center,1.135,z+.013,1.823,.08,2.48)
            cb('rail',center,1.057,z+1.082,1.68,.1,.058)
            cb('charcoal',center,-.003,z+2.463,1.988,2.289,.102)
            cb('lamp',center,-.008,z+2.427,1.571,1.893,.041)
            car=cab.finish();car['停靠楼层']=level_tag(i)
            stats['cars']+=1
    # Call station with two illuminated tactile buttons.
    B('inox',0,-1.65,z+.85,.224,.094,.678)
    for j in range(2):
        h0=z+1.049+j*.218
        m.tube('charcoal',(0,-1.67,h0),(0,-1.724,h0),.062,16)
        m.tube('amber' if j==1 else 'rail',(0,-1.721,h0),(0,-1.735,h0),.049,16)
        m.quad('charcoal',[(-.024,-1.736,h0+(.016 if j==0 else -.016)),(.024,-1.736,h0+(.016 if j==0 else -.016)),(0,-1.736,h0+(-.021 if j==0 else .021))])
    for x in (-2.291,-.421,.421,2.291):
        B('limestone',x,-1.621,z,.363,.06,2.88)
    for x in (-2.58,2.58):
        B('bronze',x,-1.598,z,.095,.162,h)
        B('lamp',x,-1.683,z+.192,.029,.023,h-.42)
    if i==0:
        # B1 has no lift access below its finished floor in this art scene.
        for x in (-1.263,1.263):
            B('charcoal',x,0,z+.004,2.278,2.628,.04)
    m.finish()
    stats['landings']+=2

def _lobby(frame,c,i,z,top):
    tag=frame.label+' · '+level_tag(i)
    ceiling=top-.30 if i>0 else -.26
    h=ceiling-z
    key=frame.k
    m=Model(frame,c,tag+'  |  梯间出入口 · 候梯厅')
    B=m.box
    # The stair enclosure is opaque on three sides. The fourth side contains
    # a 1.40 m portal opening onto an uninterrupted level landing.
    B('wall',6.523,1.741,z,7.756,.222,h)
    B('wall',10.29,0,z,.22,3.26,h)
    B('wall',2.736,.0,z,.179,3.26,h)
    B('wall',7.324,-1.739,z,6.152,.218,h)
    B('wall',2.734,-1.739,z,.176,.218,h)
    B('wall',3.535,-1.739,z+2.51,1.427,.218,h-2.51)
    for t in (2.826,4.238):
        B('charcoal',t,-1.753,z,.082,.272,2.487)
        B('bronze',t,-1.903,z+.02,.107,.047,2.488)
    B('charcoal',3.531,-1.748,z+2.429,1.47,.286,.081)
    B('lamp',3.531,-1.781,z+2.393,1.169,.122,.041)
    B('charcoal',3.531,-1.891,z+2.615,.996,.122,.335)
    B('green',3.531,-1.957,z+2.648,.926,.034,.271)
    word(frame,c,tag+' · 入口标记','STAIR',3.53,-1.987,z+2.779,.183)
    B('concrete',10.158,.0,z+.088,.047,3.258,.13)
    B('grey',6.46,1.891,z,7.62,.079,.17)
    B('grey',7.327,-1.885,z,6.092,.076,.181)
    B('bronze',6.481,1.868,z+1.086,7.64,.04,.032)
    # Stone return and a wall-mounted floor index.
    for j in range(8):
        x=4.664+j*.758
        B('limestone',x,-1.88,z+.171,.743,.067,2.787)
    B(key,5.217,-1.971,z+.02,1.665,.109,2.922)
    B('bronze',4.378,-1.997,z+.035,.047,.146,2.884)
    B('bronze',6.058,-1.997,z+.035,.047,.146,2.884)
    word(frame,c,tag+' · 分区','WEST' if key=='W' else 'EAST',5.213,-2.041,z+2.369,.222)
    word(frame,c,tag+' · 楼层',level_tag(i),5.211,-2.044,z+1.633,1.013)
    word(frame,c,tag+' · 区域号','SOUTH   /   '+key,5.218,-2.046,z+.964,.138)
    B('type',5.218,-2.036,z+2.107,1.063,.019,.018)
    # Vertical oak slats return behind the public bench.
    for j in range(30):
        x=6.239+j*.133
        B('wood',x,-1.966,z+.191,.099,.114,2.728)
    if i:
        B('wood',8.24,-2.281,z+.417,3.19,.584,.078)
        for x in (6.879,9.591):
            B('charcoal',x,-2.268,z+.015,.134,.486,.408)
            B('rail',x,-2.265,z+.009,.264,.517,.052)
        B('bronze',8.24,-2.571,z+.396,3.19,.013,.036)
    else:
        B('charcoal',8.213,-2.095,z+.44,2.88,.13,1.62)
        B(key,8.213,-2.174,z+.516,2.75,.052,1.48)
        word(frame,c,tag+' · 停车指引','P   /   '+key,8.21,-2.213,z+1.426,.71)
        word(frame,c,tag+' · 停车指引','UNDERGROUND',8.21,-2.21,z+.829,.178)
    # Jointed floor inset and the direction strip approach the two lifts.
    B('charcoal',3.803,-3.547,z+.0008,13.09,3.072,.006)
    for j in range(13):
        for k in range(3):
            B('tile',3.803+(j-6)*1.005,-3.547+(k-1)*1.014,z+.005,1.000,1.009,.009)
    B(key,3.803,-5.013,z+.014,13.02,.092,.004)
    B('bronze',3.803,-4.949,z+.014,13.02,.018,.005)
    for x in (-1.26,1.26,3.532):
        for ax in range(7):
            for v in range(3):
                B('ochre',x+(ax-3)*.079,-2.22-.069*v,z+.014,.042,.042,.008)
    # Suspended ceiling locally covers the lobby, never the floor openings.
    hs=min(h-.22,3.24)
    B('wall',3.71,-3.442,z+hs,13.29,3.167,.122)
    for x in [-2.531,.18,3.508,6.381,9.94]:
        for y in (-2.226,-4.771):
            B('rail',x,y,z+hs+.116,.065,.065,h-hs-.116)
    for j in range(6):
        B('wood',3.71,-4.436-j*.103,z+hs-.095,13.274,.067,.096)
    for j in range(3):
        x=-.631+4.33*j
        B('charcoal',x,-2.887,z+hs-.078,4.207,.157,.079)
        B('lamp',x,-2.884,z+hs-.096,4.125,.118,.026)
    # A recessed backlit date plaque and direction marks on the stair landings.
    B(key,3.518,1.596,z+.57,1.038,.071,1.88)
    word(frame,c,tag+' · 步梯层号',level_tag(i),3.518,1.543,z+1.664,.671)
    word(frame,c,tag+' · 步梯方向','LOBBY',3.518,1.544,z+1.097,.161)
    m.finish()
    area(frame,c,tag+' · 候梯厅洗墙',2.98,-3.106,z+hs-.148,10.05,201.5)
    if i<8:area(frame,c,tag+' · 梯间柔光',9.437,.0,(z+top)*.5+1.723,1.06,49.1,True)
    stats['portals']+=1

def _levels(frame,root):
    for i,z in enumerate(heights[:-1]):
        top=heights[i+1]
        title='B1' if i==0 else 'F%02d'%i
        c=section(frame.label+'  '+title+'   |   核心筒',root)
        c['标高 m']=z
        c['层间高度 m']=round(top-z,3)
        _shaft(frame,c,i,z,top)
        _stair(frame,c,i,z,top)
        _lobby(frame,c,i,z,top)

def _support(frame,c):
    R=frame
    m=Model(R,c,R.label+' · B1  |  独立承台 · 支撑框架')
    deck=Model(R,c,R.label+' · B1  |  地库顶板 · 深灰面层')
    # The low roof covers the ground layers. The three openings continue up
    # through the slab, turf, plaza and F1 deck, without changing the perimeter.
    deck.slab('concrete',[R.floor]+R.holes(False),-.128,.132)
    deck.slab('garage',[R.floor],-4.146,.007)
    deck.finish()
    B=m.box
    def fits(x,y,r):
        return all(inside(x+dx,y+dy,R.floor) for dx in (-r,r) for dy in (-r,r))
    # Add low foundations under the existing perimeter supports too.
    for x,y in R.rim:
        if fits(x,y,1.08):
            B('concrete',x,y,-5.12,2.08,2.08,.61)
            stats['pads']+=1
    cols=[]
    def pier(x,y,angle=0,parking=False):
        if not fits(x,y,1.23):return False
        if min((math.hypot(u-x,v-y) for u,v in R.rim+cols),default=10)<2.84:return False
        if -4.1<x<11.67 and -6.49<y<2.93:return False
        cols.append((x,y))
        B('concrete',x,y,-5.25,2.29,2.29,.73,angle)
        B('grey',x,y,-4.146,.73,.73,.237,angle)
        B('concrete',x,y,-3.913,.582,.582,3.653,angle)
        B('concrete',x,y,-.874,1.07,1.07,.61,angle)
        B('charcoal',x,y,-3.926,.62,.62,.733,angle)
        B(R.k,x,y,-2.414,.60,.60,.51,angle)
        if parking:
            B('ochre',x,y,-3.225,.63,.63,.16,angle)
            for i in (.14,.35):B('ochre',x,y,-3.957+i,.635,.635,.09,angle)
            B('marks',x,y,-1.931,.607,.607,.078,angle)
        stats['piers']+=1;stats['pads']+=1
        return True
    def beam(p,q):
        x=(p[0]+q[0])*.5;y=(p[1]+q[1])*.5
        a=math.atan2(q[1]-p[1],q[0]-p[0]);L=math.dist(p,q)
        if not all(fits(p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),.36) for t in (.04,.5,.96)):return
        B('concrete',x,y,-.799,L+.01,.419,.538,a)
        B('grey',x,y,-.831,L+.053,.374,.034,a)
    # The southern two rows flank the parking aisle. Neither row crosses it.
    L=13.20
    yl,yh=(-1.64,5.56) if R.k=='W' else (-4.12,2.54)
    for j in range(6):
        x=L+j*9
        for y in (yl,yh):
            if pier(x,y,parking=True) and j:
                beam((x-9,y),(x,y))
        beam((x,yl),(x,yh))
    def run(points,angle):
        prior=None
        for p in points:
            if pier(*p,angle):
                if prior and math.dist(p,prior)<13:beam(prior,p)
                prior=p
    def worldrow(y):
        return [R.inverse(x,y) for x in (-81,-72,-63,-54,-45,-36,-27)]
    if R.k=='W':
        for i in (38.72,47.21):run(worldrow(i),-R.ang)
        for x in (-81,-72,-63,-54,-45,-36,-27):
            beam(R.inverse(x,38.72),R.inverse(x,47.21))
        run([R.inverse(-26.6,y) for y in (-19.,-10.,-1.,8.,17.,26.,35.)],-R.ang)
    else:
        a=radians(20.30)
        def eastnorth(t,d):return R.inverse(6.85+t*cos(a)+d*sin(a),57.1+t*sin(a)-d*cos(a))
        for v in (7.25,14.47):
            run([eastnorth(t,v) for t in (11,20,29,38,47,56)],a-R.ang)
        for t in (11,20,29,38,47,56):
            beam(eastnorth(t,7.25),eastnorth(t,14.47))
        run([R.inverse(23.27-y*.18,y) for y in (-18.,-9.,0.,9.,18.,27.,36.,45.)],radians(10)-R.ang)
    m.finish()

def _lift_lobby_b1(frame,c):
    m=Model(frame,c,frame.label+' · B1  |  地库步行区 · 折板灯箱')
    B=m.box
    # Short pedestals protect the exposed corner of the lobby, leaving both
    # stairs and elevator doors accessible to the marked pedestrian route.
    for j in range(6):
        x=-1.94+j*2.19
        if abs(x-3.54)<1.16:continue
        B('grey',x,-5.22,-4.142,.381,.381,.112)
        m.tube('rail',(x,-5.22,-4.03),(x,-5.22,-3.29),.13,12)
        m.tube('ochre',(x,-5.22,-3.49),(x,-5.22,-3.36),.134,12)
    B(frame.k,5.4,-6.491,-4.145,16.6,2.041,.006)
    for side in (-1,1):
        B('marks',5.4,-6.49+side*.923,-4.139,16.6,.082,.004)
    for t in range(14):
        B('marks',11.76,-5.967+t*.832,-4.143,1.72,.349,.006)
    for x in (-2.517,9.61):
        B('charcoal',x,-5.603,-1.493,2.887,.18,.623)
        for s in (-1,1):B('inox',x+s*.954,-5.604,-.871,.075,.067,.613)
        word(frame,c,frame.label+' · B1 车行导视','LIFT    /    '+frame.k,x,-5.705,-1.17,.358)
    m.finish()

def _garage(frame,c):
    m=Model(frame,c,frame.label+' · B1  |  车位 · 车挡与引导标线')
    B=m.box;T=m.tube
    origin=13.20
    yl,yh=(-1.64,5.56) if frame.k=='W' else (-4.12,2.54)
    pavement=-4.145
    centre=(yl+yh)*.5
    depth=5.08 if frame.k=='W' else 4.957
    slots=[]
    for j in range(5):
        x=origin+j*9
        for sign,y in ((-1,yl),(1,yh)):
            parallel=(frame.k=='E' and sign<0)
            n=1 if parallel else 3
            w=7.65/n if parallel else 8.04/n
            D=2.78 if parallel else depth
            group_x=x+4.5
            yy=y+sign*(.15+D/2)
            B('marks',group_x,y+sign*(D+.15),pavement,w*n+.08,.079,.005)
            for k in range(n+1):
                xx=group_x+w*(k-n*.5)
                B('marks',xx,yy,pavement,.079,D,.005)
            for k in range(n):
                xx=group_x+w*(k+.5-n*.5)
                slots.append((xx,yy,w,D))
                stats['parking']+=1
                for side in (-1,1):
                    B('marks',xx+side*(w*.5-.188),y+sign*.167,pavement,.354,.08,.006)
                    if not parallel:
                        ty=y+sign*(D-.691)
                        B('rubber',xx+side*.72,ty,pavement,.573,.169,.123)
                        for q in (-1,1):
                            B('ochre',xx+side*.72+.148*q,ty,pavement+.119,.103,.166,.013)
                if parallel:B('ochre',xx+3.42,yy,pavement,.134,2.37,.012)
            if j==0 and sign>0:
                # Informational wall strip for charging spaces.
                for k in range(n):
                    tx=group_x+w*(k+.5-n*.5)
                    B('green',tx,yy,pavement,w-.27,1.93,.004)
                    B('marks',tx,yy,pavement+.004,.45,.67,.004)
                    B('green',tx,yy,pavement+.008,.34,.55,.004)
                    for s in (-1,1):B('marks',tx+.105*s,yy-.396,pavement+.004,.051,.128,.004)
        # Ceiling-mounted numbering, independently editable as curve objects.
        number=frame.k+'  |  '+str(1+3*j).zfill(2)+' - '+str(3+3*j).zfill(2)
        B('charcoal',x+4.5,yh-.246,-1.546,3.236,.176,.598)
        B(frame.k,x+3.206,yh-.35,-1.541,.59,.05,.587)
        for s in (-1,1):
            B('rail',x+4.5+1.236*s,yh-.246,-.95,.061,.062,.691)
        word(frame,c,frame.label+' · 车位号 '+str(j+1),number,x+4.5,yh-.389,-1.23,.39)
        for v in (yl+.995,yh-.977):
            B('rail',x+4.50,v,-.898,5.4,.202,.097)
            B('hall',x+4.50,v,-.94,5.25,.147,.048)
            for z in (-2,2):B('charcoal',x+4.50+z,v,-.807,.048,.049,.55)
        area(frame,c,frame.label+' · 地库照明 '+str(j+1),x+4.5,centre,-.94,6.0,302.,True)
        # Arrows are individual filled polygons so their silhouettes remain
        # legible in wireframe and the material preview.
        if j%2==1:
            for sign in (-1,1):
                ay=centre+sign*1.43;ax=x+4.5
                pts=[(-1.27,-.15),(.33,-.15),(.33,-.51),(1.3,0),(.33,.51),(.33,.15),(-1.27,.15)]
                m.quad('marks',[(ax+sign*u,ay+sign*v,pavement+.007) for u,v in pts])
    for i in range(10):B('ochre',14.35+4.5*i,centre,pavement,2.14,.124,.007)
    for i in (-1,1):B('marks',36.,centre+i*(yh-yl-.86)*.5,pavement,44.1,.097,.006)
    # Structural bay terminates within the site model. The closed shutters are
    # a scenic boundary only; no speculative surface ramp cuts the exterior.
    gate=61.21 if frame.k=='W' else 60.03
    for s in (-1,1):
        B('concrete',gate,centre+s*3.16,pavement,.524,.452,3.884)
        B('charcoal',gate-.278,centre+s*3.04,pavement,.111,.172,2.923)
        B('ochre',gate-.346,centre+s*3.042,pavement+.31,.038,.143,.782)
    B('concrete',gate,centre,-1.292,.518,6.36,1.034)
    B('inox',gate,centre,pavement,.161,5.98,2.863)
    for j in range(22):B('rail',gate-.092,centre,pavement+j*.13,.043,5.97,.021)
    B('charcoal',gate-.29,centre,-1.206,.162,4.38,.629)
    word(frame,c,frame.label+' · B1 车库标识','P   /   '+frame.k+'     B1',gate-.39,centre,-.87,.477,angle=-pi/2)
    m.finish()
    return slots

def _vehicle(frame,collection,xy,a,variant,colour,number):
    # Complete, original car meshes. Each can be repositioned as a single
    # object within its bay, independently of the street-traffic animation.
    mesh=Model(frame,collection,frame.label+' · B1 停车位 %02d'%number)
    B=mesh.box;T=mesh.tube
    body='auto'+str(colour)
    long=(2.108,2.187,2.003)[variant]
    width=(.849,.883,.864)[variant]
    roof=(1.453,1.623,1.486)[variant]
    r=(.312,.334,.31)[variant]
    def loft(samples,keys):
        verts=[];faces=[]
        for i,pts in enumerate(samples):
            verts.extend(pts)
            if i==0:continue
            n=len(pts)
            for j in range(n):
                u=(i-1)*n+j;v=(i-1)*n+(j+1)%n
                faces.append((u,v,v+n,u+n))
        mesh.put(keys,verts,faces+[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    samples=[]
    for t,k,h in [(-1,.831,.789),(-.977,.916,.877),(-.891,.98,.906),
                  (-.687,1.,.947),(-.401,1.017,.927),(.18,1.01,.882),(.58,1.,.831),
                  (.794,.98,.814),(.958,.908,.732),(1.,.78,.621)]:
        x=long*t;w=width*k
        samples.append([(x,-w*.91,.167),(x,w*.91,.167),(x,w,.327),(x,w,.66 if h>.70 else .527),
                        (x,w*.92,h-.071),(x,w*.81,h),(x,-w*.81,h),(x,-w*.92,h-.071),
                        (x,-w,.66 if h>.70 else .527),(x,-w,.333)])
    loft(samples,body)
    smooth_count=len(mesh.f)-2
    tail=(-.786,-.938,-.902)[variant]
    rear=(-.433,-.657,-.593)[variant]
    windows=[]
    spine=[(tail,.741,.891),((tail+rear)/2,.729,(.891+roof)*.5),(rear,.694,roof-.069),
           (rear+.142,.674,roof-.009),(.012,.669,roof),(.203,.684,roof-.062),(.517,.736,.798)]
    for t,w,h in spine:
        x=long*t
        windows.append([(x,-w-.067,.726),(x,w+.067,.726),(x,w,h-.064),(x,w-.062,h),
                        (x,-w+.062,h),(x,-w,h-.064)])
    loft(windows,'tint')
    for (t,w,h),(t2,w2,h2) in zip(spine[2:-2],spine[3:-1]):
        mesh.quad(body,[(t*long,-w*.95,h+.008),(t2*long,-w2*.95,h2+.008),
                        (t2*long,w2*.95,h2+.008),(t*long,w*.95,h+.008)])
    for side in (-1,1):
        for t,w,h in (spine[2],spine[4],spine[5]):
            T(body if t!=spine[4][0] else 'charcoal',(t*long,side*(w+.091),.812),(t*long,side*w,h-.016),.061,6)
        for (t,w,h),(q,ww,rh) in zip(spine,spine[1:]):
            T(body,(t*long,side*(w-.047),h-.003),(q*long,side*(ww-.047),rh-.003),.037,6)
            T('rail',(t*long,side*(w+.069),.818),(q*long,side*(ww+.069),.818),.014,6)
        for t in (-.751,.184):
            B('rail',t,side*(width+.016),.721,.16,.045,.045)
        B('charcoal',.016,side*(width+.01),.239,1.77,.038,.069)
        B('charcoal',.009,side*(width+.017),.285,.011,.013,.514)
        T('charcoal',(.729,side*.753,.84),(.645,side*.915,.963),.033)
        B(body,.643,side*.947,.944,.163,.197,.083)
        B('lens',.543,side*.947,.949,.038,.172,.061)
        for x in (-1.29,1.288):
            # Recessed sidewall, annulus, hub and six split spokes.
            T('rubber',(x,side*(width-.166),r),(x,side*(width+.053),r),r,24)
            T('charcoal',(x,side*(width+.052),r),(x,side*(width+.061),r),r*.766,20)
            T('rail',(x,side*(width+.061),r),(x,side*(width+.066),r),r*.598,20)
            T('rubber',(x,side*(width+.068),r),(x,side*(width+.072),r),r*.531,20)
            for j in range(6):
                u=tau*j/6
                T('lens',(x,side*(width+.078),r),(x+.177*cos(u),side*(width+.078),r+.177*sin(u)),.022,6)
            T('inox',(x,side*(width+.066),r),(x,side*(width+.097),r),.064,12)
            # Wheel-arch lip follows the tyre rather than a rectangular cutout.
            for j in range(12):
                u=pi*j/12;v=pi*(j+1)/12
                T(body,(x+(r+.038)*cos(u),side*(width+.036),r+(r+.038)*sin(u)),
                       (x+(r+.038)*cos(v),side*(width+.036),r+(r+.038)*sin(v)),.021,5)
        B('redlens',-long+.003,side*.491,.628,.073,.386,.112)
        B('lens',long-.006,side*.501,.525,.11,.413,.085)
        B('lamp',long+.048,side*.496,.557,.015,.321,.019)
        B('rubber',long-.012,side*.527,.348,.08,.19,.109)
    B('rubber',long+.018,0,.293,.044,.729,.201)
    B('charcoal',-long+.019,0,.261,.074,1.218,.106)
    for side in (-1,1):
        B('blue',side*(long+.045),0,.421,.045,.398,.117)
        B('rail',side*(long+.046),0,.611,.031,.063,.043)
    ob=mesh.finish()
    for p in ob.data.polygons[:smooth_count]:p.use_smooth=True
    ob.location=(*frame.xy(*xy),-4.145);ob.rotation_euler[2]+=a
    ob['镜头用途']='B1 停车区静态车辆'
    stats['vehicles']+=1

def _vehicles(frame,c,bays):
    # Leave the crosswalk and the first charging spot accessible.
    chosen=[(1,0,3),(5,1,0),(9,0,1),(11,2,2),(13,1,5),(17,2,3),
            (18,1,1),(23,0,0),(26,0,2),(28,2,4)] if frame.k=='W' else [
            (1,0,5),(2,1,2),(4,1,0),(7,2,1),(9,0,0),(12,0,4),(15,0,3),(17,1,2)]
    for index,variant,tint in chosen:
        x,y,w,d=bays[index]
        if w>d:
            a=pi if index%3 else 0
        else:
            y+=(-.16 if y>0 else .16)
            a=-pi/2 if y>0 else pi/2
        if index%5==1:a+=pi
        _vehicle(frame,c,(x,y),a,variant,tint,index+1)

# Local per-wing camera positions; these are independent photographs, never
# inserted into the twelve-shot animation or assigned to the scene camera.
views=(
    ('候梯厅 · 西楼一层','W',(6.22,-4.94,1.99),(2.13,-1.67,1.97),19,1.20),
    ('折返楼梯 · 东楼三层','E',(3.04,-.029,11.62),(8.83,-.05,11.95),18,2.18),
    ('地下停车 · 西楼','W',(11.13,1.51,-2.41),(44.17,3.93,-2.57),22,.95),
    ('轿厢入口 · 西楼一层','W',(-1.37,-4.25,1.88),(-1.28,-.24,1.76),26,1.2),
    ('地库导视 · 东楼','E',(20.11,-1.08,-2.73),(26.22,4.77,-3.05),25,.84),
    ('等候区 · 东楼四层','E',(1.91,-5.24,15.78),(5.19,-1.87,15.827),18,1.15))

def _cameras(root):
    group=section('13C  导览镜头',root)
    for i,(title,k,camera,target,lens,ev) in enumerate(views,1):
        title='13C-%02d  |  '%i+title
        frame=Frame(k)
        data=bpy.data.cameras.new(title)
        data.lens=lens;data.sensor_width=36;data.clip_start=.045;data.clip_end=240.
        data.display_size=.21
        ob=bpy.data.objects.new(title,data)
        group.objects.link(ob)
        ob.location=(*frame.xy(*camera[:2]),camera[2])
        direction=Vector((*frame.xy(*target[:2]),target[2]))-ob.location
        ob.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        data.dof.focus_distance=direction.length
        ob['建议曝光']=float(ev)
        ob['色彩管理']='AgX · Medium High Contrast'
        ob['用途']='非绑定导览镜头，独立静帧；无剪辑标记'
        ob['测试帧']=194
        stats['guide_cameras']+=1

def build():
    """Add two model-space cores to the already open campus, without saving."""
    if bpy.data.collections.get(name):return {'existing':True}
    stats.clear()
    stats.update(cuts=0,meshes=0,triangles=0,risers=0,flights=0,portals=0,
                 landings=0,cars=0,parking=0,piers=0,pads=0,lights=0,vehicles=0,guide_cameras=0)
    frames=[Frame('W'),Frame('E')]
    _plates(*frames)
    M.clear();pigments()
    root=section(name,bpy.context.scene.collection)
    root['说明']='南翼核心筒与地库为功能性美术推演，非竣工测绘。'
    root['层高']='B1 −4.15 m，F01 +0.45 m，F08 +31.05 m，屋面 +35.25 m'
    for frame in frames:
        g=section('13'+frame.k+'  '+frame.label+'楼  |  南翼',root)
        g['电梯基点 m']=[frame.x,frame.y,0.]
        g['平面旋转角度']=math.degrees(frame.ang)
        _levels(frame,g)
        base=section(frame.label+'  B1  |  结构与停车',g)
        _support(frame,base)
        _lift_lobby_b1(frame,base)
        bays=_garage(frame,base)
        _vehicles(frame,section(frame.label+'  B1  |  静态车辆',base),bays)
        base['设计车位']=len(bays)
    _cameras(root)
    for k,v in stats.items():root[k]=v
    print('DEEP CORE',stats,flush=True)
    return dict(stats)
