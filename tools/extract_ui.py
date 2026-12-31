#!/usr/bin/env python3
"""Extract player-visible English UI strings from the game sources."""
import os, re, json, collections

from paths import SRC as ROOT, TOOLS
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')
DIRS = ['game/frontend', 'game/sys', 'game/viewer']

def unesc(s):
    return s.replace('\\"', '"').replace('\\n', '\n').replace('\\t', '\t').replace('\\\\', '\\')

SKIP_FILE = re.compile(r'(port_log|log_header|mod_commands|data_manifest|exe_builds|usage_run|stats_sender|update_)')
PATHY = re.compile(r'(/|\\|\.(c|h|cpp|png|qfs|fsh|ffn|dat|cfg|ini|exe|dll|wav|as4|bnk|rpl|txt|zip|ppm|trk|fam|cfm|pbs|tri|vsm|lgt|tgv|ico|icns|sh|plist|inv)\b|://|@|0x|\.\.)', re.I)
FORMAT_HEX = re.compile(r'^(0<[ldu]|0>[ldu]|[0-9a-fA-F]{6,}|[a-z]{2,4}%d|bgn%d|ga%d0|bsg%d|ssg%d)$')
LOGY = re.compile(r'\n|(^[a-z].*[:,]|^[a-z][a-z]+ [a-z]+ (the|not|could|was|is|has|from|in) )')
GERMAN_CHARS = re.compile(r'[äöüßÄÖÜ]|\\x[eE][0-9a-fA-F]{2}|%c')
NONWORD = re.compile(r'^[^\sA-Za-z]+$')
# technical identifiers / keys / path fragments that are not UI
BLACKLIST = set('''!pal no room out of memory view only Auto: %s by %s ABS: %s TC: %s
CD or folder... ISO image... Other folder Other image Choose again
button 1 button 2 <user>%s --managed-updates ../MacOS/tnfs-launcher
.spirited-drive .app/Contents/Resources/ too long tnfs-launcher spirited-drive-menu
TNFS drive TNFS track viewer TNFS asset viewer tnfs-tournament-variants 1
circuit-masters dust-devil-rally bgn%d ssg%d opn%d ga%d0
BACK in %s. (the invitation) Host: off , waiting lap# moving aside
snapped: going on no clipboard here -a -b'''.split('\n'))

def is_ui(t):
    if len(t) < 2 or len(t) > 90: return False
    if '\n' in t: return False
    if PATHY.search(t) or FORMAT_HEX.match(t) or LOGY.search(t) or GERMAN_CHARS.search(t): return False
    if NONWORD.match(t): return False
    if t in BLACKLIST: return False
    # reject all-lowercase identifier-like strings without spaces
    if re.fullmatch(r'[a-z][a-z0-9]*', t) and t not in ('mph', 'km/h'): return False
    if re.fullmatch(r'[A-Z0-9_]{2,12}', t) and not re.search(r'[A-Z]{3,}', t): return False
    if not re.search(r'[A-Za-z]{2,}', t): return False
    return True

def main():
    found = collections.defaultdict(list)
    for d in DIRS:
        for root, _, fs in os.walk(os.path.join(ROOT, d)):
            for f in sorted(fs):
                if not f.endswith(('.c', '.h')): continue
                p = os.path.join(root, f)
                rel = os.path.relpath(p, ROOT)
                if SKIP_FILE.search(rel): continue
                s = open(p, encoding='utf-8', errors='ignore').read()
                s = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n'), s, flags=re.S)
                s = re.sub(r'//[^\n]*', '', s)
                for m in LIT.finditer(s):
                    t = unesc(m.group(1))
                    if is_ui(t): found[t].append(rel)
    # add known important UI strings even if filter is strict
    for t in ['On', 'Off', 'ON', 'OFF', 'Yes', 'No', 'Cancel', 'Done', 'Easy', 'Hard',
              'Multiplayer', 'Exit', 'Game Mode', 'Options', 'Controls', 'Graphics', 'Sound',
              'Back', 'Start', 'Continue', 'Load', 'Save', 'Delete', 'Quit', 'Play',
              'Automatic', 'Manual', ' km/h', ' mph', 'Restomod', 'Restored', 'Stock']:
        if t not in found:
            hits = []
            for root, _, fs in os.walk(os.path.join(ROOT, 'game')):
                for f in fs:
                    if not f.endswith(('.c', '.h')): continue
                    p = os.path.join(root, f)
                    s = open(p, encoding='utf-8', errors='ignore').read()
                    if ('"' + t.replace('"', '\\"') + '"') in s:
                        hits.append(os.path.relpath(p, ROOT))
                        if len(hits) >= 2: break
                if len(hits) >= 2: break
            if hits: found[t] = hits
    out = {k: v[:3] for k, v in sorted(found.items(), key=lambda kv: kv[0])}
    with open(f'{TOOLS}/ui_strings.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('extracted', len(out), 'UI candidate strings')

if __name__ == '__main__':
    main()
