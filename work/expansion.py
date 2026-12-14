from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector as V
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
db=bpy.data
def film_look(s):
    def kf(owner,key,frame,val):
        setattr(owner,key,val)
        owner.keyframe_insert(data_path=key,frame=frame)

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

    # Native final-look preview. Full precision display-referred grading is saved with its source.
    nt=s.node_tree;ln=nt.links.new
    outnode=next(i for i in nt.nodes if i.type=='COMPOSITE')
    raw=outnode.inputs[0].links[0].from_socket
    nodes=nt.nodes
    def create(t,name,x,y):
        n=nodes.new('CompositorNode'+t);n.name=name;n.label=name;n.location=(x,y)
        return n
    def point(p,f,val):
        p.default_value=val;p.keyframe_insert('default_value',frame=f)
    gl=create('Glare','01   轻柔高光   |   Bloom',50,250)
    gl.glare_type='FOG_GLOW';gl.quality='MEDIUM'
    gl.inputs['Threshold'].default_value=1.24
    gl.inputs['Strength'].default_value=.105
    ln(raw,gl.inputs[0])
    last=gl.outputs[0]
    grade=create('MixRGB','02   暖色滤镜   |   Warmth',349,250)
    grade.blend_type='MULTIPLY';grade.inputs[2].default_value=(1.118,.995,.893,1.)
    grade.inputs[0].default_value=.595
    ln(last,grade.inputs[1]);last=grade.outputs[0]
    for i,(name,times) in enumerate([('片名   |   秋水连廊',(13,42,111,137)),('地点   |   东校区',(153,175,250,275)),('署名   |   GPT 6.3 astra',(1310,1340,1413,1437))]):
        key='ABC'[i]
        im=db.images[name]
        tex=create('Image',name,683+i*426,-245);tex.image=im
        scale=create('Scale','适配分辨率  '+key,675+i*426,-31);scale.space='RENDER_SIZE'
        ln(tex.outputs[0],scale.inputs[0])
        over=create('AlphaOver',key+'  字幕叠印',800+i*426,240)
        ln(last,over.inputs[1]);ln(scale.outputs[0],over.inputs[2])
        for f,k in zip(times,[0.,1.,1.,0.]):point(over.inputs[0],f,k)
        last=over.outputs[0]
    fade=create('MixRGB','映入与淡出   |   24p',2013,190)
    fade.inputs[1].default_value=(.0,.0,.0,1.)
    ln(last,fade.inputs[2])
    for f,v in [(1,0.),(18,1.),(1405,1.),(1440,0.)]:point(fade.inputs[0],f,v)
    toggle=create('Switch','显示片名与柔光  |  Title preview',2301,174)
    toggle.check=True;ln(raw,toggle.inputs[0]);ln(fade.outputs[0],toggle.inputs[1])
    outnode.location=(2592,226);ln(toggle.outputs[0],outnode.inputs[0])
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16'
    s.render.filepath='//renders/Autumn_';s.cycles.samples=24
    s.cycles.preview_samples=10;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.385
    s.render.use_persistent_data=True
    s.render.resolution_percentage=100
    s.render.fps=24;s.render.fps_base=1.

def shared_scene(src,name,film=False):
    """Use independent scene-owned memory for view layers, render settings and strips."""
    target=db.scenes.new(name)
    for col in src.collection.children:target.collection.children.link(col)
    for obj in src.collection.objects:target.collection.objects.link(obj)
    target.world=src.world
    target.render.engine=src.render.engine
    for owner,props in [
        ('unit_settings','system scale_length'),
        ('render','fps fps_base resolution_x resolution_y resolution_percentage film_transparent use_persistent_data use_motion_blur motion_blur_shutter filepath'),
        ('cycles','device samples preview_samples max_bounces diffuse_bounces glossy_bounces transmission_bounces transparent_max_bounces sample_clamp_indirect blur_glossy caustics_reflective caustics_refractive use_denoising denoiser use_adaptive_sampling use_animated_seed'),
        ('view_settings','view_transform look gamma exposure')]:
        for prop in props.split():
            setattr(getattr(target,owner),prop,getattr(getattr(src,owner),prop))
    target.render.image_settings.file_format='PNG'
    target.render.image_settings.color_depth='16'
    target.frame_start=src.frame_start
    target.frame_end=src.frame_end
    target.camera=src.camera
    if film:
        for item in src.timeline_markers:
            mark=target.timeline_markers.new(item.name,frame=item.frame)
            mark.camera=item.camera
        target.animation_data_create()
        target.animation_data.action=src.animation_data.action.copy()
        # Recreate strips without duplicating sample data.
        editor=target.sequence_editor_create()
        tracks=[W/'sound'/'Between_Two_Wings_Mix.wav',W/'score'/'music.wav',*sorted((W/'sound').glob('0*.wav'))]
        for item in src.sequence_editor.strips:
            track=editor.strips.new_sound(item.name,str(tracks[item.channel-1]),item.channel,1)
            temporary=track.sound
            track.sound=item.sound
            if temporary.users==0:db.sounds.remove(temporary)
            track.mute=item.mute
            track.volume=item.volume
            track.show_waveform=True
            track.select=False
            assert track.frame_final_duration==1440
        target.render.use_sequencer=True
        target.sync_mode='AUDIO_SYNC'
        film_look(target)
        target.frame_set(src.frame_current)
    return target

def duplicate_path(source):
    """Keep a film set sharing all unchanged geometry, with original foundation and slabs."""
    film=shared_scene(source,'02  |  影片原场景 · Film set',True)
    frozen={}
    for c in list(film.collection.children):
        if not c.name.startswith(('01  ','02  ','05  ','06  ')):continue
        clone=c.copy();clone.name='Film   /   '+c.name
        film.collection.children.unlink(c);film.collection.children.link(clone)
        for o in list(clone.objects):
            if o.type!='MESH' or ('楼板' not in o.name and '溪岸  |  卵石护坡' not in o.name and '路网  |  喻家湖东路' not in o.name):continue
            op=o.copy();op.data=o.data.copy();op.name='Film   /   '+o.name
            clone.objects.unlink(o);clone.objects.link(op)
            frozen[op]=o
    assert len(frozen)>=18
    film['版本']='影片的三维场景。保留原始楼板和场地。拓展设计在场景 01，未在成片中单独取景。'
    print('Preserved original media',len(film.objects),len(frozen),flush=True)
    return film
def extra_cam(c,name,pos,aim,lens,ortho=0):
    d=db.cameras.new(name);ob=db.objects.new(name,d);c.objects.link(ob)
    d.clip_start=.1;d.clip_end=3000;d.lens=lens
    ob.location=pos;ob.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
    if ortho:
        d.type='ORTHO';d.ortho_scale=ortho;ob.rotation_euler=(0,0,0)
    d.dof.focus_distance=math.dist(pos,aim)
    ob['Use']='选景预览 · 不参与十三镜头的动画切换'
    return ob
def develop():
    s=bpy.context.scene
    film=duplicate_path(s)
    assert bpy.context.scene==s
    s.name='01  |  秋水连廊 · 设计主场景'
    for target in (s,film):
        for n in target.node_tree.nodes:
            if n.type=='R_LAYERS':n.scene=target
    original=set(m.camera for m in s.timeline_markers if m.camera)
    import deepcore,lakeside
    for module in [deepcore,lakeside]:
        print('ADDING',module.__name__,flush=True)
        module.build()
        bpy.context.view_layer.update()
    c=db.collections.new('19  选景  |  补充视点');s.collection.children.link(c)
    plan=extra_cam(c,'Plan  |  北上 · 总平面',(2,4,410),(2,4,0),45,322)
    front=extra_cam(c,'Front  |  喻家湖东路',(-94,-271,146),(2,2,13),35)
    north=extra_cam(c,'North  |  屋顶与梯台',(24,309,158),(2,4,14),40)
    east=extra_cam(c,'East  |  河口',(146,-108,24.5),(64,-39,16.5),30)
    link=extra_cam(c,'Bridge  |  连廊',(18,-75,1.75),(0,0,12.2),29)
    extra=sorted((o for o in s.objects if o.type=='CAMERA' and o not in original),key=lambda o:o.name)
    for o in extra:o.data.display_size=.53
    assert len(film.timeline_markers)==13 and len(s.timeline_markers)==13
    # Same 3D objects in an independent scene with only the still cameras.
    views=shared_scene(s,'03  |  选景浏览 · Studies')
    views.animation_data_clear()
    views.render.use_sequencer=False
    views.timeline_markers.clear()
    views.use_nodes=False
    views.render.use_compositing=False
    views.render.use_motion_blur=False
    views.render.filepath='//renders/Studies_'
    views.render.resolution_percentage=100;views.frame_start=1;views.frame_end=24*len(extra)
    overview=[]
    for j,o in enumerate(extra):
        f=j*24+1
        mark=views.timeline_markers.new(o.name,frame=f)
        mark.camera=o
        ex=.16
        title=' '.join(c.name for c in o.users_collection)
        if any(a in title for a in ('机房','作室','自习','教学','研习','研讨','教室','书','东翼','阅读')):ex=1.12
        if any(a in title for a in ('竖向','交通','地库','电梯','楼梯')):ex=1.65
        if '建议曝光' in o:ex=o['建议曝光']
        for i in (f,f+23):
            views.view_settings.exposure=ex
            views.view_settings.keyframe_insert(data_path='exposure',frame=i)
        overview.append({'frame':f,'name':o.name,'collection':title,'exposure':ex,'pos':list(o.location)})
    views.camera=extra[0];views.frame_set(1)
    views['说明']='每隔 24 帧切换一个检查视点，供查看功能空间、屋顶与场地。无配乐和片头。'
    (W/'viewpoints.json').write_text(json.dumps(overview,ensure_ascii=False,indent=2),encoding='utf8')
    print('ADDITIONAL CAMERAS',len(extra),flush=True)
    s['补充空间']='南翼电梯、楼梯、地下层、东翼教学空间及西北湖畔均为美术补全。场景 02 保留影片拍摄时的布景。'
    assert bpy.context.scene==s
    s.frame_set(198)
    return s,film,views
