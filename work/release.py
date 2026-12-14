"""Read a self-contained scene from disk and perform a clean delivery save."""
from pathlib import Path
import bpy,sys,os,json
from mathutils import Vector as V
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'expanded.blend'))
s=bpy.context.scene
assert len(bpy.data.scenes)==3 and len(s.timeline_markers)==13
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
assert all(u.packed_file for u in bpy.data.sounds)
east=next(o for o in s.objects if o.name.startswith('East  |') and o.type=='CAMERA')
east.location=(146,-108,24.5)
east.rotation_euler=(V((64,-39,16.5))-east.location).to_track_quat('-Z','Y').to_euler()
east.data.lens=30.
east.data.dof.focus_distance=(V((64,-39,16.5))-east.location).length
table=root/'viewpoints.json'
locs=json.loads(table.read_text(encoding='utf8'))
for row in locs:
    if row['name']==east.name:row['pos']=list(east.location)
table.write_text(json.dumps(locs,ensure_ascii=False,indent=2),encoding='utf8')
for p in ['studio/README.md','studio_clearance.txt','deepcore_check.json','lakeside_clearance.txt','inputs.md','textures/sources.json','life/traffic.json','life/sources.json']:
    if (root/p).exists():
        t=bpy.data.texts.new('Docs   /   '+p);t.write((root/p).read_text(encoding='utf-8-sig'));t.use_module=False
for scene in bpy.data.scenes:
    scene.frame_set(198 if not scene.name.startswith('03') else 361)
    for st in (list(scene.sequence_editor.strips) if scene.sequence_editor else []):
        assert st.frame_final_duration==1440 and st.sound.packed_file
s.frame_set(198)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root.parent/'outputs'/'HUST_East_Campus.blend'),compress=True,relative_remap=False)
print('Delivery save',s.name,len(s.objects),len(bpy.data.scenes),len(bpy.data.images),len(bpy.data.sounds),flush=True)
