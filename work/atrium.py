"""Western wing, HUST School of Computer Science. Blender 4.5, metres.

build() inserts an atrium at (-64, 43), inside an existing 22 x 14 m slab cutout.
Photo evidence for rails, spandrels, piano, floor and lobby fittings:
https://news.hust.edu.cn/info/1004/58779.htm (images 3, 4 and 5).
All interior geometry is authored here. Exact location and layout, the
skylight structure, studio fit-out, graphics and concert score are inferred.
"""
import math, random
from pathlib import Path
from math import sin,cos,pi,tau
import bpy
from mathutils import Matrix as M, Vector as V

_origin=V((-64,43,0))
_slabs=(.45,5.55,10.05,14.25,18.45,22.65,26.85,31.05,35.25)
_floor=.458
_identity=M.Identity(4)
_faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
_palette={}
_fonts={}
_letters=[]
_collections={}
_units={}

def shift(x=0,y=0,z=0): return M.Translation((x,y,z))
def rx(v): return M.Rotation(v,4,'X')
def ry(v): return M.Rotation(v,4,'Y')
def rz(v): return M.Rotation(v,4,'Z')

def _material(key,color,r=.46,metal=0,light=0,glass=0,coat=0,texture=False):
    mat=bpy.data.materials.new('西翼中庭 | '+key)
    _palette[key]=mat
    mat.use_nodes=True
    mat.diffuse_color=(*color,1)
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    p=nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=r
    p.inputs['Metallic'].default_value=metal
    if coat:
        p.inputs['Coat Weight'].default_value=coat
        p.inputs['Coat Roughness'].default_value=.098
    if light:
        p.inputs['Emission Color'].default_value=(*color,1)
        p.inputs['Emission Strength'].default_value=light
        if hasattr(mat,'cycles') and hasattr(mat.cycles,'emission_sampling'):
            mat.cycles.emission_sampling='NONE'
    def node(type,x,y):
        n=nodes.new('ShaderNode'+type)
        n.location=x,y
        return n
    if glass:
        # Thin coated pane approximation, no doubled solid refraction in railings.
        out=nodes.get('Material Output')
        out.location=(870,240)
        transparent=node('BsdfTransparent',-292,395)
        transparent.inputs[0].default_value=(*color,1)
        f=node('Fresnel',-298,670)
        f.inputs[0].default_value=1.48
        scale=node('Math',0,675)
        scale.operation='MULTIPLY_ADD'
        scale.inputs[1].default_value=glass
        scale.inputs[2].default_value=.025
        link(f.outputs[0],scale.inputs[0])
        mix=node('MixShader',470,258)
        link(scale.outputs[0],mix.inputs[0])
        link(transparent.outputs[0],mix.inputs[1])
        link(p.outputs[0],mix.inputs[2])
        link(mix.outputs[0],out.inputs[0])
    if texture:
        geo=node('NewGeometry',-1275,80)
        def noise(scale,y):
            n=node('TexNoise',-1018,y)
            n.inputs['Scale'].default_value=scale
            n.inputs['Detail'].default_value=3.8
            n.inputs['Roughness'].default_value=.72
            link(geo.outputs[0],n.inputs[0])
            return n
        tile=texture=='floor'
        n=noise(325 if tile else 35,126)
        large=noise(1.43 if tile else 2.9,535)
        c=node('MixRGB',-782,307)
        c.blend_type='MIX'
        c.inputs[0].default_value=.35
        link(n.outputs['Fac'],c.inputs[1])
        link(large.outputs['Fac'],c.inputs[2])
        ramp=node('ValToRGB',-533,360)
        f1,f2=(.57,1.32) if tile else (.944,1.034)
        ramp.color_ramp.elements[0].position=.323
        ramp.color_ramp.elements[1].position=.668
        ramp.color_ramp.elements[0].color=(*(t*f1 for t in color),1)
        ramp.color_ramp.elements[1].color=(*(t*f2 for t in color),1)
        link(c.outputs[0],ramp.inputs[0])
        link(ramp.outputs[0],p.inputs['Base Color'])
        bump=node('Bump',-453,-253)
        bump.inputs['Distance'].default_value=.00049 if tile else .001
        bump.inputs['Strength'].default_value=.218
        link(n.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs[0],p.inputs['Normal'])
        if tile:
            rough=node('Math',-461,58)
            rough.operation='MULTIPLY_ADD'
            rough.inputs[1].default_value=.26
            rough.inputs[2].default_value=.085
            link(c.outputs[0],rough.inputs[0])
            link(rough.outputs[0],p.inputs['Roughness'])
    return mat

def _palette_build():
    _material('灰白花岗岩',(.376,.411,.42),.22,0,coat=.17,texture='floor')
    _material('填缝',(.127,.129,.128),.66)
    _material('雪白墙面',(.74,.739,.719),.776,texture='wall')
    _material('陶白',(.744,.734,.719),.36)
    _material('银色铝板',(.48,.507,.53),.37,.48)
    _material('铬钢',(.66,.691,.709),.171,.88)
    _material('深灰粉末涂层',(.045,.052,.06),.35,.44)
    _material('黑钢',(.014,.017,.022),.344,.42)
    _material('电泳金',(.756,.428,.129),.22,.82)
    _material('青玻',(.901,.968,.966),.087,.92,glass=.85)
    _material('净玻',(.972,.986,.988),.055,.84,glass=.76)
    _material('暖光', (1.,.709,.424),.32,light=5.4)
    _material('线性灯', (1.,.886,.722),.31,light=6.1)
    _material('磨砂背板',(.541,.703,.721),.47,light=.285)
    _material('海蓝',(.018,.08,.175),.35)
    _material('靛青',(.018,.148,.209),.43)
    _material('冰蓝',(.19,.49,.549),.3)
    _material('浅湖',(.521,.75,.733),.41)
    _material('深枫木',(.217,.065,.023),.32)
    _material('榉木',(.502,.259,.094),.39)
    _material('浅枫木',(.566,.359,.191),.41)
    _material('浅烟灰',(.316,.332,.35),.54)
    _material('青灰织物',(.064,.141,.141),.87)
    _material('橘黄',(.8,.304,.036),.54)
    _material('绿色',(.149,.373,.055),.52)
    _material('墨',(.01,.015,.017),.71)
    _material('背光蓝',(.102,.279,.391),.34,light=.68)
    _material('亮绿',(.054,.436,.128),.51,light=1.6)
    _material('黑色聚酯琴漆',(.0032,.0035,.0042),.155,.028,coat=.765)
    _material('黑檀',(.009,.008,.009),.232,0,coat=.23)
    _material('白键',(.762,.735,.69),.256,0,coat=.16)
    _material('琴弦',(.562,.404,.191),.297,.88)
    _material('红呢',(.289,.006,.004),.79)
    _material('琴凳皮革',(.009,.011,.012),.485)
    _material('乐谱纸',(.837,.812,.741),.749)
    _material('黑色表带',(.018,.016,.015),.566)
    _material('橄榄',(.093,.175,.031),.494)
    _material('佛手',(.021,.071,.022),.439)
    _material('浅绿',(.149,.291,.075),.472)
    _material('豆绿',(.337,.442,.109),.49)
    _material('陶土',(.15,.068,.033),.65)
    _material('山茶',(.641,.183,.141),.51)
    _material('海棠',(.731,.47,.391),.52)
    _material('素白',(.819,.77,.692),.52)

def _collection(name):
    if name not in _collections:
        c=bpy.data.collections.new('西翼 | '+name)
        _collections[name]=c
        if name=='中庭':
            bpy.context.scene.collection.children.link(c)
        else:
            _collection('中庭').children.link(c)
    return _collections[name]

def _add(group,mat,points,faces,tr=_identity,bevel=0,smooth=False):
    data=_units.setdefault((group,mat,bevel,smooth),([],[]))
    v,f=data
    idx=len(v)
    v.extend(tuple(tr@V(point)) for point in points)
    f.extend(tuple(idx+i for i in face) for face in faces)

def box(group,mat,p,s,tr=_identity,bevel=0):
    x,y,z=p
    u,v,w=(d*.5 for d in s)
    points=[(x+i*u,y+j*v,z+k*w) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    _add(group,mat,points,_faces,tr,bevel)

def rod(group,mat,a,b,r,tr=_identity,n=10,r2=None):
    p=V(a)
    q=V(b)
    w=(q-p).normalized()
    u=w.orthogonal().normalized()
    v=w.cross(u)
    if r2==None: r2=r
    ring=[cos(tau*i/n)*u+sin(tau*i/n)*v for i in range(n)]
    pts=[p+r*z for z in ring]+[q+r2*z for z in ring]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    _add(group,mat,pts,faces,tr,smooth=True)
    _add(group,mat,pts,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))],tr)

def slab(group,mat,xy,z0,z1,tr=_identity,bevel=0):
    n=len(xy)
    pts=[(x,y,z) for z in (z0,z1) for x,y in xy]
    if sum(x*xy[(j+1)%n][1]-y*xy[(j+1)%n][0] for j,(x,y) in enumerate(xy))<0:
        pts=[(x,y,z) for z in (z0,z1) for x,y in reversed(xy)]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    _add(group,mat,pts,faces,tr,bevel)

def pane(group,mat,x,y,z,w,h,tr=_identity):
    _add(group,mat,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),
                    (x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[(0,1,2,3)],tr)

def text(group,mat,body,p,height,tr=_identity,width=None,font='msyhbd.ttc',depth=.002):
    path='C:/Windows/Fonts/'+font
    if font not in _fonts and Path(path).is_file():
        _fonts[font]=bpy.data.fonts.load(path,check_existing=True)
    data=bpy.data.curves.new('字形','FONT')
    if font in _fonts: data.font=_fonts[font]
    data.body=body
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.resolution_u=4
    data.extrude=depth/max(height,.001)
    data.size=1
    obj=bpy.data.objects.new(body,data)
    _collection(group).objects.link(obj)
    obj.matrix_world=shift(*_origin)@tr@shift(*p)@rx(pi/2)
    data.materials.append(_palette[mat])
    _letters.append((obj,height,width))

def _finish():
    # Archive outlines instead of redistributing system typefaces in the project.
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    all_text=[]
    for o,h,w in _letters:
        sz=o.dimensions
        k=h/max(sz.y,.01)
        mesh=bpy.data.meshes.new_from_object(o.evaluated_get(graph))
        target=bpy.data.objects.new(o.name,mesh)
        o.users_collection[0].objects.link(target)
        target.matrix_world=o.matrix_world.copy()
        target.scale=(w/max(sz.x,.01) if w else k,k,h)
        all_text.append((o,o.data))
    for o,d in all_text:
        bpy.data.objects.remove(o,do_unlink=True)
        if d.users==0: bpy.data.curves.remove(d)
    for (group,mat,bevel,smooth),(v,f) in _units.items():
        name=group+' · '+mat
        m=bpy.data.meshes.new(name)
        m.from_pydata(v,[],f)
        m.materials.append(_palette[mat])
        if smooth: m.shade_smooth()
        m.update()
        ob=bpy.data.objects.new(name,m)
        ob.location=_origin
        _collection(group).objects.link(ob)
        if bevel:
            mod=ob.modifiers.new('小倒角','BEVEL')
            mod.width=bevel
            mod.segments=3 if bevel>=.006 else 2
            mod.harden_normals=True
            mod.use_clamp_overlap=True
    _letters.clear()
    _units.clear()

def _lamp(label,p,power,color,size,depth,target=None):
    d=bpy.data.lights.new(label,'AREA')
    d.shape='RECTANGLE'
    d.energy=power
    d.color=color
    d.size=size
    d.size_y=depth
    ob=bpy.data.objects.new(label,d)
    ob.location=_origin+V(p)
    if target is not None: ob.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    _collection('06 照明').objects.link(ob)

def _hall():
    g='01 大厅'
    box(g,'填缝',(0,0,.452),(33.994,23.994,.004))
    for i in range(34):
        for j in range(24):
            box(g,'灰白花岗岩',(i-16.5,j-11.5,.4556),(.9974,.9974,.0048),bevel=.00067)
    # Two wide open passages below the galleries, with a digital wall to the north.
    for side in (-1,1):
        for y in (-7.33,7.33):
            box(g,'雪白墙面',(side*11.34,y,2.865),(.68,.66,4.82),bevel=.012)
            box(g,'深灰粉末涂层',(side*11.34,y,.505),(.691,.67,.094))
        for x in (-4.14,4.14):
            box(g,'雪白墙面',(x,side*7.24,2.866),(.62,.48,4.82),bevel=.012)
            box(g,'黑钢',(x,side*7.24,.502),(.636,.494,.088))
        # North and south soffit.
        y=side*9.52
        box(g,'陶白',(0,y,4.394),(33.94,4.944,.12))
        for j in range(7):
            pos=side*(7.29+j*.724)
            box(g,'银色铝板',(0,pos,4.33),(33.9,.038,.018))
            box(g,'线性灯',(0,pos,4.321),(33.88,.024,.011))
        for i in range(17):
            box(g,'浅烟灰',(i*2-16,y,4.333),(.004,4.92,.005))
        # East and west lobby returns.
        x=side*14
        box(g,'陶白',(x,0,4.394),(5.988,14.075,.12))
        for j in range(8):
            pos=side*(11.37+j*.735)
            box(g,'线性灯',(pos,0,4.329),(.029,14,.014))
        box(g,'陶白',(side*11.026,0,4.812),(.26,14.02,.954))
        box(g,'银色铝板',(side*10.9,0,4.361),(.027,14.02,.058))
        box(g,'陶白',(0,side*7.026,4.812),(22.28,.26,.954))
        box(g,'银色铝板',(0,side*6.9,4.361),(22.28,.027,.058))
    # North, typography wall. Frosted, varying heights of backprinted blue marks.
    y=9.968
    box(g,'雪白墙面',(0,y+.216,2.39),(23.9,.282,3.86))
    box(g,'黑钢',(0,y+.061,.518),(23.93,.043,.12))
    box(g,'深灰粉末涂层',(0,y+.018,2.409),(13.01,.097,3.796),bevel=.022)
    box(g,'磨砂背板',(0,y-.041,2.409),(12.875,.038,3.655))
    rng=random.Random(812)
    for col in range(-49,50):
        x=col*.128
        for row in range(20):
            z=.681+row*.181
            if abs(x)<4.98 and 1.58<z<3.22: continue
            if rng.random()>.44: continue
            mat=rng.choice(('浅湖','浅湖','冰蓝','陶白','浅湖','浅湖'))
            box(g,mat,(x,y-.062,z),(.043,.003,rng.uniform(.067,.168)))
    for x in (-5.79,-4.5,-3.216,-1.929,-.643,.643,1.929,3.216,4.5,5.79):
        pane(g,'净玻',x,y-.11,2.409,1.284,3.649)
    text(g,'海蓝','华中科技大学',(-3.344,y-.147,2.408),.356,width=2.25,font='STKAITI.TTF',depth=.008)
    box(g,'靛青',(-1.922,y-.148,2.395),(.018,.019,.871))
    text(g,'海蓝','计算机科学与技术学院',(1.273,y-.154,2.595),.493,width=5.64,depth=.012)
    text(g,'海蓝','SCHOOL OF COMPUTER SCIENCE AND TECHNOLOGY',(1.273,y-.156,2.081),.125,width=5.62,font='arialbd.ttf',depth=.004)
    # Floor-to-ceiling passage through the opposite, southern, end of the atrium.
    t=rz(pi)
    for side in (-1,1):
        box(g,'雪白墙面',(side*8.52,10.98,2.389),(7.035,.25,3.86),t)
        box(g,'黑钢',(side*8.52,10.84,.51),(7.044,.045,.109),t)
    box(g,'深灰粉末涂层',(0,10.986,3.994),(10.094,.141,.667),t)
    for i in range(9):
        x=(i-4)*1.25
        if i!=4: box(g,'深灰粉末涂层',(x,10.988,2.062),(.046,.084,3.214),t)
        if i<8 and i not in (3,4):
            pane(g,'净玻',x+.625,10.99,2.061,1.204,3.209,t)
            box(g,'浅湖',(x+.625,10.985,1.578),(1.2,.01,.054),t)
    box(g,'深灰粉末涂层',(0,10.987,3.115),(10.044,.088,.049),t)
    box(g,'绿色',(0,10.88,3.494),(.411,.111,.162),t)
    text(g,'线性灯','EXIT',(0,10.81,3.489),.083,t,width=.244,font='arialbd.ttf')
    # Narrow luminous bands, plus a soft broad fill for low-sample interiors.
    _lamp('天光补偿',(0,0,13.48),651,(.78,.902,1.),18.,12.)
    _lamp('南廊反射',(1.69,-8.68,3.94),304,(1.,.792,.572),7.9,1.64,(0,-1.,1.5))
    _lamp('文化墙洗墙',(0,7.58,4.264),53,(1.,.873,.691),10.44,1.03,(0,9.99,2.18))
    _lamp('内院暖反射',(-7.61,-4.5,4.112),197,(1.,.652,.392),3.94,3.04,(-.87,-.63,1.449))
    for s in (-1,1):
        _lamp('廊灯',(s*12.15,.9,4.21),214,(1.,.854,.697),2.5,9.8)

def _balconies():
    g='02 回廊'
    # Local +Y points from the void into the corridor on each side.
    for side,angle,span,full_depth in ((7,0,22,4.91),(7,pi,22,4.91),(11,pi/2,14,5.91),(11,-pi/2,14,5.91)):
        is_long=span==22
        t=rz(angle)@shift(y=side)
        n=18 if is_long else 12
        step=span/n
        # The two long faces are divided into three bays as in the hall photographs.
        if is_long:
            for x in (-4.14,4.14):
                box(g,'雪白墙面',(x,.197,20.233),(.62,.417,29.442),t,bevel=.008)
        for x in (-span/2,span/2):
            box(g,'雪白墙面',(x,.228,20.253),(.404,.458,29.479),t,bevel=.009)
        for j in range(1,len(_slabs)-1):
            z=_slabs[j]
            top=_slabs[j+1]
            compact=j==7 and angle==0
            depth=.82 if compact else full_depth
            # Loft fascia overlaps just the cut edge of the existing structural floor.
            box(g,'雪白墙面',(0,-.061,z-.114),(span,.145,.392),t)
            box(g,'雪白墙面',(0,.015,top-.855),(span,.236,1.21),t)
            box(g,'银色铝板',(0,.021,top-1.517),(span,.258,.114),t)
            box(g,'深灰粉末涂层',(0,.073,top-1.587),(span,.094,.031),t)
            box(g,'铬钢',(0,.098,z+.086),(span,.132,.074),t)
            rod(g,'铬钢',(-span*.5,.102,z+1.192),(span*.5,.102,z+1.192),.029,t,12)
            for i in range(n):
                x=-span*.5+i*step
                pane(g,'青玻',x+step*.5,.111,z+.642,step-.031,1.021,t)
                box(g,'铬钢',(x,.093,z+.638),(.032,.051,1.084),t)
                if j<=3:
                    for height in (.314,.973):
                        box(g,'铬钢',(x,.071,z+height),(.123,.026,.044),t)
            # Services and linear fins above the corridor.
            soffit_span=span+9.94 if is_long else span-.031
            mid=depth*.5
            box(g,'深灰粉末涂层',(0,mid,top-1.038),(soffit_span,depth,.086),t)
            for yy in (.33,1.59,2.97,4.43):
                if yy>depth: continue
                box(g,'银色铝板',(0,yy,top-1.176),(soffit_span,.048,.073),t)
            for i in range(round(soffit_span/(.115 if j<4 else .21))):
                x=i*(.115 if j<4 else .21)-soffit_span/2+.052
                box(g,'银色铝板',(x,mid,top-1.27),(.032,depth,.104),t)
            if compact: continue
            for i in range(-int(span//7),int(span//7)+1):
                box(g,'线性灯',(i*3.26,1.611,top-1.325),(.064,2.114,.031),t)
            # Academic office fronts; occasional windows and illuminated room signs.
            y=depth-1.163
            box(g,'雪白墙面',(0,y+.084,(z+top-1.017)/2),(soffit_span,.164,top-z-1.017),t)
            box(g,'黑钢',(0,y-.006,z+.052),(soffit_span,.048,.104),t)
            for i in range(5 if is_long else 3):
                x=((i+.5)/(5 if is_long else 3)-.5)*span
                box(g,'深灰粉末涂层',(x,y-.022,z+1.133),(1.143,.046,2.264),t)
                box(g,'浅烟灰' if (i+j)%3 else '榉木',(x,y-.059,z+1.112),(1.021,.041,2.202),t)
                box(g,'海蓝',(x+.809,y-.053,z+1.881),(.391,.042,.121),t)
                box(g,'铬钢',(x+.379,y-.154,z+1.027),(.138,.058,.032),t)
                if (i+j)%2:
                    box(g,'浅湖',(x-.248,y-.089,z+1.483),(.238,.024,.817),t)
                if (i+j)%3==1:
                    box(g,'暖光',(x-.831,y-.014,z+1.643),(.302,.024,.944),t)
        if is_long and angle==0:
            # Only three slim fabric drops; the photographed reunion banners were temporary.
            for i,(color,word) in enumerate((('靛青','明德'),('浅湖','厚学'),('橘黄','求是'),('绿色','创新'))):
                x=-9.35+i*.944
                box(g,color,(x,-.221,5.481),(.698,.014,2.584),t)
                rod(g,'铬钢',(x-.374,-.21,4.178),(x+.374,-.21,4.178),.016,t,8)
                for k,ch in enumerate(word):
                    text('04 导视','陶白' if color!='浅湖' else '靛青',ch,(x,-.235,5.773-k*.527),.321,t,width=.329)
                text('04 导视','陶白' if color!='浅湖' else '靛青','H U S T',(x,-.235,6.41),.057,t,width=.345,font='arialbd.ttf')
    # Flush-grid skylight with structural secondary beams and perimeter flashing.
    g='03 天窗'
    for s in (-1,1):
        box(g,'银色铝板',(0,s*6.941,35.359),(22.284,.319,.411))
        box(g,'银色铝板',(s*10.946,0,35.359),(.331,14.274,.411))
        box(g,'深灰粉末涂层',(0,s*6.957,35.561),(22.268,.329,.049))
        box(g,'深灰粉末涂层',(s*10.944,0,35.561),(.341,14.268,.049))
    for i in range(13):
        x=(i-6)*1.819
        box(g,'银色铝板',(x,0,35.364),(.115,13.961,.325))
        box(g,'深灰粉末涂层',(x,0,35.543),(.074,13.958,.047))
        if i%3==0:
            box(g,'陶白',(x,0,35.129),(.262,14.003,.417))
            for y in (-6.81,6.81):
                box(g,'深灰粉末涂层',(x,y,34.838),(.284,.342,.191))
    for i in range(9):
        y=(i-4)*1.729
        box(g,'银色铝板',(0,y,35.467),(21.837,.066,.12))
        box(g,'深灰粉末涂层',(0,y,35.543),(21.837,.052,.041))
    _add(g,'净玻',[(-10.931,-6.937,35.526),(10.931,-6.937,35.526),(10.931,6.937,35.526),(-10.931,6.937,35.526)],[(0,1,2,3)])

def _studio():
    g='05 工作室'
    for s in (-1,1):
        # Fully glazed partition and viewed-through workstations on both flanks.
        tr=rz(-s*pi/2)@shift(y=12.871)
        for side in (-1,1):
            box(g,'雪白墙面',(side*8.886,.011,2.395),(6.152,.27,3.879),tr)
            box(g,'黑钢',(side*8.886,-.136,.513),(6.161,.029,.103),tr)
        box(g,'深灰粉末涂层',(0,0,3.966),(11.682,.123,.732),tr)
        box(g,'深灰粉末涂层',(0,0,3.15),(11.682,.094,.059),tr)
        box(g,'银色铝板',(0,0,.475),(11.681,.082,.033),tr)
        for j in range(11):
            x=-5.81+j*1.162
            box(g,'深灰粉末涂层',(x,0,2.038),(.046,.104,3.164),tr)
            if j==10: continue
            pane(g,'青玻',x+.581,0,2.037,1.12,3.131,tr)
            box(g,'浅湖',(x+.581,-.009,1.64),(1.117,.012,.098),tr)
            box(g,'浅湖',(x+.581,-.009,1.531),(1.117,.012,.009),tr)
            if j in (4,5):
                a=-.114 if j==4 else .114
                rod(g,'铬钢',(a,-.089,1.307),(a,-.089,1.957),.018,tr,12)
                for z in (1.331,1.933):
                    rod(g,'铬钢',(a,-.089,z),(a,0,z),.011,tr,10)
        main='计算机系统实验室' if s==1 else '学生创新工作室'
        eng='COMPUTER SYSTEMS LAB' if s==1 else 'STUDENT INNOVATION STUDIO'
        text('04 导视','陶白',main,(0,-.081,4.068),.166,tr,width=1.957,depth=.003)
        text('04 导视','银色铝板',eng,(0,-.08,3.814),.061,tr,width=1.97,font='arialbd.ttf')
        box(g,'雪白墙面',(0,3.791,2.385),(11.8,.114,3.868),tr)
        for x in (-5.94,5.94):
            box(g,'雪白墙面',(x,1.939,2.385),(.159,3.641,3.868),tr)
        for row in (-1,1):
            x=row*3.042
            box(g,'浅枫木',(x,1.888,1.228),(4.097,.84,.049),tr,bevel=.008)
            for a in (x-1.883,x+1.883):
                for y in (1.551,2.203):
                    box(g,'陶白',(a,y,.831),(.063,.063,.743),tr)
            for k in (-1,0,1):
                a=x+k*1.329
                box(g,'深灰粉末涂层',(a,2.043,1.264),(.281,.17,.018),tr)
                box(g,'深灰粉末涂层',(a,2.043,1.347),(.044,.037,.191),tr)
                box(g,'黑钢',(a,2.02,1.608),(.653,.054,.387),tr,bevel=.009)
                box(g,'背光蓝' if k else '深灰粉末涂层',(a,1.992,1.615),(.623,.006,.344),tr)
                if k:
                    box(g,'海蓝',(a-.19,1.987,1.615),(.195,.002,.34),tr)
                    for u in range(7):
                        box(g,'冰蓝',(a+.076,1.986,1.734-u*.029),(.205+(u%4)*.041,.003,.011),tr)
                box(g,'深灰粉末涂层',(a,1.697,1.267),(.432,.154,.024),tr,bevel=.004)
                seat=tr@shift(a,1.03+.072*cos(a*4),0)@rz(.249*sin(a*6)+.034)
                box(g,'青灰织物',(0,0,.923),(.48,.452,.093),seat,bevel=.039)
                box(g,'青灰织物',(0,-.182,1.181),(.451,.092,.542),seat,bevel=.035)
                rod(g,'铬钢',(0,.006,.548),(0,.006,.891),.037,seat)
                for j in range(5):
                    b=V((.271*cos(tau*j/5),.006+.271*sin(tau*j/5),.507))
                    rod(g,'深灰粉末涂层',(0,.006,.573),b,.019,seat,7)
                    rod(g,'黑钢',b-V((0,.025,.011)),b+V((0,.025,-.011)),.038,seat)
                box(g,'黑钢',(a+.325,1.7,1.266),(.171,.201,.012),tr,bevel=.005)
                box(g,'陶白',(a+.32,1.684,1.287),(.057,.102,.034),tr,bevel=.015)
                for j in range((k+row)%4):
                    b=tr@shift(a-.423,1.848,1.277+j*.032)@rz(.126*cos(a*7+j))
                    box(g,('深枫木','海蓝','靛青')[j],(0,0,0),(.224,.286,.031),b,bevel=.002)
                    box(g,'乐谱纸',(0,-.005,0),(.217,.286,.025),b,bevel=.002)
                if k==row:
                    mug=tr@shift(a+.416,1.952,1.253)
                    rod(g,'陶白',(0,0,0),(0,0,.11),.042,mug,18,r2=.046)
                    rod(g,'深枫木',(0,0,.108),(0,0,.112),.039,mug,18)
                    for j in range(9):
                        def handle(t): return (.044+.033*sin(t*pi/9),0,.053+.033*cos(t*pi/9))
                        rod(g,'陶白',handle(j),handle(j+1),.005,mug,7)
        for x in (-3.418,0,3.418):
            box(g,'线性灯',(x,1.882,4.308),(2.29,.317,.038),tr)
        box(g,'银色铝板',(0,3.723,2.346),(3.896,.084,1.452),tr)
        box(g,'陶白',(0,3.672,2.346),(3.84,.027,1.407),tr)
        # Marker lines on a studio whiteboard, with magnets and coloured notes.
        for j in range(23):
            t0=j/23
            t1=(j+1)/23
            for v in (0,1):
                def f(t):return (-1.726+t*1.376,3.651,1.928+.645*t**(.34 if v else 2.3))
                rod(g,'海蓝' if v else '山茶',f(t0),f(t1),.004,tr,5)
        for a,b in (((-1.753,3.65,1.889),(-.207,3.65,1.889)),((-1.74,3.65,1.858),(-1.74,3.65,2.78))):
            rod(g,'墨',a,b,.0032,tr,6)
        rng=random.Random(404)
        verts=[(.254+i*.37,3.654,1.864+j*.254+rng.uniform(-.036,.036)) for i in range(4) for j in range(4-i%2)]
        for i,p in enumerate(verts):
            rod(g,'靛青',p,V(p)+V((0,-.003,0)),.019,tr,12)
            for q in verts[i+1:]:
                if .249<(V(p)-V(q)).length<.57 and rng.random()<.75:
                    rod(g,'海蓝',p,q,.003,tr,5)
        for j in range(4):
            box(g,('橘黄','绿色','浅湖','浅枫木')[j],(1.715,3.645,2.102+j*.199),(.139,.004,.144),tr)
        for j in range(3):
            rod(g,('海蓝','墨','山茶')[j],(-.613+j*.229,3.59,1.637),(-.426+j*.229,3.59,1.637),.009,tr,7)
        box(g,'银色铝板',(0,3.632,1.617),(2.332,.168,.02),tr)
        for a in (-3.876,3.871):
            box(g,'深灰粉末涂层',(a,3.288,.935),(2.735,.72,.951),tr,bevel=.011)
            box(g,'浅枫木',(a,3.288,1.426),(2.812,.741,.041),tr,bevel=.006)
            for j in range(4):
                x=a+(j-1.5)*.677
                box(g,'陶白',(x,2.918,.954),(.67,.024,.899),tr)
                box(g,'黑钢',(x+.245,2.889,1.285),(.041,.021,.131),tr)
        for i in range(17):
            a=-4.469+i*.054
            height=rng.uniform(.198,.352)
            box(g,rng.choice(('浅湖','海蓝','陶白','靛青','黑钢','山茶')),(a,3.213,1.448+height*.5),(.045,.212,height),tr)
            box(g,'乐谱纸',(a,3.102,1.53),(.036,.006,.031),tr)
        for j in range(14):
            box(g,'浅枫木',(-4.307+j*.155,3.63,2.384),(.085,.08,3.858),tr)
        _lamp('工作室软光',(s*14.867,0,4.164),128,(1.,.806,.628),2.8,7.1)

def _lounge():
    g='05 工作室'
    for s in (-1,1):
        tr=shift(s*8.382,9.243,_floor)
        box(g,'深灰粉末涂层',(0,0,.151),(3.1,.632,.257),tr,bevel=.031)
        for j in range(-1,2):
            x=j*1.054
            box(g,'青灰织物',(x,0,.366),(1.043,.802,.221),tr,bevel=.064)
            box(g,'青灰织物',(x,.294,.571),(1.043,.233,.573),tr,bevel=.068)
        for x in (-1.604,1.604):
            box(g,'浅枫木',(x,0,.342),(.052,.812,.682),tr,bevel=.023)
        rod(g,'榉木',(0,-.965,.398),(0,-.965,.435),.407,tr,32)
        rod(g,'黑钢',(0,-.965,0),(0,-.965,.035),.253,tr,24)
        rod(g,'黑钢',(0,-.965,.035),(0,-.965,.401),.036,tr,12)
        for i,m in enumerate(('海蓝','暖光','榉木')):
            box(g,m if i!=1 else '乐谱纸',(0,0,.456+i*.034),(.218,.271,.029),tr@shift(.079,-.922)@rz(s*(i+1)*.117),bevel=.003)
        for j in (-1,0,1):
            x=j*.831
            box(g,'深灰粉末涂层',(x,.76,2.2),(.712,.069,1.037),tr)
            box(g,'乐谱纸',(x,.721,2.2),(.661,.018,.981),tr)
            for k in range(23):
                t=tau*k/22
                box(g,('橘黄','靛青','冰蓝')[j+1],(x+.226*cos(t),.705,2.214+.301*sin(t)),(.059,.015,.029+.14*abs(sin(t*3))),tr)

def _outline():
    shape=[(-.751,.271),(.751,.271),(.751,.667)]
    def arc(b,c,d,n=15):
        a=shape[-1]
        for j in range(1,n+1):
            k=j/n
            shape.append(tuple((1-k)**3*a[i]+3*k*(1-k)**2*b[i]+3*k*k*(1-k)*c[i]+k**3*d[i] for i in (0,1)))
    arc((.751,1.327),(.21,1.184),(.068,1.619))
    arc((-.055,2.023),(-.071,2.194),(-.422,2.192))
    arc((-.691,2.191),(-.751,2.034),(-.751,1.848))
    return shape

def _music(tr):
    g='09 乐谱'
    # A slim folding desk, a two-page score and an engraved melody.
    t=tr@shift(0,.261,.967)@rx(-.382)
    box(g,'黑色聚酯琴漆',(0,.018,.169),(.793,.021,.366),t,.009)
    box(g,'黑檀',(0,-.024,.005),(.817,.095,.019),t,.006)
    rng=random.Random(1952)
    for sign in (-1,1):
        page=t@shift(sign*.116,-.014,.028)@rz(-sign*.047)
        box(g,'乐谱纸',(0,0,.1465),(.232,.0034,.293),page,.0012)
        if sign==-1:
            text(g,'墨','AUTUMN',(0,-.002,.271),.008,page,width=.068,font='arialbd.ttf',depth=.00014)
        for j in range(8):
            z=.241-j*.0298
            for k in range(5):
                box(g,'墨',(0,-.0022,z-k*.00284),(.197,.00047,.00036),page)
            for k in range(5):
                box(g,'墨',(-.098+k*.049,-.0022,z-.00565),(.00045,.00056,.0117),page)
            for k in range(16):
                x=-.091+k*.012
                zz=z-rng.randrange(-1,10)*.00142
                rod(g,'墨',(x,-.0029,zz),(x,-.0021,zz),.00154,page,7)
                if k%5!=4:
                    box(g,'墨',(x+.00143,-.00241,zz+.0041),(.00047,.00051,.0083),page)
                if k%4==0 and j%2:
                    box(g,'墨',(x+.0069,-.00254,zz+.0081),(.0122,.00065,.00138),page)
    box(g,'红呢',(0,-.021,.108),(.0029,.0011,.218),t)

def _concert():
    g='07 三角钢琴'
    black='黑色聚酯琴漆'
    gold='电泳金'
    tr=shift(-.80,-1.4,_floor)@rz(-.196)
    shape=_outline()
    slab(g,black,shape,.652,.745,tr,.005)
    # Bentwood case rim. Outer and inner walls remain open to the soundboard.
    inner=[(.913*x,.912*y+.092) for x,y in shape]
    for j in range(len(shape)):
        k=(j+1)%len(shape)
        a,b=shape[j],shape[k]
        c,d=inner[k],inner[j]
        for p,q,z0,z1,mat in ((a,b,.732,.987,black),(c,d,.74,.977,'深枫木')):
            _add(g,mat,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)],[(0,1,2,3)],tr)
        _add(g,black,[(*a,.987),(*b,.987),(*c,.988),(*d,.988)],[(0,1,2,3)],tr)
    slab(g,'榉木',inner,.745,.777,tr)
    slab(g,gold,[(x*.945,y*.955+.047) for x,y in inner],.777,.814,tr,.003)
    # Cast plate, bridges and a pair of crossed string registers.
    for i,(x,y,x2,y2) in enumerate(((-.597,.447,-.568,2.012),(-.256,.447,-.326,2.009),
                                     (.02,.447,-.051,1.543),(.284,.447,.12,1.208),(.566,.447,.551,.951))):
        rod(g,gold,(x,y,.851),(x2,y2,.851),.032,tr,12)
    for j in range(3):
        box(g,('红呢','深枫木',gold)[j],(0,.362+j*.041,.868),(1.283,.031,.054),tr,.002)
    for i in range(112):
        x=-.626+1.246*i/111
        y=1.917-.855*(x+.443)-.188*(x+.199)**2
        y=min(2.021,y)
        xend=x*.77-.134
        if i<35: xend+=.055
        z=.893 if i<35 else .883
        rod(g,'琴弦',(x,.417,z),(xend,y,z-.011),.00095 if i<35 else .00061,tr,5)
        rod(g,'铬钢',(x,.454,.847),(x,.454,z+.012),.00325,tr,6)
        rod(g,'铬钢',(xend,y,.811),(xend,y,z-.007),.00325,tr,6)
    for j in range(17):
        x=-.594+j*.073
        rod(g,'铬钢',(x,.501,.812),(x,.501,.863),.008,tr,8)
    # The full lid rotates about a continuous hinge on the bass side.
    angle=.517
    lid=tr@shift(-.751,0,.998)@ry(-angle)@shift(.751,0,0)
    slab(g,black,shape,0,.033,lid,.004)
    box(g,black,(0,.387,.045),(1.488,.212,.025),lid,.005)
    box(g,gold,(0,.51,.034),(1.49,.007,.012),lid,.001)
    rod(g,gold,(-.748,.291,.994),(-.748,1.866,.994),.009,tr,10)
    for y in (.456,1.21,1.769):
        box(g,gold,(-.751,y,.949),(.009,.102,.061),tr,.002)
    stop=V((-.751+1.351*cos(angle),.674,.998+1.351*sin(angle)))
    rod(g,black,(.641,.976,.907),stop,.018,tr,12)
    rod(g,gold,stop-V((0,0,.006)),stop,.026,tr)
    # Key bed, cheek blocks, fallboard and felt.
    box(g,black,(0,.129,.686),(1.504,.363,.078),tr,.007)
    box(g,black,(0,.229,.85),(1.393,.058,.249),tr,.007)
    box(g,gold,(0,.196,.949),(1.383,.003,.0035),tr)
    box(g,'红呢',(0,.183,.746),(1.34,.012,.015),tr)
    box(g,black,(0,-.047,.707),(1.5,.022,.038),tr,.004)
    for s in (-1,1):
        box(g,black,(s*.697,.112,.741),(.109,.313,.099),tr,.009)
        box(g,black,(s*.718,.252,.858),(.067,.084,.243),tr,.006)
    text(g,gold,'C O N C E R T    G R A N D',(0,.197,.858),.014,tr,width=.237,font='arial.ttf',depth=.00054)
    # 52 white and 36 black keys; lowest octave starts at A0.
    k='08 琴键与琴凳'
    pitch=1.231/52
    for i in range(52):
        x=(i-25.5)*pitch
        box(k,'白键',(x,.068,.741),(pitch-.00098,.217,.0254),tr,.00122)
        if i<51 and i%7 not in (1,4):
            box(k,'黑檀',(x+pitch/2,.116,.767),(.0134,.131,.0272),tr,.00183)
    # Tapered square legs with turned brass toe caps and wheels.
    for x,y in ((-.667,.134),(.667,.134),(-.446,1.979)):
        for z0,z1,w0,w1 in ((.102,.207,.074,.077),(.207,.58,.068,.107),(.58,.674,.116,.147)):
            pts=[(x+a*w/2,y+b*w/2,z) for z,w in ((z0,w0),(z1,w1)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            _add(g,black,pts,_faces,tr,.004)
        rod(g,gold,(x,y,.059),(x,y,.113),.032,tr,14)
        rod(g,gold,(x-.035,y,.058),(x+.035,y,.058),.043,tr,20)
        rod(g,black,(x,y,0),(x,y,.021),.073,tr,20)
    box(g,black,(0,.296,.118),(.237,.147,.077),tr,.014)
    for x in (-.087,.087):
        box(g,black,(x,.305,.385),(.029,.05,.534),tr,.006)
        rod(g,gold,(x,.32,.179),(x,.542,.664),.0068,tr,8)
    for x in (-.066,0,.066):
        rod(g,gold,(x,.283,.104),(x,.115,.083),.011,tr,10)
        box(g,gold,(x,.151,.083),(.044,.093,.018),tr,.008)
        rod(g,gold,(x,.305,.15),(x,.305,.656),.004,tr,8)
    # Adjustable quilted bench.
    t=tr@shift(y=-.495)
    box(k,black,(0,0,.377),(.647,.353,.117),t,.009)
    box(k,'琴凳皮革',(0,0,.435),(.673,.383,.048),t,.019)
    for i in range(4):
        for j in range(2):
            box(k,'琴凳皮革',((i-1.5)*.165,(j-.5)*.177,.471),(.167,.181,.079),t,.031)
    for x in (-.164,0,.164):
        rod(k,'黑檀',(x,0,.467),(x,0,.491),.009,t,10)
    for x in (-.282,.282):
        for y in (-.134,.134):
            box(k,black,(x,y,.18),(.047,.047,.358),t,.004)
            box(k,'黑色表带',(x,y,.015),(.056,.056,.028),t,.003)
        rod(k,'黑檀',(x,0,.378),(x*1.277,0,.378),.035,t,16)
    _music(tr)

def _botanicals():
    g='10 室内植栽'
    rng=random.Random(81952)
    u=rng.uniform
    def leaf(base,axis,w,mat,tr):
        side=V((-axis.y,axis.x,0)).normalized()*w
        pts=[];faces=[]
        for i in range(7):
            k=i/6
            p=base+axis*k+V((0,0,sin(k*pi)*axis.length*.26))
            half=side*(.006+sin(k*pi)**.715)
            ridge=V((0,0,half.length*.246))
            pts.extend((p-half,p+ridge,p+half))
            if i:
                a=3*i
                faces.extend(((a-3,a,a+1,a-2),(a-2,a+1,a+2,a-1)))
        _add(g,mat,pts,faces,tr,smooth=True)
    for x,y,sz in ((-6.04,8.906,1.23),(6.024,8.881,1.15),(-10.56,-6.64,.91),(10.59,-6.656,1.04)):
        tr=shift(x,y,_floor)@M.Diagonal((sz,sz,sz,1))
        rod(g,'陶白',(0,0,0),(0,0,.478),.188,tr,24,.26)
        rod(g,'深灰粉末涂层',(0,0,.464),(0,0,.471),.261,tr,24)
        rod(g,'陶土',(0,0,.478),(0,0,.479),.244,tr,24)
        for j in range(42):
            a=2.39996*j
            d=V((cos(a),sin(a),0))
            b=d*u(.012,.15)+V((0,0,.451))
            k=j/42
            rise=.324+k*.567
            p=b+d*u(.013,.144)+V((0,0,rise))
            rod(g,'佛手',b,p,.005,tr,5)
            axis=d*u(.17,.489)+V((0,0,k*.408+u(-.223,.133)))
            leaf(p,axis,u(.038,.11),rng.choice(('佛手','橄榄','浅绿','佛手')),tr)
    # Low autumn arrangements along the treble rim, keeping the pianist's area clear.
    tr=shift(-.8,-1.4,_floor)@rz(-.196)
    for x,y,sz in ((.858,.531,.79),(.967,.929,1.14),(.778,1.281,.92)):
        t=tr@shift(x,y,0)@M.Diagonal((sz,sz,sz,1))
        rod(g,'陶白',(0,0,0),(0,0,.188),.12,t,24,.148)
        rod(g,'陶土',(0,0,.188),(0,0,.193),.139,t,24)
        for j in range(24):
            a=2.39996*j
            d=V((cos(a),sin(a),0))
            p=d*u(.126,.244)+V((0,0,u(.391,.661)))
            b=d*.062+V((0,0,.181))
            rod(g,'橄榄',b,p,.0025,t,5)
            m=b.lerp(p,u(.19,.69))
            leaf(m,d*.131+V((0,0,u(-.076,.152))),u(.018,.033),rng.choice(('橄榄','佛手','浅绿')),t)
            tint=rng.choice(('素白','素白','海棠','山茶'))
            for k in range(9):
                phi=k*tau/9
                q=V((cos(phi),sin(phi),.29))
                side=V((-sin(phi),cos(phi),0))*.014
                _add(g,tint,[p,p+q*.021-side,p+q*.037+V((0,0,.009)),p+q*.021+side],[(0,1,2,3)],t)
            rod(g,'橘黄',p,p+V((0,0,.01)),.008,t,7)

def build():
    """Build the atrium. All objects are parented through a collection hierarchy."""
    _palette.clear()
    _letters.clear()
    _collections.clear()
    _units.clear()
    _palette_build()
    _hall()
    _balconies()
    _studio()
    _lounge()
    _concert()
    _botanicals()
    _finish()
    return _collection('中庭')
