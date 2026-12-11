"""
Риг существа (Meshy-модель: тощий монстр с ушами-крыльями и когтями) для Roblox — полноценная анимация.

Скелет — стандарт Roblox R15 (Root -> HumanoidRootPart -> LowerTorso -> UpperTorso -> Head, руки, ноги),
поэтому Roblox Studio импортирует модель как персонажа с Humanoid: работают Animation Editor,
стандартные анимации, ходьба. Дополнительно:
  * {Left|Right}Finger{N}_{1..3} — каждый коготь: 3 фаланги (найдены автоматически по сетке кисти);
  * {Left|Right}Ear1, Ear2 — по две кости в каждом ухе (взмах, подёргивание);
  * {Left|Right}Toe — носок стопы.
Модель разбита на 15 частей R15 (MeshPart), веса плавные на суставах, ≤ 4 влияний на вершину.
Масштаб: 1 BU = 1 стад, рост ~8 стадов, лицо смотрит в -Z (как в Roblox).

Запуск: python creature_rig.py -- model.glb out_dir [pose]
"""

import heapq
import math
import os
import sys
from collections import deque

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

HEIGHT_STUDS = 8.0
SMOOTH_ITERS = 6
MIN_FINGER = 8

# суставы в координатах исходной модели (лицо в -Y, левая сторона персонажа = +X), сняты по срезам сетки
J = {
    "root":       (0.02, 0.05, 0.06),
    "waist":      (0.015, 0.03, 0.13),
    "neck":       (0.0, -0.06, 0.255),
    "head_top":   (-0.02, -0.08, 0.36),
    "L_shoulder": (0.075, -0.01, 0.21),  "R_shoulder": (-0.05, 0.0, 0.215),
    "L_elbow":    (0.14, -0.03, 0.0),    "R_elbow":    (-0.095, 0.015, 0.0),
    "L_wrist":    (0.15, -0.10, -0.125), "R_wrist":    (-0.125, -0.04, -0.13),
    "L_hand_end": (0.155, -0.13, -0.29), "R_hand_end": (-0.11, -0.08, -0.29),
    "L_hip":      (0.05, 0.04, 0.04),    "R_hip":      (-0.01, 0.06, 0.04),
    "L_knee":     (0.095, -0.07, -0.12), "R_knee":     (-0.065, 0.025, -0.12),
    "L_ankle":    (0.08, -0.01, -0.36),  "R_ankle":    (-0.025, 0.18, -0.335),
    "L_toe":      (0.13, -0.2, -0.5),    "R_toe":      (-0.13, 0.0, -0.5),
    "L_ear0":     (0.03, -0.03, 0.36),   "R_ear0":     (-0.065, -0.03, 0.36),
    "L_ear1":     (0.08, -0.04, 0.43),   "R_ear1":     (-0.12, -0.04, 0.43),
    "L_ear2":     (0.14, -0.02, 0.5),    "R_ear2":     (-0.19, -0.02, 0.5),
}
BONES = {
    "HumanoidRootPart": ("root", "waist", "Root"),
    "LowerTorso":    ("root", "waist", "HumanoidRootPart"),
    "UpperTorso":    ("waist", "neck", "LowerTorso"),
    "Head":          ("neck", "head_top", "UpperTorso"),
}
for side, s in (("Left", "L"), ("Right", "R")):
    BONES.update({
        f"{side}UpperArm": (f"{s}_shoulder", f"{s}_elbow", "UpperTorso"),
        f"{side}LowerArm": (f"{s}_elbow", f"{s}_wrist", f"{side}UpperArm"),
        f"{side}Hand":     (f"{s}_wrist", f"{s}_hand_end", f"{side}LowerArm"),
        f"{side}UpperLeg": (f"{s}_hip", f"{s}_knee", "LowerTorso"),
        f"{side}LowerLeg": (f"{s}_knee", f"{s}_ankle", f"{side}UpperLeg"),
        f"{side}Foot":     (f"{s}_ankle", f"{s}_toe", f"{side}LowerLeg"),
        f"{side}Ear1":     (f"{s}_ear0", f"{s}_ear1", "Head"),
        f"{side}Ear2":     (f"{s}_ear1", f"{s}_ear2", f"{side}Ear1"),
    })
DEFORM = [b for b in BONES if b != "HumanoidRootPart"]
R15 = ["LowerTorso", "UpperTorso", "Head"] + [f"{s}{p}" for s in ("Left", "Right")
                                              for p in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot")]
PART_OF = {b: b for b in R15}
PART_OF.update({"LeftEar1": "Head", "LeftEar2": "Head", "RightEar1": "Head", "RightEar2": "Head"})


def log(*a):
    print("[creature]", *a, flush=True)


def activate(o):
    for x in bpy.context.selected_objects:
        x.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(a + t[:, None] * ab - P, axis=1), t


def label_vertices(co, edges):
    """Ядра у осей костей + распространение по рёбрам сетки (Дейкстра): когти не липнут к ногам."""
    nb = len(DEFORM)
    D = np.empty((len(co), nb))
    T = np.empty((len(co), nb))
    for i, b in enumerate(DEFORM):
        h, t, _ = BONES[b]
        D[:, i], T[:, i] = seg_dist(co, np.array(J[h]), np.array(J[t]))
    near = D.argmin(1)
    inner = T[np.arange(len(co)), near]
    seed = (D.min(1) < 0.03) & (inner > 0.1) & (inner < 0.9)
    adj = [[] for _ in range(len(co))]
    for a, b in edges:
        w = float(np.linalg.norm(co[a] - co[b]))
        adj[a].append((b, w))
        adj[b].append((a, w))
    dist = np.full(len(co), np.inf)
    lab = np.full(len(co), -1)
    heap = []
    for v in np.nonzero(seed)[0]:
        dist[v], lab[v] = 0.0, near[v]
        heap.append((0.0, int(v)))
    heapq.heapify(heap)
    while heap:
        d, v = heapq.heappop(heap)
        if d > dist[v]:
            continue
        for u, w in adj[v]:
            if d + w < dist[u]:
                dist[u], lab[u] = d + w, lab[v]
                heapq.heappush(heap, (d + w, u))
    orphan = lab < 0
    lab[orphan] = near[orphan]
    log(f"метки: ядер {int(seed.sum())}, без связи {int(orphan.sum())}")
    return lab


def smooth_weights(lab, edges, n):
    W = np.zeros((n, len(DEFORM)), np.float32)
    W[np.arange(n), lab] = 1.0
    e = np.asarray(edges)
    for _ in range(SMOOTH_ITERS):
        acc = np.zeros_like(W)
        cnt = np.zeros(n)
        np.add.at(acc, e[:, 0], W[e[:, 1]])
        np.add.at(acc, e[:, 1], W[e[:, 0]])
        np.add.at(cnt, e[:, 0], 1)
        np.add.at(cnt, e[:, 1], 1)
        W = 0.5 * W + 0.5 * acc / np.maximum(cnt, 1)[:, None]
    return W


def limit4(W):
    order = np.argsort(-W, 1)
    rows = np.arange(len(W))[:, None]
    K = np.zeros_like(W)
    K[rows, order[:, :4]] = W[rows, order[:, :4]]
    K[K < 0.02] = 0
    K /= np.maximum(K.sum(1, keepdims=True), 1e-9)
    return K


# ----------------------------------------------------------------------------- пальцы (когти)
def adjacency(me):
    adj = [[] for _ in me.vertices]
    for e in me.edges:
        i, j = e.vertices
        adj[i].append(j)
        adj[j].append(i)
    return adj


def components(sel, adj):
    seen = np.zeros(len(sel), bool)
    out = []
    for s in np.nonzero(sel)[0]:
        if seen[s]:
            continue
        q, comp = deque([s]), []
        seen[s] = True
        while q:
            v = q.popleft()
            comp.append(v)
            for u in adj[v]:
                if sel[u] and not seen[u]:
                    seen[u] = True
                    q.append(u)
        out.append(np.array(comp))
    return out


def geodesic(comp, co, adj, starts):
    inside = set(comp.tolist())
    dist = {int(s): 0.0 for s in starts}
    q = deque(int(s) for s in starts)
    while q:
        v = q.popleft()
        for u in adj[v]:
            if u in inside:
                d = dist[v] + float(np.linalg.norm(co[u] - co[v]))
                if d < dist.get(u, 1e9) - 1e-9:
                    dist[u] = d
                    q.append(u)
    return np.array([dist.get(int(v), 0.0) for v in comp])


def obj_weights(obj):
    names = [g.name for g in obj.vertex_groups]
    W = np.zeros((len(obj.data.vertices), len(names)), np.float32)
    for v in obj.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    return names, W


def write_weights(obj, names, W):
    K = limit4(W)
    n = len(obj.data.vertices)
    for gi, name in enumerate(names):
        g = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
        g.remove(list(range(n)))
        for vi in np.nonzero(K[:, gi])[0]:
            g.add([int(vi)], float(K[vi, gi]), 'REPLACE')


def rig_fingers(obj, side, a, c):
    """Когти: срез по оси кисти, на котором сетка распадается на больше всего «веток»."""
    me = obj.data
    co = np.array([v.co[:] for v in me.vertices])
    L = np.linalg.norm(c - a)
    ax = (c - a) / L
    t = (co - a) @ ax / L
    adj = adjacency(me)
    best = None
    for cut in np.arange(0.15, 0.8, 0.025):
        comps = [cp for cp in components(t > cut, adj) if len(cp) >= MIN_FINGER]
        if best is None or len(comps) > len(best[1]):
            best = (cut, comps)
    cut, comps = best
    ref = np.cross(ax, [0, 1.0, 0])
    ref /= np.linalg.norm(ref)
    ref2 = np.cross(ax, ref)
    comps.sort(key=lambda cp: math.atan2((co[cp].mean(0) - a) @ ref2, (co[cp].mean(0) - a) @ ref))
    names, W = obj_weights(obj)
    hi = names.index(f"{side}Hand")
    chains = []
    for fi, cp in enumerate(comps, 1):
        base = cp[t[cp] < t[cp].min() + 0.03]
        g = geodesic(cp, co, adj, base)
        s = g / max(g.max(), 1e-6)
        pts = []
        for lo, hi_ in ((0.0, 0.1), (0.3, 0.4), (0.62, 0.72), (0.9, 1.01)):
            m = (s >= lo) & (s < hi_)
            pts.append(co[cp][m].mean(0) if m.any() else co[cp][np.argmin(np.abs(s - (lo + hi_) / 2))])
        bn = [f"{side}Finger{fi}_{k}" for k in (1, 2, 3)]
        for b in bn:
            if b not in names:
                names.append(b)
                W = np.concatenate([W, np.zeros((len(W), 1), np.float32)], 1)
        tot = W[cp].sum(1)
        W[cp] = 0
        W[cp, hi] = (1 - smooth(s, 0.0, 0.12)) * tot
        W[cp, names.index(bn[0])] = smooth(s, 0.0, 0.12) * (1 - smooth(s, 0.28, 0.4)) * tot
        W[cp, names.index(bn[1])] = smooth(s, 0.28, 0.4) * (1 - smooth(s, 0.6, 0.72)) * tot
        W[cp, names.index(bn[2])] = smooth(s, 0.6, 0.72) * tot
        chains.append((bn, pts))
    write_weights(obj, names, W)
    log(f"{side}: срез {cut:.2f}, когтей {len(comps)} ({', '.join(str(len(c)) for c in comps)} верш.)")
    return chains


def rig_toe(obj, side, a, c):
    co = np.array([v.co[:] for v in obj.data.vertices])
    L = np.linalg.norm(c - a)
    t = (co - a) @ ((c - a) / L) / L
    w = smooth(t, 0.55, 0.72).astype(np.float32)
    names, W = obj_weights(obj)
    if f"{side}Toe" not in names:
        names.append(f"{side}Toe")
        W = np.concatenate([W, np.zeros((len(W), 1), np.float32)], 1)
    tot = W.sum(1)
    W *= (1 - w)[:, None]
    W[:, names.index(f"{side}Toe")] += w * tot
    write_weights(obj, names, W)
    return a + (c - a) * 0.63, c


# ----------------------------------------------------------------------------- main
def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    src, out = a[0], os.path.abspath(a[1])
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    body = next(o for o in bpy.data.objects if o.type == 'MESH')
    for o in list(bpy.data.objects):
        if o != body:
            bpy.data.objects.remove(o, do_unlink=True)
    body.parent = None
    activate(body)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)    # glTF режет по швам — свариваем
    bm.to_mesh(body.data)
    bm.free()
    me = body.data
    co = np.array([v.co[:] for v in me.vertices])
    edges = [tuple(e.vertices) for e in me.edges]
    lab = label_vertices(co, edges)
    W = limit4(smooth_weights(lab, edges, len(co)))
    for b in DEFORM:
        body.vertex_groups.new(name=b)
    for i, b in enumerate(DEFORM):
        g = body.vertex_groups[b]
        for v in np.nonzero(W[:, i])[0]:
            g.add([int(v)], float(W[v, i]), 'REPLACE')

    # разбиение на 15 частей R15 (уши — в Head)
    dom = np.array([R15.index(PART_OF[DEFORM[i]]) for i in W.argmax(1)])
    face_part = np.array([np.bincount(dom[list(p.vertices)], minlength=len(R15)).argmax() for p in me.polygons])
    mat = bpy.data.materials.new("Creature")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.06, 0.055, 0.06, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    me.materials.clear()
    me.materials.append(mat)
    parts = {}
    for i, name in enumerate(R15):
        sel = face_part == i
        if not sel.any():
            continue
        o = body.copy()
        o.data = body.data.copy()
        o.name = o.data.name = name
        bpy.context.scene.collection.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not sel[f.index]], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
        parts[name] = o
    bpy.data.objects.remove(body, do_unlink=True)
    log("части: " + ", ".join(f"{k} {len(v.data.polygons)}" for k, v in parts.items()))

    fingers = {s: rig_fingers(parts[f"{s}Hand"], s, np.array(J[f"{s[0]}_wrist"]), np.array(J[f"{s[0]}_hand_end"]))
               for s in ("Left", "Right")}
    toes = {s: rig_toe(parts[f"{s}Foot"], s, np.array(J[f"{s[0]}_ankle"]), np.array(J[f"{s[0]}_toe"])) for s in ("Left", "Right")}

    # HumanoidRootPart — маленький бокс внутри таза
    hrp_me = bpy.data.meshes.new("HumanoidRootPart")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0.025, 0.06, 0.07))) @
                          Matrix.Diagonal((0.014, 0.014, 0.022, 1)))
    bm.to_mesh(hrp_me)
    bm.free()
    hrp = bpy.data.objects.new("HumanoidRootPart", hrp_me)
    bpy.context.scene.collection.objects.link(hrp)
    hrp.vertex_groups.new(name="HumanoidRootPart").add(list(range(8)), 1.0, 'REPLACE')
    hm = bpy.data.materials.new("HumanoidRootPart")
    hm.diffuse_color = (1, 1, 1, 0)
    hrp_me.materials.append(hm)
    parts["HumanoidRootPart"] = hrp

    # скелет
    arm = bpy.data.armatures.new("Armature")
    rig = bpy.data.objects.new("Armature", arm)
    bpy.context.scene.collection.objects.link(rig)
    activate(rig)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    root = arm.edit_bones.new("Root")
    rx, ry, _ = J["root"]
    root.head, root.tail = Vector((rx, ry, -0.5)), Vector((rx, ry, -0.44))
    eb["Root"] = root
    for name, (h, t, _) in BONES.items():
        b = arm.edit_bones.new(name)
        b.head, b.tail = Vector(J[h]), Vector(J[t])
        eb[name] = b
    for name, (_, _, parent) in BONES.items():
        eb[name].parent = eb[parent]
    for side, chains in fingers.items():
        for bn, pts in chains:
            parent = eb[f"{side}Hand"]
            for k, n in enumerate(bn):
                b = arm.edit_bones.new(n)
                b.head, b.tail = Vector(pts[k].tolist()), Vector(pts[k + 1].tolist())
                b.parent = parent
                parent = b
    for side, (p0, p1) in toes.items():
        b = arm.edit_bones.new(f"{side}Toe")
        b.head, b.tail = Vector(p0.tolist()), Vector(p1.tolist())
        b.parent = eb[f"{side}Foot"]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in parts.values():
        o.parent = rig
        o.modifiers.new("Armature", 'ARMATURE').object = rig

    # масштаб в стады, ступни на земле, unit scale 0.01 — как требует Roblox
    k = HEIGHT_STUDS / 1.0
    rig.location = (0, 0, 0.5 * k)
    rig.scale = (k, k, k)
    activate(rig)
    for o in parts.values():
        o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.scene.unit_settings.scale_length = 0.01
    n_f = sum(len(c) for c in fingers.values())
    log(f"кости: R15 + {n_f} когтей x 3 фаланги, 4 кости ушей, 2 носка; всего {len(arm.bones)}")

    if "pose" in a:
        render_poses(rig, out)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "Creature_R15.blend"))
    activate(rig)
    for o in parts.values():
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, "Creature_R15.fbx"), use_selection=True,
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE',
                             axis_forward='-Z', axis_up='Y', add_leaf_bones=False,
                             primary_bone_axis='Y', secondary_bone_axis='X',
                             use_armature_deform_only=False, bake_anim=False, path_mode='STRIP')
    log("готово ->", out)


# ----------------------------------------------------------------------------- проверочные позы
def render_poses(rig, out):
    from mathutils import Quaternion
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 24
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 600, 800
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.55, 0.57, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 40
    lt = bpy.data.objects.new("l", bpy.data.lights.new("l", 'SUN'))
    lt.data.energy = 3.0
    lt.rotation_euler = (0.8, 0.2, -0.6)
    sc.collection.objects.link(lt)
    B, PB = rig.data.bones, rig.pose.bones
    for p in PB:
        p.rotation_mode = 'QUATERNION'
    R, F, U = Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1))

    def rot(name, axis_w, ang):
        bl = B[name].matrix_local.to_3x3().inverted() @ axis_w
        PB[name].rotation_quaternion = PB[name].rotation_quaternion @ Quaternion(bl.normalized(), ang)

    def reset():
        for p in PB:
            p.rotation_quaternion = Quaternion()

    def curl(side, amt):
        palm = Vector((0, 0, 0))
        ch = {}
        for b in B:
            if b.name.startswith(side + "Finger"):
                fi, kk = b.name[len(side) + 6:].split("_")
                ch.setdefault(fi, {})[int(kk)] = b
        for c in ch.values():
            palm += (c[1].head_local + c[3].head_local) / 2 - c[2].head_local
        palm.normalize()
        for c in ch.values():
            for kk in (1, 2, 3):
                d = (c[kk].tail_local - c[kk].head_local).normalized()
                rot(c[kk].name, d.cross(palm), amt)

    poses = [
        ("покой", lambda: None),
        ("рык: когти, уши назад", lambda: (curl("Left", 0.7), curl("Right", 0.7), rot("LeftEar1", F, -0.5), rot("RightEar1", F, 0.5),
                                         rot("LeftUpperArm", F, 0.6), rot("RightUpperArm", F, -0.6),
                                         rot("Head", R, 0.3))),
        ("замах лапой", lambda: (rot("RightUpperArm", R, -1.6), rot("RightLowerArm", R, -0.7), curl("Right", -0.3),
                                 rot("UpperTorso", U, 0.4), rot("LeftEar2", F, -0.6))),
        ("присед", lambda: (rot("LeftUpperLeg", R, 1.0), rot("LeftLowerLeg", R, -1.6), rot("RightUpperLeg", R, 0.8),
                            rot("RightLowerLeg", R, -1.2), rot("UpperTorso", R, 0.5), rot("Head", R, -0.4),
                            rot("LeftToe", R, -0.5), rot("RightToe", R, -0.5))),
    ]
    paths = []
    c = Vector((0, 0, 4.2))
    for i, (_, fn) in enumerate(poses):
        reset()
        fn()
        bpy.context.view_layer.update()
        cam.location = c + Vector((-6.5, -13.5, 2.0))
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        p = os.path.join(out, f"_p{i}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    reset()
    S = np.zeros((800, 2400, 4), np.float32)
    for i, p in enumerate(paths):
        S[:, i * 600:(i + 1) * 600] = np.array(bpy.data.images.load(p).pixels[:]).reshape(800, 600, 4)
        os.remove(p)
    img = bpy.data.images.new("poses", 2400, 800)
    img.pixels = S.ravel()
    img.filepath_raw = os.path.join(out, "poses.png")
    img.file_format = 'PNG'
    img.save()


if __name__ == "__main__":
    main()
