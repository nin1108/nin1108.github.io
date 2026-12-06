"""Material library for the Lakeside Residence."""
import bpy
from common import pbr, principled, emission, _nodes, blackbody

M = {}


def node(nt, t, loc=(0, 0), **inputs):
    n = nt.nodes.new(t)
    n.location = loc
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def window_glass():
    mat = bpy.data.materials.new('Glass_Window')
    nt, out = _nodes(mat)
    L = nt.links
    lp = nt.nodes.new('ShaderNodeLightPath')
    fr = node(nt, 'ShaderNodeFresnel', IOR=1.52)
    tr = node(nt, 'ShaderNodeBsdfTransparent', Color=(0.93, 0.965, 0.955, 1))
    gl = node(nt, 'ShaderNodeBsdfGlossy', Roughness=0.0)
    gl.inputs['Color'].default_value = (1, 1, 1, 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    L.new(fr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    # shadow & diffuse rays see straight through (lets skylight in, avoids caustic noise)
    mx2 = nt.nodes.new('ShaderNodeMixShader')
    mxm = nt.nodes.new('ShaderNodeMath'); mxm.operation = 'MAXIMUM'
    L.new(lp.outputs['Is Shadow Ray'], mxm.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'], mxm.inputs[1])
    L.new(mxm.outputs[0], mx2.inputs[0]); L.new(mx.outputs[0], mx2.inputs[1]); L.new(tr.outputs[0], mx2.inputs[2])
    L.new(mx2.outputs[0], out.inputs[0])
    mat.blend_method = 'BLEND' if hasattr(mat, 'blend_method') else None
    return mat


def clear_glass(name='Glass_Clear', tint=(0.96, 0.98, 0.97), rough=0.0):
    """Solid glass for objects (shower screen, vases, globes)."""
    return principled(name, tint, rough, 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.5})


def marble(name='Marble_White', base=(0.88, 0.87, 0.85), vein=(0.42, 0.42, 0.44), scale=1.0, rough=0.12, warp=6.0, seed=0.0):
    """Procedural Carrara/Calacatta-like marble with soft grey veins."""
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    L = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = node(nt, 'ShaderNodeMapping', loc=(-1400, 0))
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    mp.inputs['Location'].default_value = (seed, seed * 0.37, seed * 0.71)
    L.new(tc.outputs['UV'], mp.inputs[0])
    # domain warp
    n1 = node(nt, 'ShaderNodeTexNoise', loc=(-1200, 200), Scale=1.2, Detail=8.0, Roughness=0.62)
    L.new(mp.outputs[0], n1.inputs['Vector'])
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs[3].default_value = warp * 0.1
    L.new(n1.outputs['Color'], vm.inputs[0])
    va = nt.nodes.new('ShaderNodeVectorMath'); va.operation = 'ADD'
    L.new(mp.outputs[0], va.inputs[0]); L.new(vm.outputs[0], va.inputs[1])
    wv = node(nt, 'ShaderNodeTexWave', loc=(-800, 200), Scale=0.9, Distortion=9.0, Detail=6.0)
    wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'; wv.wave_profile = 'SIN'
    wv.inputs['Detail Scale'].default_value = 1.5
    L.new(va.outputs[0], wv.inputs['Vector'])
    # thin veins: 1-abs(sin) sharpened
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.location = (-500, 200)
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (*vein, 1)
    cr.color_ramp.elements[1].position = 0.10
    cr.color_ramp.elements[1].color = (*base, 1)
    L.new(wv.outputs['Fac'], cr.inputs[0])
    # secondary faint veining
    n2 = node(nt, 'ShaderNodeTexNoise', loc=(-800, -200), Scale=6.0, Detail=10.0, Roughness=0.7)
    L.new(va.outputs[0], n2.inputs['Vector'])
    cr2 = nt.nodes.new('ShaderNodeValToRGB'); cr2.location = (-500, -200)
    cr2.color_ramp.elements[0].position = 0.35; cr2.color_ramp.elements[0].color = (0.9, 0.9, 0.9, 1)
    cr2.color_ramp.elements[1].position = 0.75; cr2.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(n2.outputs['Fac'], cr2.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
    L.new(cr.outputs[0], mx.inputs[6]); L.new(cr2.outputs[0], mx.inputs[7])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (200, 0)
    L.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = 0.08
    b.inputs['Subsurface Radius'].default_value = (0.02, 0.02, 0.02)
    b.inputs['Coat Weight'].default_value = 0.25
    b.inputs['Coat Roughness'].default_value = 0.05
    L.new(b.outputs[0], out.inputs[0])
    mat.diffuse_color = (*base, 1)
    return mat


def snow_shader(name, tex_mat=None):
    pass


def build():
    if M:
        return M
    M['oak_floor'] = pbr('Oak_Floor', 'laminate_floor_02', size=2.2, sat=0.85, bright=1.05, rough_mul=0.9, rough_add=0.05, nstrength=0.6, coat=0.15)
    M['plaster'] = pbr('Plaster_White', 'plastered_wall_04', tint=(1.0, 0.97, 0.92), bright=1.18, sat=0.3, nstrength=0.35, rough_add=0.25)
    M['ceiling'] = pbr('Plaster_Ceiling', 'plastered_wall_04', tint=(1.0, 0.98, 0.95), bright=1.22, sat=0.2, nstrength=0.2, rough_add=0.3)
    M['stone'] = pbr('Stone_Slate', 'castle_wall_slates', size=2.2, sat=0.55, bright=0.9, nstrength=1.3, bump=0.02, rough_add=0.05)
    M['granite'] = pbr('Granite_Tile', 'granite_tile', size=2.4, sat=0.6, bright=0.85, nstrength=0.7, rough_mul=0.6, coat=0.1)
    M['oak'] = pbr('Oak_Wood', 'white_oak_veneer', size=0.9, sat=0.9, nstrength=0.5, rough_add=0.05, coat=0.05)
    M['oak_v'] = pbr('Oak_Wood_V', 'white_oak_veneer', size=0.9, sat=0.9, nstrength=0.5, rough_add=0.05, rot=1.5708, coat=0.05)
    M['walnut'] = pbr('Walnut', 'smoked_walnut_veneer', size=1.0, sat=0.9, bright=0.9, nstrength=0.5, coat=0.2)
    M['walnut_v'] = pbr('Walnut_V', 'smoked_walnut_veneer', size=1.0, sat=0.9, bright=0.9, nstrength=0.5, coat=0.2, rot=1.5708)
    M['deck'] = pbr('Deck_Wood', 'washed_grey_oak_veneer', size=1.2, sat=0.7, bright=0.75, nstrength=0.8, rough_add=0.15, rot=1.5708)
    M['cladding'] = pbr('Cladding_Charred', 'smoked_walnut_veneer', size=1.5, sat=0.5, bright=0.25, nstrength=1.0, rough_add=0.25, rot=1.5708)
    M['linen'] = pbr('Linen_White', 'rough_linen', tint=(1.0, 0.98, 0.94), sat=0.0, bright=1.25, nstrength=0.8, sheen=0.6, rough_add=0.2)
    M['linen_sand'] = pbr('Linen_Sand', 'rough_linen', tint=(0.78, 0.68, 0.55), sat=0.0, bright=1.0, nstrength=0.8, sheen=0.6, rough_add=0.2)
    M['linen_grey'] = pbr('Linen_Grey', 'rough_linen', tint=(0.42, 0.42, 0.42), sat=0.0, bright=1.0, nstrength=0.8, sheen=0.5, rough_add=0.2)
    M['boucle'] = pbr('Boucle_Ivory', 'curly_teddy_natural', size=0.22, tint=(0.95, 0.92, 0.86), sat=0.3, bright=1.05, nstrength=1.0, sheen=0.8, bump=0.003, rough_add=0.2)
    M['velvet_moss'] = pbr('Velvet_Moss', 'velour_velvet', tint=(0.30, 0.36, 0.26), sat=0.0, bright=1.0, nstrength=0.6, sheen=1.0)
    M['velvet_rust'] = pbr('Velvet_Rust', 'velour_velvet', tint=(0.55, 0.26, 0.14), sat=0.0, bright=1.0, nstrength=0.6, sheen=1.0)
    M['towel'] = pbr('Towel_White', 'terry_cloth', tint=(0.95, 0.94, 0.9), sat=0.0, bright=1.25, nstrength=1.0, sheen=0.7, bump=0.002)
    M['towel_grey'] = pbr('Towel_Grey', 'terry_cloth', tint=(0.5, 0.48, 0.45), sat=0.0, bright=1.1, nstrength=1.0, sheen=0.7, bump=0.002)
    M['rug'] = pbr('Rug_Wool', 'poly_wool_herringbone', size=0.35, tint=(0.82, 0.78, 0.72), sat=0.2, bright=1.1, nstrength=1.0, sheen=0.7, bump=0.003)
    M['rug_dark'] = pbr('Rug_Wool_Dark', 'poly_wool_herringbone', size=0.35, tint=(0.35, 0.33, 0.31), sat=0.2, bright=1.0, nstrength=1.0, sheen=0.6, bump=0.003)
    M['leather'] = pbr('Leather_Cognac', 'fabric_leather_02', size=0.6, sat=0.9, bright=0.9, nstrength=0.7, coat=0.1)
    M['concrete'] = pbr('Concrete_Smooth', 'brushed_concrete', tint=(0.8, 0.8, 0.8), sat=0.2, nstrength=0.4)
    M['bark'] = pbr('Log_Bark', 'pine_bark', size=0.6, sat=0.8, bright=0.8, nstrength=1.2, bump=0.01)
    M['snow'] = pbr('Snow', 'snow_02', size=3.0, tint=(0.95, 0.97, 1.0), sat=0.0, bright=1.15, nstrength=0.8, extra={'Subsurface Weight': 0.3, 'Subsurface Radius': (0.3, 0.4, 0.6)})
    M['marble'] = marble('Marble_White')
    M['marble_bath'] = marble('Marble_Bath', base=(0.86, 0.85, 0.83), vein=(0.35, 0.34, 0.34), scale=0.6, seed=3.0)
    M['glass'] = window_glass()
    M['glass_clear'] = clear_glass()
    M['glass_frost'] = clear_glass('Glass_Frosted', (0.97, 0.97, 0.96), 0.25)
    M['black_metal'] = principled('Metal_Black', (0.025, 0.025, 0.025), 0.32, 0.8)
    M['steel'] = principled('Steel_Brushed', (0.62, 0.62, 0.62), 0.22, 1.0, **{'Anisotropic': 0.6})
    M['brass'] = principled('Brass_Brushed', (0.78, 0.6, 0.34), 0.25, 1.0, **{'Anisotropic': 0.4})
    M['chrome'] = principled('Chrome', (0.9, 0.9, 0.9), 0.05, 1.0)
    M['ceramic_white'] = principled('Ceramic_White', (0.9, 0.89, 0.86), 0.08, 0.0, **{'Coat Weight': 0.5})
    M['solid_surface'] = principled('Stone_Resin_White', (0.9, 0.89, 0.87), 0.18, 0.0, **{'Subsurface Weight': 0.15, 'Subsurface Radius': (0.05, 0.05, 0.05)})
    M['black_glass'] = principled('Glass_Black', (0.01, 0.01, 0.01), 0.04, 0.0, **{'Coat Weight': 1.0})
    M['shadow_gap'] = principled('Shadow_Gap', (0.04, 0.04, 0.04), 0.6, 0.0)
    M['firebox'] = principled('Firebox_Steel', (0.015, 0.014, 0.013), 0.55, 0.6)
    M['mirror'] = principled('Mirror', (0.95, 0.95, 0.95), 0.0, 1.0)
    M['paint_dark'] = principled('Paint_Charcoal', (0.08, 0.085, 0.09), 0.45)
    M['fabric_shade'] = principled('Lampshade_Linen', (0.95, 0.9, 0.8), 0.7, 0.0, **{'Transmission Weight': 0.0, 'Subsurface Weight': 0.6, 'Subsurface Radius': (0.1, 0.08, 0.05)})
    return M
