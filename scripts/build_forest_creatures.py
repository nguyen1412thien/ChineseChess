#!/usr/bin/env python3
"""Generate 16x16 pixel-art forest creatures for ambient map life."""

from pathlib import Path
from PIL import Image

FX_DIR = Path(__file__).resolve().parent.parent / "web" / "assets" / "forest" / "fx"


def draw_grid(grid: list[str], palette: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(grid)
    w = len(grid[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in palette:
                px[x, y] = palette[ch]
    return im


def build_butterfly(wing_main: tuple[int, int, int, int], wing_hi: tuple[int, int, int, int]) -> Image.Image:
    grid = [
        "................",
        "................",
        "..OO........OO..",
        ".OYYO......OYYO.",
        ".OYYYO.OO.OYYYO.",
        ".OYYYYOOOOYYYYO.",
        "..OYYYOYYOYYYO..",
        "...OO.OYYO.OO...",
        "..OYYYOYYOYYYO..",
        ".OYYYYOOOOYYYYO.",
        ".OYYO..OO..OYYO.",
        "..OO...OO...OO..",
        "................",
        "................",
        "................",
        "................",
    ]
    # Replace upper-left highlights with wing_hi
    grid_hi = list(grid)
    grid_hi[3] = ".OHHO......OHHO."
    grid_hi[4] = ".OHYYO.OO.OHYYO."
    return draw_grid(
        grid_hi,
        {
            "O": (26, 20, 14, 255),
            "Y": wing_main,
            "H": wing_hi,
        },
    )


def build_frog() -> Image.Image:
    grid = [
        "................",
        "................",
        "....OO....OO....",
        "...OEEO..OEEO...",
        "...OEOOOOOOEO...",
        "..OGGGGGGGGGGO..",
        "..OGGGGGGGGGGO..",
        ".OGGLLLLLLLLGGO.",
        ".OGGLLLLLLLLGGO.",
        ".OGGGGGGGGGGGGO.",
        "..OOGGGGGGGGOO..",
        ".OGGOOOOOOOOGGO.",
        ".OOOO......OOOO.",
        "................",
        "................",
        "................",
    ]
    return draw_grid(
        grid,
        {
            "O": (18, 28, 12, 255),
            "G": (96, 152, 54, 255),
            "L": (158, 202, 88, 255),
            "E": (245, 240, 195, 255),
        },
    )


def build_bird() -> Image.Image:
    grid = [
        "................",
        "................",
        "......OOOO......",
        ".....OBBBBO.....",
        "....OBBEBBOO....",
        "...YYBBBBBBBO...",
        "....OBBBRRRRO...",
        "...OBBBRRRRRRO..",
        "...OBBBRRRRRRO..",
        "....OBBBRRRRO...",
        ".....OOOOOOO....",
        "......O...O.....",
        ".....OO..OO.....",
        "................",
        "................",
        "................",
    ]
    return draw_grid(
        grid,
        {
            "O": (26, 18, 12, 255),
            "B": (132, 88, 54, 255),
            "R": (214, 102, 64, 255),
            "E": (250, 245, 230, 255),
            "Y": (238, 186, 62, 255),
        },
    )


def build_rabbit() -> Image.Image:
    grid = [
        "................",
        "....OO....OO....",
        "....OWO..OWO....",
        "....OPO..OPO....",
        "....OWO..OWO....",
        "....OWOOOOOWO...",
        "...OWWWWWWWWWO..",
        "...OWEWWEWWWWO..",
        "...OWWWWPWWWWO..",
        "..OOWWWWWWWWWO..",
        ".OWWWWWWWWWWWO..",
        ".OWWWWWWWWWWWOO.",
        "..OOWWWWWWWWO...",
        "...OOOO..OOOO...",
        "................",
        "................",
    ]
    return draw_grid(
        grid,
        {
            "O": (34, 28, 22, 255),
            "W": (242, 236, 222, 255),
            "P": (228, 162, 166, 255),
            "E": (28, 22, 18, 255),
        },
    )


def main() -> None:
    FX_DIR.mkdir(parents=True, exist_ok=True)
    build_butterfly((242, 188, 54, 255), (255, 236, 148, 255)).save(FX_DIR / "butterfly_gold.png")
    build_butterfly((92, 192, 242, 255), (186, 238, 255, 255)).save(FX_DIR / "butterfly_blue.png")
    build_frog().save(FX_DIR / "frog.png")
    build_bird().save(FX_DIR / "bird.png")
    build_rabbit().save(FX_DIR / "rabbit.png")
    print(f"Generated creature sprites in {FX_DIR}")


if __name__ == "__main__":
    main()
