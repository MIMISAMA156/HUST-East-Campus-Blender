import bpy, pathlib
bpy.ops.wm.read_homefile(use_empty=True)
s=bpy.context.scene
s.name='喻家湖畔  |  East Campus'
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1.0
s.render.engine='CYCLES'
s.render.fps=24
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.frame_start=1
s.frame_end=1440
s['Production']='GPT 6.3 astra'
s['Building']='华中科技大学 · 计算机大楼 | 8F + B1'
s['Origin']='建筑双翼中轴 · 场地完成面 · 米'
for title in ['01  西楼  WEST','02  东楼  EAST','03  空中连廊  LINK','04  红庭  LOBBY','05  湖溪河  WATER','06  场地  GROUND','07  街区  DISTRICT','08  日光  SKY','09  摄影  LENSES','10  风  MOTION']:
    s.collection.children.link(bpy.data.collections.new(title))
bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path('work/axis.blend').resolve()))
print(s.name,s.unit_settings.system,s.frame_end, bpy.app.version_string)

