"""Render review stills from the named test cameras.

blender -b scene.blend -P render_views.py -- outdir pct samples [cam1 cam2 ...]
"""
import bpy, sys, os, time
argv = sys.argv[sys.argv.index('--') + 1:]
out, pct, spp = argv[0], int(argv[1]), int(argv[2])
cams = argv[3:] or [o.name for o in bpy.data.objects if o.name.startswith('v_')]
sc = bpy.context.scene
sc.render.resolution_percentage = pct
sc.cycles.samples = spp
sc.cycles.adaptive_min_samples = min(16, spp)
frame = int(os.environ.get('FRAME', '1'))
sc.frame_set(frame)
os.makedirs(out, exist_ok=True)
for c in cams:
    sc.camera = bpy.data.objects[c]
    sc.render.filepath = os.path.join(out, c + '.png')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDERED', c, round(time.time() - t, 1), 's')
