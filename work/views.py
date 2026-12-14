"""Inspect the additional cameras from the portable master."""
from pathlib import Path
import bpy,os,sys,json,time
W=Path(__file__).resolve().parent
argv=sys.argv[sys.argv.index('--')+1:]
master=W.parent/'outputs'/'HUST_East_Campus.blend'
bpy.ops.wm.open_mainfile(filepath=str(master))
D=bpy.data
scenes=sorted(D.scenes,key=lambda s:s.name)
assert len(scenes)==3
s,film,preview=scenes
print('CHECK',bpy.context.scene.name,flush=True)
report={}
assert bpy.context.scene==s
for scene in scenes:
    keys=sorted(scene.timeline_markers,key=lambda t:t.frame)
    n=len(keys)
    print(scene.name,'objects',len(scene.objects),'marks',n,'seq',bool(scene.sequence_editor),'nodes',bool(scene.use_nodes))
    for i,marker in enumerate(keys):
        scene.frame_set(marker.frame)
        assert scene.camera==marker.camera
    if scene!=preview:
        assert n==13 and [m.frame for m in keys]==[1,145,289,433,577,649,721,793,865,937,1009,1153,1297]
        assert len(scene.sequence_editor.strips)==7
        assert len(scene.objects)>7800
        for item in scene.node_tree.nodes:
            if item.type=='R_LAYERS':assert item.scene==scene
    report[scene.name]={'objects':len(scene.objects),'mesh':sum(o.type=='MESH' for o in scene.objects),'cameras':sum(o.type=='CAMERA' for o in scene.objects),'timeline':[(m.camera.name,m.frame) for m in keys]}
assert len(film.objects)<len(s.objects)
assert len(preview.objects)==len(s.objects)
for im in D.images:
    if im.source=='FILE':assert im.packed_file and min(im.size)>0,im.name
for snd in D.sounds:assert snd.packed_file and snd.samplerate==48000
assert not D.libraries
info={'scenes':report,'sounds':len(D.sounds),'images':len([im for im in D.images if im.source=='FILE']),'materials':len(D.materials),'media':'verified'}
(W/'extra.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
if argv[0]=='only':print('PORTABLE OK',flush=True)
else:
    folder=W/'portfolio';folder.mkdir(exist_ok=True)
    bpy.context.window.scene=preview
    c=preview
    c.render.use_persistent_data=True
    c.render.use_motion_blur=False
    c.render.resolution_x=640;c.render.resolution_y=360;c.render.resolution_percentage=100
    c.render.image_settings.file_format='JPEG';c.render.image_settings.quality=96
    c.cycles.device='CPU';c.cycles.samples=5;c.cycles.denoiser='OPENIMAGEDENOISE'
    if hasattr(c.cycles,'denoising_use_gpu'):c.cycles.denoising_use_gpu=False
    c.render.threads_mode='FIXED';c.render.threads=3
    keys=sorted(c.timeline_markers,key=lambda t:t.frame)
    for j,m in enumerate(keys):
        if len(argv)>1 and str(j) not in argv[1:]:continue
        c.frame_set(m.frame)
        c.render.filepath=str(folder/f'view{j:02d}.jpg')
        print('VIEW',j,c.frame_current,c.camera.name,round(c.view_settings.exposure,3),flush=True)
        bpy.ops.render.render(write_still=True)
    c.render.use_persistent_data=False
print('VERIFICATION COMPLETE',flush=True)
