"""Add independently designed interiors and viewing scenes to the film project."""
from pathlib import Path
import bpy,sys,json,math
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
db=bpy.data
from expansion import develop
s,film,views=develop()
bpy.context.preferences.filepaths.save_version=0
def text(name,words):
    t=db.texts.new(name)
    t.write(words);t.use_module=False
book=json.loads((W/'viewpoints.json').read_text(encoding='utf8'))
description="""01   设计主场景
保留电影的十三镜头和声音，扩展教学空间、地下层、南翼核心筒与西北滨水区。为展示用途设计的补充内容未经实测。物理楼层只代表本场景中的设计值。

02   影片原场景
与主场景共享主体模型、材质和相机。保留拍摄时的楼板与场地，不含后续增设的核心筒、地下细化与栈道。渲染发行基础画面时使用该场景，关闭合成器标题预览，按制作包用外部脚本调色。

03   选景浏览
在时间线上按以下帧号查看总平面、角部和新增设计空间。此视图不含片名，不改变正片的摄影机。
"""
description+='\n'+'\n'.join(f"{o['frame']:04}     {o['name']}" for o in book)
text('00a  选景与设计范围  |  Three scenes',description)
for path in [W/'deepcore.py',W/'lakeside.py',W/'expansion.py',W/'photos.py']:
    text('Source   /   '+path.name,path.read_text(encoding='utf-8-sig'))
for path in sorted(W.glob('*.md')):
    if path.name.startswith(('deepcore','studio','lakeside')):
        text('Notes   /   '+path.name,path.read_text(encoding='utf-8-sig'))
meta=db.texts.get('00  请先阅读  |  Read me')
if meta:meta.write('\n\n'+description)
deps=bpy.context.evaluated_depsgraph_get()
for o in list(s.objects):
    if o.type!='FONT' or o.data.font.filepath=='<builtin>':continue
    me=db.meshes.new_from_object(o.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
    ob=db.objects.new('字形 · '+o.name,me);ob.matrix_world=o.matrix_world.copy()
    ob['Text']=o.data.body;ob['Typeface']=o.data.font.name
    for c in list(o.users_collection):c.objects.link(ob)
    db.objects.remove(o,do_unlink=True)
for c in list(db.curves):
    if c.users==0:db.curves.remove(c)
for font in list(db.fonts):
    if font.users==0 and font.filepath!='<builtin>':db.fonts.remove(font)
for j,im in enumerate(db.images):
    if im.source!='FILE':continue
    if not im.packed_file:im.pack()
    if not im.filepath or im.filepath.endswith(('/','\\')):
        nm='//textures/Facade_'+str(j)+'.png'
        im.filepath_raw=nm
    elif not im.filepath.startswith('//'):
        im.filepath_raw='//textures/'+Path(im.filepath).name
    assert im.packed_file
for scene in (s,film,views):
    for obj in scene.objects:
        if obj.type=='CAMERA':obj.data.clip_end=max(1000,obj.data.clip_end)
bpy.context.window.scene=s
s.frame_set(198)
print('SCENES', [(x.name,len(x.objects),len(x.timeline_markers)) for x in db.scenes],flush=True)
output=W/'expanded.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
print('MASTER READY',output,output.stat().st_size,flush=True)
