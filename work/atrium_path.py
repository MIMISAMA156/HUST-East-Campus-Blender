"""Read-only CPU distance and camera sweep report. No render, no save."""
import bpy,sys,time,math
from pathlib import Path
from mathutils import Vector as V, Euler
from mathutils.bvhtree import BVHTree
import numpy as np
root=Path(__file__).resolve().parent
start=time.monotonic()
src=root/'edition.blend'
bpy.ops.wm.open_mainfile(filepath=str(src))
s=bpy.context.scene
s.cycles.device='CPU'
graph=bpy.context.evaluated_depsgraph_get()
timeline=sorted([(m.frame,m.camera) for m in s.timeline_markers if m.camera],key=lambda t:t[0])
obs=[o for o in s.objects if o.type in ('MESH','FONT','CURVE') and not o.hide_render]
def animated(o):
    while o:
        if o.animation_data and o.animation_data.action:return True
        o=o.parent
    return False
def bounds(o):
    corners=[o.matrix_world@V(v) for v in o.bound_box]
    return [[min(c[k] for c in corners) for k in range(3)],[max(c[k] for c in corners) for k in range(3)]]
bb=np.asarray([bounds(o) for o in obs],dtype=np.float32)
dynamic=[i for i,o in enumerate(obs) if animated(o)]
cache={}
def bvh(o):
    key=o.data.as_pointer() if not o.modifiers else o.as_pointer()
    if key not in cache:
        cache[key]=BVHTree.FromObject(o,graph)
    return cache[key]
def getcam(cam,f):
    fc=cam.animation_data.action.fcurves
    fcd=cam.data.animation_data.action.fcurves
    p=V([fc.find('location',index=j).evaluate(f) for j in range(3)])
    rot=Euler([fc.find('rotation_euler',index=j).evaluate(f) for j in range(3)])
    lens=next((curve.evaluate(f) for curve in fcd if curve.data_path=='lens'),cam.data.lens)
    return p,rot.to_quaternion(),lens
report=[]
problems=[]
def record(msg):
    print(msg,flush=True)
    report.append(msg)
record('Source '+src.name+' / '+str(src.stat().st_size)+' bytes / '+str(len(obs))+' objects / '+str(len(dynamic))+' dynamic meshes')
for js,(first,cam) in enumerate(timeline):
    end=timeline[js+1][0]-1 if js+1<len(timeline) else s.frame_end
    safe=cam.data.clip_start
    best=(float('inf'),-1,'')
    front=(float('inf'),-1,'')
    center=(float('inf'),-1,'')
    for i in range(first,end+1):
        p,q,lens=getcam(cam,i)
        nxt=getcam(cam,min(i+1,end))[0]
        pp=np.asarray(p,dtype=np.float32)
        near=np.flatnonzero(np.all((bb[:,0,:]<pp+7)&(bb[:,1,:]>pp-7),axis=1))
        for idx in near:
            o=obs[idx]
            if idx in dynamic:continue
            tree=bvh(o)
            mx=o.matrix_world
            inv=mx.inverted_safe()
            origin=inv@p
            a,b,c,d=tree.find_nearest(origin)
            if a is None:continue
            offset=(mx@a-p).length
            best=min(best,(offset,i,o.name))
            if offset>7: continue
            if i<end and offset<(nxt-p).length+.004:
                dr=(inv@nxt)-origin
                if dr.length>1e-5 and tree.ray_cast(origin,dr.normalized(),dr.length)[0]!=None:
                    problems.append((i,'path',o.name))
            for u,v in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,1),(1,1),(-1,-1),(1,-1)):
                ray=q@V((u*18/lens,v*10.125/lens,-1)).normalized()
                a,b,c,d=tree.ray_cast(origin,inv.to_3x3()@ray,18.)
                if a is None:continue
                distance=(mx@a-p).length
                front=min(front,(distance,i,o.name))
                if u==v==0:center=min(center,(distance,i,o.name))
                if distance<safe*1.5:
                    problems.append((i,'near',o.name))
    record(f'{first:4d}–{end:4d} {cam.name}: nearest {best} / near-frustum {front} / centre {center}')
record('Potential collisions '+str(problems[:50])+' after %.2fs'%(time.monotonic()-start))
(root/'atrium_final_qc.txt').write_text('\n'.join(report),encoding='utf8')
# Evaluate animated geometry on each actual frame. Bounding-sphere distances
# conservatively include rigid transforms, rigs and objects with animated parents.
moving=[obs[i] for i in dynamic]
radii=[max(V(c).length for c in o.bound_box) for o in moving]
nearest=(float('inf'),0,'')
near_actors=[]
for js,(first,cam) in enumerate(timeline):
    end=timeline[js+1][0]-1 if js+1<len(timeline) else s.frame_end
    for i in range(first,end+1):
        s.frame_set(i)
        loc=cam.matrix_world.translation
        for o,r in zip(moving,radii):
            m=o.matrix_world
            gap=(m.translation-loc).length
            if gap>r*max(m.to_scale())+2.1:continue
            inv=m.inverted_safe()
            hit=bvh(o).find_nearest(inv@loc)[0]
            if hit is None:continue
            gap=(m@hit-loc).length
            nearest=min(nearest,(gap,i,o.name))
            if gap<cam.data.clip_start*1.35:near_actors.append((i,o.name))
record('Dynamic nearest '+str(nearest)+' / potential errors '+str(near_actors[:20])+' total %.2fs'%(time.monotonic()-start))
(root/'atrium_final_qc.txt').write_text('\n'.join(report),encoding='utf8')
