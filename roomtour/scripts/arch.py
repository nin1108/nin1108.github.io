"""Architecture: slab, walls, ceiling, glazing, doors, fireplace wall, roof, terrace deck.

Plan (metres). +Y faces the lake. Interior floor z=0, ceiling z=3.2.
  Bathroom   X 0.00-4.50  Y 4.50-11.0
  Bedroom    X 4.65-10.50 Y 4.00-11.0
  Fireplace  X 10.50-11.10 (stone face toward living)
  Living     X 11.10-18.0 Y 4.00-11.0
  Dining     X 18.0-22.0  Y 4.00-11.0
  Kitchen    X 22.0-27.0  Y 4.00-11.0
  Entrance   X 12.0-16.0  Y 0.00-3.85 (front door in south wall at X 13.4-14.6)
  Corridor   X 4.65-12.0  Y 2.60-3.85
  Terrace    X 4.65-22.0  Y 11.0-15.0
"""
import bpy, bmesh, math
from mathutils import Vector
from common import box, set_coll, link, add_bevel, obj_from_bm, rbox, cylinder
import mats

H = 3.2          # ceiling height
GLASS_Y = 11.0
ROOMS = {
    'bath': (0.0, 4.5, 4.5, 11.0), 'bed': (4.65, 10.5, 4.0, 11.0), 'living': (11.1, 18.0, 4.0, 11.0),
    'dining': (18.0, 22.0, 4.0, 11.0), 'kitchen': (22.0, 27.0, 4.0, 11.0), 'entrance': (12.0, 16.0, 0.0, 3.85),
    'terrace': (4.65, 22.0, 11.0, 15.0),
}


def area(r):
    x0, x1, y0, y1 = ROOMS[r]
    return (x1 - x0) * (y1 - y0)


def wall_along_x(name, y0, y1, x0, x1, mat, openings=(), z0=0.0, z1=H, mat_b=None):
    """Wall running along X between x0..x1 with thickness y0..y1. openings: (xa, xb, za, zb)."""
    parts = []
    xs = sorted(openings)
    cur = x0
    for xa, xb, za, zb in xs:
        if xa > cur:
            parts.append(box(f'{name}_s', cur, xa, y0, y1, z0, z1, mat, bevel=0.002))
        if za > z0:
            parts.append(box(f'{name}_sill', xa, xb, y0, y1, z0, za, mat, bevel=0.002))
        if zb < z1:
            parts.append(box(f'{name}_head', xa, xb, y0, y1, zb, z1, mat, bevel=0.002))
        cur = xb
    if cur < x1:
        parts.append(box(f'{name}_s', cur, x1, y0, y1, z0, z1, mat, bevel=0.002))
    return parts


def wall_along_y(name, x0, x1, y0, y1, mat, openings=(), z0=0.0, z1=H):
    parts = []
    cur = y0
    for ya, yb, za, zb in sorted(openings):
        if ya > cur:
            parts.append(box(f'{name}_s', x0, x1, cur, ya, z0, z1, mat, bevel=0.002))
        if za > z0:
            parts.append(box(f'{name}_sill', x0, x1, ya, yb, z0, za, mat, bevel=0.002))
        if zb < z1:
            parts.append(box(f'{name}_head', x0, x1, ya, yb, zb, z1, mat, bevel=0.002))
        cur = yb
    if cur < y1:
        parts.append(box(f'{name}_s', x0, x1, cur, y1, z0, z1, mat, bevel=0.002))
    return parts


def glass_pane(name, a, b, fixed, axis='x', z0=0.0, z1=H, offset=0.0):
    """Single glass plane. axis 'x': pane spans X a..b at Y=fixed."""
    M = mats.M
    bm = bmesh.new()
    if axis == 'x':
        vs = [bm.verts.new(v) for v in ((a, fixed + offset, z0), (b, fixed + offset, z0), (b, fixed + offset, z1), (a, fixed + offset, z1))]
    else:
        vs = [bm.verts.new(v) for v in ((fixed + offset, a, z0), (fixed + offset, b, z0), (fixed + offset, b, z1), (fixed + offset, a, z1))]
    bm.faces.new(vs)
    ob = obj_from_bm(name, bm, [M['glass']])
    ob.visible_shadow = True
    return ob


def mullion(name, x, y, axis='x', w=0.05, d=0.12, z0=0.0, z1=H):
    M = mats.M
    if axis == 'x':  # facade along X; mullion vertical at x
        return box(name, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1, M['black_metal'], bevel=0.003)
    return box(name, x - d / 2, x + d / 2, y - w / 2, y + w / 2, z0, z1, M['black_metal'], bevel=0.003)


def facade_x(y, x0, x1, step=2.4, z0=0.0, z1=H, open_slots=()):
    """Glass facade along X at y. open_slots: list of (xa, xb) left without glass (open sliders)."""
    M = mats.M
    n = max(1, round((x1 - x0) / step))
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    for i, x in enumerate(xs):
        mullion(f'Mullion_{y:.1f}_{i}', x, y)
    # head & sill frames
    box('Facade_Sill', x0, x1, y - 0.06, y + 0.06, z0, z0 + 0.03, M['black_metal'], bevel=0.002)
    box('Facade_Head', x0, x1, y - 0.06, y + 0.06, z1 - 0.06, z1, M['black_metal'], bevel=0.002)
    for i in range(n):
        a, b = xs[i] + 0.025, xs[i + 1] - 0.025
        skip = False
        for sa, sb in open_slots:
            if a >= sa - 0.05 and b <= sb + 0.05:
                skip = True
        if not skip:
            glass_pane(f'Glass_{y:.1f}_{i}', a, b, y, 'x', z0 + 0.03, z1 - 0.06)
    return xs


def facade_y(x, y0, y1, step=2.0, z0=0.0, z1=H):
    M = mats.M
    n = max(1, round((y1 - y0) / step))
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    for i, y in enumerate(ys):
        mullion(f'MullionY_{x:.1f}_{i}', x, y, axis='y')
    box('FacadeY_Sill', x - 0.06, x + 0.06, y0, y1, z0, z0 + 0.03, M['black_metal'], bevel=0.002)
    box('FacadeY_Head', x - 0.06, x + 0.06, y0, y1, z1 - 0.06, z1, M['black_metal'], bevel=0.002)
    for i in range(n):
        glass_pane(f'GlassY_{x:.1f}_{i}', ys[i] + 0.025, ys[i + 1] - 0.025, x, 'y', z0 + 0.03, z1 - 0.06)


def floor_planks(x0, x1, y0, y1, mat, name='Floor'):
    """Floor as one slab; plank seams come from texture + subtle gaps via shader texture."""
    return box(name, x0, x1, y0, y1, -0.05, 0.0, mat, bevel=0)


def build():
    M = mats.build()
    set_coll('Architecture')
    # --------------------------------------------------------------- floors
    floor_planks(4.65, 11.1, 2.6, 11.0, M['oak_floor'], 'Floor_Bed_Corr')
    floor_planks(11.1, 27.0, 3.85, 11.0, M['oak_floor'], 'Floor_LDK')
    floor_planks(10.5, 12.0, 2.6, 3.85, M['oak_floor'], 'Floor_Corr2')
    box('Floor_Entrance', 12.0, 16.0, 0.0, 3.85, -0.05, 0.0, M['granite'], bevel=0)
    box('Floor_Bath', 0.0, 4.5, 4.5, 11.0, -0.05, 0.0, M['granite'], bevel=0)
    box('Floor_Back', 0.0, 27.0, 0.0, 2.6, -0.06, -0.01, M['concrete'], bevel=0)   # utility rooms (unseen)
    box('Floor_WIC', 0.0, 4.5, 2.6, 4.5, -0.06, -0.01, M['concrete'], bevel=0)
    box('Slab', -0.4, 27.4, -0.4, 11.0, -0.5, -0.05, M['concrete'], bevel=0)
    # threshold strips (brass) between finishes
    box('Threshold_Entr', 12.0, 16.0, 3.83, 3.87, -0.002, 0.001, M['brass'], bevel=0)
    # --------------------------------------------------------------- ceilings
    box('Ceiling_All', -0.3, 27.3, -0.3, 11.0, H, H + 0.25, M['ceiling'], bevel=0)
    # --------------------------------------------------------------- exterior walls
    ext = M['plaster']
    # south wall with front door
    wall_along_x('Wall_S', -0.3, 0.0, -0.3, 27.3, ext, openings=[(13.4, 14.6, 0.0, 2.85)])
    box('Clad_S', -0.3, 27.3, -0.34, -0.3, -0.3, H + 0.3, M['cladding'], bevel=0)
    # west wall: bathroom corner glazing Y 7.5-11
    wall_along_y('Wall_W', -0.3, 0.0, -0.3, 7.5, ext)
    facade_y(-0.06, 7.5, 11.0, step=1.75)
    # east wall: kitchen glazing Y 5.5-11
    wall_along_y('Wall_E', 27.0, 27.3, -0.3, 5.5, ext)
    facade_y(27.06, 5.5, 11.0, step=1.85)
    # --------------------------------------------------------------- front glazing (lake side)
    # living slider open at X 13.2-15.6 ; bedroom slider closed
    facade_x(GLASS_Y, -0.06, 27.06, step=2.25, open_slots=[(13.4, 15.65)])
    # --------------------------------------------------------------- interior walls
    w = M['plaster']
    wall_along_x('Wall_BathWIC', 4.35, 4.5, 0.0, 4.5, w)                                     # bath | WIC
    wall_along_y('Wall_BathBed', 4.5, 4.65, 0.0, 11.0, w, openings=[(5.4, 6.6, 0.0, 2.45), (3.0, 3.85, 0.0, 2.3)])
    wall_along_x('Wall_BedCorr', 3.85, 4.0, 4.65, 10.5, w, openings=[(9.25, 10.25, 0.0, 2.45)])
    wall_along_x('Wall_CorrS', 2.45, 2.6, 4.65, 12.0, w)
    wall_along_x('Wall_LivBack', 3.85, 4.0, 10.5, 12.0, w)
    wall_along_y('Wall_EntrW', 11.85, 12.0, 0.0, 2.6, w)
    wall_along_y('Wall_EntrE', 16.0, 16.15, 0.0, 4.0, w)
    wall_along_x('Wall_DKBack', 3.85, 4.0, 16.0, 27.0, w)
    # --------------------------------------------------------------- fireplace wall
    fireplace_wall()
    # --------------------------------------------------------------- ceiling details: cove + downlight trims
    ceiling_details()
    # --------------------------------------------------------------- doors
    doors()
    # --------------------------------------------------------------- roof & terrace
    roof_and_terrace()
    # --------------------------------------------------------------- skirting shadow gaps
    for (x0, x1, y0, y1) in [(11.1, 27.0, 3.995, 4.005), (4.65, 10.5, 3.995, 4.005)]:
        box('ShadowGap', x0, x1, y0, y1 + 0.01, 0.0, 0.012, M['shadow_gap'], bevel=0)


def fireplace_wall():
    M = mats.M
    # plaster core (bedroom side) and stone cladding (living side) with firebox opening
    FY0, FY1, FZ0, FZ1 = 6.5, 8.5, 0.55, 1.05
    wall_along_y('FP_Core', 10.5, 10.98, 4.0, 11.0, M['plaster'], openings=[(FY0, FY1, FZ0, FZ1)])
    # stone cladding as separate slabs so the texture wraps the opening
    wall_along_y('FP_Stone', 10.98, 11.12, 4.0, 11.0, M['stone'], openings=[(FY0, FY1, FZ0, FZ1)])
    # firebox liner (blackened steel), back at X=10.62
    fb = M['firebox']
    box('Firebox_Back', 10.6, 10.64, FY0, FY1, FZ0, FZ1, fb, bevel=0)
    box('Firebox_Floor', 10.6, 11.12, FY0, FY1, FZ0 - 0.02, FZ0, fb, bevel=0)
    box('Firebox_Top', 10.6, 11.12, FY0, FY1, FZ1, FZ1 + 0.02, fb, bevel=0)
    box('Firebox_SideA', 10.6, 11.12, FY0, FY0 + 0.02, FZ0, FZ1, fb, bevel=0)
    box('Firebox_SideB', 10.6, 11.12, FY1 - 0.02, FY1, FZ0, FZ1, fb, bevel=0)
    # thin steel frame around the opening
    for (a, b, c, d) in [(FY0 - 0.03, FY1 + 0.03, FZ1, FZ1 + 0.03), (FY0 - 0.03, FY1 + 0.03, FZ0 - 0.03, FZ0),
                         (FY0 - 0.03, FY0, FZ0, FZ1), (FY1, FY1 + 0.03, FZ0, FZ1)]:
        box('Firebox_Frame', 11.12, 11.13, a, b, c, d, M['black_metal'], bevel=0.001)
    # floating stone hearth bench (honed dark stone)
    hearth = pbr_hearth()
    box('Hearth_Bench', 11.12, 11.62, 4.6, 10.4, 0.36, 0.46, hearth, bevel=0.004)
    # log niche under hearth: stacked birch/pine logs
    from common import cylinder
    import random
    rnd = random.Random(7)
    for row in range(3):
        for i in range(9):
            y = 4.75 + i * 0.13 + (0.065 if row % 2 else 0)
            if y > 5.95:
                continue
            r = 0.055 + rnd.random() * 0.012
            cylinder(f'Log_{row}_{i}', r, r, 0.42, loc=(11.36, y, 0.06 + row * 0.105), rot=(0, math.pi / 2, rnd.random() * 3), mat=M['bark'], segs=14, bevel=0.003)


def pbr_hearth():
    M = mats.M
    if 'hearth' not in M:
        from common import pbr
        M['hearth'] = pbr('Stone_Hearth', 'granite_tile', size=4.0, sat=0.3, bright=0.6, nstrength=0.3, rough_mul=0.8, rough_add=0.1)
    return M['hearth']


def ceiling_details():
    M = mats.M
    # Oak slatted ceiling in LDK (X 11.1-27, Y 4-11) and over terrace soffit, hung 4 cm below plaster
    slat_ceiling('Ceil_Slats_LDK', 11.2, 26.9, 4.25, 10.85, H - 0.045)
    # perimeter cove along the back wall (light trough)
    box('Cove_LDK', 11.1, 27.0, 4.0, 4.25, H - 0.12, H, M['ceiling'], bevel=0.002)
    box('Cove_Bed', 4.65, 10.5, 4.0, 4.25, H - 0.12, H, M['ceiling'], bevel=0.002)


def slat_ceiling(name, x0, x1, y0, y1, z, slat_w=0.045, gap=0.025, depth=0.04):
    """Slats run along Y (toward the view), arrayed in X."""
    M = mats.M
    ob = box(name, x0, x0 + slat_w, y0, y1, z, z + depth, M['oak_v'], bevel=0.002, uv_world=True)
    n = int((x1 - x0) / (slat_w + gap))
    arr = ob.modifiers.new('Array', 'ARRAY')
    arr.count = n
    arr.use_relative_offset = False
    arr.use_constant_offset = True
    arr.constant_offset_displace = (slat_w + gap, 0, 0)
    arr.offset_u = 0.137
    # black acoustic felt behind
    box(name + '_Felt', x0, x1, y0, y1, z + depth, z + depth + 0.005, M['shadow_gap'], bevel=0)
    return ob


def doors():
    M = mats.M
    # front pivot door (oak), slightly open? closed - camera starts inside looking away
    box('FrontDoor', 13.42, 14.58, -0.2, -0.13, 0.0, 2.84, M['oak_v'], bevel=0.003)
    box('FrontDoor_Pull', 14.35, 14.38, -0.13, -0.09, 0.6, 2.2, M['black_metal'], bevel=0.004)
    # bedroom door from corridor, swung open against the corridor side
    box('BedDoor', 9.23, 9.27, 3.85 - 0.98, 3.85, 0.0, 2.43, M['oak_v'], bevel=0.003)
    # closet door (closed, flush)
    box('ClosetDoor', 4.5, 4.52, 3.0, 3.85, 0.0, 2.3, M['oak_v'], bevel=0.002)
    # bathroom pocket door: slid into wall (not visible)
    # living sliding door panel parked behind fixed glass at X 15.65-17.8
    box('Slider_Frame', 15.6, 17.9, GLASS_Y + 0.07, GLASS_Y + 0.12, 0.03, H - 0.06, M['black_metal'], bevel=0.002)
    glass_pane('Slider_Glass', 15.65, 17.85, GLASS_Y + 0.095, 'x', 0.08, H - 0.11)


def roof_and_terrace():
    M = mats.M
    set_coll('Exterior_House')
    # roof slab and overhang over terrace
    box('Roof', -0.6, 27.6, -0.6, 13.6, H + 0.25, H + 0.55, M['paint_dark'], bevel=0.004)
    box('Roof_Fascia', -0.62, 27.62, 13.6, 13.64, H + 0.18, H + 0.57, M['black_metal'], bevel=0.002)
    # exterior soffit: continues the oak slats outside
    slat_ceiling('Soffit_Slats', 0.0, 27.0, 11.15, 13.5, H + 0.2)
    # steel columns at overhang edge
    for x in (4.65, 13.0, 22.0):
        box(f'Column_{x}', x - 0.06, x + 0.06, 13.35, 13.47, -0.05, H + 0.25, M['black_metal'], bevel=0.003)
    # terrace deck: individual boards along X with 8 mm gaps
    deck_boards(4.65, 22.0, 11.0, 15.0)
    # deck substructure / edge fascia
    box('Deck_Edge', 4.65, 22.0, 14.95, 15.0, -0.45, 0.0, M['deck'], bevel=0.003)
    box('Deck_EdgeW', 4.6, 4.65, 11.0, 15.0, -0.45, 0.0, M['deck'], bevel=0.003)
    box('Deck_EdgeE', 22.0, 22.05, 11.0, 15.0, -0.45, 0.0, M['deck'], bevel=0.003)
    # glass balustrade on the lake side
    for i, (a, b) in enumerate([(4.7, 9.15), (9.2, 13.6), (13.65, 18.05), (18.1, 21.95)]):
        pane = box(f'Balustrade_{i}', a, b, 14.88, 14.9, 0.05, 1.05, M['glass_clear'], bevel=0.002)
        box(f'Balustrade_Shoe_{i}', a, b, 14.84, 14.94, -0.02, 0.07, M['black_metal'], bevel=0.002)
    box('Balustrade_Rail', 4.7, 21.95, 14.85, 14.93, 1.05, 1.08, M['black_metal'], bevel=0.003)
    # bathroom-side and kitchen-side exterior: snow-covered gravel border under eaves
    box('Plinth_House', -0.4, 27.4, 11.0, 11.12, -0.45, 0.0, M['concrete'], bevel=0.003)


def deck_boards(x0, x1, y0, y1, bw=0.14, gap=0.008):
    M = mats.M
    n = int((y1 - y0) / (bw + gap))
    b = box('Deck_Board', x0, x1, y0, y0 + bw, -0.03, 0.0, M['deck'], bevel=0.002, uv_world=True)
    arr = b.modifiers.new('Array', 'ARRAY')
    arr.count = n
    arr.use_relative_offset = False
    arr.use_constant_offset = True
    arr.constant_offset_displace = (0, bw + gap, 0)
    arr.offset_u = 0.311
    box('Deck_Joists', x0, x1, y0, y1, -0.2, -0.03, M['shadow_gap'], bevel=0)
