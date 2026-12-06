"""Interior & exterior artificial lighting (warm 2700-3000K against the blue-hour exterior)."""
import bpy, math
from mathutils import Vector
from common import set_coll, link, blackbody, cylinder, box, principled, emission
import mats

H = 3.2
WARM = blackbody(2700)
WARM3 = blackbody(3000)


def light(name, kind, loc, energy, color=WARM, size=0.05, rot=(0, 0, 0), spot=None, blend=0.5, size_y=None, spread=None,
          shadow_soft=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind in ('POINT', 'SPOT'):
        ld.shadow_soft_size = size
    if kind == 'SPOT':
        ld.spot_size = math.radians(spot or 80)
        ld.spot_blend = blend
    if kind == 'AREA':
        ld.shape = 'RECTANGLE'
        ld.size = size
        ld.size_y = size_y or size
        if spread is not None:
            ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob)
    return ob


def downlight(name, x, y, energy=18, spot=70):
    """Recessed downlight: visible trim + glowing lens + spot light."""
    M = mats.M
    trim = cylinder(name + '_Trim', 0.045, 0.045, 0.004, loc=(x, y, H - 0.047), mat=M['black_metal'], segs=24, bevel=0)
    lens = cylinder(name + '_Lens', 0.03, 0.03, 0.002, loc=(x, y, H - 0.05), mat=emission('Downlight_Lens', WARM3, 30), segs=20, bevel=0)
    lens.visible_shadow = False
    trim.visible_shadow = False
    return light(name, 'SPOT', (x, y, H - 0.06), energy, WARM3, size=0.03, spot=spot, blend=0.6)


def build():
    M = mats.build()
    set_coll('Lighting')
    # -------------------------------------------------------------- cove LEDs (wash the back walls / ceilings)
    # LDK cove along the back wall: area lights facing down-forward to wash wall
    for i, (x0, x1) in enumerate([(11.3, 16.0), (16.0, 21.5), (21.5, 26.8)]):
        light(f'Cove_LDK_{i}', 'AREA', ((x0 + x1) / 2, 4.12, H - 0.14), 55, WARM, size=x1 - x0, size_y=0.04,
              rot=(math.radians(-25), 0, 0), spread=120)
    light('Cove_Bed', 'AREA', (7.6, 4.12, H - 0.14), 40, WARM, size=5.6, size_y=0.04, rot=(math.radians(-25), 0, 0), spread=120)
    # -------------------------------------------------------------- downlights
    for x, y in [(12.6, 6.0), (12.6, 9.0), (16.2, 6.0), (16.2, 9.0)]:      # living perimeter
        downlight('DL_Liv', x, y, 14)
    for x, y in [(23.2, 5.0), (24.6, 5.0), (26.0, 5.0)]:                    # kitchen worktop
        downlight('DL_Kit', x, y, 22, 60)
    for x, y in [(13.0, 1.4), (15.0, 1.4), (14.0, 2.9)]:                    # entrance
        downlight('DL_Ent', x, y, 16)
    for x, y in [(5.8, 9.4), (9.4, 9.4)]:                                  # bedroom
        downlight('DL_Bed', x, y, 8)
    for x, y in [(1.2, 5.6), (3.0, 5.6), (2.2, 8.2), (3.9, 9.6)]:           # bathroom
        downlight('DL_Bath', x, y, 10)
    # stone wall grazing lights (wall washers in ceiling close to fireplace wall)
    for y in (5.0, 6.4, 7.8, 9.2, 10.4):
        light('Graze_Stone', 'SPOT', (11.32, y, H - 0.06), 9, WARM3, size=0.02, spot=50, blend=0.4)
    # -------------------------------------------------------------- fireplace (flickering)
    fire_lights()
    # -------------------------------------------------------------- exterior: soffit downlights over terrace
    for x in (6.5, 9.0, 11.5, 14.0, 16.5, 19.0, 21.5, 24.0):
        light('Soffit_DL', 'SPOT', (x, 12.6, H + 0.16), 6, WARM3, size=0.02, spot=70, blend=0.7)


def key_flicker(ld, base, seed, f0=1, f1=3800):
    """Bake a natural flicker into keyframes (no Python drivers needed at render time)."""
    from mathutils import noise
    for f in range(f0, f1 + 1, 2):
        v = base * (0.78 + 0.22 * noise.noise(Vector((f / 9.0, seed * 3.1, 0.5))) + 0.12 * noise.noise(Vector((f / 3.0, seed * 1.7, 2.5))))
        ld.energy = max(0.0, v)
        ld.keyframe_insert('energy', frame=f)


def fire_lights():
    """Several point lights in the firebox with noise-driven flicker."""
    for i, (y, z, e) in enumerate([(7.0, 0.75, 55), (7.5, 0.8, 60), (8.0, 0.75, 50)]):
        ob = light(f'Fire_Light_{i}', 'POINT', (10.9, y, z), e, blackbody(1900), size=0.12)
        key_flicker(ob.data, e, i)
    # bounce from the hearth onto the room
    light('Fire_Fill', 'AREA', (11.25, 7.5, 0.8), 25, blackbody(1900), size=1.8, size_y=0.4, rot=(0, math.radians(90), 0))
