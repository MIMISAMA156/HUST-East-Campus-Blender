from pathlib import Path
import bpy,sys,time,os,datetime,json
W=Path(__file__).resolve().parent
argv=sys.argv[sys.argv.index('--')+1:]
src=W/'edition.blend' if (W/'edition.blend').exists() else W/'campus.blend'
if len(argv)>2:src=Path(argv[2]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(src))
s=bpy.context.scene
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU'
s.cycles.denoiser='OPTIX';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.render.use_persistent_data=True
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.385
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16'
s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=1
s.render.use_sequencer=False
s.render.fps=24;s.render.fps_base=1.
out=W/'negative'
out.mkdir(exist_ok=True)
t0=time.monotonic()
cuts=sorted(m.frame for m in s.timeline_markers if m.camera)
for f in range(int(argv[0]),int(argv[1])+1):
    if (W/'pause_render').exists():break
    p=out/f'{f:04}.png'
    if p.exists() and p.stat().st_size>200000:continue
    samples=[22,24,21,23,23,22,25,22,22,24,24,28,26]
    if (W/'sampling.json').exists():samples=json.loads((W/'sampling.json').read_text(encoding='utf-8-sig'))
    shot=sum(k<=f for k in cuts)-1
    if len(cuts)==12 and f>=937:shot+=1
    s.cycles.samples=samples[shot];s.frame_set(f)
    temp=out/f'temp{f:04}.png'
    s.render.filepath=str(temp);t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    assert temp.stat().st_size>200000
    temp.replace(p)
    record=[f,shot+1,s.cycles.samples,round(time.monotonic()-t,3),round(time.monotonic()-t0,2),datetime.datetime.now().isoformat(timespec='seconds'),p.stat().st_size]
    with open(W/'frames.csv','a',encoding='utf8') as h:h.write(','.join(map(str,record))+'\n')
    print('FINISHED',record,flush=True)
s.render.use_persistent_data=False
print('END TAKE',flush=True)
