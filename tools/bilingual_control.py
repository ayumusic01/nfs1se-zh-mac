#!/usr/bin/env python3
"""Borderless Chinese captions for CONTROL CENTRAL's race-type and track cards.

These cards are single-entry ('0000') indexed bitmaps that have no '!pal' of
their own: the game renders them with CENTRAL.QFS's palette. We therefore read
their indices and write captions using CENTRAL.QFS's palette, then patch the
'0000' entry back in place.
"""
import json
import os
import subprocess
import sys

import build_bilingual_qfs as B

ROOT = B.ROOT
CD = B.CD
TOOL = B.TOOL
WORK = B.WORK
OUTDIR = B.OUTDIR
PAL = open('/tmp/ins_CENTRAL/palette.bin', 'rb').read()

RED = (238, 0, 0)


class Card(B.Bank):
    def __init__(self, stem):
        rel = f'FRONTEND/ART/CONTROL/{stem}.QFS'
        self.rel = rel
        self.stem = stem
        tag = B.safe_name(rel.replace('.QFS', ''))
        self.ins = f'{WORK}/{tag}_inspect'
        os.makedirs(self.ins, exist_ok=True)
        subprocess.run([TOOL, 'inspect', f'{CD}/{rel}', self.ins],
                       check=True, stdout=subprocess.DEVNULL)
        self.meta = json.load(open(f'{self.ins}/meta.json'))
        self.pal = PAL
        self.bg = self.meta['entries'][0]
        self.tag = self.bg['name']
        self.W, self.H = self.bg['w'], self.bg['h']
        self.orig = bytearray(open(f"{self.ins}/{self.bg['index']:03d}_{self.tag}.idx", 'rb').read())
        self.pix = bytearray(self.orig)

    def save(self, rel=None, outroot=OUTDIR):
        rel = rel or self.rel
        rawdir = f'{WORK}/tsv'
        os.makedirs(rawdir, exist_ok=True)
        raw = f'{rawdir}/{B.safe_name(rel)}.idx'
        open(raw, 'wb').write(self.pix)
        tsv = f'{rawdir}/{B.safe_name(rel)}.tsv'
        with open(tsv, 'w') as f:
            f.write(f'{self.tag}\t{self.W}\t{self.H}\t@{raw}\n')
        dst = f'{outroot}/{rel}'
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run([TOOL, 'patchraw', f'{CD}/{rel}', tsv, dst],
                       check=True, stdout=subprocess.DEVNULL)
        return dst


def cap(en_x1, zh, px=None, cy=116, size=13):
    # Long English labels leave less than 75 px on the right: step down to 12 pt
    # so the caption keeps a comfortable margin inside the 208 px card.
    if en_x1 >= 120 and len(zh) >= 4:
        size = min(size, 12)
    pw = len(zh) * (size + 1) + 4
    return dict(en=(0, 0, 1, 1), kind='red', col=RED, zh=zh, size=size,
                place='right', px=px if px is not None else en_x1 + 8,
                pw=pw, ph=size + 5, cx=en_x1, cy=cy, outline=True)


# 4 race types (238x66, red label along y=49..59)
RACE = {
    'SINGLE':   [cap(116, '单人赛', cy=54, size=14)],
    'HEADHEAD': [cap(120, '双人对决', cy=54, size=14)],
    'WATCH1':   [cap(100, '计时赛', cy=54, size=14)],
    'TOURNY':   [cap(114, '锦标赛', cy=54, size=14)],
}

# 9 tracks (208x127, red label along y=112..120); also applied to M/R variants
TRACK = {
    'CITY':     [cap(36, '都市')],
    'COAST':    [cap(72, '海岸公路')],
    'ALPINE':   [cap(58, '阿尔卑斯')],
    'SPRINGS':  [cap(131, '荒漠锈泉')],
    'AVALLEY':  [cap(137, '秋色山谷')],
    'BSIENNA':  [cap(123, '赤岩鬼镇')],
    'VRIDGE':   [cap(138, '绝壁山脊')],
    'TPOLIS':   [cap(130, '钢城都会')],
    'LVEGAS':   [cap(103, '拉斯维加斯')],
}

VARIANTS = {
    'ALPINEM': 'ALPINE', 'ALPINER': 'ALPINE',
    'AVALLEYM': 'AVALLEY', 'AVALLEYR': 'AVALLEY', 'VALLEYR': 'AVALLEY',
    'BSIENNAM': 'BSIENNA', 'BSIENNAR': 'BSIENNA',
    'CITYM': 'CITY', 'CITYR': 'CITY',
    'COASTM': 'COAST', 'COASTR': 'COAST',
    'LVEGASM': 'LVEGAS', 'LVEGASR': 'LVEGAS',
    'SPRINGSM': 'SPRINGS', 'SPRINGSR': 'SPRINGS',
    'TPOLISM': 'TPOLIS', 'TPOLISR': 'TPOLIS',
    'VRIDGER': 'VRIDGE',
}


def export_png(c, path):
    with open(path + '.ppm', 'wb') as f:
        f.write(f'P6\n{c.W} {c.H}\n255\n'.encode())
        for y in range(c.H):
            for x in range(c.W):
                f.write(bytes(B.rgb_of(c.pal, c.pix[y * c.W + x])))
    subprocess.run(['sips', '-s', 'format', 'png', path + '.ppm', '--out', path + '.png'],
                   stdout=subprocess.DEVNULL, check=True)


def build_all(only=None):
    all_specs = dict(RACE)
    for k, v in TRACK.items():
        all_specs[k] = v
        all_specs[k + 'M'] = v
        all_specs[k + 'R'] = v
    for k, base in VARIANTS.items():
        all_specs[k] = TRACK[base]
    for stem, specs in all_specs.items():
        if only and stem not in only:
            continue
        c = Card(stem)
        n = c.build(specs)
        c.save()
        changed = sum(1 for a, b in zip(c.orig, c.pix) if a != b)
        print(f'{stem:10s} captions={n} pixels={changed}')
        if stem in RACE or stem in TRACK:
            export_png(c, f'/tmp/card_{stem}')


if __name__ == '__main__':
    build_all(sys.argv[1:] or None)
