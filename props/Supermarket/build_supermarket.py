"""
Набор «Супермаркет» для Roblox (по референсу) — построен с нуля чистой геометрией.

Стеллажи с товарами (бакалея, напитки, бытовая химия, угловой), холодильник с дверями, открытая
витрина, фруктовая горка, стеллаж для хлеба, кассы (длинная и короткая), тележка, корзина, стойки
«Акция!» и «Скидка!», штендер «Лучшая цена!», антикражные ворота, стопка корзин, весы, морозильные
лари (2), мини-холодильник, урна, скамейка, растение, тотем, паллета с коробками, складской стеллаж,
гидравлическая тележка, ручная тележка, служебная дверь, табличка «ВЫХОД», вывеска «СУПЕРМАРКЕТ»,
плакат «Большие скидки», камера наблюдения.

Библиотека построения (примитивы, детали, экспорт, Lua) — из props/HotelSet/build_hotel_set.py,
Lua-скрипт — тот же универсальный шаблон: двери холодильников/служебная дверь открываются,
крышки ларей сдвигаются, камера поворачивается, ворота мигают при игроке, витрины светятся.

Запуск: python build_supermarket.py -- out_dir [render]
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "HotelSet"))
import build_hotel_set as hs                                   # noqa: E402
from build_hotel_set import (PI, Item, bm_box, bm_cyl, bm_lathe, bm_prism, bm_ring_prism, bm_tube, bm_sphere,  # noqa: E402
                             bm_torus, bm_ico, mat4, arc, text_mesh, rect_ring, raised_panel, catmull, plan_prism)

import bpy                                                     # noqa: E402
import numpy as np                                             # noqa: E402
from mathutils import Matrix, Vector                           # noqa: E402

# ----------------------------------------------------------------------------- палитра супермаркета
hs.PALETTE.update({
    "ShelfMetal": ((206, 208, 212), "Metal", 0, 0, 0.35),
    "DarkMetal":  ((58, 60, 64), "Metal", 0, 0, 0.4),
    "Laminate":   ((150, 154, 160), "SmoothPlastic", 0, 0, 0.5),
    "Rubber":     ((34, 34, 37), "Rubber", 0, 0, 0.9),
    "WoodLight":  ((176, 126, 78), "WoodPlanks", 0, 0, 0.7),
    "Cardboard":  ((188, 143, 94), "Cardboard", 0, 0, 0.9),
    "Tape":       ((150, 110, 70), "SmoothPlastic", 0, 0, 0.6),
    "RedPlastic": ((205, 30, 32), "Plastic", 0, 0, 0.5),
    "YellowPaint": ((245, 190, 30), "Plastic", 0, 0, 0.5),
    "White":      ((240, 240, 238), "SmoothPlastic", 0, 0, 0.5),
    "SignGreen":  ((30, 150, 70), "Neon", 0, 0, 0.5),
    "Screen":     ((40, 90, 170), "Neon", 0, 0, 0.3),
    "Glow":       ((225, 240, 255), "Neon", 0.2, 0, 0.3),
    "FreezerBlue": ((90, 130, 200), "SmoothPlastic", 0, 0, 0.4),
    "Bread":      ((196, 136, 72), "SmoothPlastic", 0, 0, 0.8),
    "PotWhite":   ((236, 234, 228), "Plastic", 0, 0, 0.5),
    "ProdRed":    ((214, 44, 40), "SmoothPlastic", 0, 0, 0.5),
    "ProdBlue":   ((40, 96, 205), "SmoothPlastic", 0, 0, 0.5),
    "ProdGreen":  ((52, 162, 66), "SmoothPlastic", 0, 0, 0.5),
    "ProdYellow": ((244, 204, 42), "SmoothPlastic", 0, 0, 0.5),
    "ProdOrange": ((242, 124, 30), "SmoothPlastic", 0, 0, 0.5),
    "ProdPurple": ((132, 62, 172), "SmoothPlastic", 0, 0, 0.5),
    "ProdWhite":  ((238, 238, 240), "SmoothPlastic", 0, 0, 0.5),
    "ProdBrown":  ((120, 70, 40), "SmoothPlastic", 0, 0, 0.6),
    "FruitRed":   ((200, 28, 30), "SmoothPlastic", 0, 0, 0.4),
    "FruitGreen": ((120, 190, 50), "SmoothPlastic", 0, 0, 0.4),
    "FruitOrange": ((248, 140, 20), "SmoothPlastic", 0, 0, 0.5),
    "FruitYellow": ((250, 220, 60), "SmoothPlastic", 0, 0, 0.5),
})
PROD = ["ProdRed", "ProdBlue", "ProdGreen", "ProdYellow", "ProdOrange", "ProdPurple", "ProdWhite"]


def log(*a):
    print("[market]", *a, flush=True)


class MItem(Item):
    """Как Item, но деталь с тем же именем и другим материалом получает суффикс материала
    (Body + DarkMetal -> Body_DarkMetal); такая деталь движется вместе с основной (префикс имени)."""
    def P(self, part, mat):
        key = f"{self.name}_{part}"
        if key in self.parts and self.parts[key].mat != mat:
            part = f"{part}_{mat}"
        return super().P(part, mat)


def Tr(x, y, z):
    return Matrix.Translation((x, y, z))


def Rz(d):
    return Matrix.Rotation(math.radians(d), 4, 'Z')


def merge(dst, src, M):
    """Перенести детали временного предмета src в dst с преобразованием M (для поворотов блоков)."""
    for name, p in src.parts.items():
        q = dst.P(name[len(src.name) + 1:], p.mat)
        off = len(q.v)
        q.v += [tuple(M @ Vector(v)) for v in p.v]
        q.f += [[i + off for i in f] for f in p.f]
        q.uv += p.uv
    dst.behaviors += [(n.replace(src.name, dst.name, 1), k) for n, k in src.behaviors]


def label(it, part, mat, text, size, x, z, y, res=3):
    """Плоская надпись лицом в -Y (центр в x, z)."""
    it.add(part, mat, text_mesh(text, size, 0.0, res=res), (x, y, z), (PI / 2, 0, 0))


# ----------------------------------------------------------------------------- товары
def boxes_row(it, x0, x1, y0, z, rnd, h=(0.18, 0.27), w=(0.06, 0.1), d=0.2, colors=PROD):
    x = x0 + 0.01
    while True:
        ww, hh = rnd.uniform(*w), rnd.uniform(*h)
        if x + ww > x1 - 0.01:
            break
        col = rnd.choice(colors)
        it.bx(f"P_{col}", col, (x, x + ww - 0.005), (y0, y0 + d), (z, z + hh), 0.004)
        x += ww


def bottle(it, x, y, z, h, r, col, square=False):
    if square:
        it.bx(f"P_{col}", col, (x - r, x + r), (y - r * 0.7, y + r * 0.7), (z, z + h * 0.75), 0.01)
        it.cyl(f"P_{col}", col, r * 0.35, h * 0.2, (x + r * 0.4, y, z + h * 0.85), segs=8)
        it.bx(f"P_{col}", col, (x - r * 0.9, x - r * 0.5), (y - 0.008, y + 0.008), (z + h * 0.35, z + h * 0.72), 0.004)
        return
    prof = [(0, 0), (r, 0), (r, h * 0.6), (r * 0.5, h * 0.78), (r * 0.33, h * 0.9), (r * 0.36, h * 0.97), (0, h)]
    it.lathe(f"P_{col}", col, prof, (x, y, z), segs=8, phase=PI / 8)


def bottles_row(it, x0, x1, y, z, rnd, h=0.27, r=0.035, colors=PROD, square=False, rows=2):
    step = 2 * r + 0.012
    for k in range(rows):
        x = x0 + r + 0.01
        col = rnd.choice(colors)
        n = 0
        while x + r < x1 - 0.01:
            if n % 3 == 0:
                col = rnd.choice(colors)
            bottle(it, x, y + k * (2 * r + 0.02), z, h, r, col, square)
            x += step if not square else 2 * r + 0.015
            n += 1


def tp_pack(it, x, y, z):
    for i in range(2):
        for j in range(2):
            it.cyl("P_ProdWhite", "ProdWhite", 0.05, 0.11, (x + i * 0.1, y + j * 0.1, z + 0.055), segs=10)


def chips_bag(it, x, y, z, col, tilt=-12):
    it.box_at(f"P_{col}", col, (0.13, 0.035, 0.19), (x, y, z + 0.095), (math.radians(tilt), 0, 0), bev=0.012)


# ----------------------------------------------------------------------------- стеллажи
LEVELS = [0.12, 0.45, 0.78, 1.11, 1.44]


def gondola(it, kind, rnd, W=1.2, D=0.5, H=1.75):
    """Пристенный стеллаж (лицом в -Y): цоколь, перфорированный задник, стойки, 5 полок с ценниками, товар."""
    w, y0, y1 = W / 2, -D / 2, D / 2
    S = "Body"
    it.bx(S, "ShelfMetal", (-w, w), (y0, y1), (0, 0.11), 0.004)
    it.bx(S, "ShelfMetal", (-w, w), (y1 - 0.04, y1), (0.11, H), 0.002)
    for k in range(9):                                     # перфорация задника
        for zz in np.linspace(0.3, H - 0.2, 8):
            it.cyl("Holes", "DarkMetal", 0.008, 0.002, (-w + 0.12 + k * (W - 0.24) / 8, y1 - 0.041, zz), (PI / 2, 0, 0), segs=6)
    for s in (-1, 1):
        it.plan = None
        poly = [(y0 + 0.02, 0), (y1, 0), (y1, H), (y1 - 0.08, H), (y0 + 0.08, 0.5)]
        it.add(S, "ShelfMetal", bm_prism([(y, z) for y, z in poly], s * w - 0.012, s * w + 0.012), rot=(0, 0, PI / 2))
    for z in LEVELS[1:]:
        it.bx(S, "ShelfMetal", (-w + 0.012, w - 0.012), (y0 + 0.03, y1 - 0.04), (z - 0.02, z), 0.003)
    for z in LEVELS:
        it.bx("Labels", "White", (-w + 0.02, w - 0.02), (y0 + 0.02, y0 + 0.03), (z - 0.035, z - 0.005), 0)
        for k in range(4):                                 # жёлтые ценники
            x = -w + 0.15 + k * (W - 0.3) / 3
            it.bx("PriceTags", "YellowPaint", (x - 0.04, x + 0.04), (y0 + 0.017, y0 + 0.02), (z - 0.033, z - 0.008), 0)
    it.bx(S, "ShelfMetal", (-w, w), (y0 + 0.06, y1), (H - 0.05, H), 0.004)
    for li, z in enumerate(LEVELS):
        top = (LEVELS[li + 1] - 0.03) if li + 1 < len(LEVELS) else H - 0.08
        hmax = top - z
        if kind == "grocery":
            boxes_row(it, -w + 0.02, w - 0.02, y0 + 0.05, z, rnd, h=(min(0.18, hmax - 0.05), min(0.27, hmax - 0.02)), d=0.24)
        elif kind == "drinks":
            bottles_row(it, -w + 0.02, w - 0.02, y0 + 0.09, z, rnd, h=min(0.28, hmax - 0.02), r=0.034)
        elif kind == "household":
            if li == 0:
                for x in np.arange(-w + 0.05, w - 0.2, 0.22):
                    tp_pack(it, x, y0 + 0.1, z)
                    tp_pack(it, x, y0 + 0.1, z + 0.11)
            else:
                bottles_row(it, -w + 0.02, w - 0.02, y0 + 0.11, z, rnd, h=min(0.27, hmax - 0.02), r=0.05,
                            colors=["ProdBlue", "ProdGreen", "ProdWhite", "ProdRed", "ProdOrange", "ProdPurple"],
                            square=(li % 2 == 0), rows=2)
        elif kind == "snacks":
            x = -w + 0.08
            while x < w - 0.08:
                col = rnd.choice(["ProdRed", "ProdYellow", "ProdGreen", "ProdBlue", "ProdOrange", "ProdPurple"])
                for k in range(2):
                    chips_bag(it, x, y0 + 0.08 + k * 0.06, z, col)
                x += 0.145


def shelf(kind, seed):
    def build(it):
        gondola(it, kind, random.Random(seed))
    return build


def shelf_corner(it):
    rnd = random.Random(5)
    a = MItem("tmp")
    gondola(a, "snacks", rnd, W=1.1)
    merge(it, a, Tr(0.3, 0, 0))
    b = MItem("tmp")
    gondola(b, "snacks", rnd, W=0.9)
    merge(it, b, Tr(-0.62, 0.02, 0) @ Rz(32))                                    # второе крыло под углом
    it.bx("Body", "ShelfMetal", (-0.27, -0.22), (-0.25, 0.25), (0, 1.75), 0.003)      # угловая стойка


# ----------------------------------------------------------------------------- холодильное
def fridge_doors(it, n=3, name_pre="Door", W=1.9, D=0.75, H=2.1, rnd=None):
    rnd = rnd or random.Random(11)
    w, y0, y1 = W / 2, -D / 2, D / 2
    B = "Body"
    it.bx(B, "DarkMetal", (-w, w), (y0 + 0.04, y1), (0, 0.12), 0.006)
    it.bx(B, "DarkMetal", (-w, -w + 0.04), (y0 + 0.04, y1), (0.12, H - 0.18))
    it.bx(B, "DarkMetal", (w - 0.04, w), (y0 + 0.04, y1), (0.12, H - 0.18))
    it.bx(B, "DarkMetal", (-w, w), (y1 - 0.04, y1), (0.12, H - 0.18))
    it.bx(B, "DarkMetal", (-w, w), (y0, y1), (H - 0.18, H), 0.008)                   # верхний короб
    it.bx("Header_Glow", "Glow", (-w + 0.05, w - 0.05), (y0 - 0.003, y0), (H - 0.14, H - 0.05), 0)
    it.bx("Back_Glow", "Glow", (-w + 0.04, w - 0.04), (y1 - 0.045, y1 - 0.04), (0.14, H - 0.2), 0)
    dw = (W - 0.08) / n
    for i in range(n):
        xa = -w + 0.04 + i * dw
        if i > 0:
            it.bx(B, "DarkMetal", (xa - 0.02, xa + 0.02), (y0 + 0.04, y1 - 0.04), (0.12, H - 0.18))
        for z in (0.45, 0.8, 1.15, 1.5):
            it.bx("Shelves", "ShelfMetal", (xa + 0.02, xa + dw - 0.02), (y0 + 0.1, y1 - 0.06), (z - 0.015, z), 0.002)
        for z in (0.12, 0.45, 0.8, 1.15, 1.5):
            bottles_row(it, xa + 0.03, xa + dw - 0.03, y0 + 0.16, z + (0.002 if z > 0.2 else 0.0), rnd, h=0.27, r=0.032, rows=2)
        D_ = f"{name_pre}{i + 1}"
        it.add(D_, "DarkMetal", rect_ring(xa + 0.005, xa + dw - 0.005, 0.125, H - 0.185, 0.045, y0, y0 + 0.04))
        it.bx(f"{D_}_Glass", "Glass", (xa + 0.05, xa + dw - 0.05), (y0 + 0.018, y0 + 0.024), (0.17, H - 0.23), 0)
        hx = xa + dw - 0.08 if i < n - 1 or n == 1 else xa + dw - 0.08
        it.bx(f"{D_}_Handle", "ShelfMetal", (hx - 0.012, hx + 0.012), (y0 - 0.045, y0 - 0.025), (0.7, 1.45), 0.004)
        for zz in (0.72, 1.43):
            it.bx(f"{D_}_Handle", "ShelfMetal", (hx - 0.01, hx + 0.01), (y0 - 0.03, y0), (zz - 0.01, zz + 0.01), 0)
        it.behaviors.append((f"{it.name}_{D_}", "hinge"))


def deli_case(it):
    rnd = random.Random(3)
    W = 1.9
    w = W / 2
    B = "Body"
    it.bx(B, "DarkMetal", (-w, w), (-0.42, 0.42), (0, 0.55), 0.01)
    it.bx(B, "ShelfMetal", (-w, w), (-0.44, -0.4), (0.12, 0.55), 0.006)
    it.bx(B, "DarkMetal", (-w, w), (0.3, 0.42), (0.55, 1.95), 0.006)
    it.bx(B, "DarkMetal", (-w, w), (-0.15, 0.42), (1.85, 1.98), 0.01)                 # козырёк
    it.bx("Top_Glow", "Glow", (-w + 0.05, w - 0.05), (-0.13, 0.28), (1.845, 1.85), 0)
    it.bx("Back_Glow", "Glow", (-w + 0.05, w - 0.05), (0.295, 0.3), (0.6, 1.8), 0)
    for s in (-1, 1):                                                                   # стеклянные боковины
        poly = [(-0.42, 0.55), (0.3, 0.55), (0.3, 1.85), (-0.15, 1.85), (-0.42, 0.9)]
        it.add("Glass", "Glass", bm_prism(poly, s * w - 0.008, s * w + 0.008), rot=(0, 0, PI / 2)) if False else \
            it.prism("SideGlass", "Glass", [(x, z) for x, z in [(s * w - 0.01, 0.55), (s * w + 0.01, 0.55)]] + [], -0.42, 0.3) if False else None
        it.add("SideGlass", "Glass", bm_prism([(y, z) for y, z in poly], -0.008, 0.008), (s * w, 0, 0), (0, 0, PI / 2))
    it.bx("FrontGlass", "Glass", (-w, w), (-0.43, -0.42), (0.55, 0.72), 0)
    shelves = [(0.62, -0.38, 0.3), (0.95, -0.25, 0.3), (1.25, -0.15, 0.3), (1.55, -0.08, 0.3)]
    for z, ya, yb in shelves:
        it.bx("Shelves", "ShelfMetal", (-w + 0.02, w - 0.02), (ya, yb), (z - 0.015, z), 0.003)
        x = -w + 0.05
        while x < w - 0.12:
            col = rnd.choice(["ProdRed", "ProdRed", "ProdYellow", "ProdWhite", "ProdOrange"])
            ww = rnd.uniform(0.09, 0.14)
            for k in range(int((yb - ya - 0.03) / 0.1)):
                it.bx(f"P_{col}", col, (x, x + ww - 0.01), (ya + 0.02 + k * 0.1, ya + 0.1 + k * 0.1), (z, z + 0.045), 0.006)
            x += ww


def freezer(kind):
    def build(it):
        W, D, H = 1.6, 0.8, 0.85
        w = W / 2
        body_mat = "FreezerBlue" if kind == "blue" else "White"
        B = "Body"
        it.bx(B, body_mat, (-w, w), (-D / 2, D / 2), (0.08, H), 0.04, 3)
        for sx in (-1, 1):
            for sy in (-1, 1):
                it.cyl("Feet", "DarkMetal", 0.03, 0.08, (sx * (w - 0.08), sy * (D / 2 - 0.08), 0.04), segs=8)
        it.bx(B, "ShelfMetal", (-w + 0.02, w - 0.02), (-D / 2 + 0.02, D / 2 - 0.02), (H - 0.02, H + 0.03), 0.01)
        it.bx("Inside_Glow", "Glow", (-w + 0.06, w - 0.06), (-D / 2 + 0.06, D / 2 - 0.06), (H - 0.06, H - 0.05), 0)
        rnd = random.Random(17)
        for k in range(26):                                    # товар внутри (виден сквозь крышки)
            col = rnd.choice(["ProdWhite", "ProdBlue", "ProdYellow"] if kind == "blue" else ["ProdWhite", "ProdRed", "ProdBrown", "ProdYellow"])
            x, y = rnd.uniform(-w + 0.12, w - 0.12), rnd.uniform(-D / 2 + 0.12, D / 2 - 0.12)
            it.box_at(f"P_{col}", col, (0.14, 0.09, 0.05), (x, y, H - 0.03), (0, 0, rnd.uniform(-0.4, 0.4)), bev=0.008)
        for i, s in enumerate((-1, 1)):                        # две сдвижные стеклянные крышки
            L = f"Lid{i + 1}"
            xa, xb = sorted((0.0, s * (w - 0.02)))
            zz = H + 0.03 + (0.012 if i else 0.0)
            it.add(L, "ShelfMetal", rect_ring(xa, xb, -D / 2 + 0.03, D / 2 - 0.03, 0.03, zz, zz + 0.012), rot=(-PI / 2, 0, 0)) if False else None
            it.bx(L, "ShelfMetal", (xa, xb), (-D / 2 + 0.02, -D / 2 + 0.05), (zz, zz + 0.014), 0.003)
            it.bx(L, "ShelfMetal", (xa, xb), (D / 2 - 0.05, D / 2 - 0.02), (zz, zz + 0.014), 0.003)
            it.bx(L, "ShelfMetal", (xa, xa + 0.03), (-D / 2 + 0.05, D / 2 - 0.05), (zz, zz + 0.014), 0.003)
            it.bx(L, "ShelfMetal", (xb - 0.03, xb), (-D / 2 + 0.05, D / 2 - 0.05), (zz, zz + 0.014), 0.003)
            it.bx(f"{L}_Glass", "Glass", (xa + 0.03, xb - 0.03), (-D / 2 + 0.05, D / 2 - 0.05), (zz + 0.004, zz + 0.01), 0)
            it.behaviors.append((f"{it.name}_{L}", "slidelat"))
        y = -D / 2 - 0.002
        if kind == "blue":                                     # снежинка
            for k in range(3):
                a = k * PI / 3
                it.box_at("Decal", "White", (0.03, 0.004, 0.36), (0, y, 0.45), (0, a, 0), bev=0)
                for sgn in (-1, 1):
                    for rr in (0.11,):
                        cx, cz = sgn * rr * math.sin(a), 0.45 + sgn * rr * math.cos(a)
                        for b in (0.6, -0.6):
                            it.box_at("Decal", "White", (0.02, 0.004, 0.08), (cx, y, cz), (0, a + b, 0), bev=0)
        else:                                                  # красная волна и рожки мороженого
            wave = [(x, 0.32 + 0.1 * math.sin(x * 4)) for x in np.linspace(-w + 0.05, w - 0.05, 20)]
            poly = [(-w + 0.05, 0.12)] + wave + [(w - 0.05, 0.12)]
            it.prism("Decal", "RedPlastic", poly, y - 0.004, y)
            for cx in (-0.35, 0.35):
                it.prism("Cones", "Bread", [(cx - 0.06, 0.55), (cx + 0.06, 0.55), (cx, 0.32)], y - 0.008, y - 0.004)
                it.add("Cones", "Bread", bm_prism(arc(cx, 0.6, 0.065, 0.06, 0, 2 * PI, 16)[:-1], y - 0.008, y - 0.004)) if False else None
                it.prism("Scoops", "ProdWhite", arc(cx, 0.6, 0.065, 0.06, 0, 2 * PI, 16)[:-1], y - 0.009, y - 0.005)
    return build


def mini_fridge(it):
    a = MItem("tmp")
    fridge_doors(a, n=1, W=0.65, D=0.6, H=1.75, rnd=random.Random(23))
    merge(it, a, Matrix.Identity(4))


# ----------------------------------------------------------------------------- торговый зал
def fruit_stand(it):
    rnd = random.Random(31)
    tiers = [(1.0, 0.0, 0.42), (0.68, 0.42, 0.68), (0.38, 0.68, 0.9)]
    for r, z0, z1 in tiers:                                    # полукруглые ярусы (передняя половина круга)
        n = 24
        outer = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(PI, 2 * PI, n)]
        poly = outer + [(r * 0.15, 0.25), (-r * 0.15, 0.25)]
        plan_prism(it, "Body", "WoodLight", [(x, y) for x, y in poly], z0, z1)
        for a in np.linspace(PI, 2 * PI, 9)[1:-1]:             # перегородки-ящики
            it.box_at("Slats", "Bread", (0.02, r * 0.5, 0.05), (r * 0.75 * math.cos(a), r * 0.75 * math.sin(a), z1 + 0.01),
                      (0, 0, a + PI / 2), bev=0.004)
        for a in np.linspace(PI, 2 * PI, 13):                  # доски обшивки
            it.box_at("Slats", "Bread", (0.012, 0.012, z1 - z0 - 0.02), (r * 1.003 * math.cos(a), r * 1.003 * math.sin(a), (z0 + z1) / 2),
                      (0, 0, a), bev=0)
    sectors = ["FruitRed", "FruitGreen", "FruitOrange", "FruitYellow", "FruitRed", "FruitOrange", "FruitGreen", "FruitYellow"]
    for r, z0, z1 in tiers:
        for k in range(8):
            a0, a1 = PI + k * PI / 8, PI + (k + 1) * PI / 8
            col = sectors[(k + int(r * 10)) % len(sectors)]
            for j in range(int(r * 30)):
                a = rnd.uniform(a0 + 0.03, a1 - 0.03)
                rr = rnd.uniform(r * 0.22, r * 0.95)
                s = 0.045 if col != "FruitYellow" else 0.04
                sc = (1, 1, 0.9) if col != "FruitYellow" else (2.2, 0.8, 0.7)
                it.add(f"Fruit_{col}", col, bm_sphere(s, 7, 5), (rr * math.cos(a), rr * math.sin(a), z1 + s * 0.8 + rnd.uniform(0, 0.03)),
                       (0, 0, rnd.uniform(0, PI)), sc)
    it.bx("Body", "WoodLight", (-1.0, 1.0), (0.2, 0.26), (0, 0.9), 0.004)           # задняя стенка


def bread_rack(it):
    rnd = random.Random(41)
    B = "Body"
    W, D = 0.9, 0.5
    w = W / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            it.bx(B, "WoodLight", (sx * w - 0.03, sx * w + 0.03), (sy * D / 2 - 0.03, sy * D / 2 + 0.03), (0, 1.75 if sy > 0 else 1.45), 0.005)
    for k, z in enumerate((0.15, 0.48, 0.81, 1.14)):
        ang = math.radians(-14)
        it.box_at(B, "WoodLight", (W, D, 0.025), (0, 0, z + 0.06), (ang, 0, 0), bev=0.004)
        it.box_at(B, "WoodLight", (W, 0.025, 0.07), (0, -D / 2 + 0.01, z - 0.0), (0, 0, 0), bev=0.003)
        for i in range(5):
            for j in range(2):
                x = -w + 0.11 + i * 0.17
                y = -0.12 + j * 0.2
                zz = z + 0.08 + (y + 0.25) * math.tan(-ang) * 0.5
                it.add("Bread", "Bread", bm_sphere(0.075, 10, 6), (x + rnd.uniform(-0.01, 0.01), y, zz + 0.04), (0, 0, rnd.uniform(-0.2, 0.2)),
                       (1.0, 0.6, 0.5))
    it.bx("Sign", "Black", (-0.35, 0.35), (D / 2 - 0.02, D / 2), (1.62, 1.92), 0.01)
    label(it, "SignText", "White", "Хлеб", 0.15, -0.03, 1.73, D / 2 - 0.024)
    it.prism("SignText", "White", [(0.18, 1.7), (0.2, 1.7), (0.21, 1.86), (0.19, 1.86)], D / 2 - 0.026, D / 2 - 0.022)


def checkout(L, monitors=2):
    def build(it):
        w = L / 2
        D, H = 0.8, 0.88
        B = "Body"
        it.bx(B, "Laminate", (-w, w), (-D / 2, D / 2), (0.05, H), 0.01)
        it.bx(B, "DarkMetal", (-w + 0.02, w - 0.02), (-D / 2 + 0.02, D / 2 - 0.02), (0, 0.06), 0.004)
        it.bx("Panels", "ShelfMetal", (-w + 0.05, w - 0.05), (-D / 2 - 0.006, -D / 2), (0.15, 0.8), 0.003)
        it.bx("Belt", "Rubber", (-w + 0.08, w * 0.35), (-0.2, 0.2), (H, H + 0.012), 0.004)
        for x in (-w + 0.08, w * 0.35):
            it.cyl("Belt", "Rubber", 0.012, 0.4, (x, 0, H + 0.002), (PI / 2, 0, 0), segs=8)
        it.bx(B, "ShelfMetal", (-w + 0.06, w * 0.35), (-0.24, -0.2), (H, H + 0.04), 0.004)
        it.bx(B, "ShelfMetal", (-w + 0.06, w * 0.35), (0.2, 0.24), (H, H + 0.04), 0.004)
        it.bx(B, "ShelfMetal", (w * 0.38, w - 0.04), (-0.3, 0.3), (H, H + 0.015), 0.004)      # стол упаковки
        it.bx(B, "Laminate", (w * 0.38 - 0.02, w * 0.38 + 0.02), (-0.3, 0.3), (H, H + 0.12), 0.004)
        # кассир: монитор, терминал, дисплей покупателя
        for k in range(monitors):
            mx = -w + 0.25 + k * 0.35
            it.cyl("Pos", "DarkMetal", 0.02, 0.22, (mx, 0.25, H + 0.11), segs=8)
            it.box_at("Pos", "DarkMetal", (0.34, 0.03, 0.26), (mx, 0.24, H + 0.33), (math.radians(-10), 0, 0), bev=0.006)
            it.box_at("Screens", "Screen", (0.3, 0.004, 0.22), (mx, 0.222, H + 0.334), (math.radians(-10), 0, 0), bev=0)
        it.box_at("Pos", "DarkMetal", (0.08, 0.14, 0.04), (w * 0.2, -0.3, H + 0.05), (math.radians(20), 0, 0), bev=0.008)
        it.box_at("Screens", "Screen", (0.06, 0.06, 0.004), (w * 0.2, -0.29, H + 0.075), (math.radians(20), 0, 0), bev=0)
        it.cyl("Pos", "DarkMetal", 0.015, 0.5, (w * 0.42, 0.25, H + 0.25), segs=8)
        it.bx("Pos", "DarkMetal", (w * 0.42 - 0.1, w * 0.42 + 0.1), (0.23, 0.27), (H + 0.48, H + 0.58), 0.005)
        it.bx("Screens", "Screen", (w * 0.42 - 0.085, w * 0.42 + 0.085), (0.226, 0.23), (H + 0.495, H + 0.565), 0)
    return build


def shopping_cart(it):
    T = "Frame"
    M = "ShelfMetal"
    L, Wd = 0.85, 0.52
    zb, zt = 0.42, 0.92
    # корзина: рёбра и сетка трубками
    top = [(-L / 2, -Wd / 2), (L / 2, -Wd / 2 - 0.04), (L / 2, Wd / 2 + 0.04), (-L / 2, Wd / 2)]
    bot = [(-L / 2 + 0.1, -Wd / 2 + 0.04), (L / 2 - 0.05, -Wd / 2), (L / 2 - 0.05, Wd / 2), (-L / 2 + 0.1, Wd / 2 - 0.04)]
    for loop, z in ((top, zt), (bot, zb)):
        pts = [(x, y, z) for x, y in loop] + [(loop[0][0], loop[0][1], z)]
        for a, b in zip(pts, pts[1:]):
            it.tube(T, M, [a, b], 0.008, segs=4)
    for t in np.linspace(0, 1, 9):                               # продольные прутья по бокам и дну
        for side in (0, 2):
            a0, a1 = top[side], top[side + 1 if side == 0 else 3]
    for k in range(10):                                         # поперечные прутья (бока)
        f = k / 9
        for s in (-1, 1):
            x_t = -L / 2 + f * L
            x_b = -L / 2 + 0.1 + f * (L - 0.15)
            y_t = s * (Wd / 2 + 0.04 * f)
            y_b = s * (Wd / 2 - 0.04 * (1 - f))
            it.tube(T, M, [(x_t, y_t, zt), (x_b, y_b, zb)], 0.005, segs=4)
        x_b = -L / 2 + 0.1 + f * (L - 0.15)
        it.tube(T, M, [(x_b, -Wd / 2 + 0.04 * (1 - f), zb), (x_b, Wd / 2 - 0.04 * (1 - f), zb)], 0.005, segs=4)
    for zz in np.linspace(zb + 0.1, zt - 0.1, 4):               # горизонтальные прутья
        f = (zz - zb) / (zt - zb)
        for s in (-1, 1):
            it.tube(T, M, [(-L / 2 + 0.1 * (1 - f), s * (Wd / 2 - 0.04 * (1 - f)), zz), (L / 2 - 0.05 * (1 - f), s * (Wd / 2 + 0.04 * f), zz)], 0.005, segs=4)
    for k in range(6):                                          # задняя стенка (сторона ручки)
        y = -Wd / 2 + k * Wd / 5
        it.tube(T, M, [(-L / 2, y, zt), (-L / 2 + 0.1, y * 0.85, zb)], 0.005, segs=4)
    # шасси, ручка, колёса
    for s in (-1, 1):
        it.tube(T, M, [(-L / 2 - 0.05, s * 0.2, 1.0), (-L / 2, s * 0.22, zt), (-L / 2 + 0.05, s * 0.2, 0.15), (L / 2 - 0.05, s * 0.18, 0.12)], 0.012, segs=6)
    it.cyl("Handle", "RedPlastic", 0.02, 0.5, (-L / 2 - 0.05, 0, 1.0), (PI / 2, 0, 0), segs=10)
    it.bx(T, M, (-L / 2 + 0.05, L / 2 - 0.05), (-0.2, 0.2), (0.13, 0.15), 0.004)          # нижняя полка
    for x in (-L / 2 + 0.05, L / 2 - 0.08):
        for s in (-1, 1):
            it.cyl("Wheels", "Rubber", 0.05, 0.025, (x, s * 0.2, 0.05), (PI / 2, 0, 0), segs=12)
            it.bx(T, M, (x - 0.012, x + 0.012), (s * 0.2 - 0.02, s * 0.2 + 0.02), (0.05, 0.13), 0.002)
    it.bx("Handle", "RedPlastic", (-L / 2 + 0.02, -L / 2 + 0.06), (-0.12, 0.12), (zt - 0.02, zt + 0.06), 0.008) if False else None


def basket(it, ox=0, oy=0, oz=0, pre=""):
    L, Wd, H = 0.45, 0.32, 0.22
    B = f"{pre}Basket"
    for (xa, xb, ya, yb) in ((-L / 2, L / 2, -Wd / 2, -Wd / 2 + 0.012), (-L / 2, L / 2, Wd / 2 - 0.012, Wd / 2),
                             (-L / 2, -L / 2 + 0.012, -Wd / 2, Wd / 2), (L / 2 - 0.012, L / 2, -Wd / 2, Wd / 2)):
        it.bx(B, "RedPlastic", (ox + xa, ox + xb), (oy + ya, oy + yb), (oz, oz + H), 0.004)
    it.bx(B, "RedPlastic", (ox - L / 2 + 0.02, ox + L / 2 - 0.02), (oy - Wd / 2 + 0.02, oy + Wd / 2 - 0.02), (oz, oz + 0.012), 0.003)
    it.bx(B, "RedPlastic", (ox - L / 2 - 0.006, ox + L / 2 + 0.006), (oy - Wd / 2 - 0.006, oy + Wd / 2 + 0.006), (oz + H - 0.025, oz + H), 0.005)
    for k in range(6):                                          # прорези
        x = ox - L / 2 + 0.06 + k * (L - 0.12) / 5
        for s in (-1, 1):
            it.bx(f"{pre}Slots", "Black", (x - 0.02, x + 0.02), (oy + s * (Wd / 2 + 0.0005) - 0.0015, oy + s * (Wd / 2 + 0.0005) + 0.0015),
                  (oz + 0.05, oz + H - 0.05), 0)
    for s in (-1, 1):
        pts = [(ox + s * 0.02, oy - Wd / 2 + 0.02, oz + H), (ox + s * 0.02, oy - 0.05, oz + H + 0.17), (ox + s * 0.02, oy + 0.05, oz + H + 0.17),
               (ox + s * 0.02, oy + Wd / 2 - 0.02, oz + H)]
        it.tube(f"{pre}Handles", "Black", catmull(pts, 5), 0.009, segs=6)


def shopping_basket(it):
    basket(it)


def basket_stack(it):
    it.bx("Stand", "DarkMetal", (-0.3, 0.3), (-0.22, 0.22), (0.06, 0.09), 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            it.cyl("Wheels", "Rubber", 0.035, 0.02, (sx * 0.24, sy * 0.17, 0.035), (PI / 2, 0, 0), segs=10)
    for k in range(5):
        basket(it, 0, 0, 0.09 + k * 0.07, pre="" if k == 0 else "")
    for s in (-1, 1):
        it.tube("Stand", "DarkMetal", [(s * 0.26, 0.2, 0.09), (s * 0.26, 0.2, 0.75), (-s * 0.26, 0.2, 0.75)] if s > 0 else
                [(s * 0.26, 0.2, 0.09), (s * 0.26, 0.2, 0.75)], 0.012, segs=6)


def promo_stand(it):
    it.bx("Base", "ShelfMetal", (-0.25, 0.25), (-0.2, 0.2), (0, 0.03), 0.006)
    it.cyl("Base", "ShelfMetal", 0.02, 0.2, (0, 0, 0.12), segs=8)
    it.bx("Board", "RedPlastic", (-0.25, 0.25), (-0.015, 0.015), (0.2, 1.65), 0.01)
    y = -0.017
    label(it, "Text", "White", "АКЦИЯ!", 0.085, 0, 1.45, y)
    label(it, "Text", "White", "%", 0.4, 0, 0.95, y)
    star = []
    for k in range(16):
        a = k * PI / 8
        r = 0.12 if k % 2 == 0 else 0.07
        star.append((0.12 + r * math.cos(a), 0.55 + r * math.sin(a)))
    it.prism("Star", "YellowPaint", star, y - 0.004, y)


def chips_stand(it):
    rnd = random.Random(51)
    M = "ShelfMetal"
    it.bx("Body", M, (-0.3, 0.3), (-0.2, 0.2), (0, 0.05), 0.004)
    for s in (-1, 1):
        it.bx("Body", M, sorted((s * 0.28, s * 0.3)), (0.1, 0.2), (0, 1.55), 0.002)
    it.bx("Body", M, (-0.28, 0.28), (0.18, 0.2), (0.05, 1.55), 0.002)
    for k in range(5):
        z = 0.15 + k * 0.26
        it.box_at("Body", M, (0.56, 0.3, 0.012), (0, 0.04, z), (math.radians(-18), 0, 0), bev=0.002)
        it.bx("Body", M, (-0.28, 0.28), (-0.11, -0.1), (z - 0.04, z + 0.02), 0.002)
        for x in (-0.15, 0.0, 0.15):
            col = rnd.choice(["ProdYellow", "ProdRed", "ProdGreen", "ProdOrange"])
            it.box_at(f"P_{col}", col, (0.13, 0.035, 0.19), (x, 0.0, z + 0.1), (math.radians(-22), 0, 0), bev=0.012)
    it.bx("Header", "RedPlastic", (-0.3, 0.3), (0.16, 0.2), (1.55, 1.75), 0.008)
    label(it, "Text", "White", "Скидка!", 0.07, 0, 1.625, 0.157)


def a_board(it):
    """Штендер: две наклонные рамы; плакат, лучи и надпись собраны в плоскости передней рамы."""
    for sgn in (-1, 1):
        it.box_at("Frame", "ShelfMetal", (0.62, 0.025, 0.95), (0, sgn * 0.12, 0.5), (math.radians(sgn * 7), 0, 0), bev=0.008)
    f = MItem("tmp")                                       # плоскость передней рамы: y = 0 — её лицевая сторона
    f.bx("Poster", "YellowPaint", (-0.28, 0.28), (-0.004, 0.0), (-0.44, 0.44), 0)
    for k in range(10):                                    # лучи солнца из центра
        a0 = k * PI / 5
        tri = [(0, 0), (0.6 * math.cos(a0 - 0.12), 0.6 * math.sin(a0 - 0.12)), (0.6 * math.cos(a0 + 0.12), 0.6 * math.sin(a0 + 0.12))]
        tri = [(max(-0.27, min(0.27, x)), max(-0.43, min(0.43, z))) for x, z in tri]
        f.prism("Rays", "ProdOrange", tri, -0.006, -0.004)
    f.add("Text", "RedPlastic", text_mesh("Лучшая", 0.085, 0.0, res=3), (0, -0.008, 0.06), (PI / 2, 0, 0))
    f.add("Text", "RedPlastic", text_mesh("цена!", 0.085, 0.0, res=3), (0, -0.008, -0.06), (PI / 2, 0, 0))
    M = Tr(0, -0.1325, 0.5) @ Matrix.Rotation(math.radians(-7), 4, 'X')
    merge(it, f, M)


def security_gate(it):
    for x in (-0.45, 0.45):
        out = [(-0.22, 0.0), (0.22, 0.0)] + arc(0, 1.45, 0.22, 0.12, 0, PI, 10)
        inn = [(-0.17, 0.05), (0.17, 0.05)] + arc(0, 1.42, 0.17, 0.08, 0, PI, 10)
        it.add("Body", "White", bm_ring_prism(out, inn, -0.035, 0.035), (x, 0, 0), (0, 0, PI / 2))
        for z in (0.45, 0.85, 1.2):
            it.bx("Body", "White", (x - 0.03, x + 0.03), (-0.17, 0.17), (z - 0.02, z + 0.02), 0.006)
        it.bx("Base", "DarkMetal", (x - 0.06, x + 0.06), (-0.26, 0.26), (0, 0.04), 0.006)
        it.bx(f"Alarm{'L' if x < 0 else 'R'}", "Screen", (x - 0.037, x + 0.037), (-0.12, 0.12), (1.5, 1.53), 0.004)
        it.behaviors.append((f"{it.name}_Alarm{'L' if x < 0 else 'R'}", "alarm"))


def scale_stand(it):
    it.bx("Body", "WoodLight", (-0.35, 0.35), (-0.3, 0.3), (0, 0.8), 0.01)
    it.bx("Body", "Bread", (-0.37, 0.37), (-0.32, 0.32), (0.8, 0.84), 0.006)
    apple = arc(0, 0.42, 0.09, 0.09, 0, 2 * PI, 16)[:-1]
    it.prism("Icon", "ProdBrown", apple, -0.306, -0.3)
    it.prism("Icon", "ProdBrown", [(0.0, 0.5), (0.05, 0.56), (0.07, 0.55), (0.02, 0.49)], -0.306, -0.3)
    it.bx("Scale", "Laminate", (-0.2, 0.2), (-0.18, 0.18), (0.84, 0.9), 0.01)
    it.bx("Scale", "ShelfMetal", (-0.17, 0.17), (-0.16, 0.12), (0.9, 0.91), 0.004)
    it.cyl("Scale", "DarkMetal", 0.015, 0.3, (0, 0.15, 1.05), segs=8)
    it.bx("Scale", "DarkMetal", (-0.14, 0.14), (0.13, 0.17), (1.18, 1.27), 0.006)
    it.bx("Screens", "Screen", (-0.12, 0.12), (0.126, 0.13), (1.195, 1.255), 0)
    it.bx("Scale", "DarkMetal", (0.24, 0.27), (-0.1, 0.1), (0.84, 1.15), 0.004)            # держатель рулона
    it.cyl("Roll", "White", 0.05, 0.18, (0.255, 0, 1.08), (PI / 2, 0, 0), segs=12)


def trash_bin(it):
    it.lathe("Body", "DarkMetal", [(0.0, 0.0), (0.19, 0.0), (0.22, 0.75), (0.17, 0.75), (0.17, 0.7), (0, 0.7)], segs=4, phase=PI / 4)
    it.lathe("Body", "DarkMetal", [(0.17, 0.75), (0.24, 0.75), (0.24, 0.8), (0.17, 0.8)], segs=4, phase=PI / 4, closed=True)
    y = -0.15
    it.prism("Icon", "White", [(-0.06, 0.28), (0.06, 0.28), (0.07, 0.46), (-0.07, 0.46)], y - 0.054, y - 0.05)
    it.bx("Icon", "White", (-0.09, 0.09), (y - 0.054, y - 0.05), (0.47, 0.49), 0)


def bench(it):
    for k in range(4):
        it.bx("Slats", "WoodLight", (-0.75, 0.75), (-0.2 + k * 0.1, -0.12 + k * 0.1), (0.42, 0.45), 0.006)
    for k in range(2):
        it.box_at("Slats", "WoodLight", (1.5, 0.09, 0.025), (0, 0.24, 0.6 + k * 0.13), (math.radians(80), 0, 0), bev=0.006)
    for x in (-0.65, 0.65):
        it.tube("Frame", "DarkMetal", [(x, -0.22, 0), (x, -0.2, 0.42), (x, 0.2, 0.42), (x, 0.25, 0.8)], 0.02, segs=6)
        it.tube("Frame", "DarkMetal", [(x, 0.18, 0), (x, 0.2, 0.42)], 0.02, segs=6)


def plant_pot(it):
    it.lathe("Pot", "PotWhite", [(0, 0), (0.15, 0), (0.2, 0.35), (0.21, 0.36), (0.21, 0.38), (0.18, 0.38), (0.17, 0.33), (0, 0.33)], segs=20)
    it.cyl("Soil", "Soil", 0.17, 0.01, (0, 0, 0.335), segs=16)
    rnd = random.Random(61)
    for k in range(13):
        a = k * 2.4
        tilt = rnd.uniform(0.35, 1.0)
        L = rnd.uniform(0.45, 0.65)
        base = Vector((0, 0, 0.34))
        d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
        pts = [base, base + d * L * 0.5 + Vector((0, 0, 0.05)), base + d * L]
        it.tube("Stems", "Leaf", [tuple(p) for p in pts], 0.006, segs=4)
        mid = base + d * L * 0.85
        q = d.to_track_quat('Z', 'Y').to_euler()
        it.add("Leaves", "Leaf", bm_sphere(0.1, 10, 6), tuple(mid), tuple(q), (0.45, 0.08, 1.1))


def totem(it):
    it.bx("Base", "ShelfMetal", (-0.3, 0.3), (-0.22, 0.22), (0, 0.06), 0.008)
    it.bx("Body", "ShelfMetal", (-0.26, 0.26), (-0.06, 0.06), (0.06, 1.8), 0.01)
    it.bx("Panel", "RedPlastic", (-0.22, 0.22), (-0.065, -0.06), (0.2, 1.7), 0)
    y = -0.068
    cart = [(-0.12, 1.42, 0.0), (-0.07, 1.42, 0.0), (-0.03, 1.28, 0.0), (0.1, 1.28, 0.0), (0.13, 1.38, 0.0), (-0.05, 1.38, 0.0)]
    it.tube("Icon", "White", [(x, y, z) for x, z, _ in cart], 0.008, segs=4)
    for x in (-0.02, 0.08):
        it.cyl("Icon", "White", 0.018, 0.008, (x, y, 1.24), (PI / 2, 0, 0), segs=10)


def pallet(it, ox=0, oy=0, oz=0):
    for y in (-0.5, -0.25, 0, 0.25, 0.5):
        it.bx("Pallet", "WoodLight", (ox - 0.6, ox + 0.6), (oy + y - 0.05, oy + y + 0.05), (oz + 0.12, oz + 0.14), 0.003)
    for x in (-0.55, 0, 0.55):
        for y in (-0.45, 0, 0.45):
            it.bx("Pallet", "WoodLight", (ox + x - 0.05, ox + x + 0.05), (oy + y - 0.05, oy + y + 0.05), (oz + 0.02, oz + 0.12), 0.003)
        it.bx("Pallet", "WoodLight", (ox + x - 0.06, ox + x + 0.06), (oy - 0.55, oy + 0.55), (oz, oz + 0.02), 0.003)


def cbox(it, c, s, rot=0.0):
    x, y, z = c
    it.box_at("Boxes", "Cardboard", s, (x, y, z + s[2] / 2), (0, 0, rot), bev=0.006)
    it.box_at("Tape", "Tape", (0.06, s[1] + 0.004, 0.004), (x, y, z + s[2] + 0.001), (0, 0, rot), bev=0)
    it.box_at("Tape", "Tape", (0.06, 0.004, s[2] * 0.4), (x + math.sin(-rot) * 0, y - (s[1] / 2 + 0.002), z + s[2] * 0.8), (0, 0, rot), bev=0) if rot == 0 else None


def pallet_boxes(it):
    pallet(it)
    rnd = random.Random(71)
    for layer in range(3):
        n = 2 if layer < 2 else 1
        for i in range(n + 1):
            for j in range(2):
                if layer == 2 and (i + j) % 2:
                    continue
                s = (0.36, 0.48, 0.3)
                x = -0.38 + i * 0.38 + rnd.uniform(-0.02, 0.02)
                y = -0.26 + j * 0.52
                cbox(it, (x, y, 0.14 + layer * 0.3), s, rnd.uniform(-0.05, 0.05))


def metal_shelf(it):
    M = "ShelfMetal"
    W, D, H = 1.5, 0.55, 1.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - 0.02), sy * (D / 2 - 0.02)
            it.bx("Frame", M, (x - 0.02, x + 0.02), (y - 0.02, y + 0.02), (0, H), 0.002)
            for zz in np.arange(0.1, H, 0.06):
                it.bx("Holes", "DarkMetal", (x - 0.006, x + 0.006), (y - 0.021, y - 0.0205) if sy < 0 else (y + 0.0205, y + 0.021), (zz, zz + 0.02), 0)
    rnd = random.Random(81)
    for k, z in enumerate((0.12, 0.6, 1.08, 1.56)):
        it.bx("Frame", M, (-W / 2, W / 2), (-D / 2, D / 2), (z - 0.03, z), 0.003)
        x = -W / 2 + 0.05
        while x < W / 2 - 0.4:
            if rnd.random() < 0.3:
                col = rnd.choice(["White", "ProdBlue"])
                it.bx(f"Crate_{col}", col, (x, x + 0.4), (-0.2, 0.2), (z, z + 0.25), 0.02, 2)
                x += 0.45
            else:
                s = (rnd.uniform(0.3, 0.42), 0.42, rnd.uniform(0.2, 0.36))
                cbox(it, (x + s[0] / 2, 0, z), s)
                x += s[0] + 0.03


def pallet_jack(it):
    for s in (-1, 1):
        it.bx("Forks", "DarkMetal", (-0.6, 0.45), (s * 0.18 - 0.08, s * 0.18 + 0.08), (0.05, 0.1), 0.006)
        it.cyl("Wheels", "Rubber", 0.035, 0.05, (-0.55, s * 0.18, 0.035), (PI / 2, 0, 0), segs=10)
    it.bx("Body", "YellowPaint", (0.4, 0.6), (-0.26, 0.26), (0.05, 0.3), 0.02)
    it.cyl("Body", "DarkMetal", 0.04, 0.25, (0.55, 0, 0.42), segs=10)
    it.cyl("Wheels", "Rubber", 0.08, 0.06, (0.58, 0, 0.08), (PI / 2, 0, 0), segs=14)
    it.tube("Handle", "YellowPaint", [(0.55, 0, 0.5), (0.62, 0, 0.9), (0.68, 0, 1.25)], 0.022, segs=8)
    it.tube("Handle", "YellowPaint", [(0.68, -0.13, 1.25), (0.72, 0, 1.32), (0.68, 0.13, 1.25)], 0.02, segs=8)
    it.tube("Handle", "Black", [(0.68, -0.13, 1.25), (0.68, 0.13, 1.25)], 0.024, segs=8)


def hand_truck(it):
    for s in (-1, 1):
        it.tube("Frame", "DarkMetal", [(0.05, s * 0.18, 0.1), (0.05, s * 0.18, 1.15), (0.08, s * 0.14, 1.3)], 0.018, segs=8)
        it.cyl("Wheels", "Rubber", 0.1, 0.07, (0.12, s * 0.22, 0.1), (PI / 2, 0, 0), segs=16)
    it.tube("Frame", "DarkMetal", [(0.08, -0.14, 1.3), (0.08, 0.14, 1.3)], 0.02, segs=8)
    for z in (0.4, 0.75):
        it.tube("Frame", "DarkMetal", [(0.05, -0.18, z), (0.05, 0.18, z)], 0.012, segs=6)
    it.bx("Frame", "DarkMetal", (-0.25, 0.06), (-0.2, 0.2), (0.0, 0.02), 0.003)
    cbox(it, (-0.12, 0, 0.02), (0.3, 0.36, 0.28))
    cbox(it, (-0.12, 0, 0.3), (0.26, 0.32, 0.22))


def staff_door(it):
    w = 0.48
    for s in (-1, 1):
        it.bx("Body", "Laminate", sorted((s * w, s * (w + 0.07))), (-0.07, 0.07), (0, 2.12), 0.005)
    it.bx("Body", "Laminate", (-w - 0.07, w + 0.07), (-0.07, 0.07), (2.05, 2.12), 0.005)
    L = "Leaf"
    it.bx(L, "Laminate", (-w + 0.004, w - 0.004), (-0.025, 0.025), (0.01, 2.046), 0.005)
    it.add(L, "DarkMetal", rect_ring(-0.14, 0.14, 1.45, 1.8, 0.025, -0.03, -0.025))
    it.bx(f"{L}_Glass", "Glass", (-0.115, 0.115), (-0.004, 0.004), (1.475, 1.775), 0)
    H = f"{L}_Handle"
    it.bx(H, "ShelfMetal", (0.3, 0.36), (-0.032, -0.025), (0.95, 1.15), 0.004)
    it.bx(H, "ShelfMetal", (0.2, 0.34), (-0.07, -0.055), (1.06, 1.08), 0.005)
    it.cyl(H, "ShelfMetal", 0.01, 0.04, (0.33, -0.05, 1.07), (PI / 2, 0, 0), segs=8)
    it.behaviors.append((f"{it.name}_{L}", "hinge"))


def exit_sign(it):
    it.bx("Body", "SignGreen", (-0.24, 0.24), (-0.03, 0.03), (0, 0.14), 0.012)
    it.bx("Body", "White", (-0.25, 0.25), (-0.028, 0.028), (-0.005, 0.145), 0.012) if False else None
    label(it, "Text", "White", "ВЫХОД", 0.07, 0, 0.045, -0.032)


def hanging_sign(it):
    it.bx("Board", "Black", (-0.8, 0.8), (-0.03, 0.03), (0, 0.32), 0.012)
    label(it, "Text", "White", "СУПЕРМАРКЕТ", 0.1, 0.12, 0.12, -0.034)
    cart = [(-0.72, 0.25), (-0.66, 0.25), (-0.62, 0.11), (-0.48, 0.11), (-0.45, 0.21), (-0.64, 0.21)]
    it.tube("Text", "White", [(x, -0.034, z) for x, z in cart], 0.008, segs=4)
    for x in (-0.61, -0.5):
        it.cyl("Text", "White", 0.015, 0.006, (x, -0.034, 0.075), (PI / 2, 0, 0), segs=10)
    for x in (-0.65, 0.65):
        it.cyl("Rods", "DarkMetal", 0.008, 0.5, (x, 0, 0.57), segs=6)
        it.cyl("Rods", "DarkMetal", 0.03, 0.015, (x, 0, 0.82), segs=10)


def poster(it):
    it.bx("Frame", "YellowPaint", (-0.36, 0.36), (-0.012, 0.0), (0, 0.98), 0.004)
    it.bx("Poster", "RedPlastic", (-0.33, 0.33), (-0.014, -0.012), (0.03, 0.95), 0)
    label(it, "Text", "White", "БОЛЬШИЕ", 0.075, 0, 0.82, -0.016)
    label(it, "Text", "White", "СКИДКИ", 0.075, 0, 0.71, -0.016)
    label(it, "Text", "White", "%", 0.34, 0, 0.3, -0.016)


def cctv(it):
    it.bx("Body", "White", (-0.08, 0.08), (0.12, 0.14), (-0.1, 0.1), 0.008)
    it.tube("Body", "White", [(0, 0.12, 0), (0, 0.04, 0.0), (0, 0.0, -0.06)], 0.018, segs=8)
    H = "Head"
    it.box_at(H, "White", (0.14, 0.3, 0.14), (0, -0.12, -0.08), (math.radians(-15), 0, 0), bev=0.03, seg=2)
    it.box_at(H, "White", (0.18, 0.34, 0.02), (0, -0.12, 0.0), (math.radians(-15), 0, 0), bev=0.008)
    it.cyl(H, "Black", 0.045, 0.02, (0, -0.27, -0.12), (PI / 2 + math.radians(-15), 0, 0), segs=14)
    it.behaviors.append((f"{it.name}_{H}", "pan"))


ITEMS = [
    ("ShelfGrocery", shelf("grocery", 1)), ("ShelfDrinks", shelf("drinks", 2)), ("ShelfHousehold", shelf("household", 3)),
    ("ShelfCorner", shelf_corner), ("FridgeDoors", fridge_doors), ("DeliCase", deli_case), ("FruitStand", fruit_stand),
    ("BreadRack", bread_rack), ("CheckoutLong", checkout(2.4, 2)), ("CheckoutSmall", checkout(1.4, 1)),
    ("ShoppingCart", shopping_cart), ("ShoppingBasket", shopping_basket), ("PromoStand", promo_stand),
    ("ChipsStand", chips_stand), ("ABoard", a_board), ("SecurityGate", security_gate), ("BasketStack", basket_stack),
    ("ScaleStand", scale_stand), ("FreezerBlue", freezer("blue")), ("FreezerIceCream", freezer("icecream")),
    ("MiniFridge", mini_fridge), ("TrashBin", trash_bin), ("Bench", bench), ("PlantPot", plant_pot), ("Totem", totem),
    ("PalletBoxes", pallet_boxes), ("MetalShelf", metal_shelf), ("PalletJack", pallet_jack), ("HandTruck", hand_truck),
    ("StaffDoor", staff_door), ("ExitSign", exit_sign), ("HangingSign", hanging_sign), ("Poster", poster), ("CCTV", cctv),
]
ROWS = [["ShelfGrocery", "ShelfDrinks", "ShelfHousehold", "ShelfCorner", "FridgeDoors", "DeliCase", "FruitStand", "BreadRack"],
        ["CheckoutLong", "CheckoutSmall", "ShoppingCart", "ShoppingBasket", "PromoStand", "ChipsStand", "ABoard", "SecurityGate", "BasketStack"],
        ["ScaleStand", "FreezerBlue", "FreezerIceCream", "MiniFridge", "TrashBin", "Bench", "PlantPot", "Totem"],
        ["PalletBoxes", "MetalShelf", "PalletJack", "HandTruck", "StaffDoor", "ExitSign", "HangingSign", "Poster", "CCTV"]]
LIFT = {"ExitSign": 1.6, "HangingSign": 1.4, "Poster": 0.6, "CCTV": 1.6}


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out = os.path.abspath(a[0])
    for sub in ("models", "roblox"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    items = []
    for name, fn in ITEMS:
        it = MItem(name)
        fn(it)
        items.append(it)
    mats = {k: hs.make_material(k) for k in hs.PALETTE}
    for k, strength in (("Glow", 3.0), ("Screen", 2.0), ("SignGreen", 1.5)):      # свечение в превью
        b = mats[k].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
        b.inputs["Emission Strength"].default_value = strength
    objs_by = {}
    total = 0
    for it in items:
        col = bpy.data.collections.new(it.name)
        bpy.context.scene.collection.children.link(col)
        objs = []
        for p in it.parts.values():
            o = hs.build_object(p, mats, col)
            hs.set_origin_bounds(o)
            objs.append(o)
        objs_by[it.name] = objs
        tris = sum(len(o.data.polygons) for o in objs)
        mx = max(len(o.data.polygons) for o in objs)
        total += tris
        log(f"{it.name:16s} деталей {len(objs):2d}  треугольников {tris:6d}  (макс. деталь {mx})")
        assert mx < 20000, it.name
    log("всего треугольников:", total)
    for it in items:
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in objs_by[it.name]:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs_by[it.name][0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(out, "roblox", f"{it.name}.fbx"), use_selection=True,
                                 axis_forward='-Z', axis_up='Y', apply_scale_options='FBX_SCALE_ALL', path_mode='STRIP')
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, "models", f"{it.name}.glb"), export_format='GLB', use_selection=True)
    lua = hs.lua_table(items)
    lua = lua.replace("Гостиничный набор мебели — настройка в Roblox (файл сгенерирован build_hotel_set.py).",
                      "Супермаркет — настройка в Roblox (файл сгенерирован build_supermarket.py).")
    with open(os.path.join(out, "roblox", "SupermarketSetup.server.lua"), "w", encoding="utf-8") as fh:
        fh.write(lua)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "Supermarket.blend"))
    if "render" in a:
        render(objs_by, out)
    log("готово ->", out)


def render(objs_by, out):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    RW, RH = 1800, 600
    sc.render.resolution_x, sc.render.resolution_y = RW, RH
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.032, 0.036, 1)
    floor = bpy.data.objects.new("floor", bpy.data.meshes.new("floor"))
    floor.data.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [[0, 1, 2, 3]])
    fm = bpy.data.materials.new("floor")
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.04, 0.042, 0.046, 1)
    floor.data.materials.append(fm)
    sc.collection.objects.link(floor)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = 'ORTHO'
    key = bpy.data.objects.new("key", bpy.data.lights.new("key", 'AREA'))
    key.data.energy, key.data.size = 3000, 8
    sc.collection.objects.link(key)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", 'AREA'))
    fill.data.energy, fill.data.size = 900, 8
    sc.collection.objects.link(fill)
    shots = []
    for ri, row in enumerate(ROWS):
        for objs in objs_by.values():
            for o in objs:
                o.hide_render = True
        x = 0.0
        for name in row:
            objs = objs_by[name]
            co = np.array([(o.matrix_world @ v.co)[:] for o in objs for v in o.data.vertices])
            lo, hi = co.min(0), co.max(0)
            dx = x - lo[0]
            dz = LIFT.get(name, 0.0) - (lo[2] if name in LIFT else 0.0)
            for o in objs:
                o.location.x += dx
                o.location.z += dz
                o.hide_render = False
            x += (hi[0] - lo[0]) + 0.5
        width = x - 0.5
        cx = width / 2
        cam.data.ortho_scale = width + 0.8
        h_vis = cam.data.ortho_scale * RH / RW
        cam.location = (cx - 2.0, -14, 1.05 + 14 * math.tan(math.radians(10)) + 0.0)
        cam.rotation_euler = (math.radians(80), 0, math.radians(-8))
        key.location = (cx - 3, -7, 7)
        key.rotation_euler = (math.radians(45), 0, math.radians(-20))
        fill.location = (cx + 5, -6, 3)
        fill.rotation_euler = (math.radians(70), 0, math.radians(40))
        path = os.path.join(out, f"_row{ri}.png")
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        shots.append(path)
    imgs = [np.array(bpy.data.images.load(p).pixels[:]).reshape(RH, RW, 4) for p in shots]
    full = np.concatenate(imgs[::-1], axis=0)
    im = bpy.data.images.new("overview", RW, RH * len(imgs))
    im.pixels = full.ravel()
    im.filepath_raw = os.path.join(out, "overview.png")
    im.file_format = 'PNG'
    im.save()
    for p in shots:
        os.remove(p)


if __name__ == "__main__":
    main()
