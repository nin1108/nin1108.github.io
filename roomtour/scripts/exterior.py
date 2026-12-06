"""Exterior: blue-hour sky (HDRI), snowy terrain, lake, mountains, forest."""
import bpy, bmesh, math, random, os
from mathutils import Vector, noise
from common import set_coll, link, obj_from_bm, append_asset, ASSETS, _nodes, pbr, TEX, tex_paths
import mats

WATER_Z = -6.0
LAKE_C = (60.0, 1650.0)
LAKE_R = (1700.0, 1590.0)
HAZE = (0.30, 0.36, 0.55)   # horizon haze colour (linear), tuned to sky


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lake_dist(x, y):
    dx = (x - LAKE_C[0]) / LAKE_R[0]
    dy = (y - LAKE_C[1]) / LAKE_R[1]
    e = math.sqrt(dx * dx + dy * dy)
    return (e - 1.0) * min(LAKE_R)


def height(x, y):
    d = lake_dist(x, y)
    p = Vector((x, y, 0))
    if d < 0:  # lake bed
        z = WATER_Z - 2.0 - 25 * smoothstep(0, 200, -d)
    else:
        # shore rises gently: water line at d=0, house level (~0) at d~45
        z = WATER_Z - 1.0 + 6.9 * smoothstep(0, 45, d)
        hills = noise.fractal(p / 420.0, 1.0, 2.0, 5) * 55 * smoothstep(60, 600, d)
        z += max(-20.0, hills) + 140 * smoothstep(150, 1500, d) ** 1.4
        r = noise.ridged_multi_fractal(p / 2600.0 + Vector((3.3, 1.7, 0)), 1.0, 2.1, 7, 1.0, 2.0)
        mount = smoothstep(500, 2600, d) * (r * 780 + 250 * noise.fractal(p / 1800.0, 1.0, 2.0, 4))
        z += max(0.0, mount)
        z += noise.fractal(p / 9.0, 1.0, 2.0, 3) * 0.25 * smoothstep(5, 30, d)
    # flatten pad around the house (snow level 12 cm below deck)
    px = smoothstep(-14, -2, x) * (1 - smoothstep(29, 41, x))
    py = smoothstep(-16, -3, y) * (1 - smoothstep(16, 30, y))
    pad = px * py
    zpad = -0.12 + noise.fractal(p / 6.0, 1.0, 2.0, 3) * 0.05
    return z * (1 - pad) + zpad * pad


def grid_mesh(name, x0, x1, y0, y1, nx, ny, mat, zoff=0.0, hole=None):
    bm = bmesh.new()
    verts = []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            z = height(x, y) + zoff
            if hole and hole[0] < x < hole[1] and hole[2] < y < hole[3]:
                z -= 3.0
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    ob = obj_from_bm(name, bm, [mat])
    ob.data.shade_smooth()
    return ob


def terrain_material():
    """Snow with exposed rock on steep slopes + distance haze (aerial perspective)."""
    mat = bpy.data.materials.new('Terrain_Snow_Rock')
    nt, out = _nodes(mat)
    L = nt.links
    N = nt.nodes
    tc = N.new('ShaderNodeTexCoord')
    geo = N.new('ShaderNodeNewGeometry')
    # textures in world metres via object coords
    def texset(tid, size):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3
        L.new(tc.outputs['Object'], mp.inputs[0])
        dif, nor, rgh, disp = tex_paths(tid)
        im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(dif, check_existing=True)
        im.projection = 'BOX'; im.projection_blend = 0.3
        L.new(mp.outputs[0], im.inputs[0])
        return im
    snow = texset('snow_02', 3.0)
    rock = texset('rock_face', 6.0)
    # slope mask: normal z
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.02; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'
    add.inputs[1].default_value = 0.25; L.new(nz.outputs['Fac'], add.inputs[0]); L.new(sep.outputs['Z'], add.inputs[2])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.84; ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.90; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(add.outputs[0], ramp.inputs[0])
    snow_tint = N.new('ShaderNodeMix'); snow_tint.data_type = 'RGBA'; snow_tint.blend_type = 'MULTIPLY'
    snow_tint.inputs['Factor'].default_value = 1; snow_tint.inputs[7].default_value = (1.05, 1.08, 1.15, 1)
    L.new(snow.outputs[0], snow_tint.inputs[6])
    rock_tint = N.new('ShaderNodeHueSaturation'); rock_tint.inputs['Saturation'].default_value = 0.4; rock_tint.inputs['Value'].default_value = 0.5
    L.new(rock.outputs[0], rock_tint.inputs['Color'])
    mixc = N.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
    L.new(ramp.outputs[0], mixc.inputs['Factor']); L.new(rock_tint.outputs[0], mixc.inputs[6]); L.new(snow_tint.outputs[2], mixc.inputs[7])
    b = N.new('ShaderNodeBsdfPrincipled')
    L.new(mixc.outputs[2], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.75; rr.inputs['To Max'].default_value = 0.45
    L.new(ramp.outputs[0], rr.inputs['Value']); L.new(rr.outputs[0], b.inputs['Roughness'])
    b.inputs['Subsurface Weight'].default_value = 0.2
    b.inputs['Subsurface Radius'].default_value = (0.4, 0.5, 0.7)
    bump = N.new('ShaderNodeBump'); bump.inputs['Distance'].default_value = 0.1
    L.new(snow.outputs[0], bump.inputs['Height']); L.new(bump.outputs[0], b.inputs['Normal'])
    final = haze_mix(nt, b.outputs[0])
    L.new(final, out.inputs[0])
    return mat


def haze_mix(nt, shader_out, haze=HAZE, dist=5200.0, strength=1.0):
    """Mix shader toward an emissive haze colour with view distance (cheap aerial perspective)."""
    N, L = nt.nodes, nt.links
    cam = N.new('ShaderNodeCameraData')
    m1 = N.new('ShaderNodeMath'); m1.operation = 'DIVIDE'; m1.inputs[1].default_value = -dist
    L.new(cam.outputs['View Distance'], m1.inputs[0])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'EXPONENT'; L.new(m1.outputs[0], m2.inputs[0])
    m3 = N.new('ShaderNodeMath'); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1.0; L.new(m2.outputs[0], m3.inputs[1])
    m4 = N.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'; m4.inputs[1].default_value = 0.92; m4.use_clamp = True
    L.new(m3.outputs[0], m4.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*haze, 1); em.inputs[1].default_value = strength
    lp = N.new('ShaderNodeLightPath')
    # only apply haze for camera/glossy rays (keep GI cheap & stable)
    mx = N.new('ShaderNodeMixShader')
    L.new(m4.outputs[0], mx.inputs[0]); L.new(shader_out, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    return mx.outputs[0]


def water_material():
    mat = bpy.data.materials.new('Lake_Water')
    nt, out = _nodes(mat)
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.08, 0.25, 0.08)
    L.new(tc.outputs['Object'], mp.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.55
    L.new(mp.outputs[0], nz.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.12; bump.inputs['Distance'].default_value = 0.2
    L.new(nz.outputs['Fac'], bump.inputs['Height'])
    b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.004, 0.008, 0.012, 1)
    b.inputs['Roughness'].default_value = 0.025
    b.inputs['IOR'].default_value = 1.333
    b.inputs['Specular IOR Level'].default_value = 0.5
    L.new(bump.outputs[0], b.inputs['Normal'])
    L.new(haze_mix(nt, b.outputs[0], dist=9000.0, strength=0.8), out.inputs[0])
    return mat


def conifer_mesh(name='Conifer_LowPoly'):
    """Simple stylised spruce (stacked jagged cones) for distant forest instancing."""
    bm = bmesh.new()
    rnd = random.Random(3)
    tiers = 7
    h = 1.0
    for t in range(tiers):
        z0 = 0.12 + t * 0.12
        r = 0.34 * (1 - t / tiers) + 0.04
        segs = 9
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs + t * 0.4
            rr = r * (0.85 + 0.3 * rnd.random())
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z0 + rnd.random() * 0.02)))
        top = bm.verts.new((0, 0, z0 + 0.26))
        for i in range(segs):
            bm.faces.new((ring[i], ring[(i + 1) % segs], top))
        bm.faces.new(list(reversed(ring)))
    # trunk
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.035, radius2=0.03, depth=0.2,
                          matrix=__import__('mathutils').Matrix.Translation((0, 0, 0.1)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    mat = bpy.data.materials.new('Conifer_Far')
    nt, out = _nodes(mat)
    N, L = nt.nodes, nt.links
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    rnd_n = N.new('ShaderNodeTexNoise'); rnd_n.inputs['Scale'].default_value = 40
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.6
    L.new(rnd_n.outputs['Fac'], add.inputs[0]); L.new(sep.outputs['Z'], add.inputs[2])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.55; ramp.color_ramp.elements[0].color = (0.012, 0.025, 0.017, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.75, 0.8, 0.9, 1)
    L.new(add.outputs[0], ramp.inputs[0])
    b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8
    L.new(ramp.outputs[0], b.inputs['Base Color'])
    L.new(haze_mix(nt, b.outputs[0]), out.inputs[0])
    me.materials.append(mat)
    return ob


def scatter(name, points, instance_coll=None, instance_obj=None, scale_range=(0.8, 1.2), seed=0):
    """Point mesh + Geometry Nodes 'Instance on Points' with random yaw & scale."""
    me = bpy.data.meshes.new(name + '_pts')
    me.from_pydata([p[:3] for p in points], [], [])
    sc = me.attributes.new('tscale', 'FLOAT', 'POINT')
    for i, p in enumerate(points):
        sc.data[i].value = p[3]
    ob = bpy.data.objects.new(name, me)
    link(ob)
    ng = bpy.data.node_groups.new(name + '_GN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    iop = N.new('GeometryNodeInstanceOnPoints')
    if instance_coll:
        ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = instance_coll
        ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
        L.new(ci.outputs[0], iop.inputs['Instance'])
        iop.inputs['Pick Instance'].default_value = True
        rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'INT'
        rv.inputs['Min'].default_value = 0; rv.inputs['Max'].default_value = 10; rv.inputs['Seed'].default_value = seed
        L.new(rv.outputs['Value'], iop.inputs['Instance Index'])
    else:
        oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = instance_obj
        L.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'
    rr.inputs['Min'].default_value = (0, 0, 0); rr.inputs['Max'].default_value = (0.04, 0.04, 6.283)
    rr.inputs['Seed'].default_value = seed + 1
    L.new(rr.outputs['Value'], iop.inputs['Rotation'])
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'tscale'
    L.new(na.outputs['Attribute'], iop.inputs['Scale'])
    L.new(gi.outputs[0], iop.inputs['Points'])
    L.new(iop.outputs[0], go.inputs[0])
    mod = ob.modifiers.new('Scatter', 'NODES')
    mod.node_group = ng
    return ob


def world(hdri_rot_deg=None, strength=0.32):
    w = bpy.data.worlds.new('BlueHour')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputWorld')
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    # glow at u=0.61 -> azimuth phi_g = (0.5-0.61)*360 = -39.6 deg ; want it at ~ +105 deg (across lake, left)
    rot = hdri_rot_deg if hdri_rot_deg is not None else (-39.6 - 100.0)
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
    L.new(tc.outputs['Generated'], mp.inputs[0])
    env = N.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(ASSETS, 'hdri', 'qwantani_dusk_2_4k.hdr'), check_existing=True)
    L.new(mp.outputs[0], env.inputs[0])
    clamp = N.new('ShaderNodeVectorMath'); clamp.operation = 'MINIMUM'; clamp.inputs[1].default_value = (6, 6, 6)
    L.new(env.outputs[0], clamp.inputs[0])
    # cool it toward blue hour, keep warm horizon band
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.15
    L.new(clamp.outputs[0], hs.inputs['Color'])
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    mul.inputs[7].default_value = (0.72, 0.84, 1.18, 1)
    L.new(hs.outputs[0], mul.inputs[6])
    bg = N.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    L.new(mul.outputs[2], bg.inputs[0])
    L.new(bg.outputs[0], out.inputs[0])
    w.cycles_visibility.diffuse = True
    return w


def build(quick=False):
    M = mats.build()
    world()
    set_coll('Exterior_Landscape')
    tmat = terrain_material()
    # near terrain (fine) and far terrain (coarse, with hole under the near patch)
    NEAR = (-160.0, 200.0, -80.0, 320.0)
    grid_mesh('Terrain_Near', *NEAR, 240 if not quick else 80, 260 if not quick else 90, tmat)
    grid_mesh('Terrain_Far', -5200, 5200, -1500, 9800, 260 if not quick else 90, 300 if not quick else 100, tmat,
              zoff=-0.6, hole=(NEAR[0] + 15, NEAR[1] - 15, NEAR[2] + 15, NEAR[3] - 15))
    # lake
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((-6000, 30, WATER_Z), (6000, 30, WATER_Z), (6000, 9000, WATER_Z), (-6000, 9000, WATER_Z))]
    bm.faces.new(vs)
    lake = obj_from_bm('Lake', bm, [water_material()])
    # ----------------------------------------------------------------- trees
    set_coll('Exterior_Trees')
    rnd = random.Random(11)
    # near hero firs (Poly Haven fir_tree_01 LOD1 variants)
    firs = append_asset('fir_tree_01', ['fir_tree_01_a_LOD1', 'fir_tree_01_b_LOD1', 'fir_tree_01_c_LOD1'])
    lib = bpy.data.collections.new('FirVariants')
    bpy.data.collections['_assets'].children.link(lib)
    for o in firs:
        bpy.data.collections['_assets'].objects.unlink(o)
        lib.objects.link(o)
        o.location = (0, 0, 0)
        snowify_tree_materials(o)
    near_pts = []
    tries = 0
    while len(near_pts) < (180 if not quick else 40) and tries < 20000:
        tries += 1
        x = rnd.uniform(-150, 190); y = rnd.uniform(-75, 140)
        if -6 < x < 33 and -10 < y < 19:      # house + terrace footprint
            continue
        if -4 < x < 32 and y >= 19:           # keep the lake view open
            continue
        if lake_dist(x, y) < 6:
            continue
        # clustering via noise
        if noise.noise(Vector((x / 35, y / 35, 0.5))) < -0.15:
            continue
        z = height(x, y)
        near_pts.append((x, y, z - 0.2, rnd.uniform(0.55, 1.15)))
    # a few framing trees close to the house corners
    for (x, y, s) in [(-9, 16, 0.75), (-14, 9, 1.0), (36, 14, 0.85), (40, 6, 1.0), (-8, -12, 0.9), (34, -9, 0.8)]:
        near_pts.append((x, y, height(x, y) - 0.2, s))
    scatter('Forest_Near', near_pts, instance_coll=lib, seed=4)
    # far forest band along shores
    cone = conifer_mesh()
    bpy.data.collections['_assets'].objects.link(cone)
    far_pts = []
    n_target = 26000 if not quick else 4000
    tries = 0
    while len(far_pts) < n_target and tries < n_target * 12:
        tries += 1
        x = rnd.uniform(-4200, 4400); y = rnd.uniform(-1200, 5200)
        d = lake_dist(x, y)
        if d < 8 or d > 1100:
            continue
        if math.hypot(x - 13, y - 10) < 230:
            continue
        z = height(x, y)
        if z > 420:
            continue
        if noise.noise(Vector((x / 260, y / 260, 2.0))) < -0.25:
            continue
        s = rnd.uniform(14, 26) * (1.0 - 0.3 * smoothstep(0, 1100, d))
        far_pts.append((x, y, z - 0.5, s))
    scatter('Forest_Far', far_pts, instance_obj=cone, seed=9)
    return lake


def snowify_tree_materials(o):
    """Dust snow on upward facing needles/branches of the fir asset."""
    for slot in o.material_slots:
        m = slot.material
        if not m or m.get('snowified'):
            continue
        m['snowified'] = True
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf:
            continue
        link_in = bsdf.inputs['Base Color'].links
        if not link_in:
            continue
        src = link_in[0].from_socket
        N, L = nt.nodes, nt.links
        geo = N.new('ShaderNodeNewGeometry')
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 8.0
        add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.5
        L.new(nz.outputs['Fac'], add.inputs[0]); L.new(sep.outputs['Z'], add.inputs[2])
        ramp = N.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.62; ramp.color_ramp.elements[1].position = 0.8
        L.new(add.outputs[0], ramp.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        mx.inputs[7].default_value = (0.82, 0.86, 0.95, 1)
        L.new(ramp.outputs[0], mx.inputs['Factor']); L.new(src, mx.inputs[6])
        L.new(mx.outputs[2], bsdf.inputs['Base Color'])
