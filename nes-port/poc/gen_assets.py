"""gen_assets.py: build the PoC title-screen assets from Primordial Paradox's own title tiles.

Reads game/sprites_src/title/spr_pp_title_logo.png (frame 0, 224x64, 3 colours) and writes the
four binaries the NES ROM needs:

  assets.chr     8 KB CHR-ROM: tile 0 blank, tiles 1..224 the logo, left to right, top to bottom
  nametable.bin  1 KB: 960-byte nametable with the logo centred, then a 64-byte all-zero attribute
                  table (every 16x16 area uses background palette 0, which is all the logo needs)
  palette.bin    32 bytes: PPU palette. BG palette 0 = navy backdrop $0C, black $0F, grey $00, gold $28
  header.bin     16 bytes: iNES header, NROM-128, mapper 0, horizontal mirroring

Colour map (the logo's three opaque colours, from data/nes_palette.json):
  transparent      -> 0  (backdrop, navy $0C)
  #000000          -> 1  (black outline,  $0F)
  #7c7c7c          -> 2  (grey fill,      $00)
  #f8b800          -> 3  (gold accent,    $28)
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
LOGO = os.path.join(REPO, "game", "sprites_src", "title", "spr_pp_title_logo.png")

LOGO_W = 224
LOGO_H = 64
LOGO_TILES_X = LOGO_W // 8  # 28
LOGO_TILES_Y = LOGO_H // 8  # 8

NT_W = 32
NT_H = 30

# RGB -> 2-bit palette index (background palette 0).
MAP = {
    (0x7C, 0x7C, 0x7C): 2,  # grey
    (0xF8, 0xB8, 0x00): 3,  # gold
    (0x00, 0x00, 0x00): 1,  # black
}


def colour_index(rgba):
    r, g, b, a = rgba
    if a == 0:
        return 0
    rgb = (r, g, b)
    if rgb in MAP:
        return MAP[rgb]
    # Any stray colour becomes the closest known: black for near-black, else grey.
    if r < 40 and g < 40 and b < 40:
        return 1
    if r > 200 and g > 160 and b < 90:
        return 3
    return 2


def build_chr(logo):
    px = logo.load()
    out = bytearray(8 * 1024)  # 512 tiles * 16 bytes = 8 KB
    for ty in range(LOGO_TILES_Y):
        for tx in range(LOGO_TILES_X):
            index = ty * LOGO_TILES_X + tx + 1  # tile 0 is blank
            base = index * 16
            for y in range(8):
                plane0 = 0
                plane1 = 0
                for x in range(8):
                    c = colour_index(px[tx * 8 + x, ty * 8 + y])
                    bit = 7 - x
                    if c & 1:
                        plane0 |= 1 << bit
                    if c & 2:
                        plane1 |= 1 << bit
                out[base + y] = plane0
                out[base + 8 + y] = plane1
    return bytes(out)


def build_nametable():
    # Place the 28x8 logo centred: x0 = 2, y0 = 11.
    x0 = (NT_W - LOGO_TILES_X) // 2  # 2
    y0 = (NT_H - LOGO_TILES_Y) // 2  # 11
    nt = bytearray(NT_W * NT_H)
    for ty in range(LOGO_TILES_Y):
        for tx in range(LOGO_TILES_X):
            nt[(y0 + ty) * NT_W + (x0 + tx)] = ty * LOGO_TILES_X + tx + 1
    attr = bytearray(64)  # all background palette 0 -> all zero
    return bytes(nt) + bytes(attr)


def build_palette():
    # 32 bytes: 8 palettes x 4 entries. Only background palette 0 matters for this screen.
    pal = bytearray(32)
    pal[0] = 0x0C  # navy backdrop
    pal[1] = 0x0F  # black
    pal[2] = 0x00  # grey
    pal[3] = 0x28  # gold
    # Fill the unused palettes with a sane value. Every 4th entry ($3F04, $3F08,
    # $3F0C, ...) mirrors the backdrop $3F00, so it must stay navy or the write
    # would silently repaint the backdrop black.
    for i in range(4, 32):
        pal[i] = 0x0C if (i % 4 == 0) else 0x0F
    return bytes(pal)


def build_header():
    # iNES: NROM-128, mapper 0, 1 PRG bank (16 KB), 1 CHR bank (8 KB), horizontal mirroring.
    hdr = bytearray(16)
    hdr[0:4] = b"NES\x1A"
    hdr[4] = 1  # PRG-ROM banks (16 KB each)
    hdr[5] = 1  # CHR-ROM banks (8 KB each)
    hdr[6] = 0  # horizontal mirroring, mapper low nibble 0
    hdr[7] = 0  # iNES 1.0, mapper high nibble 0
    hdr[8] = 0  # PRG-RAM 0
    hdr[9] = 0  # NTSC
    return bytes(hdr)


def main():
    logo = Image.open(LOGO).convert("RGBA")
    if logo.width != 448 or logo.height != 64:
        raise SystemExit("unexpected logo size %dx%d" % (logo.width, logo.height))
    logo0 = logo.crop((0, 0, LOGO_W, LOGO_H))

    for name, data in (
        ("assets.chr", build_chr(logo0)),
        ("nametable.bin", build_nametable()),
        ("palette.bin", build_palette()),
        ("header.bin", build_header()),
    ):
        path = os.path.join(HERE, name)
        with open(path, "wb") as fh:
            fh.write(data)
        print("wrote %s (%d bytes)" % (name, len(data)))

    # Sanity: report the logo's colour usage so the map can be eyeballed.
    px = logo0.load()
    from collections import Counter
    counts = Counter()
    for y in range(LOGO_H):
        for x in range(LOGO_W):
            r, g, b, a = px[x, y]
            if a:
                counts[(r, g, b)] += 1
    print("logo frame 0 colours:", ["#%02x%02x%02x:%d" % (c[0], c[1], c[2], n) for c, n in counts.most_common()])


if __name__ == "__main__":
    main()
