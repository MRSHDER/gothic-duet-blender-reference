"""Rebuild using Blender on this computer. No rendering unless --render is passed."""
from pathlib import Path
import runpy
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
do_render = '--render' in sys.argv
print('Building on this computer. CPU and memory will be used.')
# The base builder supports --render as a standalone option; the top-level
# wrapper owns the final render so intermediate stages never render.
while '--render' in sys.argv:
    sys.argv.remove('--render')
runpy.run_path(str(ROOT / 'scripts' / 'build_base.py'), run_name='__main__')
runpy.run_path(str(ROOT / 'scripts' / 'upgrade_humans.py'), run_name='__main__')
runpy.run_path(str(ROOT / 'scripts' / 'featured_pose.py'), run_name='__main__')

out = ROOT / 'build'
out.mkdir(exist_ok=True)
sc = bpy.context.scene
sc.render.filepath = str(out / 'duet.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'Gothic_Duet.blend'))
if do_render:
    bpy.ops.render.render(write_still=True)
for name in ('Actor_A', 'Actor_B', 'Lantern_Runtime'):
    bpy.data.collections[name].hide_render = True
    bpy.data.collections[name].hide_viewport = True
sc.render.filepath = str(out / 'church_only.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'Church_Only.blend'))
if do_render:
    bpy.ops.render.render(write_still=True)
print('Build complete:', out)
