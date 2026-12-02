#!/usr/bin/env python3
"""Generate thick 2.5D pixel-art piece sprites and grounded shadows for the Forest theme."""

from pathlib import Path
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent.parent / "web" / "assets" / "forest"


def build_stump() -> tuple[Image.Image, Image.Image]:
    """Build 32x32 thick 2.5D wooden stump piece + separate grounded shadow."""
    w, h = 32, 32
    body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = body.load()
    spx = shadow.load()

    outline = (28, 16, 10, 255)
    top_hi = (242, 198, 128, 255)
    top_base = (218, 164, 92, 255)
    top_mid = (198, 140, 72, 255)
    top_ring = (176, 118, 56, 255)
    bevel_lt = (248, 214, 152, 255)
    bevel_rt = (162, 106, 48, 255)

    bark_lit = (154, 94, 44, 255)
    bark_mid = (118, 68, 30, 255)
    bark_dark = (84, 46, 20, 255)
    bark_shd = (58, 32, 14, 255)
    ao_base = (38, 20, 10, 255)

    cx = 15.5
    top_cy = 13.0
    rx = 11.2
    ry = 7.4
    wall_h = 6  # balanced 2.5D front cylinder wall (~24% height)

    # First pass: determine solid silhouette mask (top ellipse + extruded cylinder wall)
    mask = [[0] * w for _ in range(h)]  # 0=empty, 1=top, 2=wall
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy_top = (y - top_cy) / ry
            if dx * dx + dy_top * dy_top <= 1.0:
                mask[y][x] = 1

    # Extrude downward from bottom half of top ellipse to form thick 2.5D cylinder
    for x in range(w):
        top_ys = [y for y in range(h) if mask[y][x] == 1]
        if not top_ys:
            continue
        bottom_top = max(top_ys)
        for dy in range(1, wall_h + 1):
            ny = bottom_top + dy
            if 0 <= ny < h and mask[ny][x] == 0:
                mask[ny][x] = 2

    # Outline around the solid mask
    solid = [[mask[y][x] > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not solid[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not solid[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = outline
                continue

            if mask[y][x] == 1:
                # Top cut wood face with subtle concentric rings & top-left lighting
                dx = (x - cx) / rx
                dy = (y - top_cy) / ry
                dist = (dx * dx + dy * dy) ** 0.5
                light = -0.6 * dx - 0.8 * dy
                if dist > 0.82:
                    px[x, y] = bevel_lt if light > 0 else bevel_rt
                elif 0.55 < dist < 0.66 or 0.25 < dist < 0.34:
                    px[x, y] = top_ring
                elif light > 0.35:
                    px[x, y] = top_hi
                elif light < -0.35:
                    px[x, y] = top_mid
                else:
                    px[x, y] = top_base
            else:
                # Thick cylindrical bark wall with vertical ridges + left-to-right shading
                nx = (x - cx) / rx
                # Find distance from bottom edge for contact AO
                below_empty = y + 1 >= h or not solid[y + 1][x]
                below2_empty = y + 2 >= h or not solid[y + 2][x]
                ridge = ((x * 3 + (y // 3)) % 5 == 0)
                if below_empty or below2_empty:
                    px[x, y] = ao_base
                elif nx < -0.35:
                    px[x, y] = bark_mid if ridge else bark_lit
                elif nx < 0.25:
                    px[x, y] = bark_dark if ridge else bark_mid
                elif nx < 0.65:
                    px[x, y] = bark_shd if ridge else bark_dark
                else:
                    px[x, y] = bark_shd

    # Grounded pixel-art shadow (shifted slightly bottom-right to match top-left light)
    sc = (14, 22, 8, 145)
    scx, scy, srx, sry = 17.0, 23.8, 11.8, 5.0
    for y in range(h):
        for x in range(w):
            dx = (x - scx) / srx
            dy = (y - scy) / sry
            if dx * dx + dy * dy <= 1.0:
                spx[x, y] = sc

    return body, shadow


def build_moss_stone() -> tuple[Image.Image, Image.Image]:
    """Build 32x32 thick 2.5D beveled mossy stone piece + separate grounded shadow."""
    w, h = 32, 32
    body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = body.load()
    spx = shadow.load()

    outline = (15, 22, 16, 255)
    top_hi = (128, 148, 118, 255)
    top_base = (84, 102, 82, 255)
    top_mid = (68, 84, 68, 255)
    bevel_lt = (152, 174, 134, 255)
    bevel_rt = (52, 66, 54, 255)

    wall_lit = (66, 82, 66, 255)
    wall_mid = (48, 62, 50, 255)
    wall_dark = (34, 45, 36, 255)
    wall_shd = (24, 32, 26, 255)
    moss_lt = (124, 166, 56, 255)
    moss_dk = (84, 122, 38, 255)

    cx = 15.5
    top_cy = 13.0
    rx = 11.2
    ry = 7.4
    wall_h = 6

    # Octagonal/chamfered stone mask
    mask = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dx = abs(x - cx) / rx
            dy = abs(y - top_cy) / ry
            # Superellipse / chamfered octagon feel for chiseled stone
            if (dx ** 2.3 + dy ** 2.3) <= 1.0:
                mask[y][x] = 1

    for x in range(w):
        top_ys = [y for y in range(h) if mask[y][x] == 1]
        if not top_ys:
            continue
        bottom_top = max(top_ys)
        for dy in range(1, wall_h + 1):
            ny = bottom_top + dy
            if 0 <= ny < h and mask[ny][x] == 0:
                mask[ny][x] = 2

    solid = [[mask[y][x] > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not solid[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not solid[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = outline
                continue

            if mask[y][x] == 1:
                dx = (x - cx) / rx
                dy = (y - top_cy) / ry
                dist = (abs(dx) ** 2.3 + abs(dy) ** 2.3) ** 0.43
                light = -0.6 * dx - 0.8 * dy
                # Small moss patch on bottom-left of top face
                if -0.78 < dx < -0.35 and 0.32 < dy < 0.78:
                    px[x, y] = moss_lt if (x + y) % 2 == 0 else moss_dk
                elif dist > 0.82:
                    px[x, y] = bevel_lt if light > 0 else bevel_rt
                elif light > 0.35:
                    px[x, y] = top_hi
                elif light < -0.35:
                    px[x, y] = top_mid
                else:
                    px[x, y] = top_base
            else:
                nx = (x - cx) / rx
                below2_empty = y + 2 >= h or not solid[y + 2][x]
                crag = ((x * 5 + y * 2) % 7 == 0)
                # Moss tuft clinging to front-left stone ledge
                if -0.75 < nx < -0.2 and not below2_empty and (x + y) % 3 == 0:
                    px[x, y] = moss_dk if crag else moss_lt
                elif below2_empty:
                    px[x, y] = wall_shd
                elif nx < -0.3:
                    px[x, y] = wall_mid if crag else wall_lit
                elif nx < 0.25:
                    px[x, y] = wall_dark if crag else wall_mid
                elif nx < 0.65:
                    px[x, y] = wall_shd if crag else wall_dark
                else:
                    px[x, y] = wall_shd

    sc = (14, 22, 8, 145)
    scx, scy, srx, sry = 17.0, 23.8, 11.8, 5.0
    for y in range(h):
        for x in range(w):
            dx = (x - scx) / srx
            dy = (y - scy) / sry
            if dx * dx + dy * dy <= 1.0:
                spx[x, y] = sc

    return body, shadow


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stump, stump_sh = build_stump()
    stone, stone_sh = build_moss_stone()
    stump.save(OUT_DIR / "stump.png")
    stump_sh.save(OUT_DIR / "stump-shadow.png")
    stone.save(OUT_DIR / "moss-stone.png")
    stone_sh.save(OUT_DIR / "moss-stone-shadow.png")
    print(f"Generated 32x32 2.5D sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
