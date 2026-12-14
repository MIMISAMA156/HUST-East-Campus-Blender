"""Portable Blender master. Load the clean render scene first. No startup handlers."""
from pathlib import Path
import bpy,sys,os,json,math
root=Path(__file__).resolve().parent
out=root.parent/'outputs';out.mkdir(exist_ok=True)
db=bpy.data;s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
s.name='秋水连廊  |  华中科技大学 · 东校区'
s['独立建模 · 摄影 · 作曲 · 声音设计']='GPT 6.3 astra'
s['测绘说明']='视觉复原，建筑尺度由公开总平与卫星影像估算。楼高、室内、屋顶设备和配景含艺术推演。'
s['Render']='1920 × 1080  |  24p  |  1440 frames  |  Cycles'
s['音频']='默认启用总混。需单独混音时静音第 1 轨总混，解除第 2 至 7 轨的静音。'
s.frame_set(198)
# Freeze the outlines of the signage without redistributing desktop fonts.
deps=bpy.context.evaluated_depsgraph_get()
for o in list(s.objects):
    if o.type!='FONT' or o.data.font.filepath=='<builtin>':continue
    name=o.name;val=o.data.body;face=o.data.font.name
    me=db.meshes.new_from_object(o.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
    ob=db.objects.new('铸字 · '+name,me);ob.matrix_world=o.matrix_world.copy()
    ob['Text']=val;ob['Original typeface']=face
    for c in list(o.users_collection):c.objects.link(ob)
    db.objects.remove(o,do_unlink=True)
for x in list(db.curves):
    if x.users==0:db.curves.remove(x)
for f in list(db.fonts):
    if not f.users and f.filepath!='<builtin>':db.fonts.remove(f)
for m in list(db.meshes):
    if m.name.startswith('屋面  |  冷凝机组') and m.use_fake_user:
        m.use_fake_user=False
        if m.users==0:db.meshes.remove(m)
if '10  风  MOTION' in db.collections and not db.collections['10  风  MOTION'].objects:
    db.collections.remove(db.collections['10  风  MOTION'])
for c in list(s.collection.children):
    if c.name=='植栽 05 | 风':c.name='10  风  |  飘叶与翻转'
    if c.name=='街道 | Mobility and campus life':c.name='11  街景  |  行人与单车'
    if c.name=='西翼 | 中庭':c.name='12  西翼  |  中庭 · 钢琴 · 工作室'
    if c.name[:2].isdigit():c.color_tag='COLOR_0'+str((int(c.name[:2])-1)%8+1)
    elif c.name.startswith('植栽'):c.color_tag='COLOR_04'
# Stereo film master, plus source groups. Sound strips alone leave F12 on the 3D camera.
sq=s.sequence_editor_create()
sources=[('01    全片总混    |    Film master',root/'sound'/'Between_Two_Wings_Mix.wav'),
         ('02    秋水连廊    |    Music',root/'score'/'music.wav')]
sources+=list(zip(['03    风与叶    |    Wind','04    湖溪河    |    Water','05    林间鸟声    |    Birds','06    单车与脚步    |    Foley','07    中庭    |    Atrium'],sorted((root/'sound').glob('0*.wav'))))
for j,(title,file) in enumerate(sources):
    st=sq.strips.new_sound(title,str(file),j+1,1)
    st.sound.pack();st.sound.filepath='//audio/'+file.name
    st.sound.name=title;st.mute=j>0;st.volume=1.0 if j==0 else 1.342
    st.show_waveform=True
    assert st.frame_final_duration==1440 and st.sound.packed_file
    st.select=False
s.render.use_sequencer=True
s.sync_mode='AUDIO_SYNC'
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
    im=db.images.load(str(root/'titles'/(key+'.png')),check_existing=True);im.name=name;im.pack();im.filepath='//titles/'+key+'.png'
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
# In 3D mode every datablock stays fully editable.
def notes(name,contents):
    t=db.texts.new(name);t.write(contents);t.use_module=False
notes('00  请先阅读  |  Read me','''秋水连廊   /   BETWEEN TWO WINGS
华中科技大学东校区计算机大楼
独立建模、摄影、作曲与声音设计   GPT 6.3 astra

场景为视觉复原。单位是米，X 向东，Y 向北，Z 向上。中心为楼群中轴地面。翼楼位置按规划图和卫星底图估算。地上 8 层，地下 1 层。层高、退台、房间、屋顶机电和景观含设计补全，近邻简化程度随距离增大。地下室建有底板、边墙与柱网。公开资料不足以还原所有房间和地下交通。

13 台成片摄影机与时间线标记对应，1 至 1440 帧每秒 24 帧。默认打开北侧航拍。数字键盘 0 可切换摄影机。画面采用 Cycles，原生 1920 × 1080。光照按武汉校园的秋景和低角度暖阳设计，片尾为蓝调时段。交付视频采用同一三维场景逐帧渲染。

声音保存在视频序列编辑器内。声道 1 为总混，声道 2 到 7 是独立配乐和环境分组，默认只听总混。字幕、海报、材质、天空与音频均内置，无需联网。门头的系统字体已转成可编辑网格。

合成器的“显示片名与柔光”开关可预览标题和轻度柔光，关闭可取原始三维画面。发行视频另有分镜曲线、色彩、光晕、轻微色差、颗粒和字幕处理，完整代码及重建指引见制作包。工程中收录的文本仅供阅读，不会自动执行。
''')
notes('01  依据与尺度  |  References',(root/'survey/Survey.md').read_text(encoding='utf8'))
notes('02  植栽与授权  |  Planting',(root/'green_assets/CREDITS.md').read_text(encoding='utf8'))
notes('03  声音与乐谱  |  Music',(root/'score/README.md').read_text(encoding='utf8'))
notes('04  轨迹检验  |  Clearance',(root/'atrium_final_qc.txt').read_text(encoding='utf8'))
for file in ['studio','labshot','edition','atelier','wings','sky','gardens','planting','green','emblem','terraces','riverside','district','life','traffic','atrium','finishing','lenses','render','titles','foley','finish','film']:
    notes('Source   /   '+file+'.py',(root/(file+'.py')).read_text(encoding='utf-8-sig'))
for image in db.images:
    if image.source=='FILE':
        if not image.packed_file:image.pack()
        assert image.packed_file
        if image.filepath:
            image.filepath_raw='//textures/'+Path(image.filepath).name
        else:image.filepath_raw='//textures/Surface_'+str(list(db.images).index(image))+'.png'
s.frame_set(198)
for screen in db.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active
            v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=7
            v.region_3d.view_distance=173
            v.region_3d.view_location=(0,2,11)
            v.shading.type='SOLID';v.shading.light='STUDIO';v.shading.color_type='MATERIAL'
            v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
            v.overlay.show_overlays=False
for obj in bpy.context.selected_objects:obj.select_set(False)
output=out/'HUST_East_Campus.blend'
print('PACK',len(s.objects),len(db.images),len(db.sounds),len(db.materials))
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
print('MASTER READY',output,output.stat().st_size,flush=True)
