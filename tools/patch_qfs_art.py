#!/usr/bin/env python3
"""Localize bitmap labels inside an unpacked QFS/SHPI bank.

Reads the `inspect` output of qfs_tool, draws Simplified Chinese into the label
patches and into the burnt-in labels of bgnd, and writes a replacement TSV for
`qfs_tool patch`.
"""
import json, os, subprocess, sys, struct

TOOLS = os.path.dirname(os.path.abspath(__file__))


def safe_name(name):
    return ''.join('_' if c == '/' else c for c in name)
RENDER = os.path.join(TOOLS, 'render_zh_bitmap.swift')


def nearest_index(pal, rgb):
    best, bd = 0, 1e9
    for i in range(256):
        d = sum((pal[i * 3 + k] - rgb[k]) ** 2 for k in range(3))
        if d < bd:
            bd, best = d, i
    return best


class Bank:
    def __init__(self, inspect_dir):
        self.dir = inspect_dir
        self.meta = json.load(open(os.path.join(inspect_dir, 'meta.json')))
        self.pal = open(os.path.join(inspect_dir, 'palette.bin'), 'rb').read()
        self.shapes = {}
        self.order = []
        self.patched = set()
        for e in self.meta['entries']:
            fn = os.path.join(inspect_dir, f"{e['index']:03d}_{safe_name(e['name'])}.idx")
            if not os.path.exists(fn):
                continue
            pix = bytearray(open(fn, 'rb').read())
            s = (e['name'], e['w'], e['h'], pix, e)
            self.shapes.setdefault(e['name'], []).append(s)
            self.order.append(s)
        self.bgnd = self.first('bgnd')

    def first(self, name):
        return self.shapes.get(name, [None])[0]

    def put(self, name, pix):
        """Queue a replacement for the first shape of this name."""
        self.shapes[name][0] = (name, self.shapes[name][0][2], self.shapes[name][0][2], bytearray(pix), self.shapes[name][0][4])

    def locate(self, patch, bgnd, hint=None):
        _, pw, ph, ppix, _ = patch
        _, bw, bh, bpix, _ = bgnd
        if hint is not None:
            return hint
        # Two-stage edge matching: sparse candidates, then dense edge score.
        sparse = [(x, y) for x in range(1, pw, max(4, pw // 12)) for y in (1, ph - 2)]
        sparse += [(x, y) for y in range(2, ph - 2, max(4, ph // 5)) for x in (1, pw - 2)]
        ss = [(x, y, ppix[y * pw + x]) for x, y in sparse]
        cands = []
        for oy in range(bh - ph + 1):
            for ox in range(bw - pw + 1):
                sc = sum(abs(bpix[(oy + y) * bw + ox + x] - c) for x, y, c in ss)
                cands.append((sc, ox, oy))
        cands.sort()
        dense = [(x, y) for x in range(1, pw - 1, 2) for y in (0, ph - 1)]
        dense += [(x, y) for y in range(1, ph - 1, 2) for x in (0, pw - 1)]
        ds = [(x, y, ppix[y * pw + x]) for x, y in dense]
        best = (1e18, 0, 0)
        for _, ox, oy in cands[:30]:
            sc = sum(abs(bpix[(oy + y) * bw + ox + x] - c) for x, y, c in ds)
            if sc < best[0]:
                best = (sc, ox, oy)
        return best[1], best[2]

    @staticmethod
    def ink_mask(a, b):
        """Pixels where lit and dark variants differ (the glyph + shadow)."""
        _, w, h, pa, _ = a
        mask = bytearray(w * h)
        if b[1] != w or b[2] != h:
            return mask
        for i in range(w * h):
            if pa[i] != b[3][i]:
                mask[i] = 1
        # dilate by 1 pixel to cover antialias fringe
        out = bytearray(mask)
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if mask[y * w + x]:
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            out[(y + dy) * w + x + dx] = 1
        return out

    @staticmethod
    def erase_rows(img, w, h, mark):
        """Replace marked pixels by vertical interpolation from clean rows above/below."""
        out = bytearray(img)
        for x in range(w):
            y = 0
            while y < h:
                if not mark[y * w + x]:
                    y += 1
                    continue
                y0 = y
                while y < h and mark[y * w + x]:
                    y += 1
                y1 = y - 1
                top = out[(y0 - 1) * w + x] if y0 > 0 else (out[(y1 + 1) * w + x] if y1 + 1 < h else 0)
                bot = out[(y1 + 1) * w + x] if y1 + 1 < h else top
                span = y1 - y0 + 2
                for yy in range(y0, y1 + 1):
                    t = (yy - y0 + 1) / span
                    out[yy * w + x] = int(top * (1 - t) + bot * t + 0.5)
        return out

    @staticmethod
    def text_color(pix, mask, pal, bright=True):
        cnt = {}
        for i, m in enumerate(mask):
            if m:
                p = pix[i]
                cnt[p] = cnt.get(p, 0) + 1
        cands = [(n, p) for p, n in cnt.items() if n >= 3]
        if not cands:
            return nearest_index(pal, (255, 255, 255) if bright else (210, 210, 210))
        cands.sort(reverse=True)
        def lum(p):
            return sum(pal[p * 3 + k] for k in range(3))
        cands_bright = [c for c in cands[:12] if lum(c[1]) > 260]
        pool = cands_bright if cands_bright else cands[:6]
        pool.sort(key=lambda c: (-c[0], -lum(c[1])))
        return pool[0][1]

    @staticmethod
    def draw_mask(pix, w, h, mask, mw, mh, x, y, color, shadow=None):
        if shadow is not None:
            for j in range(mh):
                for i in range(mw):
                    if mask[j * mw + i] >= 110:
                        X, Y = x + i + 1, y + j + 1
                        if 0 <= X < w and 0 <= Y < h:
                            pix[Y * w + X] = shadow
        for j in range(mh):
            for i in range(mw):
                v = mask[j * mw + i]
                if v >= 60:
                    X, Y = x + i, y + j
                    if 0 <= X < w and 0 <= Y < h:
                        pix[Y * w + X] = color

    def render_all(self, tasks, workdir):
        """tasks: list of dicts with key,text,w,h,size"""
        os.makedirs(workdir, exist_ok=True)
        tsv = os.path.join(workdir, 'render.tsv')
        with open(tsv, 'w', encoding='utf-8') as f:
            for t in tasks:
                f.write("{}\t{}\t{}\t{}\t{}\t{}\n".format(safe_name(t['key']), t['text'], t['w'], t['h'], t['size'], 'HiraginoSansGB-W6'))
        subprocess.run(['swift', RENDER, tsv, workdir], check=True)
        out = {}
        for t in tasks:
            fn = os.path.join(workdir, safe_name(t['key']) + '.mask')
            out[t['key']] = (open(fn, 'rb').read(), t['w'], t['h'])
        return out

    def write_patches(self, out_tsv):
        with open(out_tsv, 'w') as f:
            for name, w, h, pix, e in self.order:
                if name in self.patched:
                    _, w, h, pix, e = self.shapes[name][0]
                    raw = os.path.join(os.path.dirname(out_tsv), safe_name(name) + '.idx')
                    open(raw, 'wb').write(pix)
                    f.write(f"{name}\t{w}\t{h}\t@{raw}\n")

    def mark(self, name):
        self.patched.add(name)


def localize(bank, groups, workdir, bgnd_title=None, bgnd_labels=None, strips=None):
    """Paint clean Chinese labels over the English bitmap labels."""
    bg = bank.bgnd
    bw, bh, bpix = bg[1], bg[2], bg[3]
    pal = bank.pal

    def rgb(i):
        return (pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2])

    def nearest_rgb(target):
        return min(range(256), key=lambda i: sum((pal[i * 3 + k] - target[k]) ** 2 for k in range(3)))

    def clean_bg(ox, oy, w, h, patch_pix):
        # Average colour of the patch's border pixels, matched in RGB space so the
        # dithered 256-colour palette keeps the photo's brown/blue hue.
        def border_rgb(rows):
            idx = []
            for x in range(w):
                idx.append(patch_pix[x])
                idx.append(patch_pix[(h - 1) * w + x])
            for y in rows:
                idx.append(patch_pix[y * w])
                idx.append(patch_pix[y * w + w - 1])
            return tuple(sum(rgb(i)[k] for i in idx) / len(idx) for k in range(3))
        top = border_rgb(range(0, h // 3))
        bot = border_rgb(range(h * 2 // 3, h))
        out = bytearray()
        for y in range(h):
            t = y / max(h - 1, 1)
            col = tuple(top[k] * (1 - t) + bot[k] * t for k in range(3))
            out.extend([nearest_rgb(col)] * w)
        return out

    placements = []
    tasks = []
    for g in groups:
        dark = bank.first(g['dark'])
        lit = bank.first(g['lit']) if g.get('lit') else None
        if dark is None:
            print('missing dark', g['dark']); continue
        ref = lit if lit else dark
        at = g.get('at')
        if at is None:
            misc = dark[4].get('misc')
            if misc and len(misc) >= 4:
                at = (misc[2], misc[3])
        ox, oy = bank.locate(ref, bg, at)
        w, h = dark[1], dark[2]
        mask = bank.ink_mask(lit, dark) if lit else bytearray(w * h)
        tasks.append(dict(key=g['dark'], text=g['text'], w=w, h=h, size=g.get('size', 16)))
        placements.append((g, dark, lit, ox, oy, w, h, mask))

    if bgnd_title:
        r = bgnd_title
        tasks.append(dict(key='_bgnd_title', text=r['text'], w=r['w'], h=r['h'], size=r.get('size', 22)))

    masks = bank.render_all(tasks, workdir)
    clean = bytearray(bpix)
    shadow = nearest_index(pal, (0, 0, 0))

    for g, dark, lit, ox, oy, w, h, ink in placements:
        mk, mw, mh = masks[g['dark']]
        dcol = bank.text_color(dark[3], ink, pal) if any(ink) else nearest_index(pal, (240, 235, 225))
        lcol = bank.text_color(lit[3], ink, pal) if lit and any(ink) else nearest_index(pal, (255, 206, 0))
        base = clean_bg(ox, oy, w, h, dark[3])
        # bgnd + dark patch
        dark_img = bytearray(base)
        bank.draw_mask(dark_img, w, h, mk, mw, mh, 0, 0, dcol, shadow)
        for y in range(h):
            clean[(oy + y) * bw + ox: (oy + y) * bw + ox + w] = dark_img[y * w:(y + 1) * w]
        bank.shapes[dark[0]][0] = (dark[0], w, h, dark_img, dark[4])
        bank.mark(dark[0])
        if lit:
            lit_img = bytearray(base)
            bank.draw_mask(lit_img, w, h, mk, mw, mh, 0, 0, lcol, shadow)
            bank.shapes[lit[0]][0] = (lit[0], w, h, lit_img, lit[4])
            bank.mark(lit[0])
        if g.get('extra'):
            for tag, tone in g['extra']:
                ex = bank.first(tag)
                if ex is None or ex[1] != w or ex[2] != h: continue
                col = nearest_index(pal, tone)
                img = bytearray(base)
                bank.draw_mask(img, w, h, mk, mw, mh, 0, 0, col, shadow)
                bank.shapes[tag][0] = (tag, w, h, img, ex[4])
                bank.mark(tag)

    if bgnd_title:
        r = bgnd_title
        x, y, w, h = r['x'], r['y'], r['w'], r['h']
        # dark red-brown base blended from surrounding title band
        c = r.get('base_rgb')
        if c is None:
            vals = [bpix[(max(0, y - 1)) * bw + x + k] for k in range(w)] + \
                   [bpix[(min(bh - 1, y + h)) * bw + x + k] for k in range(w)]
            c = tuple(sum(rgb(i)[k] for i in vals) / len(vals) for k in range(3))
        idx = nearest_rgb(c)
        for yy in range(h):
            clean[(y + yy) * bw + x: (y + yy) * bw + x + w] = bytes([idx] * w)
        mk, mw, mh = masks['_bgnd_title']
        col = nearest_index(pal, r.get('rgb', (255, 40, 40)))
        bank.draw_mask(clean, bw, bh, mk, mw, mh, x, y, col, shadow)

    # Extra labels painted directly on bgnd (titles, captions without a patch pair)
    if bgnd_labels:
        t2 = [dict(key='_bg_' + str(k), text=r['text'], w=r.get('tw', r['w']),
                   h=r.get('th', r['h']), size=r.get('size', 16))
              for k, r in enumerate(bgnd_labels)]
        mk2 = bank.render_all(t2, workdir)
        for k, r in enumerate(bgnd_labels):
            x, y, w, h = r['x'], r['y'], r['w'], r['h']
            if r.get('base_rgb') is not None:
                idx = nearest_rgb(r['base_rgb'])
                for yy in range(h):
                    clean[(y + yy) * bw + x: (y + yy) * bw + x + w] = bytes([idx] * w)
            else:
                # Median-filtered horizontal samples from clean rows above/below:
                # preserves texture while rejecting thin bright glyph strokes.
                def sample_row(ry):
                    out = []
                    for i in range(w):
                        X = x + i
                        cs = [bpix[ry * bw + t] for t in range(max(0, X - 8), min(bw, X + 9))]
                        cs.sort(key=lambda idx: sum(rgb(idx)))
                        out.append(cs[len(cs) // 2])
                    return out
                top = sample_row(max(0, y - 3))
                bot = sample_row(min(bh - 1, y + h + 3))
                for yy in range(h):
                    t = (yy + 1) / (h + 1)
                    for i in range(w):
                        a, b = rgb(top[i]), rgb(bot[i])
                        clean[(y + yy) * bw + x + i] = nearest_rgb(
                            tuple(a[c] * (1 - t) + b[c] * t for c in range(3)))
            mk, mw, mh = mk2['_bg_' + str(k)]
            col = nearest_rgb(r.get('rgb', (240, 230, 210)))
            bank.draw_mask(clean, bw, bh, mk, mw, mh, r.get('text_x', x),
                           r.get('text_y', y), col, shadow)

    # Replace only a bottom text strip inside large photo tiles, keeping the photo.
    if strips:
        t3 = [dict(key='_st_' + r['tag'] + '_' + str(k), text=r['text'], w=r['w'], h=r['h'], size=r.get('size', 16))
              for k, r in enumerate(strips)]
        mk3 = bank.render_all(t3, workdir)
        for k, r in enumerate(strips):
            mk, mw, mh = mk3['_st_' + r['tag'] + '_' + str(k)]
            sx, sy, sw, sh = r['sx'], r['sy'], r['sw'], r['sh']
            col = nearest_rgb(r.get('rgb', (240, 225, 200)))
            for suffix in ('d', 'l'):
                tag = r['tag'] + suffix
                shp = bank.first(tag)
                if shp is None: continue
                _, pw, ph, ppix, pe = shp
                if sx + sw > pw or sy + sh > ph: continue
                base = bytearray(ppix)
                ox0, oy0 = r.get('at', (0, 0))
                vals = [bpix[(max(0, oy0 + sy - 1)) * bw + ox0 + sx + i] for i in range(sw)]
                c = r.get('base_rgb') or tuple(sum(rgb(i)[t] for i in vals) / len(vals) for t in range(3))
                idx = nearest_rgb(c)
                for yy in range(sh):
                    base[(sy + yy) * pw + sx: (sy + yy) * pw + sx + sw] = bytes([idx] * sw)
                tone = col if suffix == 'l' else nearest_rgb(r.get('dark_rgb', (225, 215, 200)))
                bank.draw_mask(base, pw, ph, mk, mw, mh, sx, sy, tone, shadow)
                bank.shapes[tag][0] = (tag, pw, ph, base, pe)
                bank.mark(tag)
            # same strip on bgnd at given coordinates
            ox, oy = r.get('at', (None, None))
            if ox is not None:
                for yy in range(sh):
                    clean[(oy + sy + yy) * bw + ox + sx: (oy + sy + yy) * bw + ox + sx + sw] = \
                        base[(sy + yy) * pw + sx: (sy + yy) * pw + sx + sw]

    # Any remaining small variants (disabled / alternate-state tags) at the same
    # position and size as a localized label get the same Chinese in muted grey.
    zones = [(g['dark'], g.get('at'), g.get('size', 16), g['text']) for g in groups]
    grey = nearest_index(pal, (175, 165, 150))
    extra_jobs = []
    for nm, shapes in list(bank.shapes.items()):
        if nm in bank.patched or nm == 'bgnd' or nm == '!pal':
            continue
        for si, ex in enumerate(shapes):
            em = ex[4].get('misc') or [0, 0, 0, 0]
            if len(em) < 4 or ex[1] >= 270 or ex[2] >= 40:
                continue
            for dark_tag, at, sz, txt in zones:
                d = bank.first(dark_tag)
                if d is None: continue
                dm = d[4].get('misc') or [0, 0, 0, 0]
                ax, ay = at if at else (dm[2], dm[3])
                if abs(em[2] - ax) <= 2 and abs(em[3] - ay) <= 2 and \
                   abs(ex[1] - d[1]) <= 3 and abs(ex[2] - d[2]) <= 3:
                    extra_jobs.append((nm, si, ex, txt, sz))
                    break
    if extra_jobs:
        tasks = [dict(key='_ex_' + str(k), text=txt, w=ex[1], h=ex[2], size=sz)
                 for k, (_, _, ex, txt, sz) in enumerate(extra_jobs)]
        masks = bank.render_all(tasks, workdir)
        for k, (nm, si, ex, txt, sz) in enumerate(extra_jobs):
            mk, mw, mh = masks['_ex_' + str(k)]
            avg = tuple(sum(rgb(ex[3][x])[c] for x in range(ex[1])) / ex[1] for c in range(3))
            bi = nearest_rgb(avg)
            img = bytearray([bi]) * (ex[1] * ex[2])
            bank.draw_mask(img, ex[1], ex[2], mk, mw, mh, 0, 0, grey, shadow)
            bank.shapes[nm][si] = (nm, ex[1], ex[2], img, ex[4])
            bank.mark(nm)

    bank.shapes['bgnd'][0] = ('bgnd', bw, bh, clean, bg[4])
    bank.mark('bgnd')
