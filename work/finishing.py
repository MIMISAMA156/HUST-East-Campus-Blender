from atelier import *
from lenses import kf,linear
import green,life,random
def lamp(name,loc,color,power,shape='POINT',size=.57,aim=None):
    l=db.lights.new(name,shape);l.energy=power;l.color=color
    o=link(db.objects.new(name,l),8);o.location=loc
    if shape=='AREA':
        l.shape='DISK';l.size=size
        o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
    else:l.shadow_soft_size=size
    return l
def moon():
    # Set up room-scale warm light on the inner, laminated face of the glass.
    for j,m in enumerate(glass):
        nt=m.node_tree;ln=nt.links.new;bs=nt.nodes.get('Principled BSDF')
        pos=node(m,'NewGeometry',-1580,-370).outputs['Position']
        sep=node(m,'SeparateXYZ',-1320,-380);ln(pos,sep.inputs[0])
        fac=node(m,'Math',-1083,-407);fac.operation='MULTIPLY_ADD'
        fac.inputs[1].default_value=1/4.2;fac.inputs[2].default_value=-10.05/4.2
        ln(sep.outputs[2],fac.inputs[0])
        u=node(m,'Math',-864,-407);u.operation='FRACT';ln(fac.outputs[0],u.inputs[0])
        rgba=[(.98,.597,.28),(.99,.803,.519),(.71,.839,.99),(.95,.636,.294)][j]
        grad=ramp(m,u.outputs[0],tuple(k*.15 for k in rgba),rgba,.186,.883,-676,-426)
        line=grain(m,times(m,pos,(.4,.44,.125),-1304,-714),1.38,3,-1064,-748)
        mask=ramp(m,line.outputs[0],(.064,)*3,(1.184,)*3,.281,.651,-696,-765)
        result=combine(m,'MULTIPLY',grad,mask,1.,-290,-235)
        ln(result,bs.inputs['Emission Color'])
        for f,k in [(1,.049),(864,.062),(865,.092),(1152,.115),(1153,.123),(1296,.155),(1297,1.05),(1440,1.44)]:
            kf(bs.inputs['Emission Strength'],'default_value',f,k*[1.0,.254,.019,.559][j])
        m.cycles.emission_sampling='NONE';linear(nt)
    for i,(x,y) in enumerate([(-75,72),(-47,72),(-24,69),(7,70),(34,80),(65,93),(90,69),(91,42),(86,18),(111,-16),(119,-47)]):
        ob=life.place('lamp',(x,y,-.068),-pi/2)
        l=lamp('步道 · 夜光',(x,y-1.25,5.19),(1.,.579,.299),0,size=.31)
        for f,k in [(1,0),(1296,0),(1297,145),(1440,245)]:kf(l,'energy',f,k)
    if 'Lens' in life.materials:
        mat=life.materials['Lens'];bs=mat.node_tree.nodes.get('Principled BSDF')
        for f,k in [(1,.12),(1296,.14),(1297,7.7),(1440,11.)]:kf(bs.inputs['Emission Strength'],'default_value',f,k)
        mat.cycles.emission_sampling='NONE'
    port=lamp('柔光 · 漫反射',(43,1.2,9.59),(1.,.875,.708),960,'AREA',9.8,(44,6.8,4.7))
    for f,k in [(1,0),(576,0),(577,468),(648,468),(649,0)]:kf(port,'energy',f,k)
    for i in (0,1):
        y=-6.95+i*4.467
        bulb=lamp('连廊下照',(0,y,9.328),(.97,.73,.48),58,'AREA',1.55,(0,y,.3))
def detail():
    B=Batch(6,'雕板  |  缓坡 · 石缝与路沿')
    # Restore the curb beds in front of the parking bays.
    for x,y,a in [(-52.3,-61.64,.35),(-41,-57.53,.35),(-30,-53.47,.35),(37.3,-56.83,-.36),(52,-62.3,-.36)]:
        B.box(cement,x,y,.087,9.23,1.42,.196,a)
        B.box(grnt,x,y,.20,9.31,1.48,.051,a)
        for j in range(-3,4):
            t=1.25*j
            green.hedge(x+cos(a)*t,y+sin(a)*t,1.36,1.16,.53+.1*sin(j*5.5),.214,flowers=(j%3==1))
    for g in (-1,1):
        for i in range(9):
            x=-1.3+g*5.13;y=-34.79+i*10.94
            B.box(beam,x,y,.027,.39,.39,.018)
            B.tube(edge,(x,y,.032),(x,y,.044),.158,20)
            for j in range(5):B.box(grilles,x+.03*(j-2),y,.048,.012,.18,.009)
    B.finish(.006)
    for x,y,a in [(-49,-55,.28),(-58,-65,-.4),(-60,-47,2.),(-79,15,1.7),(-71,16,2.8)]:
        green.litter(x,y,4.6,2.2,.027,count=70)
    for x,y,z,ori,v in [(-71.1,44,.464,.3,2),(-70.27,44.65,.464,-2.37,8),(-59,46.6,.464,-.89,4)]:
        life.place('person',(x,y,z),ori,v)
    # Amenity bins / localised linear illumination under entry soffits
    for x,y in [(73,7),(-87,16),(16.5,-39),(-85,-56)]:
        life.place('bin',(x,y,.019),.06)
    for x,y in [(-58,-71.94),(-35,-68),(22,-71.1)]:
        green.litter(x,y,7.1,2.,.057,count=88)
    for x,y in [(-61,-66.4),(-53,-63.8),(-40,-59.7),(-27,-55.3)]:
        green.breeze(x,y,4,2.2,height=6,count=8)
def build():
    moon();detail()
    # Fine lawn fibres and leaf clusters in the low tracking shot, clipped to the diagonal edge.
    green.verge((-60,-72.32),(-24,-55.65),3.82,.039,1.14)
    for j in range(254):
        rr=random.Random(2760+j)
        xx=rr.uniform(-260,278);yy=rr.uniform(364,419)
        if xx<-15 or xx>100:green.tree(xx,yy,rr.uniform(11,18),rr.choice(['plane','camphor','plane']),-.07,seed=7823+j,lod=2)
    for i in range(430):
        rr=random.Random(9482+i)
        x=rr.uniform(-144,210);y=rr.uniform(-406,-322)
        if abs(x-9)<6:continue
        green.tree(x,y,rr.uniform(10,19),rr.choice(['camphor','camphor','plane','ginkgo']),-.07,seed=742+i,lod=2)
    for j in range(31):
        rx=-94+6.04*j
        if abs(rx)<8:continue
        ry=82.77+.188*max(rx,0)
        green.hedge(rx,ry,5.34,1.34,.733,-.057,seed=9603+j,flowers=j%3==0)
    for i in range(22):
        rr=random.Random(84790+i); x=-97+6.6*i;y=78.5+max(0,x*.17)
        if abs(x)>9:green.tree(x,y,rr.uniform(9,13),rr.choice(['camphor','ginkgo','plane']),-.07,seed=99048+i,lod=1)
    if (W/'emblem.py').exists():
        import emblem
        emblem.build()
    if (W/'traffic.py').exists():
        import traffic
        traffic.build()


