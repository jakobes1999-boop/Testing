"""Bilder av motorideene i Blender Cycles. python motor_foto.py <mappe> <scene> <bredde> <høyde> <prøver>"""
import sys, math, os, bpy, bmesh; from mathutils import Vector
M, scene, W, H, SP = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, rgb, ru=.4, met=0., gl=0., a=1.):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = ru; p.inputs["Metallic"].default_value = met; p.inputs["Alpha"].default_value = a
    if gl: p.inputs["Emission Color"].default_value = (*rgb, 1); p.inputs["Emission Strength"].default_value = gl
    return m
ORA = mat("o", (.80, .13, .02), .38); SORT = mat("s", (.02, .021, .024), .3, .5); ALU = mat("a", (.80, .81, .83), .24, 1.); GRA = mat("g", (.16, .18, .21), .5); LYS = mat("l", (.62, .65, .68), .5); GUL = mat("y", (.85, .45, .03), .45); BLA = mat("b", (.03, .10, .30), .35); JET = mat("j", (1., .35, .05), .6, 0, 1.1, .5)
def inn(n, m, x=0, y=0, z=0, rx=0, rz=0):
    bpy.ops.wm.stl_import(filepath=os.path.join(M, n + ".stl")); o = bpy.context.selected_objects[0]; o.scale = (.01,) * 3; me = o.data; q = bmesh.new(); q.from_mesh(me); bmesh.ops.remove_doubles(q, verts=q.verts, dist=2e-3); q.to_mesh(me); q.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32)); me.materials.clear(); me.materials.append(m); rx = rx - 122 if n.endswith('_kutt') else rx; o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); o.location = (x / 100, y / 100, z / 100); return o
def vifte(hus="hus_kutt", st=ALU, rot="rotor", sta="stator", husm=GRA, **k): [inn(n, m, **k) for n, m in ((rot, ORA), ("motor", SORT), (sta, st), ("halekon", LYS), (hus, husm)) if n]
cam_, mot, f, gulv = (-.75, -1.05, .55), (.12, 0, 0), 58, -.30
if scene == "hoved": vifte("kanal_kutt", husm=LYS); cam_, mot, f, gulv = (-.55, -1.75, .55), (.13, 0, -.01), 56, -.34
elif scene == "kanal": vifte("kanal_kutt", LYS, husm=LYS); cam_, mot, f, gulv = (-1.25, -1.45, .55), (.0, 0, .0), 60, -.34
elif scene == "alu": inn("motor", SORT, x=-12); inn("stator", ALU, x=8); cam_, mot, f, gulv = (-.55, -.75, .42), (.17, 0, 0), 62, -.25
elif scene == "batteri": inn("bat4", BLA, x=62, y=-8, z=-9, rz=-24); vifte(x=-8, y=6, z=2); cam_, mot, f, gulv = (-.25, -1.95, .75), (.27, 0, -.03), 62, -.2
elif scene == "stor": vifte(x=-14, y=30, z=0); inn("rotor40", ORA, x=10, y=-14); inn("motor", SORT, x=10, y=-14); inn("stator40", LYS, x=10, y=-14); inn("halekon", LYS, x=10, y=-14); inn("hus40_kutt", GRA, x=10, y=-14); cam_, mot, f, gulv = (-1.15, -1.05, .55), (.08, .07, -.02), 58, -.22
elif scene == "to": [vifte(st=LYS, y=q) for q in (-19.5, 19.5)]; cam_, mot, f, gulv = (-1.15, -.85, .55), (.08, 0, 0), 60, -.2
elif scene == "jet": inn("jetving", GRA); inn("jetstrale", JET); cam_, mot, f, gulv = (3.1, -5.2, 1.35), (1.12, -.85, -.12), 60, -.75
elif scene == "blader": inn("rotor", ORA, y=21); inn("rotor17", ORA, y=-21); cam_, mot, f, gulv = (-1.35, -.35, .35), (0, 0, 0), 62, -.2
elif scene == "ejektor": vifte(st=LYS); inn("dyse_kutt", GRA); inn("kappe_kutt", LYS); cam_, mot, f, gulv = (-1.1, -1.85, .80), (.56, 0, .0), 60, -.33
elif scene.startswith("s_"):   # 40 mm, 17 blader
    alt = lambda k=None, **q: [inn("s_" + n, m, **q) for n, m in (("rotor", ORA), ("nesekon", ORA), ("motor", SORT), ("skovler_aluminium", ALU), ("halekon", LYS), (k, LYS)) if n]
    if scene == "s_hoved": alt("kanal_kutt"); cam_, mot, f, gulv = (-.80, -1.75, .55), (.08, 0, -.01), 56, -.36
    elif scene == "s_front": alt("kanal"); cam_, mot, f, gulv = (-1.75, -.55, .30), (-.1, 0, 0), 58, -.36
    elif scene == "s_rotorer": inn("rotor", ORA, y=24); inn("s_rotor", ORA, y=-23); inn("s_nesekon", ORA, y=-23); cam_, mot, f, gulv = (-1.5, -.40, .38), (0, .0, 0), 62, -.21
    elif scene == "s_tre": inn("rotor", ORA, y=45); inn("s_rotor", ORA); inn("s_nesekon", ORA); inn("s_rotor9", GUL, y=-46); inn("s_nesekon", GUL, y=-46); cam_, mot, f, gulv = (-2.1, -.02, .42), (0, -.005, 0), 55, -.21
    elif scene == "s_skovler": inn("s_motor", SORT, x=-14); inn("s_skovler_aluminium", ALU, x=6); cam_, mot, f, gulv = (-.70, -1.0, .50), (.18, 0, 0), 60, -.25
elif scene == "v_spreng":
    for n, m, x in (("nesekon", ORA, -52), ("rotor", ORA, -32), ("motor", SORT, -7), ("hus", LYS, 21), ("halekon", GUL, 44)): inn("v_" + n, m, x=x)
    cam_, mot, f, gulv = (-1.25, -2.2, .8), (.115, 0, .0), 58, -.26
elif scene == "v_kropp":
    for n, m in (("kropp", GRA), ("rotor", ORA), ("nesekon", ORA), ("motor", SORT), ("hus", LYS), ("halekon", GUL)): inn("k_" + n, m, x=-374)
    cam_, mot, f, gulv = (-2.3, -1.5, 3.3), (-.1, .0, -.1), 50, -.8
elif scene == "v_benk":
    for n, m in (("nesekon", ORA), ("rotor", ORA), ("motor", SORT), ("hus", LYS), ("halekon", GUL), ("munning", LYS), ("stativ", GRA), ("vekt", ALU), ("skjerm", SORT)): inn("b_" + n, m)
    cam_, mot, f, gulv = (-1.7, -4.0, 1.7), (0, -.05, .52), 62, -.17
elif scene.startswith("h_"):   # YF-23: halene
    def glass(n, rgb, a): m = mat(n, rgb, .5); p = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); p.inputs["Alpha"].default_value = a; return m
    rolle = 0
    if scene == "h_mek":
        inn("h_snitt", GRA); inn("h_enkelt0", glass("gh", (.90, .55, .05), .30))
        for n, m in (("aksling", SORT), ("lager", LYS), ("arm", ORA), ("servo", BLA), ("servoarm", ORA), ("stang", ALU)): inn("h_%s0" % n, m)
        cam_, mot, f, gulv = (-.35, 2.55, 3.5), (-.80, .30, -.05), 56, -1.2
    elif scene == "h_utslag":
        inn("h_kropp", GRA); inn("h_flaps", LYS); inn("h_enkelt0", GUL); inn("h_enkelt20", glass("g1", (.8, .13, .02), .45)); inn("h_enkelt-20", glass("g2", (.03, .15, .6), .45)); cam_, mot, f, gulv = (1.9, 4.6, .9), (.25, .75, .45), 62, -1.2
    else:
        inn("h_kropp", GRA); inn("h_flaps", LYS); inn("h_hale_" + scene[2:], GUL); cam_, mot, f, gulv = (5.8, -1.6, 2.6), (-.6, 0, .25), 50, -1.2
g = mat("gulv", (.80, .83, .86), .7); me = bpy.data.meshes.new("g"); n = 24; V = []; F = []     # hulkil: gulv som bøyer opp til bakvegg
P = [(-6, 0)] + [(1.6, 0)] + [(1.6 + 1.5 * math.sin(a), 1.5 - 1.5 * math.cos(a)) for a in [math.pi / 2 * i / n for i in range(1, n + 1)]] + [(3.1, 9)]
d = Vector((mot[0] - cam_[0], mot[1] - cam_[1], 0)).normalized(); s = Vector((-d.y, d.x, 0))
for u, z in P:
    for t in (-12, 12): V.append(tuple(Vector((mot[0], mot[1], 0)) + d * (u + .6) + s * t + Vector((0, 0, gulv + z))))
F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]; me.from_pydata(V, [], F); me.materials.append(g); me.shade_smooth(); sc.collection.objects.link(bpy.data.objects.new("gulv", me))
def lys(p, e, st, farge=(1, 1, 1)): l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = st; l.color = farge; o = bpy.data.objects.new("l", l); o.location = Vector(mot) + d * p[0] + s * p[1] + Vector((0, 0, p[2])); o.rotation_euler = (Vector(mot) - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
lys((-1.0, 1.7, 2.2), 62, 1.1, (1, .96, .9)); lys((-1.2, -2.0, 1.0), 20, 1.6, (.85, .92, 1)); lys((1.0, -.6, 2.4), 34, .8)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); bg.inputs[0].default_value = (.80, .87, .95, 1); bg.inputs[1].default_value = .55
c = bpy.data.cameras.new("c"); c.lens = f; o = bpy.data.objects.new("c", c); o.location = cam_; o.rotation_euler = (Vector(mot) - Vector(cam_)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o; c.clip_start = .01
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; r.resolution_x, r.resolution_y = W, H; r.threads_mode = "FIXED"; r.threads = int(os.environ.get('TR', 2)); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; r.filepath = os.path.join(M, scene + ".png"); bpy.ops.render.render(write_still=True)
