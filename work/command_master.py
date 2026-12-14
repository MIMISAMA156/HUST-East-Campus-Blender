import bpy, pathlib, runpy
folder=pathlib.Path('work').resolve()
bpy.ops.wm.open_mainfile(filepath=str(folder/'edition.blend'))
runpy.run_path(str(folder/'pack.py'),run_name='__main__')
