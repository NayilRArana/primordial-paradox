"""verify_assets.py: decode the generated CHR + nametable back into a title screen
and check the logo round-trips correctly. Runs locally with the same python/PIL
that generated the assets; no cc65 or emulator needed."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
LOGO = os.path.join(REPO, "game", "sprites_src", "title", "spr_pp_title_logo.png")

# Colour map back from 2-bit index to RGB (for the screen render only).
IDX_RGB = {0: (0x00, 0x40, 0x58), 1: (0, 0, 0), 2: (0x7C, 0x7C, 0x7C), 3: (0xF8, 0xB8, 0x00)}


def decode_chr(path):
    data = open(path, "rb").read()
    tiles = []
    for i in range(len(data) // 16):
        tile = [[0] * 8 for _ in range(8)]
        for y in range(8):
            p0 = data[i * 16 + y]
            p1 = data[i * 16 + 8 + y]
            for x in range(8):
                bit = 7 - x
                tile[y][x] = ((p0 >> bit) & 1) | (((p1 >> bit) & 1) << 1)
        tiles.append(tile)
    return tiles


def main():
    tiles = decode_chr(os.path.join(HERE, "assets.chr"))
    assert len(tiles) >= 225, "expected 512 tiles"
    nt = open(os.path.join(HERE, "nametable.bin"), "rb").read()
    assert len(nt) == 1024

    # Reconstruct the 256x240 screen.
    img = Image.new("RGB", (256, 240))
    px = img.load()
    for ty in range(30):
        for tx in range(32):
            idx = nt[ty * 32 + tx]
            tile = tiles[idx]
            for y in range(8):
                for x in range(8):
                    px[tx * 8 + x, ty * 8 + y] = IDX_RGB[tile[y][x]]

    # The logo should be centred at x0=2 tiles (16 px), y0=11 tiles (88 px).
    logo = Image.open(LOGO).convert("RGBA").crop((0, 0, 224, 64))
    lpx = logo.load()
    mismatches = 0
    for y in range(64):
        for x in range(224):
            r, g, b, a = lpx[x, y]
            want = None
            if a:
                want = {(0, 0, 0): 1, (0x7C, 0x7C, 0x7C): 2, (0xF8, 0xB8, 0x00): 3}.get((r, g, b), 1)
            got = px[16 + x, 88 + y]
            got_idx = {v: k for k, v in IDX_RGB.items()}[got]
            if (want is None and got_idx != 0) or (want is not None and got_idx != want):
                mismatches += 1
    print("logo round-trip mismatched pixels: %d" % mismatches)
    print("CHR tiles:", len(tiles), "non-zero tile count:", sum(1 for t in tiles if any(any(row) for row in t)))
    out = os.path.join(HERE, "_verify_title.png")
    img.save(out)
    print("reconstructed title screen saved to", out)
    print("OK" if mismatches == 0 else "MISMATCH")


if __name__ == "__main__":
    main()
