#!/usr/bin/env python3
"""Trộn 3 bộ asset (TopDownFantasy-Forest + Ancient Ruins + Grass Land 2.0) thành 1 map Rừng Cổ Tích thống nhất."""

import json
import os
import random
from PIL import Image, ImageChops, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF_DIR = os.path.join(ROOT, "web/assets/fantasy_forest")
RUINS_DIR = "/Users/nguyenthien1412/Downloads/EPIC RPG World Pack - [FREE Demo]Ancient Ruins - Copia"
GL_DIR = "/Users/nguyenthien1412/Downloads/EPIC RPG World Pack - [FREE Demo]Grass Land 2.0-REWORK"
PA_DIR = "/Users/nguyenthien1412/Downloads/Pixel Art Top Down - Basic v1/Texture/Extra"
OUT_DIR = os.path.join(ROOT, "web/assets/forest")

# Load 4 packs
ff_tiles = Image.open(os.path.join(FF_DIR, "Tiles/Tileset.png")).convert("RGBA")
ff_decor = Image.open(os.path.join(FF_DIR, "Decorations/Decorations.png")).convert("RGBA")
ruins_terrain = Image.open(os.path.join(RUINS_DIR, "Tilesets/Tileset-Terrain2.png")).convert("RGBA")
ruins_props = Image.open(os.path.join(RUINS_DIR, "Props/Atlas-Props.png")).convert("RGBA")
gl_demo = Image.open(os.path.join(GL_DIR, "Tilesets and props/Tilesets and props Demo.png")).convert("RGBA")
pa_props = Image.open(os.path.join(PA_DIR, "TX Props with Shadow.png")).convert("RGBA")
pa_plants = Image.open(os.path.join(PA_DIR, "TX Plant with Shadow.png")).convert("RGBA")
pa_stone_ground = Image.open("/Users/nguyenthien1412/Downloads/Pixel Art Top Down - Basic v1/Texture/TX Tileset Stone Ground.png").convert("RGBA")
pa_struct = Image.open("/Users/nguyenthien1412/Downloads/Pixel Art Top Down - Basic v1/Texture/TX Struct.png").convert("RGBA")

GRASS_COLOR = (131, 164, 72, 255)
DIRT_BASE = (152, 138, 102, 255)
DIRT_LIGHT = (176, 162, 122, 255)
DIRT_DARK = (114, 102, 74, 255)
GROOVE_DARK = (68, 59, 44, 255)
GROOVE_MID = (114, 102, 74, 255)
GROOVE_LIGHT = (209, 198, 148, 215)

SPRITES = {
    # Từ TopDownFantasy-Forest
    "oak": ff_decor.crop((11, 143, 81, 241)),
    "pine": ff_decor.crop((163, 163, 201, 237)),
    "bush": ff_decor.crop((13, 4, 48, 31)),
    "small_bush": ff_decor.crop((136, 9, 152, 23)),
    "log": ff_decor.crop((75, 0, 115, 32)),
    "mush_pair": ff_decor.crop((170, 10, 183, 23)),
    "mush_big": ff_decor.crop((203, 8, 216, 22)),
    "cattail": ff_decor.crop((68, 67, 92, 94)),
    "rock_sm": ff_decor.crop((169, 109, 184, 120)),
    "rock_lg": ff_decor.crop((163, 133, 189, 155)),
    "pond": ff_tiles.crop((0, 160, 48, 208)),
    "lily": ff_tiles.crop((112, 208, 128, 224)),
    # Từ Ancient Ruins
    "ruin_tree_gold": ruins_props.crop((10, 2, 111, 184)).resize((76, 136), Image.NEAREST),
    "ruin_shrine": ruins_props.crop((263, 114, 316, 190)),
    "ruin_altar": ruins_props.crop((389, 148, 442, 190)),
    "ruin_pillar": ruins_props.crop((205, 209, 241, 280)),
    "ruin_block": ruins_props.crop((259, 235, 349, 283)),
    "ruin_chalice": ruins_props.crop((16, 306, 45, 346)),
    "ruin_fountain": ruins_props.crop((83, 294, 206, 413)),
    # Từ Grass Land 2.0
    "gl_bridge": gl_demo.crop((418, 486, 574, 583)).resize((116, 72), Image.NEAREST),
    "gl_campfire": gl_demo.crop((651, 567, 721, 617)),
    "gl_flower": gl_demo.crop((201, 497, 244, 526)),
    "gl_rocks": gl_demo.crop((611, 496, 672, 536)),
    # Từ Pixel Art Top Down - Basic v1
    "pa_tree_lg": pa_plants.crop((24, 14, 137, 153)),
    "pa_tree_md": pa_plants.crop((161, 17, 256, 153)),
    "pa_bush_lg": pa_plants.crop((216, 185, 266, 229)),
    "pa_bush_sm": pa_plants.crop((156, 190, 197, 223)),
    "pa_tuft1": pa_plants.crop((8, 394, 25, 403)),
    "pa_tuft2": pa_plants.crop((41, 394, 57, 404)),
    "pa_statue": pa_props.crop((445, 21, 483, 93)),
    "pa_bench_h": pa_props.crop((292, 19, 355, 60)),
    "pa_rune_tall": pa_props.crop((227, 9, 259, 61)),
    "pa_rune_med": pa_props.crop((227, 183, 258, 221)),
    "pa_pedestal": pa_props.crop((453, 118, 481, 155)),
    "pa_broken_pillar": pa_props.crop((416, 194, 451, 251)),
    "pa_stone_ring": pa_props.crop((353, 269, 450, 341)),
    "pa_well": pa_props.crop((420, 359, 478, 408)),
    "pa_sign_e": pa_props.crop((99, 160, 128, 192)),
    "pa_barrel": pa_props.crop((162, 153, 193, 189)),
    "pa_boulder": pa_props.crop((3, 430, 63, 472)),
    "pa_pebble1": pa_props.crop((130, 484, 159, 506)),
    "pa_pebble2": pa_props.crop((289, 486, 320, 505)),
}

GRASS_TUFT = ruins_terrain.crop((576, 192, 608, 224))
GRASS_DETAIL = ruins_terrain.crop((64, 64, 96, 96))
RUIN_STONE_TILE = ruins_terrain.crop((640, 224, 672, 256))


def draw_carved_line(px, x1, y1, x2, y2, rng):
    dx, dy = x2 - x1, y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return
    for i in range(steps + 1):
        t = i / steps
        x = round(x1 + dx * t)
        y = round(y1 + dy * t)
        px[x, y] = GROOVE_DARK
        if abs(dx) >= abs(dy):
            if rng.random() > 0.12:
                px[x, y + 1] = GROOVE_MID
            if rng.random() > 0.22:
                px[x, y - 1] = GROOVE_LIGHT
        else:
            if rng.random() > 0.12:
                px[x + 1, y] = GROOVE_MID
            if rng.random() > 0.22:
                px[x - 1, y] = GROOVE_LIGHT


def draw_star_mark(px, cx, cy, left_side, right_side):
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
                px[x, y] = GROOVE_DARK


def paint_unified_clearing(canvas, gx0, gy0, seed=42, trail_pts=None):
    rng = random.Random(seed)
    px = canvas.load()
    w, h = canvas.size
    cell = 32
    gw, gh = 8 * cell, 9 * cell

    # 1. Cỏ rêu tự nhiên tông Ancient Ruins khắp vùng rừng ngoài sân
    for y in range(0, h, 32):
        for x in range(0, w, 32):
            if (gx0 - 32 <= x <= gx0 + gw) and (gy0 - 32 <= y <= gy0 + gh):
                continue
            canvas.alpha_composite(GRASS_TUFT if rng.random() < 0.42 else GRASS_DETAIL, (x, y))

    # Cỏ thấp mọc thành cụm lệch nhau, chừa lề quanh các giao điểm ngoài cùng.
    grass_rng = random.Random(seed + 1000)
    for cell_y in range(0, h, 32):
        for cell_x in range(0, w, 32):
            if grass_rng.random() >= 0.29:
                continue
            tuft = SPRITES[grass_rng.choice(("pa_tuft1", "pa_tuft2"))]
            x = cell_x + grass_rng.randrange(0, 15)
            y = cell_y + grass_rng.randrange(0, 22)
            near_board = (
                x + tuft.width > gx0 - 14 and x < gx0 + gw + 14
                and y + tuft.height > gy0 - 14 and y < gy0 + gh + 14
            )
            if not near_board:
                canvas.alpha_composite(tuft, (x, y))

    # 2. Lối mòn dẫn vào sân (đá cuội / đất nện êm)
    if trail_pts:
        for (px0, py0, rad) in trail_pts:
            for dy in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    tx, ty = px0 + dx, py0 + dy
                    if 0 <= tx < w and 0 <= ty < h:
                        dist = (dx * dx + dy * dy) ** 0.5
                        if dist <= rad - 2 or (dist <= rad and rng.random() < 0.5):
                            px[tx, ty] = DIRT_BASE if rng.random() > 0.3 else DIRT_DARK

    # 3. Mặt sân tàn tích đá cổ pha rêu cỏ hoà quyện tự nhiên (mép rách bất đối xứng)
    for y in range(gy0 - 10, gy0 + gh + 10):
        for x in range(gx0 - 10, gx0 + gw + 10):
            dx = max(gx0 - x, x - (gx0 + gw), 0)
            dy = max(gy0 - y, y - (gy0 + gh), 0)
            edge_dist = max(dx, dy)
            noise = ((x // 8) * 31 + (y // 8) * 17) % 10
            if edge_dist <= 3 or (edge_dist <= 10 and noise < (11 - edge_dist)):
                sr, sg, sb, _ = RUIN_STONE_TILE.getpixel((x % 32, y % 32))
                gr, gg, gb, _ = px[x, y]
                px[x, y] = (int(sr * 0.42 + gr * 0.58), int(sg * 0.42 + gg * 0.58), int(sb * 0.42 + gb * 0.58), 255)

    # 4. Dải Sở Hà - Hán Giới: mép đá cuội so le và nhô nhẹ ra hai bên.
    ry1, ry2 = gy0 + 4 * cell + 2, gy0 + 5 * cell - 2
    rh = ry2 - ry1
    cobble = gl_demo.crop((72, 408, 136, 436)).resize((64, rh), Image.NEAREST)
    left_overhang = (5, 8, 10, 12, 10, 8, 4)
    right_overhang = (4, 7, 10, 11, 12, 9, 5)
    for yy in range(rh):
        left = left_overhang[yy // 4]
        right = right_overhang[yy // 4]
        for xx in range(-left, gw + right):
            sr, sg, sb, sa = cobble.getpixel((xx % cobble.width, yy))
            if sa == 0:
                continue
            gr, gg, gb, _ = px[gx0 + xx, ry1 + yy]
            edge = 0.68 if yy in (0, rh - 1) else 0.85
            if xx < 0 or xx >= gw:
                distance_from_tip = min(xx + left, gw + right - 1 - xx)
                edge *= min(1.0, 0.55 + 0.15 * distance_from_tip)
            px[gx0 + xx, ry1 + yy] = (
                int(sr * edge + gr * (1.0 - edge)),
                int(sg * edge + gg * (1.0 - edge)),
                int(sb * edge + gb * (1.0 - edge)),
                255,
            )

    # 5. Rãnh lưới cờ khắc trên mặt sân
    for r in range(10):
        draw_carved_line(px, gx0, gy0 + r * cell, gx0 + gw, gy0 + r * cell, rng)
    for c in range(9):
        x = gx0 + c * cell
        if c in (0, 8):
            draw_carved_line(px, x, gy0, x, gy0 + gh, rng)
        else:
            draw_carved_line(px, x, gy0, x, gy0 + 4 * cell, rng)
            draw_carved_line(px, x, gy0 + 5 * cell, x, gy0 + gh, rng)

    draw_carved_line(px, gx0 + 3 * cell, gy0, gx0 + 5 * cell, gy0 + 2 * cell, rng)
    draw_carved_line(px, gx0 + 5 * cell, gy0, gx0 + 3 * cell, gy0 + 2 * cell, rng)
    draw_carved_line(px, gx0 + 3 * cell, gy0 + 7 * cell, gx0 + 5 * cell, gy0 + 9 * cell, rng)
    draw_carved_line(px, gx0 + 5 * cell, gy0 + 7 * cell, gx0 + 3 * cell, gy0 + 9 * cell, rng)

    for r, c in [(2, 1), (2, 7), (7, 1), (7, 7), (3, 0), (3, 2), (3, 4), (3, 6), (3, 8), (6, 0), (6, 2), (6, 4), (6, 6), (6, 8)]:
        draw_star_mark(px, gx0 + c * cell, gy0 + r * cell, c > 0, c < 8)


# Each placement is (sprite, horizontal foot center, ground contact Y).
LANDSCAPE = [
    # Northern tree line and shrine approach.
    ("oak", 86, 102), ("ruin_tree_gold", 160, 108), ("pine", 246, 90),
    ("ruin_shrine", 302, 96), ("pa_statue", 382, 98), ("pa_tuft1", 427, 105),
    ("pine", 555, 79), ("oak", 618, 105), ("ruin_tree_gold", 700, 108),
    ("pa_bush_sm", 671, 112), ("rock_lg", 744, 125),
    # Western forest edge and a rest stop beside the path.
    ("pa_tree_lg", 103, 253), ("oak", 190, 186), ("bush", 224, 196),
    ("pa_boulder", 178, 249), ("mush_pair", 185, 267), ("pa_tuft1", 276, 215),
    ("log", 298, 239), ("ruin_pillar", 301, 193),
    ("ruin_fountain", 199, 372), ("pa_bench_h", 274, 386),
    ("gl_campfire", 263, 466), ("log", 204, 467), ("pa_tuft2", 312, 412),
    ("pine", 114, 424), ("ruin_tree_gold", 126, 539), ("bush", 176, 539),
    ("rock_sm", 312, 477), ("pa_sign_e", 422, 510), ("mush_big", 375, 526),
    # Eastern pond, reeds on its banks and rock outcrop.
    ("pa_tree_md", 821, 238), ("oak", 900, 179), ("rock_lg", 660, 184),
    ("mush_big", 695, 219), ("cattail", 669, 258), ("cattail", 731, 329),
    ("cattail", 754, 308), ("pa_tuft2", 645, 330), ("pa_bush_sm", 785, 359),
    ("ruin_block", 814, 430), ("pine", 698, 454), ("mush_pair", 650, 459),
    ("oak", 737, 519), ("pa_bush_lg", 773, 525), ("pa_tree_lg", 874, 563),
    ("gl_flower", 651, 490), ("pa_pebble1", 570, 472), ("pa_tuft1", 543, 505),
    # Close to the clearing, with a break at the southern path.
    ("pine", 438, 122), ("bush", 478, 120), ("pa_bush_sm", 581, 121),
    ("oak", 297, 299), ("small_bush", 326, 305), ("pine", 309, 369),
    ("bush", 278, 506), ("pa_bush_lg", 363, 490), ("pine", 571, 550),
    ("bush", 493, 486), ("small_bush", 536, 493),
    ("oak", 659, 216), ("small_bush", 633, 231),
    ("pine", 647, 356), ("bush", 657, 391), ("pa_bush_sm", 646, 423),
]

PORTRAIT = [
    ("oak", 40, 112), ("ruin_shrine", 123, 103), ("pa_statue", 190, 112),
    ("ruin_tree_gold", 303, 105), ("pine", 377, 111),
    ("pa_bush_sm", 341, 112), ("rock_sm", 240, 106),
    # Keep the narrow sides passable and reserve the central approach.
    ("pine", 33, 211), ("rock_lg", 44, 238), ("mush_pair", 247, 123),
    ("pa_sign_e", 27, 326), ("pa_tuft1", 38, 346), ("bush", 33, 395),
    ("pine", 415, 174), ("pa_rune_med", 390, 223), ("rock_sm", 437, 268),
    ("pa_tuft2", 398, 314), ("small_bush", 415, 375), ("mush_big", 301, 492), ("gl_flower", 280, 520),
    ("oak", 42, 502), ("gl_campfire", 129, 535), ("log", 67, 532),
    ("rock_sm", 161, 494), ("pa_tuft2", 197, 518),
    ("cattail", 329, 498), ("cattail", 390, 558), ("small_bush", 416, 531),
    ("bush", 256, 116), ("small_bush", 72, 130),
    ("oak", 45, 292), ("bush", 63, 337),
    ("oak", 407, 317), ("bush", 390, 347), ("pine", 398, 442),
    ("pa_bush_sm", 157, 482), ("bush", 284, 474), ("pine", 296, 542),
]

SWAY_NAMES = {
    "oak", "pine", "ruin_tree_gold", "bush", "small_bush", "pa_tree_lg",
    "pa_tree_md", "pa_bush_lg", "pa_bush_sm", "pa_tuft1", "pa_tuft2", "cattail",
    "gl_flower", "mush_big", "mush_pair",
}


# The forest atlas supplies aligned shadow-free versions. Other atlases encode
# their cast shadows as translucent pixels and the plants as opaque pixels.
UNSHADOWED_FOREST = {
    "oak": (88, 143, 158, 241),
    "pine": (211, 163, 249, 237),
    "bush": (13, 35, 48, 62),
    "small_bush": (136, 41, 152, 55),
    "mush_pair": (170, 42, 183, 55),
    "mush_big": (203, 40, 216, 54),
}
TRANSLUCENT_SHADOWS = {"ruin_tree_gold", "pa_tree_lg", "pa_tree_md", "pa_bush_lg", "pa_bush_sm", "gl_flower"}


def split_plant(name):
    source = SPRITES[name]
    if name in UNSHADOWED_FOREST:
        plant = ff_decor.crop(UNSHADOWED_FOREST[name])
    elif name in TRANSLUCENT_SHADOWS:
        plant = source.copy()
        plant.putalpha(source.getchannel("A").point(lambda alpha: alpha if alpha >= 128 else 0))
    else:
        return source, None
    ground = source.copy()
    ground.putalpha(ImageChops.subtract(source.getchannel("A"), plant.getchannel("A")))
    return plant, ground


def draw_contact_shadow(plant, root_x, bottom):
    shadow = Image.new("RGBA", plant.size)
    width, height = plant.size
    radius = max(3, min(width // 3, 24))
    top = max(0, bottom - max(3, min(height // 4, 9)))
    left = max(0, int(root_x) - radius)
    right = min(width - 1, int(root_x) + radius + max(1, radius // 4))
    ImageDraw.Draw(shadow).ellipse(
        (left, top, right, min(height - 1, bottom + 2)), fill=(33, 46, 23, 106)
    )
    return shadow


def plant_hit_shape(plant):
    # Sample the visible silhouette, without transparent padding or the ground shadow.
    alpha = plant.getchannel("A").point(lambda value: 255 if value >= 128 else 0)
    _, top, _, bottom = alpha.getbbox()
    left_edge, right_edge = [], []
    for y in range(top, bottom, 3):
        row_end = min(y + 3, bottom)
        bounds = alpha.crop((0, y, plant.width, row_end)).getbbox()
        if bounds:
            left_edge.extend(((bounds[0], y), (bounds[0], row_end)))
            right_edge.extend(((bounds[2], y), (bounds[2], row_end)))
    points = left_edge + list(reversed(right_edge))
    return "polygon(" + ", ".join(f"{x / plant.width:.1%} {y / plant.height:.1%}" for x, y in points) + ")"


def build_scene(filename, size, grid, trail, pond, placements, seed):
    canvas = Image.new("RGBA", size, GRASS_COLOR)
    gx, gy = grid
    paint_unified_clearing(canvas, gx, gy, seed=seed, trail_pts=trail)
    px, py, pond_size = pond
    canvas.alpha_composite(SPRITES["pond"].resize((pond_size, pond_size), Image.NEAREST), (px, py))
    canvas.alpha_composite(SPRITES["lily"], (px + pond_size // 3, py + pond_size // 3))

    # Test opaque pixels, including a sway margin, against the playing area.
    scene_props = []
    for name, foot_x, foot_y in placements:
        sprite = SPRITES[name]
        mask = sprite.getchannel("A").point(lambda alpha: 255 if alpha > 24 else 0)
        left, top, right, bottom = mask.getbbox()
        x = foot_x - (left + right) // 2
        y = foot_y - bottom
        margin = 14 if name in SWAY_NAMES else 10
        clearance = (gx - margin - x, gy - margin - y, gx + 8 * 32 + margin - x, gy + 9 * 32 + margin - y)
        if mask.crop(clearance).getbbox():
            raise ValueError(f"{filename}: {name} near ({foot_x}, {foot_y}) crosses the playing area")
        plant, ground = split_plant(name)
        body_alpha = plant.getchannel("A")
        body_bottom = body_alpha.getbbox()[3]
        root_left, _, root_right, _ = body_alpha.crop((0, max(0, body_bottom - 3), sprite.width, body_bottom)).getbbox()
        root_x = (root_left + root_right) / 2
        if ground:
            canvas.alpha_composite(ground, (x, y))
        if name in SWAY_NAMES:
            canvas.alpha_composite(draw_contact_shadow(plant, root_x, body_bottom), (x, y))
        scene_props.append([name, x, y, sprite.width, sprite.height, y + body_bottom,
                            name in SWAY_NAMES, root_x, body_bottom])

    canvas.save(os.path.join(OUT_DIR, filename), optimize=True)
    return sorted(scene_props, key=lambda prop: prop[5])


def save_campfire_animation(fx_dir):
    width, height = 16, 24
    sheet = Image.new("RGBA", (width * 6, height))
    tips = [(7, 4), (9, 3), (10, 6), (8, 2), (6, 5), (7, 6)]
    for index, (tip_x, tip_y) in enumerate(tips):
        frame = Image.new("RGBA", (width, height))
        flame = ImageDraw.Draw(frame)
        flame.polygon([(3, 22), (3, 17), (5, 15), (4, 12), (6, 13),
                       (tip_x - 1, tip_y + 4), (tip_x, tip_y),
                       (tip_x + 2, tip_y + 6), (9, 15), (12, 12),
                       (11, 17), (13, 19), (12, 22), (9, 23), (5, 23)],
                      fill="#d7ab32")
        flame.polygon([(4, 21), (5, 17), (7, 16), (tip_x, tip_y + 3),
                       (tip_x + 1, tip_y + 7), (8, 16), (10, 17),
                       (11, 15), (12, 21), (9, 23), (5, 22)],
                      fill="#f5da3d")
        flame.polygon([(5, 21), (7, 18), (8, 13 + index % 3),
                       (9, 18), (11, 20), (10, 22), (6, 23)], fill="#ffff8b")
        flame.line([(7, 22), (8, 18), (9, 22)], fill="#fffbd0")
        sheet.alpha_composite(frame, (index * width, 0))
    sheet.save(os.path.join(fx_dir, "campfire-flame.png"), optimize=True)


def main():
    landscape = build_scene(
        "glade.png", (960, 576), (352, 144),
        [(485 - i * 8, 575 - i * 8, 14) for i in range(19)],
        (664, 232, 96), LANDSCAPE, 901,
    )
    portrait = build_scene(
        "glade-portrait.png", (448, 576), (96, 144),
        [(224, 575 - i * 8, 12) for i in range(18)],
        (336, 471, 80), PORTRAIT, 902,
    )
    fx_dir = os.path.join(OUT_DIR, "fx")
    os.makedirs(fx_dir, exist_ok=True)
    save_campfire_animation(fx_dir)
    plant_hits = {}
    for name in sorted({entry[0] for entry in landscape + portrait}):
        plant, _ = split_plant(name)
        plant.save(os.path.join(fx_dir, f"{name}.png"), optimize=True)
        if name in SWAY_NAMES:
            plant_hits[name] = plant_hit_shape(plant)
    manifest = os.path.join(ROOT, "web/js/forest-scene.js")
    with open(manifest, "w", encoding="utf-8") as file:
        file.write("// Generated by scripts/build_forest_glade.py.\n")
        file.write("window.XiangqiForestScene = ")
        file.write("{\n")
        for name, placements in (("landscape", landscape), ("portrait", portrait)):
            file.write(f"  {name}: [\n")
            for placement in placements:
                file.write(f"    {json.dumps(placement)},\n")
            file.write("  ],\n")
        file.write(f"  plantHits: {json.dumps(plant_hits)},\n")
        file.write("};\n")


if __name__ == "__main__":
    main()
