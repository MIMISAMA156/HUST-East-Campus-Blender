"""Pedestrian, cycle and street furniture kit. Blender 4.5+. Coordinates in metres.
Import this module with the containing folder on sys.path. Everything built lazily.
All data are native meshes, materials, packed textures and keyframes after saving.
"""
from math import pi, sin, cos, sqrt, atan2, radians, tau, hypot
import random, pathlib, math
import bpy
from mathutils import Vector as V, Matrix as M
from array import array
base=pathlib.Path(__file__).resolve().parent/'life'
cache={}
materials={}
collection=None
def group():
    global collection
    if not collection or collection.name not in bpy.data.collections:
        collection=bpy.data.collections.new('街道 | Mobility and campus life')
        bpy.context.scene.collection.children.link(collection)
    return collection
def rgb(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def material(key,h,met=0,rough=.55,coat=0,noise=0,lit=0,path=None):
    if key in materials:return key
    m=bpy.data.materials.new('ST • '+key)
    m.use_nodes=True
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    sh=nodes.get('Principled BSDF'); s=sh.inputs
    s['Base Color'].default_value=m.diffuse_color=rgb(h)
    s['Metallic'].default_value=met;s['Roughness'].default_value=rough
    s['Coat Weight'].default_value=coat;s['Coat Roughness'].default_value=.23
    if lit:
        s['Emission Color'].default_value=rgb(h);s['Emission Strength'].default_value=lit
    if noise:
        tx=nodes.new('ShaderNodeTexCoord');tx.location=(-1000,100)
        n=nodes.new('ShaderNodeTexNoise');n.location=(-610,120);n.inputs['Scale'].default_value=noise;n.inputs['Detail'].default_value=2.1
        vec=tx.outputs['Object']
        if key.startswith('Ash'):
            mp=nodes.new('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.location=(-800,140)
            mp.inputs[1].default_value=(.052,1,1.5);link(vec,mp.inputs[0]);vec=mp.outputs[0]
        link(vec,n.inputs['Vector'])
        ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-350,210)
        a,b=ramp.color_ramp.elements;a.position=.27;b.position=.72
        a.color=tuple(x*(.5 if key.startswith('Ash') else .79) for x in rgb(h)[:3])+(1,)
        b.color=tuple(min(1,x*1.15) for x in rgb(h)[:3])+(1,)
        link(n.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],s['Base Color'])
        bump=nodes.new('ShaderNodeBump');bump.location=(-290,-240)
        bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.001
        link(n.outputs[0],bump.inputs['Height']);link(bump.outputs[0],s['Normal'])
    if path:
        im=nodes.new('ShaderNodeTexImage');im.location=(-420,120)
        im.image=bpy.data.images.load(str(path),check_existing=True)
        if not im.image.packed_file:im.image.pack()
        link(im.outputs[0],s['Base Color'])
    materials[key]=m;return key
def palette():
    if 'Steel' in materials:return
    material('Steel','8D989E',.8,.32)
    material('Alloy','B7C1C1',.85,.25)
    material('Graphite','2F3839',.65,.44,.18,26)
    material('Vinyl','212322',.04,.53,.14)
    material('Tyre','242627',.03,.77)
    material('Cream','E4DECC',.07,.34,.31)
    material('Lens','FFEDD4',.09,.24,.7,lit=.15)
    material('Brake','BE3321',.08,.22,.7)
    material('Indicator','EF9C30',.2,.25,.67)
    material('Mirror','BCD3DD',.95,.08)
    material('Ink','121915',.03,.83)
    material('Jade','23695D',.35,.45,.16)
    material('Canopy','708A92',.28,.35,.38,11)
    material('Reflector','C6C7BC',.36,.27)
    material('Ash cedar','A2734D',.03,.48,.19,65)
    material('Ash honey','BA8354',.03,.49,.2,72)
    material('Ash oil','885436',.03,.48,.19,61)
    material('Blue','255378',.24,.35)
class Geo:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.s=[];self.uv={}
    def face(self,f,m,s=False):
        self.f.append(tuple(f));self.m.append(m);self.s.append(s)
    def rings(self,rings,m,s=True,closed=False,caps=True):
        count=len(rings);n=len(rings[0]);k=len(self.v)
        for r in rings:self.v.extend(r)
        for j in range(count if closed else count-1):
            a=k+j*n;b=k+((j+1)%count)*n
            for i in range(n):
                l=(i+1)%n;self.face((a+i,a+l,b+l,b+i),m,s)
        if caps and not closed:
            self.face(reversed(range(k,k+n)),m);self.face(range(k+(count-1)*n,k+count*n),m)
    def rod(self,a,b,r,m='Graphite',n=8,r2=None,caps=True):
        a=V(a);b=V(b);axis=b-a
        if axis.length<1.e-6:return
        u=axis.orthogonal().normalized();v=axis.normalized().cross(u)
        rim=[u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)]
        self.rings([[p+d*x for d in rim] for p,x in ((a,r),(b,r if r2 is None else r2))],m,caps=caps)
    def path(self,pts,r,m='Graphite',n=7):
        for a,b in zip(pts,pts[1:]):self.rod(a,b,r,m,n)
    def box(self,c,d,m='Graphite',be=0,rx=0,ry=0,rz=0):
        c=V(c);x,y,z=(v*.5 for v in d);be=min(x*.88,y*.88,z*.88,be)
        rot=M.Rotation(rz,3,'Z')@M.Rotation(ry,3,'Y')@M.Rotation(rx,3,'X')
        def ring(a,b,h,t):
            if t>0:p=[(a,-b+t),(a,b-t),(a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t),(-a+t,-b),(a-t,-b)]
            else:p=[(a,-b),(a,b),(-a,b),(-a,-b)]
            return [c+rot@V((i,j,h)) for i,j in p]
        if be:
            self.rings([ring(x-be,y-be,-z,be*.28),ring(x,y,-z+be,be),ring(x,y,z-be,be),ring(x-be,y-be,z,be*.28)],m,False)
        else:self.rings([ring(x,y,-z,0),ring(x,y,z,0)],m,False)
    def ball(self,c,d,m,n=12,bands=7):
        x,y,z=c;a,b,k=d
        self.rings([[(x+a*cos(h)*cos(i*tau/n),y+b*cos(h)*sin(i*tau/n),z+k*sin(h)) for i in range(n)] for h in [-1.5+j*3/bands for j in range(bands+1)]],m)
    def wheel(self,c,r,t,m,n=36,k=7,start=0,end=tau,wide=1):
        x,y,z=c
        closed=abs(end-start-tau)<.0001
        # Wheel plane is XZ. Facing +X. Width is along the axle.
        self.rings([[(x+(r+t*cos(j*tau/k))*cos(a),y+t*wide*sin(j*tau/k),z+(r+t*cos(j*tau/k))*sin(a)) for j in range(k)] for a in [start+i*(end-start)/n for i in range(n if closed else n+1)]],m,closed=closed)
    def poster(self,x,y,z,w,h,m):
        k=len(self.v);self.v.extend([(x+i*w*.5,y,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
        self.uv[len(self.f)]=[(0,0),(1,0),(1,1),(0,1)]
        self.face(range(k,k+4),m)
    def mesh(self,name):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f)
        matids={}
        for key in dict.fromkeys(self.m):
            matids[key]=len(mesh.materials);mesh.materials.append(materials[key])
        mesh.polygons.foreach_set('material_index',array('i',(matids[m] for m in self.m)))
        mesh.polygons.foreach_set('use_smooth',array('b',self.s))
        if self.uv:
            ly=mesh.uv_layers.new()
            for i,uv in self.uv.items():
                for k,j in enumerate(mesh.polygons[i].loop_indices):ly.data[j].uv=uv[k]
        mesh.update();return mesh
def basket(g,x,z,w=.34,l=.29,h=.205,m='Graphite'):
    def v(i,j,t):return (x+i*l*.5*(.79+.21*t),j*w*.5*(.8+.2*t),z+h*t)
    for t in [0,.35,.68,1]:
        g.path([v(i,j,t) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]],.006 if t==1 else .0028,m,5)
    for sign in [-1,1]:
        for a in range(-4,5):
            g.rod(v(sign,a/4,0),v(sign,a/4,1),.0023,m,4)
            if abs(a)<4:g.rod(v(a/4,sign,0),v(a/4,sign,1),.0023,m,4)
    g.box((x,0,z),(l*.79,w*.8,.01),m)
    for side in [-1,1]:
        g.rod((x-.108,side*.079,z),(x-.194,side*.038,z-.035),.008,m)
        g.rod((x-.13,side*.082,z+.143),(x-.2,side*.04,z+.102),.008,m)
def vehicle(g,i,ebike=False):
    coat=['65A8B5','E5B428','B64222','273B4E','9AAB9C','413D3A','DBCAB8','148192'][i%8]
    if ebike:coat=['DBD5C2','A1C7C4','595D6B','AC5B51','30393B','A2AD88','DFAB8B','667888'][i%8]
    c=material(('Scooter ' if ebike else 'Cycle ')+coat,coat,.36,.31,.29)
    b=g.box;r=g.rod;p=g.path;a=g.ball
    R,T,X=(.235,.045,.515) if ebike else (.334,.022,.536)
    for side in [-1,1]:
        x=X*side;hub=(x,0,R)
        g.wheel(hub,R-T,T,'Tyre',40,8)
        g.wheel(hub,R-2*T-.008,.013,'Alloy',40,6,wide=1.55)
        g.wheel(hub,R+(.016 if ebike else .02),.008,c,20,6,.25 if side==1 else .4,2.73 if side==1 else 3.31,wide=6 if ebike else 4.3)
        r((x,-.083,R),(x,.083,R),.065 if ebike else .026,'Steel',14)
        if ebike:r((x,-.066,R),(x,.066,R),.098,'Graphite',22)
        N=5 if ebike else 20
        for j in range(N):
            t=j*tau/N
            r((x,0 if ebike else (-1)**j*.035,R),(x+cos(t)*(R-2*T),0,R+sin(t)*(R-2*T)),.014 if ebike else .00145,'Steel',5,caps=False)
        for sy in [-1,1]:
            r((x,sy*.082,R),(x,sy*.095,R),.012,'Alloy',6)
            r((x,sy*.074,R),(x+(-.7 if side==-1 else -.83)*R,sy*.032,R+R*.72),.0032,'Steel',5)
        if not ebike:b((x+.134,0,R+.104),(.068,.011,.022),'Indicator',.003,ry=.94)
    for sy in [-1,1]:
        r((X,sy*.066,R),(.39,sy*.049,.626 if ebike else .704),.029 if ebike else .013,c,9)
        r((-.52,.061*sy,R),(-.096,sy*.054,.287),.035 if ebike else .013,'Graphite' if ebike else c,8)
        r((-.52,.068*sy,R),(-.192,sy*.031,.702),.022 if ebike else .009,c,8)
    r((.39,0,.608 if ebike else .685),(.3,0,.985),.045 if ebike else .021,c,9)
    r((.306,0,.953),(.297,0,1.05),.024,'Steel')
    if ebike:
        b((-.04,0,.235),(.82,.33,.093),c,.026)
        b((.019,0,.293),(.573,.31,.029),'Vinyl',.011)
        for t in [-1,1]:
            for j in range(4):b((.047,t*(.048+.026*j),.31),(.32,.01,.007),'Tyre')
        b((.338,0,.444),(.164,.301,.441),c,.044,ry=.16)
        b((.337,0,.679),(.146,.239,.213),c,.039,ry=-.126)
        b((-.324,0,.466),(.36,.278,.436),c,.05,ry=.02)
        b((-.341,0,.642),(.418,.294,.103),'Graphite',.042)
        b((-.334,0,.722),(.473,.32,.112),'Vinyl',.05)
        b((-.58,0,.596),(.128,.285,.108),c,.033)
        for ss in [-1,1]:
            r((-.61,ss*.07,.57),(-.66,ss*.07,.516),.006,'Steel')
            r((.341,ss*.038,.741),(.343,0,.756),.009,'Steel')
        b((-.648,0,.61),(.022,.202,.052),'Brake',.009)
        b((-.663,0,.53),(.012,.184,.082),'Jade',.004,ry=-.17)
        b((.316,0,1.034),(.142,.253,.115),c,.034)
        a((.384,0,1.027),(.036,.099,.043),'Lens')
        for s in [-1,1]:
            a((.396,s*.112,.922),(.021,.037,.019),'Indicator')
            p([(.28,s*.152,1.057),(.3,s*.227,1.21),(.256,s*.291,1.23)],.008,'Steel')
            a((.255,s*.299,1.235),(.032,.071,.046),'Graphite')
            a((.234,s*.293,1.235),(.016,.06,.039),'Mirror')
            p([(-.44,s*.158,.661),(-.551,s*.154,.716),(-.616,s*.108,.727),(-.616,0,.727)],.013,'Steel')
            b((-.325,s*.14,.466),(.148,.005,.049),'Steel',.002,ry=-.13)
        basket(g,.538,.641,.355,.315,.263)
    else:
        r((-.079,0,.286),(-.222,0,.799),.021,c)
        r((-.215,0,.768),(-.246,0,.894),.016,'Steel')
        a((-.25,0,.896),(.121,.083,.036),'Vinyl');a((-.158,0,.889),(.077,.038,.024),'Vinyl')
        r((-.076,0,.292),(.382,0,.701),.028,c)
        r((-.194,0,.696 if i%3==0 else .58),(.358,0,.766 if i%3==0 else .623),.017 if i%3==0 else .013,c)
        if i%3:r((.358,0,.623),(.38,0,.697),.022,c)
        r((-.074,-.13,.287),(-.074,.13,.287),.023,'Steel')
        g.wheel((-.074,-.083,.287),.087,.009,'Steel',24,5)
        for s in [-1,1]:
            r((-.074, s*.116,.287),(-.074+s*.1,s*.116,.287+s*.115),.011,'Graphite')
            b((-.074+s*.1,s*.157,.287+s*.115),(.066,.092,.024),'Vinyl',.005)
            r((-.536,-.083,.334+s*.032),(-.074,-.083,.287+s*.086),.004,'Graphite')
            p([(-.545,s*.058,.334),(-.602,s*.069,.733),(-.353,s*.069,.733),(-.218,s*.01,.755)],.007,'Steel')
            r((-.679,s*.069,.733),(-.601,s*.069,.733),.008,'Steel')
        for x in [-.679,-.602,-.485,-.381]:r((x,-.069,.733),(x,.069,.733),.006,'Steel')
        b((-.689,0,.714),(.03,.082,.034),'Brake',.008)
        if i%3!=0:
            basket(g,.531,.744)
            for ss in [-1,1]:
                r((.338,ss*.038,.719),(.372,0,.712),.009,'Graphite')
                r((.331,ss*.04,.846),(.337,0,.846),.008,'Graphite')
        else:
            r((.349,0,.876),(.411,0,.876),.035,'Graphite')
            r((.41,0,.876),(.418,0,.876),.031,'Lens')
        b((.196,-.022,.535),(.091,.012,.023),'Cream',.003,ry=-.73)
    for s in [-1,1]:
        p([(.298,0,1.042),(.321,s*.131,1.045),(.238,s*.228,1.074),(.202,s*.31,1.075)],.013,'Alloy')
        r((.249,s*.208,1.074),(.199,s*.315,1.074),.02,'Vinyl',10)
        r((.253,s*.204,1.07),(.251,s*.299,1.036),.007,'Steel')
        p([(.253,s*.206,1.07),(.277,s*.173,.942),(.295,s*.103,.902),(.299,s*.042,.942)],.0034,'Tyre',5)
    r((-.223,-.066,.244),(-.336,-.201,.011),.012,'Graphite',7)
    b((-.336,-.201,.008),(.049,.032,.016),'Vinyl',.003)
def street(g,kind,i):
    b=g.box;r=g.rod;p=g.path
    if kind=='bench':
        woods=['Ash cedar','Ash honey','Ash oil','Ash cedar','Ash cedar','Ash honey','Ash oil','Ash cedar','Ash honey']
        for s in [-1,1]:
            x=s*.699
            for y in [-.184,.184]:
                b((x,y,.012),(.142,.131,.024),'Graphite',.006)
                b((x,y*.79,.208),(.067,.064,.405),'Graphite',.008,rx=y*.96)
                for side in [-1,1]:r((x+side*.05,y,.017),(x+side*.05,y,.033),.012,'Steel',6)
            b((x,0,.39),(.071,.526,.063),'Graphite',.005)
            b((x,.291,.632),(.067,.045,.52),'Graphite',.005,rx=-.212)
            b((x,-.177,.521),(.039,.043,.21),'Graphite',.007)
            b((x,.035,.626),(.067,.483,.041),'Graphite',.008)
            b((x,.035,.653),(.068,.483,.021),'Ash oil',.005)
        for j in range(5):
            y=(j-2)*.102
            b((0,y,.442),(1.852,.092,.044),woods[(i+j)%9],.006)
            for x in [-.697,.697]:r((x,y,.463),(x,y,.466),.007,'Steel')
        for j in range(4):
            z=.529+.099*j;y=.219+.0213*j
            b((0,y,z),(1.852,.034,.091),woods[(i+j+5)%9],.005,rx=-.212)
            for x in [-.697,.697]:r((x,y-.02,z),(x,y-.012,z),.007,'Steel')
        b((0,.232,.325),(1.438,.041,.033),'Graphite',.005)
    elif kind=='bin':
        for s in [-1,1]:
            x=s*.225;m='Blue' if s==-1 else 'Graphite'
            b((x,0,.358),(.427,.39,.617),m,.019)
            b((x,-.202,.36),(.385,.018,.555),m,.007)
            b((x,0,.69),(.437,.423,.043),'Steel',.009)
            b((x,0,.713),(.367,.34,.012),'Ink',.005)
            t=0 if s==-1 else 1
            mat=material('Waste '+str(t),'F2ECDD',.04,.44,path=base/f'bin{t}.png')
            g.poster(x,-.212,.421,.252,.189,mat)
            r((x+.146,-.216,.59),(x+.146,-.208,.59),.014,'Alloy',10)
        b((0,0,.038),(.932,.431,.076),'Graphite',.013)
        for x in [-.478,.478]:b((x,0,.471),(.062,.393,.942),'Graphite',.015)
        b((0,0,.932),(1.04,.487,.063),'Steel',.013)
        b((0,0,.874),(.922,.37,.065),'Ink',.011)
    elif kind=='lamp':
        r((0,0,.0),(0,0,.12),.174,'Graphite',12,.155)
        r((0,0,.106),(0,0,.41),.135,'Graphite',14,.106)
        r((0,0,.39),(0,0,5.46),.083,'Graphite',16,.047)
        for z in [.41,.62,.75,5.32,5.4]:r((0,0,z),(0,0,z+.023),.094-z*.007,'Steel',16)
        for a in range(4):
            x=.14*cos(a*pi/2);y=.14*sin(a*pi/2);r((x,y,.099),(x,y,.146),.016,'Alloy',6)
        b((.08,0,.943),(.009,.064,.249),'Steel',.003)
        p([(0,0,5.24),(.276,0,5.484),(.565,0,5.573),(1.193,0,5.608)],.043,'Graphite',12)
        r((.013,0,4.99),(.66,0,5.573),.021,'Graphite',9)
        b((1.187,0,5.619),(.717,.303,.096),'Graphite',.032,ry=-.038)
        b((1.259,0,5.566),(.489,.244,.046),'Lens',.018,ry=-.038)
        for j in range(6):b((1.102+j*.054,0,5.678),(.015,.172,.033),'Graphite',.005)
    elif kind=='board':
        for x in [-1.45,1.45]:
            b((x,0,.028),(.23,.305,.056),'Steel',.009)
            b((x,0,1.138),(.087,.13,2.276),'Graphite',.009)
            for dx in [-.08,.08]:
                for dy in [-.106,.106]:r((x+dx,dy,.048),(x+dx,dy,.074),.015,'Alloy',6)
        b((0,0,1.457),(2.88,.102,1.302),'Graphite',.016)
        b((0,-.057,1.456),(2.814,.016,1.247),'Alloy',.006)
        mat=material('Bulletin '+str(i%2),'ECE8D9',.04,.33,.18,path=base/f'poster{i%2}.png')
        g.poster(0,-.066,1.457,2.76,1.213,mat)
        b((0,0,2.251),(3.25,.491,.084),'Graphite',.013,rx=.067)
        for x in [-.69,.69]:b((x,-.072,2.183),(1.27,.039,.029),'Lens',.004)
        for x in [-1.358,1.358]:
            for z in [.88,2.034]:r((x,-.074,z),(x,-.056,z),.009,'Alloy')
    elif kind in ('shelter','rack'):
        # Rear wheel stop beyond the furthest point of bicycle handlebars.
        for x in [-2.88,0,2.88]:
            b((x,.965,.023),(.18,.22,.046),'Steel',.005)
            b((x,.965,.364),(.075,.074,.687),'Steel',.006)
        r((-2.948,.965,.609),(2.948,.965,.609),.035,'Steel',12)
        r((-2.948,.965,.24),(2.948,.965,.24),.025,'Steel',12)
        if kind=='shelter':
            for x in [-2.921,2.921]:
                for y in [.952,-.952]:
                    b((x,y,.036),(.221,.211,.072),'Graphite',.01)
                    b((x,y,1.15),(.105,.104,2.3),'Graphite',.008)
                    r((x,y,1.814),(x,y*.47,2.439),.029,'Steel')
                    r((x,y,1.843),(x*.84,y,2.25),.029,'Steel')
            for y in [-1.064,-.537,0,.537,1.064]:
                b((0,y,2.439-y*y*.176),(6,.049,.059),'Graphite',.005)
            for i in range(9):
                x=-2.952+i*.738
                for j in range(8):
                    y=-1.05+.30*j;z=2.465-y*y*.176
                    b((x,y,z),(.043,.314*sqrt(1+(.352*y)**2),.081),'Steel',.004,rx=-.352*y)
            for j in range(12):
                y=-1.1+.20*j
                b((0,y,2.52-y*y*.176),(6.08,.201*sqrt(1+(.352*y)**2),.028),'Canopy',.003,rx=math.atan(-.352*y))
            for j in range(30):
                x=-2.9+j*.2
                p([(x,y,2.536-y*y*.176) for y in [-1.2+j*.3 for j in range(9)]],.007,'Steel',5)
    elif kind=='bollard':
        r((0,0,0),(0,0,.05),.094,'Graphite',12)
        r((0,0,.035),(0,0,.676),.062,'Graphite',12)
        r((0,0,.534),(0,0,.584),.063,'Reflector',12)
        r((0,0,.612),(0,0,.632),.063,'Indicator',12)
        g.ball((0,0,.675),(.062,.062,.025),'Graphite')
    else:raise ValueError(kind)
# Realistic generic figures. See life/sources.json for original URLs and SHA-256s.
PEOPLE=[(2536,1.772),(2538,1.661),(3336,1.806),(2926,1.634),(3345,1.753),
        (3347,1.693),(3491,1.781),(3606,1.653),(2906,1.628),(2924,1.759),(3656,1.655)]
def pedestrian(i,ride=False):
    import numpy as np,json,struct
    id,h=(3641,1.706) if ride else PEOPLE[i%len(PEOPLE)]
    raw=(base/f'{id}.glb').read_bytes()
    ln=struct.unpack_from('<I',raw,12)[0]; data=json.loads(raw[20:20+ln])
    def read(j):
        ac=data['accessors'][j]
        view=data['bufferViews'][ac['bufferView']]
        start=ln+28+view.get('byteOffset',0)+ac.get('byteOffset',0)
        return np.frombuffer(raw,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[ac['componentType']],count=ac['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[ac['type']],offset=start)
    prim=data['meshes'][0]['primitives'][0];at=prim['attributes']
    pts=read(at['POSITION']).reshape(-1,3)[:,[2,0,1]].copy()
    pts[:,2]-=pts[:,2].min();pts*=h/pts[:,2].max()
    uv=read(at['TEXCOORD_0']).reshape(-1,2).copy();uv[:,1]=1-uv[:,1]
    ix=read(prim['indices']).astype('int32')
    mesh=bpy.data.meshes.new('Campus • '+str(id))
    mesh.vertices.add(len(pts));mesh.vertices.foreach_set('co',pts.ravel())
    mesh.loops.add(len(ix));mesh.loops.foreach_set('vertex_index',ix)
    mesh.polygons.add(len(ix)//3)
    mesh.polygons.foreach_set('loop_start',np.arange(0,len(ix),3,dtype='int32'))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(ix)//3,dtype='bool'))
    mesh.update()
    mesh.uv_layers.new().data.foreach_set('uv',uv[ix].ravel())
    mesh.normals_split_custom_set_from_vertices(read(at['NORMAL']).reshape(-1,3)[:,[2,0,1]].tolist())
    key='Visitor '+str(id)
    if key not in materials:
        material(key,'C8C7BB',.02,.57,path=base/f'{id}_diffuse.jpg')
        tree=materials[key].node_tree;link=tree.links.new;nodes=tree.nodes
        p=nodes.get('Principled BSDF')
        def image(type,y):
            t=nodes.new('ShaderNodeTexImage');t.location=(-655,y)
            t.image=bpy.data.images.load(str(base/f'{id}_{type}.jpg'),check_existing=True)
            t.image.colorspace_settings.name='Non-Color'
            if not t.image.packed_file:t.image.pack()
            return t.outputs[0]
        sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-300,-160)
        link(image('orm',-176),sep.inputs[0]);link(sep.outputs[1],p.inputs['Roughness'])
        normal=nodes.new('ShaderNodeNormalMap');normal.location=(-316,-437)
        normal.inputs['Strength'].default_value=.57;link(image('normal',-487),normal.inputs['Color'])
        link(normal.outputs[0],p.inputs['Normal'])
    mesh.materials.append(materials[key])
    mesh['source']='https://mint.gg/free-3d-models/';mesh['catalog_id']=str(id);mesh['license']='CC0 1.0'
    return mesh
def place(kind,xyz,yaw=0,variant=0,scale=1.0,parent=None):
    """Meters, radians. +X traveler direction, -Y bench or board front, Z up.
    The origin is at nominal grade. A placed item is a single linked mesh object."""
    palette()
    v=int(variant)%{'person':len(PEOPLE),'bike':8,'scooter':8,'board':2,'bench':3}.get(kind,1)
    key=(kind,v);label='ST • '+kind+' '+str(v+1).zfill(2)
    if key not in cache:
        if kind in ('person','rider'):cache[key]=pedestrian(v,kind=='rider')
        else:
            g=Geo()
            if kind in ('bike','scooter'):vehicle(g,v,kind=='scooter')
            else:street(g,kind,v)
            cache[key]=g.mesh(label)
    obj=bpy.data.objects.new(label,cache[key]);group().objects.link(obj)
    if parent is not None:obj.parent=parent
    obj.location=xyz;obj.rotation_euler.z=yaw;obj.scale=(scale,)*3
    return obj
def parking(xyz,yaw=0,slots=8,covered=True,seed=0):
    """Single six-metre bay, up to eight spaces. Add more bays for greater capacity."""
    rnd=random.Random(seed)
    parent=place('shelter' if covered else 'rack',xyz,yaw)
    slots=max(1,min(8,slots))
    for i in range(slots):
        if slots>4 and rnd.random()<.126:continue
        kind='scooter' if rnd.random()<.429 else 'bike'
        ang=pi/2+rnd.uniform(-.026,.026)
        if rnd.random()<.21:ang+=pi
        place(kind,((i-(slots-1)*.5)*.726+rnd.uniform(-.008,.008),rnd.uniform(-.157,-.027),0),ang,rnd.randrange(8),rnd.uniform(.926,.944) if kind=='scooter' else rnd.uniform(.956,1.02),parent)
    return parent
def _motion(obj,a,b,start,end):
    for t,pos in [(start,a),(end,b)]:
        obj.location=pos;obj.keyframe_insert(data_path='location',frame=t)
    obj.location=a
    for fc in obj.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    return obj
def ride(a,b,start=1,end=1440,variant=0):
    d=V(b)-V(a);yaw=atan2(d.y,d.x)
    o=place('rider',a,yaw,variant,1.+.013*(variant%4-1))
    return _motion(o,a,b,start,end)
def walk(a,b,start=1,end=1440,variant=0):
    """Independent gait using soft vertex weights, alternating planted feet and a
    bent swing leg. All shape keys and translation paths are editable in Blender.
    Choose about 1.1-1.5 m/s at 24 fps. For wider shots, not facial closeups."""
    import numpy as np
    ids=(0,5,2,3,4,6,9,10);i=ids[variant%len(ids)]
    dist=V(b)-V(a);D=hypot(dist.x,dist.y)
    if D<.03 or end<=start:return place('person',a,0,i)
    obj=place('person',a,atan2(dist.y,dist.x),i)
    obj.data=obj.data.copy();mesh=obj.data;mesh.name+=' • walking'
    # Recompute normals with deformation.
    if mesh.has_custom_normals:
        norm=mesh.attributes.get('custom_normal')
        if norm:mesh.attributes.remove(norm)
    h=PEOPLE[i][1]
    xyz=np.empty(len(mesh.vertices)*3,dtype=np.float32);mesh.vertices.foreach_get('co',xyz)
    pts=xyz.reshape(-1,3)/h
    x,y,z=pts.T
    def ease(a,b,t):
        u=np.clip((t-a)/(b-a),0.,1.);return u*u*(3-2*u)
    span=(end-start)
    speed=D*24/span
    stride=h*max(.51,min(.833,.369+.292*speed))
    period=span*stride/D
    side=np.clip(y/(.005+.032*ease(.344,.459,z)),-1,1)
    hand=ease(.095,.119,abs(y))*ease(.794,.514,z)*ease(.316,.378,z)
    if i in (3,4,5,6,10):hand*=.06
    calf=(np.clip((.277-z)/.206,0,1)+ease(.291,.056,z)*.18)/1.18
    thigh=(np.clip((.498-z)/.223,0,1)+ease(.527,.249,z)*.15)/1.15;leg=(1-hand)
    arm=hand*ease(.753,.502,z)
    swing=ease(.376,.659,z)
    foot=ease(.182,.082,z)
    obj.shape_key_add(name='Rest',from_mix=False)
    N=12
    for j in range(N):
        f=j/N;phase=tau*f
        out=pts.copy()
        for sign in (-1,1):
            t=(f+(.5 if sign==1 else 0))%1
            # 56% stance, 44% swing. Radian knee flex peaks on passing.
            u=(t-.56)/.44
            v=0 if u<0 else math.sin(math.pi*u)
            reach=(.28-t if t<=.56 else -.28-u*.44+u*u*(3-2*u))*stride/h
            dz=.066*v*(1.15-.34*u)
            m=.5*(1+side*sign)
            knee=reach*.482+.089*v+.016-.019*max(reach,0)/.209
            out[:,0]+=m*((thigh-calf)*knee+calf*reach)*leg
            out[:,2]+=m*(dz*(.69*calf+.31*thigh)-v*foot*(x-.028)*.418)*leg
            out[:,0]-=m*arm*reach*.428
        sway=.009*sin(phase);lift=-.019-.0145*cos(2*phase)
        out[:,0]+=swing*(.011+.10*y*cos(phase))
        out[:,1]+=swing*sway-(.302 if i in (4,5,6,10) else .138)*y*leg*ease(.47,.12,z)
        out[:,2]+=ease(.092,.437,z)*lift
        out[:,2]-=out[:,2].min()
        key=obj.shape_key_add(name='Step %02d'%j,from_mix=False)
        key.data.foreach_set('co',(out*h).astype('float32').ravel())
        for k in sorted(set([0,N,j,max(0,j-1),min(N,j+1)]+([N-1] if j==0 else []))):
            key.value=1 if k%N==j else 0
            key.keyframe_insert(data_path='value',frame=start+period*(k/N-(variant%7)*.115))
        key.value=0
    for curve in mesh.shape_keys.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation='LINEAR'
            point.handle_left_type='AUTO_CLAMPED';point.handle_right_type='AUTO_CLAMPED'
        curve.modifiers.new('CYCLES')
    return _motion(obj,a,b,start,end)

