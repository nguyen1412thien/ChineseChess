#!/usr/bin/env python3
"""Dựng glade.png (960x576) & glade-portrait.png (448x576) cho 2 map mới: Tàn Tích Cổ (ruins) & Thảo Nguyên 2.0 (grassland)."""

import os
import random
from PIL import Image

ROOT = "/Users/nguyenthien1412/Documents/ChineseChess"
RUINS_DIR = "/Users/nguyenthien1412/Downloads/EPIC RPG World Pack - [FREE Demo]Ancient Ruins - Copia"
GL_DIR = "/Users/nguyenthien1412/Downloads/EPIC RPG World Pack - [FREE Demo]Grass Land 2.0-REWORK"


def draw_carved_line(px, x1, y1, x2, y2, dark, mid, light, rng):
    dx, dy = x2 - x1, y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return
    for i in range(steps + 1):
        t = i / steps
        x = round(x1 + dx * t)
        y = round(y1 + dy * t)
        px[x, y] = dark
        if abs(dx) >= abs(dy):
            if rng.random() > 0.12:
                px[x, y + 1] = mid
            if rng.random() > 0.22:
                px[x, y - 1] = light
        else:
            if rng.random() > 0.12:
                px[x + 1, y] = mid
            if rng.random() > 0.22:
                px[x - 1, y] = light


def draw_star_mark(px, cx, cy, left_side, right_side, dark):
    d, l = 4, 5
    segs = []
    if left_side:
        segs.extend([
            (cx - d - l, cy - d, cx - d, cy - d),
            (cx - d, cy - d - l, cx - d, cy - d),
            (cx - d - l, cy + d, cx - d, cy + d),
            (cx - d, cy + d, cx - d, cy + d + l),
        ])
    if right_side:
        segs.extend([
            (cx + d, cy - d, cx + d + l, cy - d),
            (cx + d, cy - d - l, cx + d, cy - d),
            (cx + d, cy + d, cx + d + l, cy + d),
            (cx + d, cy + d, cx + d, cy + d + l),
        ])
    for x1, y1, x2, y2 in segs:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                px[x, y] = dark


def draw_grid(canvas, gx0, gy0, dark, mid, light, river_base, river_alt, seed=1):
    rng = random.Random(seed)
    px = canvas.load()
    cell = 32
    gw, gh = 8 * cell, 9 * cell

    # Dải Sở Hà - Hán Giới thấp xuống
    ry1, ry2 = gy0 + 4 * cell + 3, gy0 + 5 * cell - 3
    for y in range(ry1, ry2):
        for x in range(gx0 - 14, gx0 + gw + 15):
            ex = min(x - (gx0 - 14), (gx0 + gw + 14) - x)
            ey = min(y - ry1, ry2 - 1 - y)
            if ex > 4 and ey > 1:
                px[x, y] = river_base if (x + y) % 5 != 0 else river_alt
            elif rng.random() < min(ex / 5.0, ey / 2.5):
                px[x, y] = dark

    for r in range(10):
        draw_carved_line(px, gx0, gy0 + r * cell, gx0 + gw, gy0 + r * cell, dark, mid, light, rng)
    for c in range(9):
        x = gx0 + c * cell
        if c in (0, 8):
            draw_carved_line(px, x, gy0, x, gy0 + gh, dark, mid, light, rng)
        else:
            draw_carved_line(px, x, gy0, x, gy0 + 4 * cell, dark, mid, light, rng)
            draw_carved_line(px, x, gy0 + 5 * cell, x, gy0 + gh, dark, mid, light, rng)

    draw_carved_line(px, gx0 + 3 * cell, gy0, gx0 + 5 * cell, gy0 + 2 * cell, dark, mid, light, rng)
    draw_carved_line(px, gx0 + 5 * cell, gy0, gx0 + 3 * cell, gy0 + 2 * cell, dark, mid, light, rng)
    draw_carved_line(px, gx0 + 3 * cell, gy0 + 7 * cell, gx0 + 5 * cell, gy0 + 9 * cell, dark, mid, light, rng)
    draw_carved_line(px, gx0 + 5 * cell, gy0 + 7 * cell, gx0 + 3 * cell, gy0 + 9 * cell, dark, mid, light, rng)

    for r, c in [(2, 1), (2, 7), (7, 1), (7, 7), (3, 0), (3, 2), (3, 4), (3, 6), (3, 8), (6, 0), (6, 2), (6, 4), (6, 6), (6, 8)]:
        draw_star_mark(px, gx0 + c * cell, gy0 + r * cell, c > 0, c < 8, dark)


def build_ruins():
    out_dir = os.path.join(ROOT, "web/assets/ruins")
    os.makedirs(out_dir, exist_ok=True)
    terrain = Image.open(os.path.join(RUINS_DIR, "Tilesets/Tileset-Terrain2.png")).convert("RGBA")
    props = Image.open(os.path.join(RUINS_DIR, "Props/Atlas-Props.png")).convert("RGBA")

    # Lấy mẫu cỏ xanh rêu & phiến đá cổ từ Tileset-Terrain2 (32x32)
    grass_tile = terrain.crop((64, 64, 96, 96))
    grass_tuft = terrain.crop((576, 192, 608, 224))
    stone_tile = terrain.crop((640, 224, 672, 256))
    bg_color = grass_tile.getpixel((16, 16))

    s = {
        "tree_gold": props.crop((10, 2, 111, 184)),
        "tree_olive": props.crop((138, 2, 239, 184)),
        "tree_sm": props.crop((256, 0, 288, 64)),
        "bush": props.crop((265, 65, 315, 95)),
        "shrine": props.crop((263, 114, 316, 190)),
        "shrine_sm": props.crop((327, 129, 378, 189)),
        "altar": props.crop((389, 148, 442, 190)),
        "pillar": props.crop((205, 209, 241, 280)),
        "block": props.crop((259, 235, 349, 283)),
        "fountain": props.crop((83, 294, 206, 413)),
        "chalice": props.crop((16, 306, 45, 346)),
        "temple": props.crop((359, 194, 503, 383)),
    }

    dark = (68, 59, 44, 255)
    mid = (114, 102, 74, 255)
    light = (209, 198, 148, 215)
    river_base = (158, 146, 106, 255)
    river_alt = (176, 164, 122, 255)

    # Landscape 960x576
    canvas = Image.new("RGBA", (960, 576), bg_color)
    rng_r = random.Random(700)
    for y in range(0, 576, 32):
        for x in range(0, 960, 32):
            canvas.alpha_composite(grass_tuft if rng_r.random() < 0.28 else grass_tile, (x, y))
    # Nền sân đá cổ tự nhiên (mép vỡ không đều, rêu & cỏ len vào rìa ngoài giao điểm)
    rng_edge = random.Random(705)
    for y in range(134, 442):
        for x in range(342, 618):
            dx = max(352 - x, x - 608, 0)
            dy = max(144 - y, y - 432, 0)
            edge_dist = max(dx, dy)
            # Mép ngoài rách tự nhiên theo từng viên đá 8x8
            noise = ((x // 8) * 31 + (y // 8) * 17) % 10
            if edge_dist <= 4 or (edge_dist <= 11 and noise < (12 - edge_dist)):
                sx, sy = x % 32, y % 32
                sr, sg, sb, _ = stone_tile.getpixel((sx, sy))
                gr, gg, gb, _ = canvas.getpixel((x, y))
                # Pha 78% đá cổ + 22% cỏ rêu để hoà vào mặt đất
                canvas.putpixel((x, y), (int(sr * 0.78 + gr * 0.22), int(sg * 0.78 + gg * 0.22), int(sb * 0.78 + gb * 0.22), 255))

    draw_grid(canvas, 352, 144, dark, mid, light, river_base, river_alt, seed=701)

    for name, x, y in [
        ("tree_gold", 16, 16), ("tree_olive", 136, 10), ("shrine", 260, 42), ("bush", 22, 214),
        ("fountain", 150, 218), ("pillar", 286, 240), ("tree_olive", 28, 360), ("block", 160, 442),
        ("chalice", 280, 412), ("tree_sm", 300, 144),
        ("temple", 790, 20), ("tree_gold", 664, 18), ("shrine_sm", 654, 232), ("pillar", 730, 234),
        ("tree_olive", 814, 232), ("altar", 666, 344), ("block", 748, 416), ("tree_gold", 844, 382),
        ("bush", 652, 464), ("tree_sm", 464, 16), ("altar", 364, 24), ("bush", 548, 36),
        ("block", 442, 498), ("chalice", 374, 488),
    ]:
        canvas.alpha_composite(s[name], (x, y))
    canvas.save(os.path.join(out_dir, "glade.png"))

    # Portrait 448x576
    pcan = Image.new("RGBA", (448, 576), bg_color)
    for y in range(0, 576, 32):
        for x in range(0, 448, 32):
            pcan.alpha_composite(grass_tuft if rng_r.random() < 0.28 else grass_tile, (x, y))
    for y in range(134, 442):
        for x in range(86, 362):
            dx = max(96 - x, x - 352, 0)
            dy = max(144 - y, y - 432, 0)
            edge_dist = max(dx, dy)
            noise = ((x // 8) * 31 + (y // 8) * 17) % 10
            if edge_dist <= 4 or (edge_dist <= 11 and noise < (12 - edge_dist)):
                sx, sy = x % 32, y % 32
                sr, sg, sb, _ = stone_tile.getpixel((sx, sy))
                gr, gg, gb, _ = pcan.getpixel((x, y))
                pcan.putpixel((x, y), (int(sr * 0.78 + gr * 0.22), int(sg * 0.78 + gg * 0.22), int(sb * 0.78 + gb * 0.22), 255))
    draw_grid(pcan, 96, 144, dark, mid, light, river_base, river_alt, seed=702)
    for name, x, y in [
        ("tree_gold", 12, -20), ("shrine", 168, 22), ("tree_olive", 334, -20),
        ("bush", 252, 58), ("pillar", 24, 220), ("chalice", 396, 250),
        ("fountain", 296, 452), ("block", 150, 484), ("tree_sm", 38, 466),
    ]:
        pcan.alpha_composite(s[name], (x, y))
    pcan.save(os.path.join(out_dir, "glade-portrait.png"))
    print("Saved ruins glades")


def build_grassland():
    out_dir = os.path.join(ROOT, "web/assets/grassland")
    os.makedirs(out_dir, exist_ok=True)
    demo = Image.open(os.path.join(GL_DIR, "Tilesets and props/Tilesets and props Demo.png")).convert("RGBA")

    grass_tile = demo.crop((448, 32, 544, 96))
    bg_color = grass_tile.getpixel((16, 16))
    cobble = demo.crop((48, 368, 176, 496))

    s = {
        "tree": demo.crop((268, 343, 366, 518)),
        "flower_bush": demo.crop((201, 497, 244, 526)),
        "bush": demo.crop((212, 562, 275, 597)),
        "bridge": demo.crop((418, 486, 574, 583)),
        "rocks": demo.crop((611, 496, 672, 536)),
        "campfire": demo.crop((651, 567, 721, 617)),
    }

    dark = (68, 45, 28, 255)
    mid = (112, 76, 44, 255)
    light = (156, 224, 88, 210)
    river_base = (146, 108, 72, 255)
    river_alt = (164, 126, 86, 255)

    canvas = Image.new("RGBA", (960, 576), bg_color)
    for y in range(0, 576, 64):
        for x in range(0, 960, 96):
            canvas.alpha_composite(grass_tile, (x, y))

    # Khoảng đất mòn & đá cuội hoà tự nhiên dưới sân chơi Thảo Nguyên 2.0
    cobble_base = demo.crop((80, 400, 144, 464))
    for y in range(134, 442):
        for x in range(342, 618):
            dx = max(352 - x, x - 608, 0)
            dy = max(144 - y, y - 432, 0)
            edge_dist = max(dx, dy)
            noise = ((x // 6) * 29 + (y // 6) * 13) % 10
            if edge_dist <= 3 or (edge_dist <= 10 and noise < (11 - edge_dist)):
                cr, cg, cb, _ = cobble_base.getpixel((x % 64, y % 64))
                gr, gg, gb, _ = canvas.getpixel((x, y))
                canvas.putpixel((x, y), (int(cr * 0.42 + gr * 0.58), int(cg * 0.42 + gg * 0.58), int(cb * 0.42 + gb * 0.58), 255))

    # Vài mảng đá cuội nối ra lối đi
    canvas.alpha_composite(cobble, (206, 412))
    canvas.alpha_composite(cobble, (624, 52))

    draw_grid(canvas, 352, 144, dark, mid, light, river_base, river_alt, seed=801)

    for name, x, y in [
        ("tree", 22, 12), ("tree", 148, 18), ("flower_bush", 254, 44), ("rocks", 252, 118),
        ("tree", 32, 204), ("campfire", 162, 254), ("bush", 256, 290), ("tree", 140, 356),
        ("flower_bush", 44, 434), ("rocks", 258, 488),
        ("tree", 654, 16), ("tree", 784, 12), ("flower_bush", 886, 62), ("bridge", 672, 228),
        ("rocks", 844, 232), ("tree", 832, 326), ("campfire", 666, 374), ("bush", 756, 476),
        ("flower_bush", 660, 488),
        ("flower_bush", 364, 34), ("rocks", 542, 30), ("bush", 446, 502),
    ]:
        canvas.alpha_composite(s[name], (x, y))
    canvas.save(os.path.join(out_dir, "glade.png"))

    pcan = Image.new("RGBA", (448, 576), bg_color)
    for y in range(0, 576, 64):
        for x in range(0, 448, 96):
            pcan.alpha_composite(grass_tile, (x, y))
    cobble_base = demo.crop((80, 400, 144, 464))
    for y in range(134, 442):
        for x in range(86, 362):
            dx = max(96 - x, x - 352, 0)
            dy = max(144 - y, y - 432, 0)
            edge_dist = max(dx, dy)
            noise = ((x // 6) * 29 + (y // 6) * 13) % 10
            if edge_dist <= 3 or (edge_dist <= 10 and noise < (11 - edge_dist)):
                cr, cg, cb, _ = cobble_base.getpixel((x % 64, y % 64))
                gr, gg, gb, _ = pcan.getpixel((x, y))
                pcan.putpixel((x, y), (int(cr * 0.42 + gr * 0.58), int(cg * 0.42 + gg * 0.58), int(cb * 0.42 + gb * 0.58), 255))
    draw_grid(pcan, 96, 144, dark, mid, light, river_base, river_alt, seed=802)
    for name, x, y in [
        ("tree", 14, -40), ("flower_bush", 142, 42), ("rocks", 230, 48), ("tree", 334, -36),
        ("flower_bush", 16, 240), ("flower_bush", 392, 260),
        ("campfire", 30, 480), ("bridge", 146, 464), ("rocks", 336, 496),
    ]:
        pcan.alpha_composite(s[name], (x, y))
    pcan.save(os.path.join(out_dir, "glade-portrait.png"))
    print("Saved grassland glades")


if __name__ == "__main__":
    build_ruins()
    build_grassland()
