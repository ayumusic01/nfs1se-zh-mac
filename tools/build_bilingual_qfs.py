#!/usr/bin/env python3
"""Build bilingual (original English + borderless Chinese caption) QFS banks.

Every original pixel is kept untouched; Chinese captions are added only in free
gaps near each English label, horizontally centred on the English bbox when
placed below/above, and vertically centred when placed beside it.
"""
import json, os, subprocess, sys

from paths import ROOT, CD, TOOL, RENDER, WORK, OUTDIR

COLORS = {
    'red': (238, 0, 0),        # CONTROL CENTRAL / GAME MODE / RACE titles
    'cream': (238, 222, 198),  # menu labels on brown/photo backgrounds
    'gold': (232, 214, 182),   # small labels on brown photo
    'white': (238, 238, 238),  # labels on blue car-showcase background
}


def safe_name(name):
    return ''.join('_' if c == '/' else c for c in name)


def rgb_of(pal, i):
    return (pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2])


def nearest(pal, target):
    return min(range(256), key=lambda i: sum((pal[i * 3 + k] - target[k]) ** 2 for k in range(3)))


class Bank:
    def __init__(self, rel):
        self.rel = rel
        tag = safe_name(rel.replace('.QFS', ''))
        self.ins = f'{WORK}/{tag}_inspect'
        os.makedirs(self.ins, exist_ok=True)
        subprocess.run([TOOL, 'inspect', f'{CD}/{rel}', self.ins],
                       check=True, stdout=subprocess.DEVNULL)
        self.meta = json.load(open(f'{self.ins}/meta.json'))
        self.pal = open(f'{self.ins}/palette.bin', 'rb').read()
        self.bg = next(e for e in self.meta['entries'] if e['name'] == 'bgnd')
        self.W, self.H = self.bg['w'], self.bg['h']
        self.orig = bytearray(open(f"{self.ins}/{self.bg['index']:03d}_bgnd.idx", 'rb').read())
        self.pix = bytearray(self.orig)

    def measure(self, roi, kind):
        """Return (x0, x1, y0, y1, dominant_colour) of English ink in roi."""
        x0, y0, w, h = roi
        pts = []
        cnt = {}
        pal, pix, W = self.pal, self.orig, self.W
        for y in range(h):
            for x in range(w):
                r, g, b = rgb_of(pal, pix[(y0 + y) * W + x0 + x])
                lum = (r + g + b) / 3
                if kind == 'red':
                    hit = r > 135 and r - g > 55 and r - b > 55
                else:
                    cs = sorted(sum(rgb_of(pal, pix[(y0 + y) * W + x0 + t])) / 3
                                for t in range(max(0, x - 9), min(w, x + 10)))
                    med = cs[len(cs) // 2]
                    hit = lum > 125 and lum - med > 22 and r >= b - 14
                if hit:
                    pts.append((x0 + x, y0 + y))
                    cnt[(r, g, b)] = cnt.get((r, g, b), 0) + 1
        if not pts:
            return None
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        col = max(cnt.items(), key=lambda kv: kv[1])[0]
        return min(xs), max(xs), min(ys), max(ys), col

    def render(self, jobs):
        """jobs: list of (key, text, w, h, size)."""
        tsv = f'{WORK}/render.tsv'
        with open(tsv, 'w', encoding='utf-8') as f:
            for k, text, w, h, sz in jobs:
                f.write(f'{k}\t{text}\t{w}\t{h}\t{sz}\tHiraginoSansGB-W6\n')
        subprocess.run(['swift', RENDER, tsv, WORK], check=True)
        return {k: open(f'{WORK}/{k}.mask', 'rb').read() for k, *_ in jobs}

    def draw(self, mask, w, h, x, y, col, outline=False, shadow=True):
        pal, pix, W, H = self.pal, self.pix, self.W, self.H
        c = nearest(pal, col)
        if outline:
            for j in range(h):
                for i in range(w):
                    if mask[j * w + i] >= 80:
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                X, Y = x + i + dx, y + j + dy
                                if 0 <= X < W and 0 <= Y < H and mask[j * w + i] < 110:
                                    r, g, b = rgb_of(pal, pix[Y * W + X])
                                    pix[Y * W + X] = nearest(pal, (r * 0.15, g * 0.15, b * 0.15))
        if shadow:
            for j in range(h):
                for i in range(w):
                    if mask[j * w + i] >= 110:
                        X, Y = x + i + 1, y + j + 1
                        if 0 <= X < W and 0 <= Y < H:
                            r, g, b = rgb_of(pal, pix[Y * W + X])
                            pix[Y * W + X] = nearest(pal, (r * 0.15, g * 0.15, b * 0.15))
        for j in range(h):
            for i in range(w):
                v = mask[j * w + i]
                if v < 60:
                    continue
                X, Y = x + i, y + j
                if not (0 <= X < W and 0 <= Y < H):
                    continue
                a = v / 255.0
                r, g, b = rgb_of(pal, pix[Y * W + X])
                cr, cg, cb = rgb_of(pal, c)
                pix[Y * W + X] = nearest(pal, (r * (1 - a) + cr * a,
                                               g * (1 - a) + cg * a,
                                               b * (1 - a) + cb * a))

    def build(self, specs):
        """specs: list of dicts:
          en=(x,y,w,h), kind='red'|'cream'|'white', zh='中文', size=N,
          place='below'|'above'|'right'|'left', py/px, pw, ph, outline=bool,
          col=optional override, cx=optional forced centre, cy=optional forced centre
        """
        jobs = []
        info = []
        for k, s in enumerate(specs):
            m = self.measure(s['en'], s['kind'])
            auto_col = None
            if m is None:
                if 'cx' in s or 'cy' in s:
                    ex0 = ex1 = int(s.get('cx', 0))
                    ey0 = ey1 = int(s.get('cy', 0))
                else:
                    print('  NO INK', self.rel, s['zh'], s['en'])
                    continue
            else:
                ex0, ex1, ey0, ey1, auto_col = m
            ecx = s.get('cx', (ex0 + ex1) / 2.0)
            ecy = s.get('cy', (ey0 + ey1) / 2.0)
            pw = s.get('pw', max(40, ex1 - ex0 + 1))
            ph = s.get('ph', s.get('h', 16))
            place = s.get('place', 'below')
            if place in ('below', 'above'):
                x = int(round(ecx - pw / 2.0))
                y = s['py']
            else:
                x = s['px']
                y = s['py'] if ('py' in s and m is None) else int(round(ecy - ph / 2.0))
            col = s.get('col') or (COLORS[s['kind']] if 'kind' in s else auto_col)
            if col is None:
                continue
            key = f'_b{k}'
            jobs.append((key, s['zh'], pw, ph, s['size']))
            info.append((key, x, y, pw, ph, col,
                         s.get('outline', False), s.get('shadow', True), (ex0, ex1, ey0, ey1)))
        masks = self.render(jobs)
        for key, x, y, pw, ph, col, outline, shadow, bbox in info:
            self.draw(masks[key], pw, ph, x, y, col, outline, shadow)
        return len(info)

    def save(self, rel, outroot=OUTDIR):
        rawdir = f'{WORK}/tsv'
        os.makedirs(rawdir, exist_ok=True)
        raw = f'{rawdir}/{safe_name(rel)}.idx'
        open(raw, 'wb').write(self.pix)
        tsv = f'{rawdir}/{safe_name(rel)}.tsv'
        with open(tsv, 'w') as f:
            f.write(f'bgnd\t{self.W}\t{self.H}\t@{raw}\n')
        dst = f'{outroot}/{rel}'
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run([TOOL, 'patch', f'{CD}/{rel}', tsv, dst],
                       check=True, stdout=subprocess.DEVNULL)
        return dst


def build_all(specs_map, only=None):
    for rel, specs in specs_map.items():
        if only and rel not in only:
            continue
        print('BUILD', rel)
        b = Bank(rel)
        n = b.build(specs)
        dst = b.save(rel)
        changed = sum(1 for a, c in zip(b.orig, b.pix) if a != c)
        print('  captions', n, 'added pixels', changed, '->', os.path.relpath(dst, ROOT))
