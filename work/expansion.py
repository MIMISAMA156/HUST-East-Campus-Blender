from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector as V
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
db=bpy.data
def duplicate_path(source):
    """Keep a film set sharing all unchanged geometry, with original foundation and slabs."""
    film=source.copy();film.name='02  |  影片原场景 · Film set'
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
    views=s.copy();views.name='03  |  选景浏览 · Studies'
    views.animation_data_clear()
    views.sequence_editor_clear()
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
