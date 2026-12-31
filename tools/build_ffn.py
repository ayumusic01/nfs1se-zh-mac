#!/usr/bin/env python3
"""Build a CJK-capable FNTF font: original graver18 ASCII glyphs + rasterised CJK glyphs."""
import struct, sys, os

from paths import CD
ORIG = os.path.join(CD, 'FRONTEND/ART/FONTS/GRAVER18.FFN')
LINE_HEIGHT = 24
ATLAS_W = 1024

def u16(b, o): return struct.unpack_from('<H', b, o)[0]
def u32(b, o): return struct.unpack_from('<I', b, o)[0]

def load_orig():
    d = open(ORIG, 'rb').read()
    n = u16(d, 0x0A)
    ao = u32(d, 0x1C)
    aw, ah = u16(d, ao + 4), u16(d, ao + 6)
    atlas = d[ao + 16:]
    glyphs = []
    for i in range(n):
        code, w, h, ax, ay, adv, xo, yo = struct.unpack_from('<HBBHHBbb', d, 32 + 11 * i)
        pix = []
        for y in range(h):
            for x in range(w):
                p = (ay + y) * aw + (ax + x)
                b = atlas[p // 2]
                pix.append((b >> 4) if (p & 1) == 0 else (b & 0xF))
        glyphs.append(dict(code=code, w=w, h=h, adv=adv, xo=xo, yo=yo, pix=pix))
    return glyphs

def load_cjk(path):
    d = open(path, 'rb').read()
    glyphs = []
    pos = 0
    while pos + 4 <= len(d):
        code, w, h = struct.unpack_from('<HBB', d, pos)
        pos += 4
        pix = list(d[pos:pos + w * h])
        pos += w * h
        adv = 18
        xo = (18 - w) // 2
        # Match graver18 caps (y_offset 6..18): Chinese body ~16 px, centre on y=12
        yo = 4 + (16 - h) // 2
        if yo < 0: yo = 0
        glyphs.append(dict(code=code, w=w, h=h, adv=adv, xo=xo, yo=yo, pix=pix))
    return glyphs

def build(glyphs, out_path):
    # Sort by code, deduplicate (CJK entries replace any original code)
    by_code = {}
    for g in glyphs:
        by_code[g['code']] = g
    records = [by_code[c] for c in sorted(by_code)]
    assert len(records) < 65535

    # Pack atlas rows with 1px padding
    x = y = 0
    row_h = 0
    placements = []
    for g in records:
        w, h = max(g['w'], 1), max(g['h'], 1)
        if x + w + 1 > ATLAS_W:
            x = 0
            y += row_h + 1
            row_h = 0
        g['ax'], g['ay'] = x, y
        placements.append(g)
        x += w + 1
        if h > row_h: row_h = h
    atlas_h = y + row_h + 2
    atlas = bytearray(((ATLAS_W * atlas_h + 1) // 2))
    for g in placements:
        for j in range(g['h']):
            for i in range(g['w']):
                p = (g['ay'] + j) * ATLAS_W + (g['ax'] + i)
                lvl = g['pix'][j * g['w'] + i] & 0xF
                if p & 1:
                    atlas[p // 2] = (atlas[p // 2] & 0xF0) | lvl
                else:
                    atlas[p // 2] = (atlas[p // 2] & 0x0F) | (lvl << 4)

    records_bytes = bytearray()
    for g in records:
        records_bytes += struct.pack('<HBBHHBbb', g['code'], g['w'], g['h'],
                                     g['ax'], g['ay'], g['adv'], g['xo'], g['yo'])
    atlas_header = struct.pack('<BBBBHHII', 0x7A, 0, 0, 0, ATLAS_W, atlas_h, 0, 0)
    atlas_at = 0x20 + len(records_bytes)
    file_size = atlas_at + len(atlas_header) + len(atlas)
    header = bytearray(0x20)
    header[0:4] = b'FNTF'
    struct.pack_into('<I', header, 4, file_size)
    struct.pack_into('<H', header, 8, 100)
    struct.pack_into('<H', header, 10, len(records))
    struct.pack_into('<H', header, 0x12, LINE_HEIGHT)
    struct.pack_into('<I', header, 0x1C, atlas_at)
    with open(out_path, 'wb') as f:
        f.write(header + records_bytes + atlas_header + atlas)
    print(f'built {out_path}: {len(records)} glyphs, atlas {ATLAS_W}x{atlas_h}, {file_size} bytes')

if __name__ == '__main__':
    glyphs = load_orig()
    if len(sys.argv) > 2:
        cjk = load_cjk(sys.argv[1])
        print(f'original {len(glyphs)} glyphs, CJK {len(cjk)} glyphs')
        glyphs += cjk
    build(glyphs, sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
