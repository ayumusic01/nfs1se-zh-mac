#!/usr/bin/env python3
import json, re, os
from paths import TOOLS, SRC
hi = json.load(open(f'{TOOLS}/ui_high.json'))
allS = json.load(open(f'{TOOLS}/ui_strings.json'))
BAD = re.compile(r'[äöüßÄÖÜ]|\\x[eE][0-9a-fA-F]{2}|%c')
PATH = re.compile(r'(\.h\b|\.c\b|\.qfs|\.inv|\.png|\.fsh|\.dll|\.exe|\.dat|\.cfg|\.ini|/|\\)')

sel = set()
for i, k in enumerate(hi):
    if i >= 500: break
    if BAD.search(k) or PATH.search(k): continue
    if re.fullmatch(r'[a-z0-9_]{2,12}', k): continue
    if k.startswith(('TNFS_', 'con', 'check/', 'option/', 'stats/', 'tracksel/', 'gamedata')): continue
    sel.add(k)

for k in allS:
    if BAD.search(k) or PATH.search(k) or '\n' in k: continue
    if not re.match(r'^[A-Z0-9]', k) and not k.startswith(('%', ' km', ' mph')): continue
    if re.search(r'\b(the|could|was|not|from|with|into|onto|when|that)\b', k, re.I) and len(k.split()) > 5: continue
    sel.add(k)

for path in ['game/frontend/extras_menu.c', 'game/frontend/controls_plus_private.h']:
    s = open(f'{SRC}/{path}').read()
    for m in re.finditer(r'"([A-Za-z][^"\n]{2,60})"', s):
        t = m.group(1)
        if not PATH.search(t) and not BAD.search(t): sel.add(t)

# remove obvious technical identifiers
sel = {s for s in sel if not re.fullmatch(r'[A-Z]{1,4}\d?[a-z]?\d?', s)}
out = sorted(sel)
json.dump(out, open(f'{TOOLS}/translate_list.json', 'w'), ensure_ascii=False, indent=1)
print('to translate', len(out))
