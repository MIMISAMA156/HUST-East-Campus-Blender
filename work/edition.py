"""Thirty-six seconds into the score the camera cuts to the computing studio."""
import bpy,sys,time,math,json,os
from pathlib import Path
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
bpy.ops.wm.open_mainfile(filepath=str(W/'campus.blend'))
s=bpy.context.scene
import studio,labshot
cams=studio.build()
o=labshot.animate()
o.name='09a  光与几何'
o.data.name='09a  光与几何'
m=next(m for m in s.timeline_markers if m.frame==865)
m.frame=937;m.name='09b  折翼';m.camera.name=m.name
new=s.timeline_markers.new(o.name,frame=865);new.camera=o
e=float((W/'studio_exposure.txt').read_text(encoding='utf-8-sig').strip())
for f,x in [(865,e),(936,e),(937,.54),(1008,.54)]:
    s.view_settings.exposure=x
    s.view_settings.keyframe_insert(data_path='exposure',frame=f)
for fc in s.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.interpolation='LINEAR'
bpy.context.preferences.filepaths.save_version=0
s.frame_set(198)
print('Edition',len(s.timeline_markers),len(cams),s.camera.name,flush=True)
for f in (864,865,899,936,937):
    s.frame_set(f)
    print('ACTION',f,s.camera.name,s.camera.location[:],s.view_settings.exposure,flush=True)
    assert (s.camera==o)==(865<=f<=936)
s.frame_set(198)
bpy.ops.wm.save_as_mainfile(filepath=str(W/'edition.blend'),compress=False)
if sys.argv[-1]=='preview':
    s.render.resolution_percentage=38;s.render.use_motion_blur=False
    s.render.threads_mode='FIXED';s.render.threads=3
    s.cycles.device='CPU';s.cycles.samples=4;s.cycles.denoiser='OPENIMAGEDENOISE'
    if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.render.use_persistent_data=True
    for f in (866,904,936,937):
        s.frame_set(f);s.render.filepath=str(W/'proof'/('lab'+str(f)+'.jpg'));bpy.ops.render.render(write_still=True)
    s.render.use_persistent_data=False
print('EDITION READY',flush=True)
