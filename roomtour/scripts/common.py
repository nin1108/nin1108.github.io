"""Shared helpers for the Lakeside Residence scene (Blender 4.5, bpy)."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, '..', 'assets'))
TEX = os.path.join(ASSETS, 'textures')
MODELS = os.path.join(ASSETS, 'models')

# real-world texture sizes in metres (Poly Haven "dimensions")
TEX_SIZE = {
    'laminate_floor_02': 1.7, 'castle_wall_slates': 2.5, 'plastered_wall_04': 3.2, 'rough_linen': 0.27,
    'curly_teddy_natural': 0.33, 'velour_velvet': 0.28, 'terry_cloth': 0.36, 'poly_wool_herringbone': 0.27,
    'white_oak_veneer': 0.5, 'smoked_walnut_veneer': 1.0, 'washed_grey_oak_veneer': 1.0, 'snow_02': 2.0,
    'rock_face': 2.38, 'pine_bark': 2.0, 'granite_tile': 2.3, 'fabric_leather_02': 0.5, 'brushed_concrete': 2.5,
}

# ----------------------------------------------------------------------------- collections

def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


_ACTIVE = {'c': None}

def set_coll(name):
    _ACTIVE['c'] = coll(name)
    return _ACTIVE['c']


def link(obj, c=None):
    (c or _ACTIVE['c'] or bpy.context.scene.collection).objects.link(obj)
    return obj

# ----------------------------------------------------------------------------- mesh building

def cube_uv(bm, scale=1.0, offset=(0, 0, 0)):
    """Box-project UVs in metres using world-ish vertex coords (+offset)."""
    uv = bm.loops.layers.uv.verify()
    ox, oy, oz = offset
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            x, y, z = co.x + ox, co.y + oy, co.z + oz
            if ax == 0:
                u, v = (y if n.x > 0 else -y), z
            elif ax == 1:
                u, v = (-x if n.y > 0 else x), z
            else:
                u, v = x, (y if n.z > 0 else -y)
            l[uv].uv = (u * scale, v * scale)


def obj_from_bm(name, bm, mats=None, loc=(0, 0, 0), uv=True, smooth=False, uv_offset=None):
    if uv:
        cube_uv(bm, 1.0, uv_offset if uv_offset is not None else loc)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    for m in (mats or []):
        me.materials.append(m)
    link(ob)
    return ob


def add_bevel(ob, width=0.004, segs=2, angle=40, harden=True):
    m = ob.modifiers.new('Bevel', 'BEVEL')
    m.width = width
    m.segments = segs
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle)
    m.harden_normals = harden
    m.use_clamp_overlap = True
    if harden:
        ob.data.shade_smooth() if hasattr(ob.data, 'shade_smooth') else None
    return m


def add_subsurf(ob, levels=2, render=None):
    m = ob.modifiers.new('Subsurf', 'SUBSURF')
    m.levels = levels
    m.render_levels = render if render is not None else levels
    return m


def box(name, x0, x1, y0, y1, z0, z1, mat=None, bevel=0.003, segs=2, uv_world=True):
    """Axis aligned box given world extents. Origin at its centre."""
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    ob = obj_from_bm(name, bm, [mat] if mat else None, loc=(cx, cy, cz), uv_offset=(cx, cy, cz) if uv_world else (0, 0, 0))
    if bevel:
        add_bevel(ob, bevel, segs)
    return ob


def rbox(name, sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.02, segs=3, subsurf=0):
    """Box with size, location, rotation (radians), rounded edges."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    ob = obj_from_bm(name, bm, [mat] if mat else None, loc=loc, uv_offset=(0, 0, 0))
    ob.rotation_euler = rot
    if bevel:
        add_bevel(ob, bevel, segs, harden=not subsurf)
    if subsurf:
        add_subsurf(ob, subsurf)
        ob.data.shade_smooth()
    return ob


def cushion(name, sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, puff=0.35, seed=0, sag=0.0, crown=0.0):
    """Upholstered cushion: subdivided box pulled into a soft, slightly irregular shape."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # subdivide for shaping
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    rnd = random.Random(seed)
    off = Vector((rnd.random() * 10, rnd.random() * 10, rnd.random() * 10))
    for v in bm.verts:
        x, y, z = v.co  # in [-0.5,0.5]
        # rounded profile: thinner toward edges in z
        ex = (2 * abs(x)) ** 4
        ey = (2 * abs(y)) ** 4
        edge = max(ex, ey)
        zz = z * (1 - puff * edge)
        # top crown / sag
        if z > 0:
            zz += crown * (1 - 4 * x * x) * (1 - 4 * y * y) / max(sz, 1e-3) * 0.5
            zz -= sag * (1 - 4 * x * x) * (1 - 4 * y * y) / max(sz, 1e-3)
        p = Vector((x * sx, y * sy, zz * sz))
        p += Vector((noise.noise(p * 6 + off), noise.noise(p * 6 + off + Vector((3, 1, 2))), noise.noise(p * 6 + off + Vector((7, 5, 1))))) * 0.006
        v.co = p
    ob = obj_from_bm(name, bm, [mat] if mat else None, loc=loc, uv_offset=(0, 0, 0))
    ob.rotation_euler = rot
    add_subsurf(ob, 2)
    ob.data.shade_smooth()
    return ob


def cylinder(name, r1, r2, depth, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, segs=32, bevel=0.002, cap=True, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    ob = obj_from_bm(name, bm, [mat] if mat else None, loc=loc, uv_offset=(0, 0, 0))
    ob.rotation_euler = rot
    if smooth:
        ob.data.shade_smooth()
    if bevel:
        add_bevel(ob, bevel, 2, angle=50)
    return ob


def superellipse(a, b, n=4.0, segs=64, z=0.0, cx=0.0, cy=0.0):
    pts = []
    for i in range(segs):
        t = 2 * math.pi * i / segs
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** (2 / n), c)
        y = b * math.copysign(abs(s) ** (2 / n), s)
        pts.append((cx + x, cy + y, z))
    return pts


def loft(name, rings, mats=None, cap_start=True, cap_end=True, loc=(0, 0, 0), smooth=True):
    """Connect rings (lists of xyz with equal count) into a closed surface."""
    bm = bmesh.new()
    vrings = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vrings[:-1], vrings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap_start:
        bm.faces.new(list(reversed(vrings[0])))
    if cap_end:
        bm.faces.new(vrings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = obj_from_bm(name, bm, mats, loc=loc, uv_offset=(0, 0, 0))
    if smooth:
        ob.data.shade_smooth()
    return ob


def lathe(name, profile, segs=48, mat=None, loc=(0, 0, 0), smooth=True):
    """profile: list of (r, z) from bottom to top."""
    rings = [[(r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z) for i in range(segs)] for r, z in profile]
    return loft(name, rings, [mat] if mat else None, cap_start=profile[0][0] > 1e-4, cap_end=profile[-1][0] > 1e-4, loc=loc, smooth=smooth)


def tube(name, pts, radius, mat=None, segs=16, closed=False):
    """Curve tube through points (bezier, auto handles) converted to mesh."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    cu.resolution_u = segs
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu)
    if mat:
        cu.materials.append(mat)
    link(ob)
    return ob


def join(objs, name=None):
    """Join objects (applies modifiers first)."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    mats = []
    for o in objs:
        eo = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(eo, depsgraph=dg)
        me.transform(o.matrix_world)
        idx_map = {}
        for i, m in enumerate(me.materials):
            if m not in mats:
                mats.append(m)
            idx_map[i] = mats.index(m)
        for p in me.polygons:
            p.material_index = idx_map.get(p.material_index, 0)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name or objs[0].name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name or objs[0].name, me)
    link(ob, objs[0].users_collection[0])
    for o in objs:
        bpy.data.objects.remove(o)
    return ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(eo, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob

# ----------------------------------------------------------------------------- materials

def _nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (600, 0)
    return nt, out


def principled(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, **kw):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in kw.items():
        b.inputs[k].default_value = v
    nt.links.new(b.outputs[0], out.inputs[0])
    mat.diffuse_color = (*color, 1)
    return mat


def _img(nt, path, colorspace='sRGB'):
    n = nt.nodes.new('ShaderNodeTexImage')
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    n.image = img
    n.interpolation = 'Cubic' if colorspace == 'sRGB' else 'Linear'
    return n


def tex_paths(tid):
    d = os.path.join(TEX, tid)
    files = os.listdir(d)
    def f(key):
        for x in files:
            if key in x:
                return os.path.join(d, x)
        return None
    return f('_diff_'), f('_nor_gl_'), f('_rough_'), f('_disp_')


def pbr(name, tid, size=None, tint=None, sat=1.0, bright=1.0, rough_add=0.0, rough_mul=1.0, nstrength=1.0,
        bump=0.0, rot=0.0, scale_mul=1.0, sheen=0.0, coat=0.0, spec=0.5, metal=0.0, extra=None):
    """Poly Haven PBR texture material mapped by UV in metres."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    L = nt.links
    size = (size or TEX_SIZE.get(tid, 1.0)) * scale_mul
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-1400, 0)
    mp = nt.nodes.new('ShaderNodeMapping'); mp.location = (-1200, 0)
    mp.inputs['Scale'].default_value = (1 / size, 1 / size, 1 / size)
    mp.inputs['Rotation'].default_value = (0, 0, rot)
    L.new(tc.outputs['UV'], mp.inputs['Vector'])
    dif, nor, rgh, disp = tex_paths(tid)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (200, 0)
    L.new(b.outputs[0], out.inputs[0])
    d = _img(nt, dif); d.location = (-900, 300)
    L.new(mp.outputs[0], d.inputs[0])
    col = d.outputs[0]
    if sat != 1.0 or bright != 1.0:
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.location = (-600, 300)
        hs.inputs['Saturation'].default_value = sat
        hs.inputs['Value'].default_value = bright
        L.new(col, hs.inputs['Color']); col = hs.outputs[0]
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.location = (-400, 300)
        mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = (*tint, 1)
        L.new(col, mx.inputs[6]); col = mx.outputs[2]
    L.new(col, b.inputs['Base Color'])
    if rgh:
        r = _img(nt, rgh, 'Non-Color'); r.location = (-900, 0)
        L.new(mp.outputs[0], r.inputs[0])
        m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; m.location = (-600, 0)
        m.inputs[1].default_value = rough_mul; m.inputs[2].default_value = rough_add
        m.use_clamp = True
        L.new(r.outputs[0], m.inputs[0]); L.new(m.outputs[0], b.inputs['Roughness'])
    nrm_out = None
    if nor and nstrength > 0:
        n = _img(nt, nor, 'Non-Color'); n.location = (-900, -300)
        L.new(mp.outputs[0], n.inputs[0])
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-600, -300)
        nm.inputs['Strength'].default_value = nstrength
        L.new(n.outputs[0], nm.inputs['Color']); nrm_out = nm.outputs[0]
    if disp and bump > 0:
        dd = _img(nt, disp, 'Non-Color'); dd.location = (-900, -600)
        L.new(mp.outputs[0], dd.inputs[0])
        bp = nt.nodes.new('ShaderNodeBump'); bp.location = (-400, -500)
        bp.inputs['Strength'].default_value = 1.0
        bp.inputs['Distance'].default_value = bump
        L.new(dd.outputs[0], bp.inputs['Height'])
        if nrm_out:
            L.new(nrm_out, bp.inputs['Normal'])
        nrm_out = bp.outputs[0]
    if nrm_out:
        L.new(nrm_out, b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Metallic'].default_value = metal
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Roughness'].default_value = 0.4
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.08
    for k, v in (extra or {}).items():
        b.inputs[k].default_value = v
    mat.diffuse_color = (*(tint or (0.6, 0.6, 0.6)), 1)
    return mat


def emission(name, color=(1, 0.8, 0.6), strength=5.0):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    return mat


def blackbody(k):
    """Approximate linear RGB of a blackbody (for light colours)."""
    t = k / 100.0
    if t <= 66:
        r = 255; g = 99.4708025861 * math.log(t) - 161.1195681661
        b = 0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * ((t - 60) ** -0.1332047592); g = 288.1221695283 * ((t - 60) ** -0.0755148492); b = 255
    c = [max(0, min(255, x)) / 255 for x in (r, g, b)]
    return tuple(x ** 2.2 for x in c)

# ----------------------------------------------------------------------------- assets

def append_asset(aid, names=None, collection_name='_assets'):
    """Append objects from a Poly Haven .blend; returns list of objects (unlinked into hidden lib collection)."""
    d = os.path.join(MODELS, aid)
    f = [x for x in os.listdir(d) if x.endswith('.blend')][0]
    path = os.path.join(d, f)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if (names is None or n in names)]
    lib = coll(collection_name)
    lib.hide_render = True
    lib.hide_viewport = True
    objs = [o for o in dst.objects if o is not None]
    for o in objs:
        if o.name not in lib.objects:
            lib.objects.link(o)
    return objs


def place(src_objs, name, loc, rot_z=0.0, scale=1.0, rot=None):
    """Create linked-duplicate copies of asset objects as a group parented to an empty."""
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_size = 0.3
    link(emp)
    emp.location = loc
    emp.rotation_euler = rot if rot else (0, 0, rot_z)
    emp.scale = (scale, scale, scale)
    out = []
    for o in src_objs:
        c = o.copy()
        link(c)
        mw = o.matrix_world.copy()
        c.parent = emp
        c.matrix_parent_inverse = Matrix.Identity(4)
        c.matrix_basis = mw
        out.append(c)
    return emp, out


def ensure_uv_seed():
    random.seed(1234)
