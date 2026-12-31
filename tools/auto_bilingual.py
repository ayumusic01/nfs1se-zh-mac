#!/usr/bin/env python3
"""Derive bilingual caption specs from the existing localisation maps.

For every English label, measure its actual ink bbox and dominant colour,
merge variants that share the same position (e.g. ON / OFF / N/A -> 开/关/不可用),
then place one borderless Chinese caption in a free gap using the same style
as the approved CONTROL CENTRAL / OPTIONS / GAME MODE pages.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_bilingual_qfs as B
import build_zh_qfs as OLD

CREAM = (238, 222, 198)
RED = (238, 0, 0)
WHITE = (238, 238, 238)


def overlaps(a, b, pad=1):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return not (ax + aw + pad <= bx or bx + bw + pad <= ax or
                ay + ah + pad <= by or by + bh + pad <= ay)


def patch_rects(bank):
    rects = []
    for e in bank.meta['entries']:
        if e['name'] in ('bgnd', '!pal'):
            continue
        m = e.get('misc') or [0, 0, 0, 0]
        if len(m) < 4:
            continue
        x, y, w, h = m[2], m[3], e['w'], e['h']
        if w >= bank.W - 10 or h >= bank.H - 10 or x < -50 or y < -50:
            continue
        rects.append((x, y, w, h))
    return rects


def place_caption(bank, rects, bbox, zh, size, col, prefer='below'):
    """Find a caption box near the measured English ink bbox that no patch covers."""
    ex0, ex1, ey0, ey1 = bbox
    ew, eh = max(1, ex1 - ex0 + 1), max(1, ey1 - ey0 + 1)
    cx, cy = (ex0 + ex1) / 2.0, (ey0 + ey1) / 2.0
    pw = min(230, max(30, len(zh) * size + 8))
    ph = max(14, size + 4)
    W, H = bank.W, bank.H
    cands = []
    if prefer == 'below':
        cands += [('below', int(round(cx - pw / 2)), ey1 + 4),
                  ('right', ex1 + 6, int(round(cy - ph / 2))),
                  ('above', int(round(cx - pw / 2)), ey0 - ph - 4),
                  ('left', ex0 - pw - 6, int(round(cy - ph / 2)))]
    else:
        cands += [('right', ex1 + 6, int(round(cy - ph / 2))),
                  ('below', int(round(cx - pw / 2)), ey1 + 4),
                  ('above', int(round(cx - pw / 2)), ey0 - ph - 4),
                  ('left', ex0 - pw - 6, int(round(cy - ph / 2)))]
    for place, x, y in cands:
        if x < 2 or y < 2 or x + pw > W - 2 or y + ph > H - 2:
            continue
        box = (x, y, pw, ph)
        if any(overlaps(box, r, 1) for r in rects):
            continue
        return dict(en=(ex0 - 2, ey0 - 2, ew + 4, eh + 4), kind='cream', col=col,
                    zh=zh, size=size, place=place, pw=pw, ph=ph,
                    cx=int(round(cx)) if place in ('below', 'above') else None,
                    cy=int(round(cy)) if place in ('right', 'left') else None,
                    **({'py': y} if place in ('below', 'above') else {'px': x}))
    return None


def specs_for(rel):
    cfg = OLD.CONFIGS[rel]
    bank = B.Bank(rel)
    rects = patch_rects(bank)
    by_tag = {}
    for e in bank.meta['entries']:
        m = e.get('misc') or [0, 0, 0, 0]
        by_tag.setdefault(e['name'], []).append((m[2] if len(m) > 3 else 0,
                                                 m[3] if len(m) > 3 else 0, e['w'], e['h']))
    blue = ('WINNER' in rel or rel.startswith('FRONTEND/SHOW/'))
    ink = CREAM if not blue else WHITE
    grey = (225, 210, 180)
    specs = []
    seen = {}   # (cx//6, cy//6) -> index, for merging same-position variants

    def add(roi, kind, zh, size, col, prefer='below', merge=True):
        m = bank.measure(roi, kind)
        if m is None:
            return
        ex0, ex1, ey0, ey1, _ = m
        key = ((ex0 + ex1) // 12, (ey0 + ey1) // 12)
        if merge and key in seen:
            idx = seen[key]
            old = specs[idx]
            if zh not in old['zh']:
                old['zh'] = old['zh'] + '/' + zh
                old['size'] = min(old['size'], 11)
            return
        s = place_caption(bank, rects, (ex0, ex1, ey0, ey1), zh, size, col, prefer)
        if s is None:
            return
        # render needs no 'en' when cx/cy are fixed, but keep for diagnostics
        s['en'] = roi
        specs.append(s)
        seen[key] = len(specs) - 1

    # burnt-in title (red) - always prefer right/below gap
    import bilingual_specs as MANUAL
    title = cfg.get('bgnd_title')
    if title and rel not in MANUAL.EXTRA_TITLES:
        r = title
        # These three dial-up/network titles are printed in dark magenta; a same-hue
        # brighter tone keeps the caption legible at 15 pt without changing the artwork.
        title_col = (235, 90, 165) if rel.endswith(('MODCONF.QFS', 'MODEMSET.QFS', 'NETSET.QFS')) else RED
        add((r['x'], r['y'], min(r['w'], 320), 34), 'red',
            r['text'].replace(' ', ''), 15, title_col, 'right', merge=False)

    # burnt-in captions (track names, labels)
    for r in cfg.get('bgnd_labels', []):
        is_title = r.get('size', 0) >= 22
        col = RED if (is_title and not blue) else (WHITE if blue else ink)
        sz = 14 if is_title else 12
        add((r['x'], r['y'], r['w'], r['h']), 'red' if (is_title and not blue) else 'cream',
            r['text'].replace(' ', ''), sz, col, 'below', merge=False)

    for tag, zh, sz, at in cfg.get('singles', []):
        x, y, w, h = at[0], at[1], by_tag.get(tag, [(0, 0, 60, 18)])[0][2:]
        add((x, y, w, h), 'cream', zh, 12, grey)

    for st in cfg.get('strips', []):
        x, y = st['at']
        add((x + st['sx'], y + st['sy'], st['sw'], st['sh']), 'cream', st['text'], 11, grey)

    # menu labels from lit/dark patch pairs (same-position variants merged)
    for dark, lit, zh, sz in cfg.get('pairs', []):
        xywh = by_tag.get(dark)
        if not xywh:
            continue
        x, y, w, h = xywh[0]
        if x < 0 or y < 0:
            continue
        add((x, y, w, h), 'cream', zh, 12, ink)
    import bilingual_specs as MANUAL
    if rel in MANUAL.EXTRA_TITLES:
        specs.insert(0, MANUAL.EXTRA_TITLES[rel])
    # Two MODEM SETUP rows have no free patch slot for the automatic placer.
    if rel == 'FRONTEND/ART/OPTION/MODEMSET.QFS':
        specs.append(dict(en=(8, 270, 210, 18), kind='cream', col=grey,
                          zh='配置调制解调器', size=11, place='below',
                          cx=100, py=290, pw=90, ph=15, outline=True))
        specs.append(dict(en=(520, 442, 90, 22), kind='cream', col=grey,
                          zh='取消', size=12, place='right',
                          px=470, cy=452, pw=44, ph=16, outline=True))
    return bank, specs


def main(only=None):
    import bilingual_specs as MANUAL
    skip = set(MANUAL.SPECS.keys())
    for rel in OLD.CONFIGS:
        if rel in skip:
            continue
        if only and rel not in only:
            continue
        try:
            bank, specs = specs_for(rel)
        except Exception as ex:
            print('SKIP', rel, ex)
            continue
        print('BUILD', rel, len(specs), 'captions')
        n = bank.build(specs)
        bank.save(rel)
        changed = sum(1 for a, c in zip(bank.orig, bank.pix) if a != c)
        print('  added', changed, 'pixels')


if __name__ == '__main__':
    main(sys.argv[1:] or None)
