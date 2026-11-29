"""
Набор «Лобби» для Roblox (по референсу): тёмный мрамор, бронза, тёплая LED-подсветка.

Ворота SPAWN (с ковриком-точкой появления), скамья ожидания, кресло, журнальный столик, длинное кашпо,
высокое растение, вендинговый автомат, кулер, шкафчики, доска объявлений, вывеска GOOD GAME!,
стойка администратора, урна, ограждение с лентой, экран «Ожидание игроков…» (живой счётчик),
указатель «Лифт».

Библиотека — props/HotelSet/build_hotel_set.py и props/Supermarket/build_supermarket.py.
Lua — общий шаблон: LED светят, на коврике у ворот SpawnLocation, экран показывает число игроков,
автомат выдаёт банку, шкафчики открываются.

Запуск: python build_lobby.py -- out_dir [render]
"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "HotelSet"))
sys.path.insert(0, os.path.join(HERE, "..", "Supermarket"))
import build_hotel_set as hs                                   # noqa: E402
import build_supermarket as sm                                 # noqa: E402
from build_hotel_set import PI, bm_prism, bm_sphere, text_mesh, rect_ring, catmull, arc   # noqa: E402
from build_supermarket import MItem, label                     # noqa: E402

import bpy                                                     # noqa: E402
import numpy as np                                             # noqa: E402
from mathutils import Vector                                   # noqa: E402

hs.PALETTE.update({
    "Marble":       ((44, 42, 44), "Marble", 0, 0, 0.3),
    "MarbleLight":  ((70, 66, 66), "Marble", 0, 0, 0.3),
    "Bronze":       ((150, 112, 72), "Metal", 0, 0, 0.3),
    "LED":          ((255, 178, 96), "Neon", 0, 0, 0.3),
    "LeatherBlack": ((32, 31, 33), "Leather", 0, 0, 0.5),
    "ScreenDark":   ((18, 20, 26), "SmoothPlastic", 0, 0, 0.2),
    "Cork":         ((176, 116, 66), "Cardboard", 0, 0, 0.9),
    "WaterBlue":    ((70, 140, 225), "Glass", 0.35, 0, 0.1),
})
M, BR, LED = "Marble", "Bronze", "LED"


def log(*a):
    print("[lobby]", *a, flush=True)


def led(it, part, xr, yr, zr):
    it.bx(f"{part}_LED", LED, xr, yr, zr, 0)


def leafy(it, base, n, size, rnd, part="Leaves", spread=1.0):
    """Куст широких листьев из точки base."""
    bx, by, bz = base
    for k in range(n):
        a = k * 2.39996 + rnd.uniform(-0.2, 0.2)
        tilt = rnd.uniform(0.25, 0.95) * spread
        L = size * rnd.uniform(0.75, 1.1)
        d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
        p0 = Vector(base)
        mid = p0 + d * L * 0.8
        it.tube("Stems", "Leaf", [tuple(p0), tuple(p0 + d * L * 0.4 + Vector((0, 0, 0.03))), tuple(p0 + d * L * 0.7)], 0.005, segs=4)
        it.add(part, "Leaf", bm_sphere(size * 0.3, 10, 6), tuple(mid), tuple(d.to_track_quat('Z', 'Y').to_euler()), (0.42, 0.07, 1.15))


def potted(it, x, y, z=0.0, pot_h=0.3, w=0.14, rnd=None, mat="PotWhite", led_strip=False, plant=0.45, n=11):
    rnd = rnd or random.Random(1)
    it.lathe("Pots", mat, [(0, z), (w * 0.85, z), (w, z + pot_h), (0, z + pot_h)], (x, y, 0), segs=4, phase=PI / 4)
    it.cyl("Soil", "Soil", w * 0.9, 0.01, (x, y, z + pot_h - 0.01), segs=8)
    if led_strip:
        led(it, "Pot", (x - 0.012, x + 0.012), (y - w * 0.93, y - w * 0.92), (z + 0.08, z + pot_h - 0.06))
    leafy(it, (x, y, z + pot_h - 0.01), n, plant, rnd)


# ----------------------------------------------------------------------------- предметы
def spawn_gate(it):
    rnd = random.Random(3)
    for s in (-1, 1):
        xa, xb = sorted((s * 1.15, s * 1.55))
        it.bx("Body", M, (xa - 0.05, xb + 0.05), (-0.42, 0.42), (0, 0.28), 0.01)
        it.bx("Body", M, (xa, xb), (-0.36, 0.36), (0.28, 2.35), 0.008)
        it.bx("Body", M, sorted((s * 1.55, s * 1.78)), (-0.3, 0.3), (0, 2.05), 0.008)      # боковые «крылья»
        xc = s * 1.35
        led(it, "Pillar", (xc - 0.025, xc + 0.025), (-0.362, -0.358), (0.75, 1.75))
        led(it, "Pillar", (xa + 0.03, xb - 0.03), (-0.362, -0.358), (2.15, 2.19))
        potted(it, s * 2.1, -0.25, rnd=rnd, plant=0.5)
    it.bx("Body", M, (-1.62, 1.62), (-0.42, 0.42), (2.3, 2.95), 0.012)
    it.bx("SignPanel", "ScreenDark", (-1.1, 1.1), (-0.425, -0.415), (2.4, 2.85), 0.004)
    label(it, "Text_LED", LED, "SPAWN", 0.36, 0, 2.5, -0.427, res=4)
    led(it, "Beam", (-1.1, 1.1), (-0.3, 0.3), (2.27, 2.3))
    it.add("Frame", BR, rect_ring(-1.15, 1.15, 0.28, 2.3, 0.035, -0.37, -0.33))
    it.bx("SpawnPad", "ScreenDark", (-1.1, 1.1), (-1.9, -0.45), (0, 0.025), 0.004)
    it.add("PadBorder_LED", LED, rect_ring(-1.05, 1.05, -1.85, -0.5, 0.035, 0.0, 0.0) if False else
           rect_ring(-1.05, 1.05, -1.85, -0.5, 0.035, -0.032, -0.025), rot=(-PI / 2, 0, 0))
    for k, dy in enumerate((0.0, 0.17)):                                                      # шевроны «вперёд»
        cy = -1.25 + dy
        chev = [(-0.32, cy - 0.06), (0.0, cy + 0.12), (0.32, cy - 0.06), (0.32, cy - 0.0), (0.0, cy + 0.18), (-0.32, cy - 0.0)]
        it.add("PadBorder_LED", LED, bm_prism(chev, -0.031, -0.026), rot=(-PI / 2, 0, 0))


def waiting_bench(it):
    it.bx("Frame", BR, (-1.15, 1.15), (-0.05, 0.05), (0.3, 0.36), 0.006)
    for x in (-0.9, 0.9):
        it.tube("Frame", BR, [(x, -0.3, 0.0), (x, -0.05, 0.25), (x, 0.0, 0.33)], 0.025, segs=8)
        it.tube("Frame", BR, [(x, 0.3, 0.0), (x, 0.05, 0.25), (x, 0.0, 0.33)], 0.025, segs=8)
        it.bx("Frame", BR, (x - 0.06, x + 0.06), (-0.33, -0.27), (0, 0.02), 0.004)
        it.bx("Frame", BR, (x - 0.06, x + 0.06), (0.27, 0.33), (0, 0.02), 0.004)
    for k in range(3):
        x = -0.72 + k * 0.72
        it.bx("Frame", BR, (x - 0.03, x + 0.03), (-0.2, 0.25), (0.36, 0.4), 0.004)
        it.bx("Seats", "LeatherBlack", (x - 0.33, x + 0.33), (-0.3, 0.22), (0.4, 0.5), 0.035, 3)
        it.box_at("Seats", "LeatherBlack", (0.66, 0.1, 0.48), (x, 0.27, 0.78), (math.radians(-10), 0, 0), bev=0.035, seg=3)
        it.bx("Frame", BR, (x - 0.02, x + 0.02), (0.2, 0.3), (0.38, 0.55), 0.003)
    for s in (-1, 1):
        x = s * 1.1
        it.tube("Frame", BR, [(x, 0.25, 0.4), (x, 0.25, 0.65), (x, -0.25, 0.65), (x, -0.25, 0.4)], 0.018, segs=8)


def lounge_chair(it):
    for s in (-1, 1):
        x = s * 0.42
        it.tube("Frame", BR, [(x, -0.38, 0.0), (x, -0.38, 0.62), (x, 0.36, 0.62), (x, 0.36, 0.0), (x, -0.38, 0.0)], 0.02, segs=6)
        it.bx("Arms", "LeatherBlack", (x - 0.05, x + 0.05), (-0.36, 0.34), (0.6, 0.66), 0.02)
    it.tube("Frame", BR, [(-0.42, 0.36, 0.05), (0.42, 0.36, 0.05)], 0.018, segs=6)
    it.tube("Frame", BR, [(-0.42, -0.38, 0.05), (0.42, -0.38, 0.05)], 0.018, segs=6)
    it.bx("Seat", "LeatherBlack", (-0.39, 0.39), (-0.36, 0.32), (0.3, 0.46), 0.04, 3)
    it.box_at("Seat", "LeatherBlack", (0.76, 0.14, 0.5), (0, 0.27, 0.72), (math.radians(-8), 0, 0), bev=0.04, seg=3)


def coffee_table(it):
    it.bx("Top", M, (-0.62, 0.62), (-0.36, 0.36), (0.38, 0.46), 0.01)
    for s in (-1, 1):
        x = s * 0.55
        it.tube("Frame", BR, [(x, -0.3, 0.0), (x, -0.3, 0.38), (x, 0.3, 0.38), (x, 0.3, 0.0), (x, -0.3, 0.0)], 0.018, segs=6)
    it.tube("Frame", BR, [(-0.55, 0.0, 0.06), (0.55, 0.0, 0.06)], 0.015, segs=6)
    potted(it, 0.3, 0.05, 0.46, pot_h=0.08, w=0.07, rnd=random.Random(5), plant=0.18, n=9)


def planter(it):
    it.bx("Body", M, (-0.8, 0.8), (-0.25, 0.25), (0, 0.55), 0.01)
    it.bx("Body", M, (-0.83, 0.83), (-0.28, 0.28), (0.55, 0.6), 0.008)
    led(it, "Front", (-0.74, 0.74), (-0.252, -0.248), (0.42, 0.445))
    led(it, "Base", (-0.8, 0.8), (-0.282, -0.278), (0.02, 0.04))
    it.bx("Soil", "Soil", (-0.77, 0.77), (-0.22, 0.22), (0.56, 0.6), 0)
    rnd = random.Random(7)
    for x in (-0.5, 0.0, 0.5):
        leafy(it, (x, 0, 0.6), 12, 0.45, rnd)


def plant_tall(it):
    it.bx("Pot", M, (-0.17, 0.17), (-0.17, 0.17), (0, 0.55), 0.008)
    led(it, "Pot", (-0.015, 0.015), (-0.172, -0.168), (0.1, 0.45))
    it.bx("Soil", "Soil", (-0.15, 0.15), (-0.15, 0.15), (0.53, 0.56), 0)
    leafy(it, (0, 0, 0.56), 16, 0.6, random.Random(9))


def vending(it):
    rnd = random.Random(11)
    B = "Body"
    it.bx(B, "DarkMetal", (-0.5, 0.5), (-0.38, 0.38), (0.06, 0.55), 0.01)          # низ с лотком
    it.bx(B, "DarkMetal", (-0.5, 0.5), (-0.38, 0.38), (1.8, 1.95), 0.01)           # верх
    it.bx(B, "DarkMetal", (-0.5, -0.44), (-0.38, 0.38), (0.55, 1.8), 0.004)        # левая стенка
    it.bx(B, "DarkMetal", (0.18, 0.5), (-0.38, 0.38), (0.55, 1.8), 0.004)          # правая панель с кнопками
    it.bx(B, "DarkMetal", (-0.44, 0.18), (0.3, 0.38), (0.55, 1.8), 0.0)            # задняя стенка
    it.bx(B, "DarkMetal", (-0.48, 0.48), (-0.36, 0.36), (0.0, 0.06), 0.004)
    led(it, "Base", (-0.45, 0.45), (-0.382, -0.378), (0.07, 0.09))
    it.bx("Window_Glow", "Glow", (-0.44, 0.18), (0.27, 0.3), (0.55, 1.8), 0)
    it.bx("Glass", "Glass", (-0.44, 0.18), (-0.376, -0.37), (0.55, 1.8), 0)
    for z in (0.62, 0.92, 1.22, 1.52):
        it.bx("Shelves", "ShelfMetal", (-0.42, 0.16), (-0.33, 0.2), (z - 0.012, z), 0)
        x = -0.38
        col = rnd.choice(sm.PROD[:5])
        while x < 0.13:
            it.cyl(f"Cans_{col}", col, 0.035, 0.13, (x, -0.28, z + 0.065), segs=10)
            it.cyl(f"Cans_{col}", col, 0.035, 0.13, (x, -0.2, z + 0.065), segs=10)
            x += 0.085
            if rnd.random() < 0.4:
                col = rnd.choice(sm.PROD[:5])
    it.bx("Screen", "Screen", (0.22, 0.42), (-0.386, -0.38), (1.5, 1.62), 0)
    for r in range(4):
        for c in range(3):
            it.bx("Keys", "ShelfMetal", (0.25 + c * 0.055, 0.29 + c * 0.055), (-0.39, -0.38), (1.2 + r * 0.055, 1.24 + r * 0.055), 0.003)
    it.bx("Keys", "ShelfMetal", (0.26, 0.38), (-0.392, -0.38), (0.95, 1.05), 0.006)
    it.bx("Slot", "Black", (-0.36, 0.1), (-0.386, -0.38), (0.22, 0.38), 0.006)
    it.behaviors.append((f"{it.name}_Slot", "vend"))


def water_cooler(it):
    it.bx("Body", "White", (-0.17, 0.17), (-0.17, 0.17), (0.45, 1.0), 0.015)
    it.bx("Lower", "DarkMetal", (-0.17, 0.17), (-0.17, 0.17), (0.0, 0.45), 0.015)
    it.bx("Lower", "DarkMetal", (-0.12, 0.12), (-0.18, -0.16), (0.55, 0.72), 0.01)
    it.bx("Tray", "ShelfMetal", (-0.1, 0.1), (-0.22, -0.16), (0.55, 0.57), 0.004)
    for x, col in ((-0.05, "ProdRed"), (0.05, "ProdBlue")):
        it.cyl(f"Tap_{col}", col, 0.015, 0.04, (x, -0.19, 0.76), (PI / 2, 0, 0), segs=8)
    it.lathe("Bottle", "WaterBlue", [(0, 1.0), (0.04, 1.0), (0.05, 1.04), (0.15, 1.08), (0.16, 1.15), (0.15, 1.3), (0.16, 1.36),
                                     (0.15, 1.43), (0.1, 1.46), (0, 1.47)], segs=18)


def lockers(it):
    B = "Body"
    W, D, H = 1.3, 0.5, 1.85
    w = W / 2
    it.bx(B, "DarkMetal", (-w, w), (-D / 2 + 0.02, D / 2), (0.05, H), 0.008)
    it.bx(B, "DarkMetal", (-w + 0.02, w - 0.02), (-D / 2 + 0.04, D / 2 - 0.02), (0, 0.06), 0.004)
    cols, rows = 4, 3
    cw, rh = (W - 0.06) / cols, (H - 0.12) / rows
    for r in range(rows):
        for c in range(cols):
            xa = -w + 0.03 + c * cw
            za = 0.08 + r * rh
            name = f"Door{r * cols + c + 1}"
            it.bx(name, "DarkMetal", (xa + 0.006, xa + cw - 0.006), (-D / 2, -D / 2 + 0.02), (za + 0.006, za + rh - 0.006), 0.004)
            for k in range(3):
                zz = za + rh - 0.1 - k * 0.03
                it.bx(f"{name}_Vents", "Black", (xa + 0.06, xa + cw - 0.06), (-D / 2 - 0.0015, -D / 2), (zz, zz + 0.012), 0)
            hx = xa + cw - 0.05
            it.bx(f"{name}_Handle", "ShelfMetal", (hx - 0.012, hx + 0.012), (-D / 2 - 0.02, -D / 2), (za + rh * 0.4, za + rh * 0.6), 0.004)
            it.behaviors.append((f"{it.name}_{name}", "hinge"))


def notice_board(it):
    it.bx("Frame", "DarkMetal", (-0.72, 0.72), (-0.04, 0.0), (0, 0.95), 0.008)
    it.bx("Board", "Cork", (-0.66, 0.66), (-0.045, -0.04), (0.06, 0.89), 0)
    led(it, "Top", (-0.3, 0.3), (-0.05, 0.0), (0.95, 0.97))
    rnd = random.Random(13)
    for k in range(11):
        col = rnd.choice(["Paper", "Paper", "Paper", "ProdBlue", "ProdOrange", "White"])
        x, z = rnd.uniform(-0.55, 0.55), rnd.uniform(0.18, 0.78)
        sz = (rnd.uniform(0.12, 0.2), 0.002, rnd.uniform(0.16, 0.26))
        it.box_at(f"Notes_{col}", col, sz, (x, -0.047 - k * 0.0005, z), (0, rnd.uniform(-0.15, 0.15), 0), bev=0)
        it.cyl("Pins", "ProdRed", 0.008, 0.006, (x, -0.052, z + sz[2] / 2 - 0.02), (PI / 2, 0, 0), segs=6)


def gg_sign(it):
    it.bx("Base", BR, (-0.42, 0.42), (-0.15, 0.15), (0, 0.05), 0.006)
    it.bx("Body", "DarkMetal", (-0.4, 0.4), (-0.06, 0.06), (0.05, 2.1), 0.01)
    it.add("Frame", BR, rect_ring(-0.38, 0.38, 0.1, 2.05, 0.025, -0.07, -0.06))
    it.bx("Display", "ScreenDark", (-0.355, 0.355), (-0.064, -0.061), (0.125, 2.025), 0)
    led(it, "Top", (-0.33, 0.33), (-0.075, -0.07), (1.96, 1.99))
    led(it, "Bottom", (-0.33, 0.33), (-0.075, -0.07), (0.16, 0.19))
    label(it, "Text", "White", "GOOD", 0.17, 0, 1.45, -0.072, res=3)
    label(it, "Text", "White", "GAME!", 0.17, 0, 1.2, -0.072, res=3)
    label(it, "Text", "White", ":)", 0.17, 0, 0.92, -0.072, res=3)


def lobby_desk(it):
    W, D, H = 2.0, 0.7, 1.0
    w = W / 2
    it.bx("Body", M, (-w, w), (-D / 2, D / 2), (0.06, H - 0.05), 0.008)
    it.bx("Body", M, (-w - 0.03, w + 0.03), (-D / 2 - 0.04, D / 2), (H - 0.05, H), 0.01)
    it.bx("Base", "DarkMetal", (-w + 0.04, w - 0.04), (-D / 2 + 0.04, D / 2 - 0.04), (0, 0.06), 0.004)
    led(it, "Front", (-w + 0.04, w - 0.04), (-D / 2 - 0.004, -D / 2), (H - 0.2, H - 0.17))
    for x in (-w / 3, w / 3):
        it.bx("Body", M, (x - 0.015, x + 0.015), (-D / 2 - 0.012, -D / 2), (0.06, H - 0.22), 0.003)
    it.bx("Panel", "MarbleLight", (-w / 3 + 0.03, w / 3 - 0.03), (-D / 2 - 0.006, -D / 2), (0.1, H - 0.25), 0.004)
    it.cyl("Monitor", "DarkMetal", 0.02, 0.15, (-0.2, 0.15, H + 0.075), segs=8)
    it.box_at("Monitor", "DarkMetal", (0.55, 0.03, 0.34), (-0.2, 0.14, H + 0.32), (math.radians(-8), 0, 0), bev=0.008)
    it.box_at("Screen", "ScreenDark", (0.5, 0.004, 0.29), (-0.2, 0.123, H + 0.322), (math.radians(-8), 0, 0), bev=0)
    it.bx("Monitor", "DarkMetal", (-0.42, 0.02), (-0.15, 0.0), (H, H + 0.015), 0.004)
    it.bx("Phone", "DarkMetal", (0.45, 0.65), (0.0, 0.2), (H, H + 0.06), 0.01)
    potted(it, -0.8, 0.1, H, pot_h=0.1, w=0.07, rnd=random.Random(15), plant=0.2, n=9)


def trash_bin(it):
    it.lathe("Body", M, [(0, 0), (0.2, 0), (0.22, 0.75), (0, 0.75)], segs=4, phase=PI / 4)
    it.lathe("Lid", "DarkMetal", [(0, 0.75), (0.23, 0.75), (0.23, 0.82), (0, 0.82)], segs=4, phase=PI / 4)
    it.bx("Lid", "Black", (-0.11, 0.11), (-0.22, -0.12), (0.8, 0.821), 0)
    led(it, "Base", (-0.2, 0.2), (-0.152, -0.148), (0.03, 0.05))
    y = -0.153
    it.prism("Icon", "White", [(-0.05, 0.3), (0.05, 0.3), (0.06, 0.46), (-0.06, 0.46)], y - 0.004, y)
    it.bx("Icon", "White", (-0.08, 0.08), (y - 0.004, y), (0.47, 0.49), 0)


def stanchions(it):
    for x in (-0.75, 0.75):
        it.lathe("Posts", BR, [(0, 0), (0.16, 0), (0.16, 0.02), (0.06, 0.05), (0.03, 0.06), (0.03, 0.95), (0.04, 0.97), (0.04, 1.0), (0, 1.0)],
                 (x, 0, 0), segs=16)
        led(it, "Post", (x - 0.008, x + 0.008), (-0.032, -0.03), (0.2, 0.85))
        it.lathe("Posts", BR, [(0, 0.0), (0.12, 0.0), (0.1, 0.015), (0, 0.015)], (x, 0, 0.0), segs=16)
    rope = catmull([(-0.72, 0, 0.92), (-0.3, 0, 0.84), (0.3, 0, 0.84), (0.72, 0, 0.92)], 8)
    it.tube("Rope", "RedPlastic", rope, 0.02, segs=8)


def waiting_screen(it):
    W, H = 2.4, 1.15
    w = W / 2
    for x in (-w + 0.15, w - 0.15):
        it.bx("Feet", BR, (x - 0.04, x + 0.04), (-0.25, 0.25), (0, 0.04), 0.006)
    it.bx("Body", "DarkMetal", (-w, w), (-0.05, 0.05), (0.04, H), 0.01)
    it.add("Frame", BR, rect_ring(-w + 0.02, w - 0.02, 0.06, H - 0.02, 0.03, -0.06, -0.05))
    it.bx("Display", "ScreenDark", (-w + 0.05, w - 0.05), (-0.055, -0.051), (0.09, H - 0.05), 0)
    for xa, xb in ((-w + 0.1, -w + 0.4), (w - 0.4, w - 0.1)):
        led(it, "Top", (xa, xb), (-0.065, -0.06), (H - 0.1, H - 0.08))
    led(it, "Bottom", (-w + 0.1, w - 0.1), (-0.065, -0.06), (0.11, 0.13))
    label(it, "Text", "White", "Ожидание игроков...", 0.13, 0, 0.72, -0.063, res=3)
    label(it, "Counter", "White", "0 / 8", 0.13, 0.1, 0.38, -0.063, res=3)
    for dx in (0.0, 0.07):                                       # значок «игроки»
        it.cyl("Icon", "White", 0.025, 0.004, (-0.22 + dx, -0.063, 0.47), (PI / 2, 0, 0), segs=10)
        it.add("Icon", "White", bm_prism(arc(-0.22 + dx, 0.38, 0.045, 0.05, 0, PI, 8), -0.065, -0.061))
    it.behaviors.append((f"{it.name}_Counter", "playercount"))


def lift_sign(it):
    it.bx("Base", BR, (-0.2, 0.2), (-0.15, 0.15), (0, 0.04), 0.006)
    it.cyl("Post", BR, 0.025, 1.2, (0, 0, 0.64), segs=10)
    it.bx("Body", "DarkMetal", (-0.4, 0.4), (-0.05, 0.05), (1.2, 1.6), 0.01)
    it.add("Frame", BR, rect_ring(-0.39, 0.39, 1.21, 1.59, 0.02, -0.06, -0.05))
    it.prism("Arrow", "White", [(-0.32, 1.4), (-0.2, 1.5), (-0.2, 1.43), (-0.08, 1.43), (-0.08, 1.37), (-0.2, 1.37), (-0.2, 1.3)], -0.062, -0.058)
    label(it, "Text", "White", "Лифт", 0.1, 0.15, 1.36, -0.061, res=3)


ITEMS = [
    ("SpawnGate", spawn_gate), ("WaitingBench", waiting_bench), ("LoungeChair", lounge_chair), ("LobbyTable", coffee_table),
    ("Planter", planter), ("PlantTall", plant_tall), ("Vending", vending), ("WaterCooler", water_cooler),
    ("Lockers", lockers), ("NoticeBoard", notice_board), ("GGSign", gg_sign), ("LobbyDesk", lobby_desk),
    ("LobbyBin", trash_bin), ("Stanchions", stanchions), ("WaitingScreen", waiting_screen), ("LiftSign", lift_sign),
]
ROWS = [["SpawnGate", "WaitingBench", "LoungeChair", "LobbyTable"],
        ["Planter", "PlantTall", "Vending", "WaterCooler", "Lockers", "NoticeBoard", "GGSign"],
        ["LobbyDesk", "LobbyBin", "Stanchions", "WaitingScreen", "LiftSign"]]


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
    for k, strength in (("LED", 5.0), ("Glow", 3.0), ("Screen", 2.0)):
        b = mats[k].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value
        b.inputs["Emission Strength"].default_value = strength
    objs_by, total = {}, 0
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
        log(f"{it.name:14s} деталей {len(objs):2d}  треугольников {tris:6d}  (макс. деталь {mx})")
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
    lua = hs.lua_table(items).replace(
        "Гостиничный набор мебели — настройка в Roblox (файл сгенерирован build_hotel_set.py).",
        "Лобби — настройка в Roblox (файл сгенерирован build_lobby.py).")
    with open(os.path.join(out, "roblox", "LobbySetup.server.lua"), "w", encoding="utf-8") as fh:
        fh.write(lua)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "Lobby.blend"))
    if "render" in a:
        sm.ROWS, sm.LIFT = ROWS, {}
        sm.render(objs_by, out)
    log("готово ->", out)


if __name__ == "__main__":
    main()
