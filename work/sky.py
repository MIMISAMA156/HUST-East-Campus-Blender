from atelier import *
def daylight(env='clouds.hdr'):
    s.render.engine='CYCLES';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
    s.cycles.transmission_bounces=3;s.cycles.transparent_max_bounces=6;s.cycles.sample_clamp_indirect=3
    s.cycles.blur_glossy=.5;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
    s.cycles.use_animated_seed=False
    s.render.use_persistent_data=True;s.render.resolution_percentage=100
    s.render.use_motion_blur=False;s.render.motion_blur_shutter=.36
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    w=s.world=db.worlds.new('云隙  |  武汉的秋天')
    w.use_nodes=True;ln=w.node_tree.links.new
    envt=node(w,'TexEnvironment',-574,85)
    envt.image=imagefile(env,'Linear Rec.709')
    tc=node(w,'TexCoord',-1113,128)
    mapping=node(w,'Mapping',-881,128)
    ln(tc.outputs['Generated'],mapping.inputs['Vector'])
    mapping.inputs['Rotation'].default_value[2]=radians(117)
    ln(mapping.outputs[0],envt.inputs[0])
    bg=w.node_tree.nodes['Background']
    ln(envt.outputs[0],bg.inputs[0]);bg.inputs['Strength'].default_value=1.54
    sun=db.lights.new('17°  |  金色时刻','SUN');sun.energy=6.05;sun.angle=.024;sun.color=(1.,.733,.485)
    ob=link(db.objects.new('斜阳  |  西南',sun),8)
    ob.location=(-65,-63,42.2);ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=-.01
    return ob,bg
def gpu(spp=6):
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX';pref.get_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU';s.cycles.samples=spp
    s.cycles.denoiser='OPTIX';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
def camera(name):
    d=db.cameras.new(name);d.clip_end=2700;d.clip_start=.103;d.sensor_width=36
    o=link(db.objects.new(name,d),9);return o
def look(o,p,q,lens,shift=0):
    o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
    o.data.shift_y=shift;o.data.dof.focus_distance=math.dist(p,q)
def snap(name,dim=880,q=96):
    folder=W/'proof';folder.mkdir(exist_ok=True)
    s.render.resolution_x=dim;s.render.resolution_y=round(dim*9/16)
    s.render.filepath=str(folder/(name+'.jpg'))
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=q
    t=time.monotonic();bpy.ops.render.render(write_still=True);print('FRAME',name,time.monotonic()-t,flush=True)

