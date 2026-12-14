import pathlib,bpy,runpy,sys
folder=pathlib.Path('work').resolve()
bpy.ops.wm.open_mainfile(filepath=str(folder/'packedBase.blend'))
sys.path.insert(0,str(folder))
runpy.run_path(str(folder/'expand_master.py'),run_name='__main__')
