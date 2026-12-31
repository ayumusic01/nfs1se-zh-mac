#!/usr/bin/env python3
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from patch_qfs_art import Bank, localize

from paths import CD, WORK, TOOL
ROOT = os.path.join(CD, 'FRONTEND/ART')

src = f'{ROOT}/OPTION/OPTIONS.QFS'
ins = f'{WORK}/options_inspect'
out = f'{WORK}/OPTIONS.QFS'
os.makedirs(ins, exist_ok=True)
subprocess.run([TOOL, 'inspect', src, ins], check=True)
bank = Bank(ins)

pairs = [
    ('Tral', 'Trad', '变速箱', 16),
    ('Absl', 'Absd', '防抱死', 16),
    ('Trcl', 'Trcd', '牵引力控制', 16),
    ('Audl', 'Audd', '音频', 16),
    ('Gral', 'Grad', '画面细节', 16),
    ('Conl', 'Cond', '控制设置', 16),
    ('Loal', 'Load', '读取与保存', 16),
    ('Crel', 'Cred', '制作人员', 16),
    ('Donl', 'Dond', '完成', 17),
    ('Canl', 'Cand', '取消', 17),
    ('Autl', 'Autd', '自动', 17),
    ('Manl', 'Mand', '手动', 17),
    ('On1l', 'On1d', '开', 17),
    ('Of1l', 'Of1d', '关', 17),
    ('N/1l', 'N/1d', '不可用', 16),
    ('On2l', 'On2d', '开', 17),
    ('Of2l', 'Of2d', '关', 17),
    ('N/2l', 'N/2d', '不可用', 16),
]
groups = [dict(lit=l, dark=d, text=t, size=s, extra=([('Loam',(150,145,140))] if d=='Load' else [])) for l, d, t, s in pairs]
localize(bank, groups, f'{WORK}/options_render',
         bgnd_title=dict(text='选 项', w=160, h=30, x=4, y=60, size=24, rgb=(255, 45, 45)))
tsv = f'{WORK}/options_patch.tsv'
bank.write_patches(tsv)
subprocess.run([TOOL, 'patch', src, tsv, out], check=True)
print('WROTE', out)

