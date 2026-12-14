import planting,lenses
planting.treesAndBuildings()
import finishing
finishing.build()
if (W/'riverside.py').exists():
    import riverside
    riverside.build()
if (W/'terraces.py').exists():
    import terraces
    terraces.build()
print('MODELED',round(time.monotonic()-start,3),len(s.objects),flush=True)
cameras=lenses.rig(sun,bg)
lenses.mist()
sky.gpu(16)
s.render.use_motion_blur=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16'
s.render.filepath='//render/frame_'
s['Coordinates']='X east  Y north  |  114.4245°E  30.5126°N approx'
s['Local plan']='0.2855 m / pixel | 500,495 | visual reconstruction'
s['Art']='GPT 6.3 astra'
s['Duration']='1,440 independently timed camera positions / 24 fps'
s.frame_set(194)
for screen in db.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_end=4000;space.clip_start=.1
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=7.4
            space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
            space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(W/'campus.blend'),compress=False)
print('BUILT',time.monotonic()-start,flush=True)
if mode=='final':
    s.render.use_motion_blur=False;sky.gpu(6)
    for f in (46,201,341,476,597,647,678,867,947,1000,1110,1250,1350,1435):
        s.frame_set(f);sky.snap('f'+str(f),880)
if mode=='check':
    s.render.use_motion_blur=False;sky.gpu(5)
    for f in (1,81,144,156,277,289,366,431,437,521,576,602,648,690,752,829,865,929,1008,1009,1084,1152,1153,1258,1301,1430):
        s.frame_set(f);sky.snap('u'+str(f),912)
s.render.use_persistent_data=False
