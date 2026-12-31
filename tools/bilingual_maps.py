#!/usr/bin/env python3
"""Borderless bilingual captions for CHECK/*.QFS track-map bitmaps.

Unlike the 640x480 bgnd banks, a map bank holds one paletted bitmap (e.g. 318x447
tag 0000). Every original pixel is kept; Chinese captions are drawn in nearby free
gaps in the same colour as the English label, with a 1px dark outline/shadow.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_bilingual_qfs as B

WORK = B.WORK
W_C = (238, 232, 218)
Y_C = (255, 204, 48)
R_C = (255, 90, 90)


def cap(bbox, zh, kind='white', place=None):
    """bbox=(x0,x1,y0,y1) of the English ink; place defaults to below (above near bottom)."""
    col = {'white': W_C, 'yellow': Y_C, 'red': R_C}[kind]
    size = 10 if kind != 'red' else 9
    return dict(bbox=bbox, zh=zh, col=col, size=size, place=place, kind=kind)


# Each entry: (x0, x1, y0, y1, 中文, 颜色类别, 可选位置)
MAP_SPECS = {
    'AL1': [
        ((18, 106, 8, 16), '检查点', 'red'),
        ((127, 293, 78, 86), '山间铁路公司', 'white', 'above'),
        ((138, 230, 198, 209), '赛段', 'yellow'),
        ((50, 244, 362, 370), '麦克拉根农场', 'white', 'above'),
        ((28, 73, 417, 423), '起点', 'red', 'above'),
    ],
    'AL2': [
        ((87, 175, 34, 42), '检查点', 'red'),
        ((27, 119, 95, 105), '赛段', 'yellow'),
        ((10, 78, 225, 233), '水晶湖', 'white'),
        ((136, 181, 383, 389), '起点', 'red', 'above'),
    ],
    'AL3': [
        ((207, 258, 39, 47), '终点', 'red'),
        ((38, 130, 126, 137), '赛段', 'yellow'),
        ((85, 213, 242, 270), '金角国家公园', 'white', 'below'),
        ((206, 251, 363, 371), '起点', 'red', 'below'),
    ],
    'CL1': [
        ((99, 187, 81, 89), '检查点', 'red'),
        ((27, 69, 183, 192), '赛段', 'yellow'),
        ((118, 166, 210, 218), '最后的度假村', 'white'),
        ((224, 271, 257, 267), '赛段', 'yellow'),
        ((23, 68, 277, 283), '起点', 'red', 'below'),
    ],
    'CL2': [
        ((92, 180, 4, 12), '检查点', 'red'),
        ((126, 181, 214, 222), '热风谷', 'white'),
    ],
    'CL3': [
        ((143, 198, 14, 22), '灯塔角', 'white'),
        ((4, 65, 66, 74), '终点', 'red'),
        ((122, 214, 94, 107), '赛段', 'yellow'),
        ((148, 203, 182, 190), '黑暗森林', 'white'),
        ((87, 132, 274, 280), '起点', 'red', 'below'),
    ],
    'CY1': [
        ((19, 107, 11, 19), '检查点', 'red'),
        ((217, 293, 87, 95), '研究所', 'white'),
        ((21, 113, 187, 198), '赛段', 'yellow'),
        ((182, 227, 391, 397), '起点', 'red', 'above'),
    ],
    'CY2': [
        ((107, 195, 58, 66), '检查点', 'red'),
        ((8, 100, 188, 199), '赛段', 'yellow'),
        ((165, 274, 226, 300), '夏谷工业园与休闲中心', 'white', 'below'),
        ((136, 181, 364, 370), '起点', 'red', 'below'),
    ],
    'CY3': [
        ((128, 179, 10, 18), '检查点', 'red'),
        ((16, 108, 95, 105), '赛段', 'yellow'),
        ((46, 184, 211, 252), 'Y.巴瑟纪念公园', 'white', 'below'),
        ((187, 277, 305, 318), '核心区', 'white', 'below'),
        ((221, 266, 419, 427), '起点', 'red', 'above'),
    ],
    # Six circuit (LOOP*) maps used by the added/restomod tracks: only FINISH is
    # written in English (the numbered dots are checkpoint markers, not words).
    'LOOP1': [((42, 103, 183, 191), '终点', 'white', 'below')],
    'LOOP2': [((6, 67, 241, 249), '终点', 'white', 'below')],
    'LOOP3': [((56, 116, 275, 284), '终点', 'white', 'below')],
    'LOOP6': [((22, 82, 195, 204), '终点', 'white', 'below')],
    'LOOP7': [((35, 94, 318, 327), '终点', 'white', 'below')],
    'LOOPX': [((208, 268, 345, 353), '终点', 'white', 'below')],
}
MAP_SPECS = {k: [cap(*s) if len(s) == 3 else cap(*s[:3], place=s[3]) for s in v]
             for k, v in MAP_SPECS.items()}


def build_map(stem, specs):
    rel = f'FRONTEND/ART/CHECK/{stem}.QFS'
    src = f'{B.CD}/{rel}'
    ins = f'{WORK}/map_{stem}_inspect'
    os.makedirs(ins, exist_ok=True)
    subprocess.run([B.TOOL, 'inspect', src, ins], check=True, stdout=subprocess.DEVNULL)
    meta = json.load(open(f'{ins}/meta.json'))
    e = next(x for x in meta['entries'] if x['name'] != '!pal')
    W, H = e['w'], e['h']
    tag = e['name']
    pal = open(f'{ins}/palette.bin', 'rb').read()
    orig = bytearray(open(f'{ins}/{e["index"]:03d}_{tag}.idx', 'rb').read())
    pix = bytearray(orig)

    def draw(mask, w, h, x, y, col, outline):
        c = B.nearest(pal, col)
        if outline:
            for j in range(h):
                for i in range(w):
                    if mask[j * w + i] >= 80:
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                X, Y = x + i + dx, y + j + dy
                                if 0 <= X < W and 0 <= Y < H and mask[j * w + i] < 110:
                                    r, g, b = B.rgb_of(pal, pix[Y * W + X])
                                    pix[Y * W + X] = B.nearest(pal, (r * 0.15, g * 0.15, b * 0.15))
        for j in range(h):
            for i in range(w):
                v = mask[j * w + i]
                if v < 60:
                    continue
                X, Y = x + i, y + j
                if not (0 <= X < W and 0 <= Y < H):
                    continue
                a = v / 255.0
                r, g, b = B.rgb_of(pal, pix[Y * W + X])
                cr, cg, cb = B.rgb_of(pal, c)
                pix[Y * W + X] = B.nearest(pal, (r * (1 - a) + cr * a,
                                                   g * (1 - a) + cg * a,
                                                   b * (1 - a) + cb * a))

    jobs, info = [], []
    for k, s in enumerate(specs):
        x0, x1, y0, y1 = s['bbox']
        pw = min(W - 4, max(28, len(s['zh']) * s['size'] + 6))
        ph = s['size'] + 4
        cx = (x0 + x1) / 2.0
        place = s['place'] or ('above' if y1 + 4 + ph >= H - 2 else 'below')
        x = int(round(max(2, min(W - pw - 2, cx - pw / 2.0))))
        y = y1 + 3 if place == 'below' else y0 - ph - 3
        y = max(2, min(H - ph - 2, y))
        key = f'_m{k}'
        jobs.append((key, s['zh'], pw, ph, s['size']))
        info.append((key, x, y, pw, ph, s['col'], True))

    tsv = f'{WORK}/render.tsv'
    with open(tsv, 'w', encoding='utf-8') as f:
        for k, text, w, h, sz in jobs:
            f.write(f'{k}\t{text}\t{w}\t{h}\t{sz}\tHiraginoSansGB-W6\n')
    subprocess.run(['swift', B.RENDER, tsv, WORK], check=True)
    for key, x, y, pw, ph, col, outline in info:
        mask = open(f'{WORK}/{key}.mask', 'rb').read()
        draw(mask, pw, ph, x, y, col, outline)

    raw = f'{WORK}/tsv/map_{stem}.idx'
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    open(raw, 'wb').write(pix)
    tab = f'{WORK}/tsv/map_{stem}.tsv'
    with open(tab, 'w') as f:
        f.write(f'{tag}\t{W}\t{H}\t@{raw}\n')
    dst = f'{B.OUTDIR}/{rel}'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run([B.TOOL, 'patch', src, tab, dst], check=True, stdout=subprocess.DEVNULL)
    print(stem, 'captions', len(specs), 'pixels', sum(1 for a, c in zip(orig, pix) if a != c), '->', dst)
    return pal, pix, W, H


def preview(stem, pal, pix, W, H, out):
    with open(out + '.ppm', 'wb') as f:
        f.write(f'P6\n{W} {H}\n255\n'.encode())
        for y in range(H):
            for x in range(W):
                f.write(bytes(B.rgb_of(pal, pix[y * W + x])))
    subprocess.run(['sips', '-s', 'format', 'png', out + '.ppm', '--out', out + '.png'],
                   stdout=subprocess.DEVNULL, check=True)


if __name__ == '__main__':
    only = sys.argv[1:] or list(MAP_SPECS)
    for stem in only:
        pal, pix, W, H = build_map(stem, MAP_SPECS[stem])
        preview(stem, pal, pix, W, H, f'/tmp/map_final_{stem}')
