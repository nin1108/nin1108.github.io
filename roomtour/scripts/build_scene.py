"""Build the Lakeside Residence scene and save an editable .blend.

blender -b --factory-startup -P build_scene.py -- [--quick] [--out path.blend] [--stage arch|full]
"""
import bpy, sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
import common, mats, arch, exterior, lighting
for m in (common, mats, arch, exterior, lighting):
    importlib.reload(m)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
QUICK = '--quick' in argv
STAGE = argv[argv.index('--stage') + 1] if '--stage' in argv else 'full'
OUT = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(os.path.dirname(__file__), '..', 'blend', 'lakeside_residence.blend')
OUT = os.path.abspath(OUT)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'


def render_settings(sc):
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = 64
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.04
    cy.adaptive_min_samples = 16
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.denoising_prefilter = 'ACCURATE'
    cy.max_bounces = 8
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 3
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 12
    cy.volume_bounces = 0
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.blur_glossy = 1.0
    cy.sample_clamp_indirect = 6.0
    cy.sample_clamp_direct = 0.0
    cy.use_light_tree = True
    cy.light_sampling_threshold = 0.01
    sc.render.use_persistent_data = True
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = 60
    sc.frame_start = 1
    sc.frame_end = 3600
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0.0
    sc.render.use_motion_blur = False
    sc.cycles.texture_limit_render = '2048'
    sc.render.threads_mode = 'AUTO'


def test_cameras():
    """Named stills used for design review (first-person, 1.6 m, 24 mm)."""
    from mathutils import Vector
    views = {
        'v_entrance': ((14.0, 0.7, 1.6), (14.0, 6.0, 1.45)),
        'v_living_fire': ((16.6, 6.2, 1.6), (11.1, 7.6, 1.0)),
        'v_living_view': ((12.5, 5.0, 1.6), (17.0, 11.0, 1.3)),
        'v_dining': ((17.0, 9.8, 1.6), (21.0, 6.0, 1.0)),
        'v_kitchen': ((22.5, 9.9, 1.6), (26.0, 5.0, 1.0)),
        'v_bedroom': ((9.8, 9.9, 1.6), (6.5, 5.0, 0.9)),
        'v_bath': ((4.2, 6.0, 1.6), (1.0, 10.5, 0.9)),
        'v_terrace': ((14.4, 12.2, 1.6), (13.0, 200.0, 25.0)),
        'v_ext_back': ((14.0, 18.0, 1.6), (14.0, 5.0, 1.8)),
    }
    for name, (loc, tgt) in views.items():
        cd = bpy.data.cameras.new(name)
        cd.lens = 24
        cd.sensor_width = 36
        cd.clip_start = 0.05
        cd.clip_end = 20000
        ob = bpy.data.objects.new(name, cd)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = loc
        d = Vector(tgt) - Vector(loc)
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = bpy.data.objects['v_entrance']


def main():
    t = time.time()
    reset()
    sc = bpy.context.scene
    render_settings(sc)
    mats.M.clear()
    mats.build()
    arch.build()
    print('arch', time.time() - t)
    exterior.build(quick=QUICK)
    print('exterior', time.time() - t)
    lighting.build()
    if STAGE == 'full':
        import furniture
        importlib.reload(furniture)
        furniture.build()
        print('furniture', time.time() - t)
    test_cameras()
    try:
        import camera_anim
        importlib.reload(camera_anim)
        camera_anim.build()
    except ImportError:
        pass
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
    print('saved', OUT, time.time() - t)


main()
