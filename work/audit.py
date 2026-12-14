from pathlib import Path
import bpy,sys,math,os,json,time,hashlib
root=Path(__file__).resolve().parent;out=root.parent/'outputs'
master=out/'HUST_East_Campus.blend'
bpy.ops.wm.open_mainfile(filepath=str(master))
s=bpy.context.scene;db=bpy.data
items=[o for o in s.objects if o.type=='MESH']
geom=set(o.data for o in items)
images=[im for im in db.images if im.source!='VIEWER' and im.type!='RENDER_RESULT']
data=dict(blender=bpy.app.version_string,scene=s.name,scale=s.unit_settings.scale_length,units=s.unit_settings.system,resolution=[s.render.resolution_x,s.render.resolution_y],fps=s.render.fps,frames=[s.frame_start,s.frame_end],objects=len(s.objects),materials=len(db.materials),meshes=len(geom),mesh_objects=len(items),authored_mesh_triangles=sum(len(g.loops)-2*len(g.polygons) for g in geom),placed_mesh_triangles=sum(len(o.data.loops)-2*len(o.data.polygons) for o in items),cameras=len([o for o in s.objects if o.type=='CAMERA']),timeline=[(m.name,m.frame,m.camera.name) for m in sorted(s.timeline_markers,key=lambda m:m.frame)],actions=len(db.actions),trees=len(db.collections['植栽 01 | 乔木'].objects),sounds=[(u.name,bool(u.packed_file),u.samplerate) for u in db.sounds],strips=[(st.name,st.mute,st.frame_final_duration) for st in s.sequence_editor.strips],imagecount=len(images),fonts=[(f.name,f.filepath) for f in db.fonts],bad_images=[],images=[],profiles=len(db.texts),linked_libraries=len(db.libraries))
for im in images:
    try:
        dims=list(im.size);l=im.packed_file.size if im.packed_file else 0
        if min(dims)<=0 or not l: data['bad_images'].append((im.name,dims,l))
        data['images'].append((im.name,dims,l,im.source,im.filepath))
    except Exception as e:data['bad_images'].append((im.name,str(e)))
data['all_media_packed']=not data['bad_images'] and all(e[1] for e in data['sounds'])
data['master_bytes']=master.stat().st_size
assert s.unit_settings.scale_length==1 and len(s.timeline_markers)==13
assert s.frame_end==1440 and data['cameras']>=13
assert all(st.frame_final_duration==1440 for st in s.sequence_editor.strips)
(root/'verified.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('RESULT',data['all_media_packed'],data['bad_images'],len(images),len(db.sounds),data['fonts'],flush=True)
assert data['all_media_packed']
if sys.argv[-1]=='audio':
    bpy.ops.sound.mixdown(filepath=str(root/'sound'/'reopen.wav'),container='WAV',codec='PCM',format='S24',channels='STEREO',accuracy=1024)
if sys.argv[-1]=='still':
    s.render.threads_mode='FIXED';s.render.threads=4
    s.render.resolution_percentage=28;s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8'
    s.render.use_motion_blur=False;s.cycles.device='CPU';s.cycles.samples=2;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.frame_set(190)
    s.render.filepath=str(root/'proof'/'readback.png')
    bpy.ops.render.render(write_still=True)
    s.render.use_persistent_data=False
