#!/usr/bin/env python3
"""Generate zh_cn.h/zh_cn.c translation table and the character list for FFN font generation."""
import json, re, os, sys

from paths import TOOLS, SRC
DICT = json.load(open(f'{TOOLS}/zh_dict.json', encoding='utf-8'))

def fmt_tokens(s):
    return re.findall(r'%[-+ #0]*\d*(?:\.\d+)?[a-zA-Z]', s)

errors = []
for en, zh in DICT.items():
    if fmt_tokens(en) != fmt_tokens(zh):
        errors.append((en, zh, fmt_tokens(en), fmt_tokens(zh)))
if errors:
    print('FORMAT SPECIFIER MISMATCHES:', len(errors))
    for e in errors[:40]: print(' ', e)
    sys.exit(1)

entries = sorted(DICT.items())
# FNV-1a hash table with power-of-two size
size = 4096
slots = [None] * size
def fnv(s):
    h = 2166136261
    for b in s.encode('utf-8'):
        h = ((h ^ b) * 16777619) & 0xffffffff
    return h
def insert(en, zh):
    h = fnv(en) & (size - 1)
    step = 1
    while slots[h] is not None and slots[h][0] != en:
        h = (h + step) & (size - 1)
        step += 1
    slots[h] = (en, zh)
for en, zh in entries:
    insert(en, zh)
    # Some menu headers uppercase the English text before it reaches the renderer.
    # keep printf specifiers like %d / %s untouched when uppercasing
    up = ''.join(part if part.startswith('%') else ''.join(c.upper() if 'a' <= c <= 'z' else c for c in part)
                 for part in re.split(r'(%[-+ #0]*\d*(?:\.\d+)?[a-zA-Z])', en))
    if up != en: insert(up, zh)

def cstr(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'

with open(f'{SRC}/game/sys/zh_cn.h', 'w', encoding='utf-8') as f:
    f.write('''/* Simplified Chinese localisation of the frontend text (GPL-3.0-or-later).
 * zh_cn() maps an English UI string to its Chinese translation; unknown strings pass through. */
#ifndef TNFS_ZH_CN_H
#define TNFS_ZH_CN_H
const char *zh_cn(const char *text);
#endif
''')

with open(f'{SRC}/game/sys/zh_cn.c', 'w', encoding='utf-8') as f:
    f.write('''#include "game/sys/zh_cn.h"
#include <string.h>

typedef struct { const char *en, *zh; } ZhEntry;

''')
    f.write(f'enum {{ TABLE_SIZE = {size} }};\n')
    f.write('static const ZhEntry TABLE[TABLE_SIZE] = {\n')
    for i, slot in enumerate(slots):
        if slot is None:
            f.write('    { NULL, NULL },\n')
        else:
            f.write(f'    {{ {cstr(slot[0])}, {cstr(slot[1])} }},\n')
    f.write('};\n\n')
    f.write('''static unsigned hash_of(const char *s)
{
    unsigned h = 2166136261u;
    for (const unsigned char *p = (const unsigned char *)s; *p; p++) h = (h ^ *p) * 16777619u;
    return h;
}

const char *zh_cn(const char *text)
{
    if (text == NULL || text[0] == '\\0') return text;
    unsigned h = hash_of(text) & (TABLE_SIZE - 1);
    unsigned step = 1;
    while (TABLE[h].en != NULL) {
        if (strcmp(TABLE[h].en, text) == 0) return TABLE[h].zh;
        h = (h + step++) & (TABLE_SIZE - 1);
    }
    return text;
}
''')

chars = set()
for zh in DICT.values():
    for ch in zh:
        if ord(ch) > 0x7F: chars.add(ch)
# extra common chars for robustness
chars.update('极品飞车特别版汉化菜单设置游戏赛道车辆速度改装原版修复多人联机公里时英等级简单困难开启')
for ch in '，。：？！（）《》·—…°': chars.add(ch)
with open(f'{TOOLS}/zh_chars.txt', 'w', encoding='utf-8') as f:
    f.write(''.join(sorted(chars)))
print(f'generated {len(entries)} translations, {len(chars)} unique non-ASCII glyphs')
