"""Three-second westbound dolly and rack focus inside the level-four lab.

Call animate() after studio.build(). Only the new camera and its own action
curves are authored. Attach its marker at 865 in the master assembly script.
"""
import math,bpy
from mathutils import Vector as V,Matrix as M
T=M.Translation((4.2825,59.384,14.28))@M.Rotation(math.atan2(89,239),4,'Z')@M.Translation((24,-21.55,0))
def mix(a,b,t):return a+(b-a)*t
def smooth(u):
    u=max(0.,min(1.,u))
    return u*u*(3-2*u)
def eval_pose(frame):
    t=(frame-865)/71
    u=t*.495+.505*t*t*(3.-2.*t)
    p=V((mix(4.981,1.797,u),mix(5.463,4.224,u)-.118*math.sin(t*math.pi),mix(1.254,1.719,u)+.012*math.sin(t*math.pi)))
    yaw=mix(.018,.508,u)
    pitch=mix(-.065,-.025,u)
    aim=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    focal=mix(36.4,27.9,u)
    near=(V((4.756,6.582,1.092))-p).length
    far=(V((6.512,15.755,2.024))-p).length
    diopters=mix(1/near,1/far,smooth((t-.135)/.606))
    fnum=mix(2.76,5.23,smooth((t-.137)/.617))
    return T@p,T.to_3x3()@aim,focal,1./diopters,fnum
def animate():
    name='09A  课间 · 光与几何'
    cam=bpy.data.cameras.new(name)
    cam.clip_start=.044;cam.clip_end=320.;cam.sensor_width=36.
    cam.dof.use_dof=True;cam.dof.aperture_blades=9
    obj=bpy.data.objects.new(name,cam)
    obj['建议曝光']=.34
    coll=next((c for c in bpy.context.scene.collection.children if c.name.startswith('09')),None)
    (coll or bpy.context.scene.collection).objects.link(obj)
    prev=None
    for f in range(864,938):
        p,a,mm,focus,iris=eval_pose(f)
        obj.location=p
        rot=a.to_track_quat('-Z','Y').to_euler()
        if prev is not None:rot.make_compatible(prev)
        obj.rotation_euler=rot;prev=rot.copy()
        cam.lens=mm;cam.dof.focus_distance=focus;cam.dof.aperture_fstop=iris
        for prop in ['location','rotation_euler']:obj.keyframe_insert(prop,frame=f)
        cam.keyframe_insert('lens',frame=f)
        cam.dof.keyframe_insert('focus_distance',frame=f)
        cam.dof.keyframe_insert('aperture_fstop',frame=f)
    for owner in [obj,cam]:
        if owner.animation_data and owner.animation_data.action:
            for curve in owner.animation_data.action.fcurves:
                for k in curve.keyframe_points:k.interpolation='LINEAR'
    return obj
