from sky import *
# time, shot, start/end location, start/end subject, focal lengths, exposure compensation, aperture
shots=[
(0,'01  湖溪初照',(122.5,15,-.77),(113.8,32,.4),(71,39,4.1),(70,40,15),30,26,.48,5.6),
(6,'02  两翼',(45,292,153),(-14,269,121),(1,2,17),(0,5,16),38,37,.39,6.3),
(12,'03  校园漫游',(-59,-69,1.07),(-52,-63.3,1.26),(-50,-59,1.4),(-43.6,-55,1.48),38,39,.27,2.9),
(18,'04  穿行',(-4,-59,2.21),(-1,-32,2.46),(-6,1,12.32),(-2,2,10.3),30,26,.23,5.6),
(24,'05  红庭',(56.8,-8.4,2.42),(52.3,-7.35,3.42),(46,6.6,5.22),(44.2,6.55,5.83),34,38,1.3,3.6),
(27,'06  序厅',(-59.61,37.62,2.48),(-61.49,38.82,2.12),(-65.1,42.66,2.11),(-65.,42.32,1.89),31,34,1.26,3.6),
(30,'07  共鸣',(-63.42,39.42,1.73),(-63.94,39.68,1.65),(-64.86,41.98,1.374),(-64.86,41.97,1.32),55,59,1.19,2.4),
(33,'08  追光',(-62.6,41.6,2.55),(-62.95,41.11,4.03),(-66.1,45.5,11.7),(-64.92,46.38,19.),17,18,1.12,5.6),
(36,'09  折翼',(154,-64,26.5),(122,-113,36.1),(90,-56,18),(55,-34,17.5),31,34,.54,5.6),
(42,'10  树影',(-84.23,17.47,1.22),(-76.3,17.32,1.89),(-66,7,3.6),(-59,9,6.7),34,30,.62,3.1),
(48,'11  远眺',(-111,-267,136),(-41,-260,119),(1,4,11),(1,6,17),36,35,.23,6.3),
(54,'12  灯火',(103,170,19.1),(86,183,22.5),(16,40,16),(14,37,17),34,33,1.07,5.6)]
def linear(a):
    if not a.animation_data or not a.animation_data.action:return
    for f in a.animation_data.action.fcurves:
        for k in f.keyframe_points:k.interpolation='LINEAR'
def kf(a,path,t,val):
    setattr(a,path,val);a.keyframe_insert(data_path=path,frame=t)
def rig(sun,bg):
    cameras=[]
    for j,(t,name,p,q,r,u,l,ll,exp,ap) in enumerate(shots):
        o=camera(name);cameras.append(o);a=round(t*24)+1;b=round(shots[j+1][0]*24) if j+1<len(shots) else 1440
        mk=s.timeline_markers.new(name,frame=a);mk.camera=o
        o.data.dof.use_dof=True;o.data.dof.aperture_fstop=ap;o.data.dof.aperture_blades=9
        prev=None
        for f in range(a-1,b+2):
            v=(f-a)/(b-a);e=v*.69+.31*(3*v**2-2*v**3)
            tr=V(p).lerp(V(q),e);target=V(r).lerp(V(u),e)
            if j in [1,8,10,11]:
                d=V(q)-V(p); tr+=V((d.y,-d.x,0))*(.040*sin(v*pi))
                tr.z+=.85*sin(pi*e)
            look(o,tr,target,l*(1-e)+ll*e)
            if prev is not None:
                rot=o.rotation_euler.copy();rot.make_compatible(prev);o.rotation_euler=rot
            prev=o.rotation_euler.copy()
            o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
            o.data.keyframe_insert(data_path='lens',frame=f)
            o.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
        linear(o);linear(o.data)
        for f in (a,b):kf(s.view_settings,'exposure',f,exp)
    s.camera=cameras[0]
    for f,ang,h,pow,col,amb,light in [(1,-133,24.85,6.1,(1.,.769,.542),1.56,6.1),(864,-133,23.1,6.,(1.,.731,.506),1.5,6.4),(865,-147,16.45,6.1,(1.,.655,.371),1.175,7.8),(1152,-149,14.3,5.62,(1.,.625,.33),1.09,8.68),(1153,-150,11.1,5.42,(1.,.559,.273),.902,9.14),(1296,-150,9.51,4.83,(1.,.523,.25),.85,10.),(1297,-152,4,.58,(1.,.482,.234),.187,16.),(1440,-152,1,.135,(1.,.389,.186),.090,20.)]:
        p=radians(ang);e=radians(h)
        kf(sun,'rotation_euler',f,(-V((cos(p)*cos(e),sin(p)*cos(e),sin(e)))).to_track_quat('-Z','Y').to_euler())
        kf(sun.data,'color',f,col);kf(sun.data,'energy',f,pow)
        kf(bg.inputs['Strength'],'default_value',f,amb)
        kf(led.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',f,light)
    for data in [s,sun,sun.data,s.world.node_tree,led.node_tree]:linear(data)
    s.frame_set(188)
    return cameras
def mist():
    s.use_nodes=True;nt=s.node_tree;nodes=nt.nodes;ln=nt.links.new;nodes.clear()
    s.view_layers[0].use_pass_z=True
    m=s.world.mist_settings;m.start=13;m.depth=1250;m.falloff='LINEAR'
    source=nodes.new('CompositorNodeRLayers');source.location=(-710,160)
    mix=nodes.new('CompositorNodeMixRGB');mix.location=(-224,170)
    fog=nodes.new('CompositorNodeMapRange');fog.location=(-475,-138)
    fog.use_clamp=True
    for j,n in enumerate((27,1600,0,.52)):fog.inputs[j+1].default_value=n
    ln(source.outputs['Depth'],fog.inputs[0])
    horizon=nodes.new('CompositorNodeMath');horizon.operation='LESS_THAN';horizon.location=(-467,-370)
    ln(source.outputs['Depth'],horizon.inputs[0]);horizon.inputs[1].default_value=1980.
    mult=nodes.new('CompositorNodeMath');mult.operation='MULTIPLY';mult.location=(-219,-140)
    ln(fog.outputs[0],mult.inputs[0]);ln(horizon.outputs[0],mult.inputs[1])
    ln(mult.outputs[0],mix.inputs[0]);ln(source.outputs['Image'],mix.inputs[1])
    for k,c in [(1,(.46,.573,.669,1)),(864,(.46,.573,.669,1)),(865,(.588,.52,.463,1)),(1296,(.644,.512,.442,1)),(1297,(.158,.196,.255,1)),(1440,(.074,.099,.155,1))]:
        kf(mix.inputs[2],'default_value',k,c)
    output=nodes.new('CompositorNodeComposite');output.location=(9,145);ln(mix.outputs[0],output.inputs[0])
