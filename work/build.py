from pathlib import Path
import sys,bpy,os,time
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
bpy.ops.wm.open_mainfile(filepath=str(root/'axis.blend'))
from atelier import *
import wings,sky
mode=sys.argv[-1];start=time.monotonic()
sun,bg=sky.daylight()
wings.mainblock()
print('Shell',time.monotonic()-start,flush=True)
if mode=='shell':
    B=Batch(6,'地');B.box(flagstone,0,0,-.055,800,800,.11);B.finish()
    o=sky.camera('test');s.camera=o
    sky.gpu()
    for nm,pos,aim,f in [('north',(13,257,122),(2,6,13),39),('front',(83,-226,74),(6,0,15),37),('axis',(2,-64,2.1),(-7,4,14),28),('door',(56,-8,1.65),(47,6.6,4.5),28),('close',(-56,-78,7),(-38,-46,13),36)]:
        sky.look(o,pos,aim,f);sky.snap(nm,1152)
else:
    exec((root/'assembly.py').read_text('utf-8'))

