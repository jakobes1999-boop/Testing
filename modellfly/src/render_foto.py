"""Fotorealistiske bilder av innløpsvariantene i Blender Cycles. python render_foto.py <variant> <gress|luft> <ut.png> [bredde] [prøver]"""
import sys, math, random, bpy, os; from mathutils import Vector, Matrix
B = "/tmp/claude-0/s/830083750127/scratchpad/blend/"; var, modus, ut = sys.argv[1:4]; W = int(sys.argv[4]) if len(sys.argv) > 4 else 1400; SP = int(sys.argv[5]) if len(sys.argv) > 5 else 96
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(4)
def mat(n, rgb, ru=.55, spek=.4, bump=0., skala=900., gjennom=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = next(q for q in N if q.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (*rgb, 1); p.inputs["Roughness"].default_value = ru; p.inputs["Specular IOR Level"].default_value = spek
    if bump:   # printlag + matt skumtekstur
        t = N.new("ShaderNodeTexCoord"); w = N.new("ShaderNodeTexWave"); w.bands_direction = "X"; w.inputs["Scale"].default_value = 420; w.inputs["Distortion"].default_value = .4; n_ = N.new("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = skala; ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .0002
        L.new(t.outputs["Object"], w.inputs["Vector"]); L.new(t.outputs["Object"], n_.inputs["Vector"]); L.new(w.outputs[0], ad.inputs[0]); L.new(n_.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
        r = N.new("ShaderNodeTexNoise"); r.inputs["Scale"].default_value = 25; mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = ru - .1; mr.inputs["To Max"].default_value = ru + .12; L.new(t.outputs["Object"], r.inputs["Vector"]); L.new(r.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], p.inputs["Roughness"])
    return m
GRA = mat("graa", (.062, .068, .076), .5, .4, .35); LYS = mat("lys", (.42, .44, .46), .5, .4, .35); ORA = mat("oransje", (.85, .16, .015), .5, .4, .2); ROD = mat("roed", (.55, .02, .025), .42, .5); GUL = mat("gul", (.85, .5, .02), .5, .4, .2); HVIT = mat("hvit", (.8, .8, .8), .4); SORT = mat("sort", (.01, .01, .012), .3)
fly = bpy.data.objects.new("fly", None); sc.collection.objects.link(fly)
def inn(n, m):
    if not os.path.exists(B + n + ".stl"): return
    bpy.ops.wm.stl_import(filepath=B + n + ".stl"); o = bpy.context.selected_objects[0]; me = o.data; o.scale = (.001,) * 3; bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    import bmesh; q = bmesh.new(); q.from_mesh(me); bmesh.ops.remove_doubles(q, verts=q.verts, dist=2e-6); q.to_mesh(me); q.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(28)); me.materials.clear(); me.materials.append(m); o.parent = fly; return o
kile = var in ("side", "f35", "oval", "f22", "yf23"); yf = var == "yf23"; sr = var == "sr71"
MBLA = mat("mattblaa", (.0085, .0095, .013), .46, .45, .2); GLASS = mat("glass", (.004, .006, .010), .05, .9); GUMMI = mat("gummi", (.016, .016, .017), .8, .2); ALU = mat("alu", (.62, .63, .65), .3, .7); TITAN = mat("titan", (.16, .145, .135), .38, .6)
for n, m in ((("yf23_skall", GRA), ("yf23_inn", ORA), ("yf23_hale", GRA), ("yf23_flaperon", LYS), ("yf23_vifte", HVIT), ("yf23_rotor", SORT), ("yf23_kile", ROD)) if yf else (("sr71_skall", MBLA), ("sr71_glass", GLASS), ("sr71_inn", SORT), ("sr71_elevon", mat("elevon", (.014, .015, .02), .5, .4, .2)), ("sr71_finne", MBLA), ("sr71_spiss", TITAN), ("sr71_legg", ALU), ("sr71_hjul", GUMMI), ("sr71_rotor", mat("grablad", (.05, .05, .055), .35))) if sr else ((var + "_skall", GRA), (var + "_inn", ORA), (var + "_plate", GUL), (var + "_rist", GUL), ("hale", GRA), ("flaperon", LYS), ("finner", GRA), ("vifte", HVIT), ("rotor", SORT), ("kile" if kile else "saale", ROD))): inn(n, m)
bak = modus == "bak"; ovenfra = modus == "ovenfra"; modus = "gress" if bak or ovenfra else modus; naer = modus == "naer"; front = modus == "front"; modus = "gress" if naer else "luft" if front else modus
if sr:
    if modus == "luft":
        for n in ("sr71_legg", "sr71_hjul"):
            o = next((q for q in bpy.data.objects if q.name.startswith(n)), None)
            if o: bpy.data.objects.remove(o)
    fly.location = (-.52, 0, .0885 if modus == "gress" else 0)
elif modus == "gress": fly.location = (-.36, 0, .041 if kile else .029); fly.rotation_euler = (math.radians(2.0), 0, 0)
else:
    under = var in ("dagens", "kinn", "mig", "f35", "oval", "f22", "yf23")
    if sr: fly.matrix_world = Matrix.Translation((0, 0, 3.)) @ Matrix.Rotation(math.radians(-4), 4, "Y") @ Matrix.Rotation(math.radians(24), 4, "X") @ Matrix.Translation((-.52, 0, 0))
    elif front: fly.location = (-.36, 0, 3.); fly.rotation_euler = (0, math.radians(1), 0)
    elif under:   # krenget sving: undersiden vender mot kameraet
        fly.location = (0, 0, 3.); M = Matrix.Rotation(math.radians(-8), 4, "Y") @ Matrix.Rotation(math.radians(-52), 4, "X"); fly.matrix_world = Matrix.Translation((0, 0, 3.)) @ M @ Matrix.Translation((-.36, 0, 0))
    else: fly.location = (-.36, 0, 3.)
# himmel og sol
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links; sky = N.new("ShaderNodeTexSky"); bg = next(q for q in N if q.type == "BACKGROUND")
for a, v in (("sun_elevation", math.radians(38)), ("sun_rotation", math.radians(215)), ("sun_size", math.radians(.9)), ("air_density", 1.), ("sun_intensity", .55)):
    if hasattr(sky, a): setattr(sky, a, v)
L.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .11
def gressmat(n, a, b):
    m = mat(n, a, .55, .3); N = m.node_tree.nodes; L = m.node_tree.links; p = next(q for q in N if q.type == "BSDF_PRINCIPLED"); oi = N.new("ShaderNodeObjectInfo"); g = N.new("ShaderNodeNewGeometry"); r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].color = (*b, 1); L.new(g.outputs["Random Per Island"], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"])
    if "Transmission Weight" in p.inputs: p.inputs["Subsurface Weight"].default_value = 0
    return m
bakke = bpy.data.meshes.new("b"); st = 900.; bakke.from_pydata([(-st, -st, 0), (st, -st, 0), (st, st, 0), (-st, st, 0)], [], [(0, 1, 2, 3)]); bo = bpy.data.objects.new("bakke", bakke); sc.collection.objects.link(bo)
jm = mat("jord", (.03, .05, .012), .95, .1); N = jm.node_tree.nodes; L = jm.node_tree.links; p = next(q for q in N if q.type == "BSDF_PRINCIPLED"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3; no.inputs["Detail"].default_value = 12; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (.035, .07, .012, 1); r.color_ramp.elements[1].color = (.09, .14, .03, 1); tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], no.inputs["Vector"]); L.new(no.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"]); bakke.materials.append(jm)
if sr and modus == "gress":   # asfalt under Blackbird
    am = mat("asfalt", (.075, .075, .078), .85, .25, .9, 260.); a_ = bpy.data.meshes.new("asf"); a_.from_pydata([(-60, -3.5, .0012), (60, -3.5, .0012), (60, 3.5, .0012), (-60, 3.5, .0012)], [], [(0, 1, 2, 3)]); a_.materials.append(am); sc.collection.objects.link(bpy.data.objects.new("asf", a_))
if modus == "gress" or under:
    gm = gressmat("gress", (.045, .11, .012), (.17, .24, .05)); fl = []
    for k in range(5):   # gressfliser 12 x 12 cm, strå 10-22 mm
        V, F = [], []
        for _ in range(3400):
            x, y = random.uniform(-.066, .066), random.uniform(-.066, .066); h = random.uniform(.010, .021); a = random.uniform(0, 6.283); l = random.uniform(.1, .75) * h; b = random.uniform(.0006, .0012); dx, dy = math.cos(a), math.sin(a); i = len(V)
            for t in (0., .5, .85): q = b * (1 - .55 * t); X, Y, Z = x + dx * l * t * t, y + dy * l * t * t, h * t * (1 - .15 * t); V += [(X - dy * q, Y + dx * q, Z), (X + dy * q, Y - dx * q, Z)]
            V.append((x + dx * l, y + dy * l, h * .86)); F += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 5, i + 4), (i + 4, i + 5, i + 6)]
        me = bpy.data.meshes.new("g%d" % k); me.from_pydata(V, [], F); me.materials.append(gm); fl.append(me)
    for i in (range(-22, 23) if modus == 'gress' and not sr else ()):
        for j in range(-34, 13):
            o = bpy.data.objects.new("g", random.choice(fl)); o.location = (i * .115 - .1, -j * .115 * 1. - .0, 0); o.rotation_euler = (0, 0, random.choice((0, 1, 2, 3)) * math.pi / 2 + random.uniform(-.1, .1)); s = random.uniform(.85, 1.1); o.scale = (1.05, 1.05, s); sc.collection.objects.link(o)
    # hekk/trær uskarpt i bakgrunnen
    tm = gressmat("lov", (.018, .05, .008), (.06, .1, .02))
    for k in range(90):
        x = random.uniform(-26, 26); R = random.uniform(1., 2.6); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=R, location=(x, 24 + random.uniform(-2, 5), R * random.uniform(.3, 1.5))); o = bpy.context.object; o.data.materials.append(tm); o.location = (o.location.y * 1.4, o.location.x * .8, o.location.z) if front else o.location; tx = bpy.data.textures.new("t%d" % k, "CLOUDS"); tx.noise_scale = .5; md = o.modifiers.new("d", "DISPLACE"); md.texture = tx; md.strength = .9
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
VIS = {"gress": ((-.98, -.92, .40), (-.01, .0, .035), 62)}
OVER = ((-.95, -.80, 3.62), (-.02, 0, 3.01), 66); UNDER = ((-.98, -.98, 2.72), (-.02, 0, 3.0), 66)
pos, mot, f = VIS["gress"] if modus == "gress" else (UNDER if under else OVER); 
if naer: pos, mot, f = {"side": ((-.42, -.36, .175), (-.09, -.028, .058), 70), "rygg": ((-.42, -.30, .20), (-.08, 0, .062), 70)}.get(var, ((-.46, -.38, .06), (-.10, -.028, .022), 70))
if yf and modus == "gress": pos, mot, f = ((1.12, -.62, .40), (.02, .0, .045), 62) if bak else ((-.30, -.05, 1.55), (.0, 0, .04), 62) if ovenfra else ((-.95, -.80, .34), (.0, .0, .045), 60)
if sr: pos, mot, f = {"gress": ((1.22, -.72, .50), (.03, .0, .03), 58) if bak else ((-.30, -.02, 1.85), (.0, 0, .03), 58) if ovenfra else ((-1.28, -.80, .40), (-.06, .0, .035), 66), "luft": ((-1.22, -1.08, 3.40), (-.02, 0, 3.), 66)}[modus]
elif front: pos, mot, f = (-1.42, -.012, 3.035), (0, -.002, 3.012), 118
co.location = pos; co.rotation_euler = (Vector(mot) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); cam.lens = f; cam.dof.use_dof = True; cam.dof.focus_distance = (Vector((-.10, -.03, mot[2])) - Vector(pos)).length; cam.dof.aperture_fstop = (14. if naer else 9.) if modus == "gress" else 11.; cam.clip_end = 500
sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = SP; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 7; sc.render.resolution_x = W; sc.render.resolution_y = round(W * .62); sc.render.resolution_percentage = 100; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(os.environ.get("EKSP", "0")); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.abspath(ut); bpy.ops.render.render(write_still=True)
