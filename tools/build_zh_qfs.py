#!/usr/bin/env python3
"""Build localized QFS art banks for the major frontend screens."""
import os, sys, subprocess, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from patch_qfs_art import Bank, localize

from paths import ROOT, DATA as CD, TOOL
WORK = f'{ROOT}/work/zh_qfs'
OUT = f'{ROOT}/work/zh_qfs_out'

CONFIGS = {}

CONFIGS['FRONTEND/ART/OPTION/OPTIONS.QFS'] = dict(
    pairs=[
        ('Tral', 'Trad', '变速箱', 20), ('Absl', 'Absd', '防抱死', 21),
        ('Trcl', 'Trcd', '牵引力控制', 20), ('Audl', 'Audd', '音频', 21),
        ('Gral', 'Grad', '画面细节', 20), ('Conl', 'Cond', '控制设置', 21),
        ('Loal', 'Load', '读取与保存', 20), ('Crel', 'Cred', '制作人员', 21),
        ('Donl', 'Dond', '完成', 21), ('Canl', 'Cand', '取消', 21),
        ('Autl', 'Autd', '自动', 21), ('Manl', 'Mand', '手动', 21),
        ('On1l', 'On1d', '开', 21), ('Of1l', 'Of1d', '关', 21),
        ('N/1l', 'N/1d', '不可用', 20), ('On2l', 'On2d', '开', 21),
        ('Of2l', 'Of2d', '关', 21), ('N/2l', 'N/2d', '不可用', 21),
    ],
    extras=[('Loam', (150, 145, 140))],
    bgnd_title=dict(text='选 项', w=160, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
)

CONFIGS['FRONTEND/ART/CONTROL/GAMEMODE.QFS'] = dict(
    pairs=[
        ('sinl', 'sind', '单人游戏', 21, (175, 128)),
        ('modl', 'modd', '调制解调器/串口', 16, (190, 200)),
        ('netl', 'netd', '网络', 21, (230, 275)),
        ('exil', 'exid', '退出', 21, (270, 350)),
    ],
    # The two taglines under the mode selector are engine-drawn and translated by zh_cn().
    bgnd_title=dict(text='游戏模式', w=210, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
)

CONFIGS['FRONTEND/ART/CONTROL/CENTRAL.QFS'] = dict(
    pairs=[
        ('oppl', 'oppd', '对手', 19),
        ('optl', 'optd', '选项', 20),
        ('chal', 'chad', '聊天', 20),
        ('canl', 'cand', '取消', 20),
    ],
    singles=[('plad', '玩家', 16, (22, 280)), ('racd', '比赛类型', 16, (90, 382)),
             ('locd', '赛道', 16, (340, 382))],
    bgnd_title=dict(text='控制中心', w=315, h=36, x=6, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
    bgnd_labels=[
        dict(text='开赛', w=75, h=26, x=4, y=429, size=21, rgb=(255, 80, 60), base_rgb=(150,128,102)),
    ],
)

CONFIGS['FRONTEND/ART/OPTION/AUDIO.QFS'] = dict(
    pairs=[
        ('Sonl', 'Sond', '歌曲', 20),
        ('Shuy', 'Shuy', '随机播放', 18), ('Shug', 'Shug', '随机电子', 16),
        ('Shuo', 'Shuo', '随机摇滚', 16),
        ('Racl', 'Racd', '比赛音乐', 20), ('Menl', 'Mend', '菜单音乐', 20),
        ('Soul', 'Soud', '音效', 21), ('Spel', 'Sped', '语音', 21),
        ('Audl', 'Audd', '音频模式', 20),
        ('3del', '3ded', '3D 增强', 20),
        ('Onul', 'Onud', '开', 21), ('Oful', 'Ofud', '关', 21),
        ('Ondl', 'Ondd', '开', 21), ('Ofdl', 'Ofdd', '关', 21),
        ('16bl', '16bd', '16位立体声', 17), ('8bil', '8bid', '8位单声道', 17),
        ('8bml', '8bmd', '8位立体声', 17), ('8bsl', '8bsd', '8位单声道', 17),
        ('Donl', 'Dond', '完成', 21), ('Canl', 'Cand', '取消', 21),
    ],
    bgnd_title=dict(text='音 频', w=200, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
)

CONFIGS['FRONTEND/ART/OPTION/GRAPHICS.QFS'] = dict(
    pairs=[
        ('scrl', 'scrd', '屏幕分辨率', 20),
        ('320l', '320d', '320×200', 18), ('640l', '640d', '640×480', 18),
        ('winl', 'wind', '窗口大小', 20),
        ('full', 'fuld', '全屏', 20), ('smal', 'smad', '小窗口', 20), ('wmdl', 'wmdd', '中窗口', 20),
        ('imal', 'imad', '画质', 21),
        ('atll', 'atld', '高', 20), ('atml', 'atmd', '中', 20), ('ihil', 'ihid', '低', 20),
        ('ilwl', 'ilwd', '自动低', 18), ('intl', 'intd', '隔行', 18), ('imdl', 'imdd', '自动中', 18),
        ('vanl', 'vand', '视距', 20),
        ('farl', 'fard', '远', 20), ('clsl', 'clsd', '中', 20), ('vmdl', 'vmdd', '近', 20),
        ('carl', 'card', '车辆细节', 20),
        ('chil', 'chid', '高', 20), ('clwl', 'clwd', '低', 20),
        ('horl', 'hord', '地平线', 20),
        ('honl', 'hond', '开', 21), ('offl', 'offd', '关', 21),
        ('donl', 'dond', '完成', 21), ('canl', 'cand', '取消', 21),
    ],
    bgnd_title=dict(text='画面细节', w=300, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
)

CONFIGS['FRONTEND/ART/OPTION/CNTRLSET.QFS'] = dict(
    pairs=[
        ('strl', 'strd', '转向', 21), ('lrtd', 'lrtl', '左/右', 20),
        ('stjl', 'stjd', '键盘', 20), ('stkl', 'stkd', '手柄', 20), ('stml', 'stmd', '鼠标', 20),
        ('accl', 'accd', '加速/刹车', 20),
        ('acjl', 'acjd', '键盘', 20), ('ackl', 'ackd', '手柄', 20), ('acml', 'acmd', '鼠标', 20),
        ('udnl', 'udnd', '上/下', 20), ('ubtl', 'ubtd', '按键', 20),
        ('shfl', 'shfd', '升/降挡', 20),
        ('shjl', 'shjd', '键盘', 20), ('shkl', 'shkd', '手柄', 20), ('shml', 'shmd', '鼠标', 20),
        ('lbtl', 'lbtd', '按键', 20),
        ('caml', 'camd', '视角', 21), ('cakl', 'cakd', '键盘', 20),
        ('hndl', 'hndd', '手刹', 21), ('hbkl', 'hbkd', '键盘', 20),
        ('hrnl', 'hrnd', '喇叭', 21), ('hnkl', 'hnkd', '键盘', 20),
        ('call', 'cald', '校准手柄', 20),
        ('enac', 'enbr', '请按键…', 20),
        ('donl', 'dond', '完成', 21), ('canl', 'cand', '取消', 21),
    ],
    bgnd_title=dict(text='控制设置', w=280, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
)

CONFIGS['FRONTEND/ART/OPTION/LOADSAVE.QFS'] = dict(
    pairs=[
        ('savl', 'savd', '保存锦标赛', 19),
        ('loal', 'load', '读取锦标赛', 19),
        ('dlgl', 'dlgd', '删除锦标赛', 19),
        ('sarl', 'sard', '保存回放/集锦', 19),
        ('vwrl', 'vwrd', '观看回放', 19),
        ('vwhl', 'vwhd', '观看集锦', 19),
        ('dlrl', 'dlrd', '删除回放/集锦', 19),
        ('donl', 'dond', '完成', 21),
    ],
    bgnd_title=dict(text='读取与保存', w=260, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
)

CONFIGS['FRONTEND/ART/CONTROL/GAMEMOD2.QFS'] = dict(
    pairs=[
        ('sinl', 'sind', '单人游戏', 21),
        ('modl', 'modd', '调制解调器/串口', 16),
        ('exil', 'exid', '退出', 21),
    ],
    bgnd_title=dict(text='游戏模式', w=210, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(150,128,102)),
)

CHECK_TITLE = dict(text='检查点', w=250, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(90, 145, 135))
CHECK_PAIRS = [
    ('conl', 'cond', '继续', 21), ('repl', 'repd', '回放', 21),
    ('higl', 'higd', '精彩集锦', 19), ('gmol', 'gmod', '游戏选项', 20),
    ('gmsl', 'gmsd', '比赛排名', 20), ('chal', 'chad', '聊天模式', 20),
    ('quil', 'quid', '退出游戏', 20),
]
CONFIGS['FRONTEND/ART/CHECK/CHKMENU.QFS'] = dict(pairs=CHECK_PAIRS, bgnd_title=CHECK_TITLE)

FIN_TITLE = dict(text='完 赛', w=250, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(90, 145, 135))
FIN_PAIRS = [
    ('conl', 'cond', '控制中心', 19), ('repl', 'repd', '回放', 21),
    ('higl', 'higd', '精彩集锦', 19), ('gmol', 'gmod', '游戏选项', 20),
    ('gmsl', 'gmsd', '比赛排名', 20), ('chal', 'chad', '聊天模式', 20),
]
CONFIGS['FRONTEND/ART/CHECK/FINMENU.QFS'] = dict(pairs=FIN_PAIRS, bgnd_title=FIN_TITLE)

CONFIGS['FRONTEND/ART/CHECK/PAUSE.QFS'] = dict(
    pairs=[
        ('conl', 'cond', '继续', 21), ('repl', 'repd', '回放', 21),
        ('audl', 'audd', '音频', 21), ('gral', 'grad', '画面细节', 19),
        ('chal', 'chad', '聊天模式', 19), ('quil', 'quid', '退出当前比赛', 19),
    ],
    bgnd_title=dict(text='暂 停', w=250, h=36, x=4, y=56, size=22, rgb=(255, 80, 60), base_rgb=(90, 145, 135)),
)

CONFIGS['FRONTEND/ART/WINNER.QFS'] = dict(
    bgnd_labels=[
        dict(text='冠 军', w=300, h=46, x=330, y=404, tw=180, th=46, text_x=395, text_y=404,
             size=32, rgb=(255, 255, 255), base_rgb=(40, 95, 140)),
    ],
)

# Track selection screens (9 stage tracks share the same layout)
TRACKSEL_PAIRS = [
    ('timl', 'timd', '时段', 18),
    ('evel', 'eved', '傍晚', 18), ('midl', 'midd', '正午', 18), ('morl', 'mord', '清晨', 18),
    ('donl', 'dond', '完成', 20), ('besl', 'besd', '最佳成绩', 18),
]
TRACKSEL_COMMON = [
    dict(text='路段长度', w=190, h=18, x=2, y=342, size=15, rgb=(240, 235, 215)),
    dict(text='赛道长度', w=170, h=18, x=2, y=366, size=15, rgb=(240, 235, 215)),
        dict(text='《公路赛道》', w=185, h=20, x=218, y=446, size=15, rgb=(240, 235, 215)),
]
for stem, zh, tw in [
    ('ALP', '阿尔卑斯', 180), ('AUT', '秋色山谷', 430), ('BRUN', '赤岩鬼镇', 350),
    ('CITY', '都市', 130), ('COAST', '海岸公路', 230),
    ('RUST', '荒漠锈泉', 470), ('TROP', '钢城都会', 370), ('VERT', '绝壁山脊', 360),
]:
    CONFIGS[f'FRONTEND/ART/TRACKSEL/{stem}SEL.QFS'] = dict(
        pairs=TRACKSEL_PAIRS,
        bgnd_labels=[dict(text=zh, w=tw, h=32, x=8, y=8, size=25, rgb=(255, 255, 255))]
                    + TRACKSEL_COMMON,
    )

CONFIGS['FRONTEND/ART/TRACKSEL/LOSTSEL.QFS'] = dict(
    pairs=[('lapl', 'lapd', '圈数', 20), ('donl', 'dond', '完成', 20), ('besl', 'besd', '最佳成绩', 18)],
    bgnd_labels=[
        dict(text='拉斯维加斯', w=310, h=32, x=8, y=8, size=25, rgb=(255, 255, 255)),
        dict(text='赛道长度', w=170, h=18, x=2, y=342, size=15, rgb=(240, 235, 215)),
        dict(text='《公路赛道》', w=185, h=20, x=218, y=446, size=15, rgb=(240, 235, 215)),
    ],
)

# Car showcase: same layout for all 8 cars
SHOW_PAIRS = [
    ('donl', 'dond', '完成', 21),
]
SHOW_STRIPS = [
    ('gen', '常规', 169, 117, 0, 94, 169, 23, (133, 165), 20),
    ('per', '性能', 225, 127, 0, 104, 225, 23, (306, 77), 20),
    ('vid', '视频', 139, 114, 0, 90, 139, 24, (306, 208), 20),
    ('his', '历史', 167, 122, 0, 96, 167, 26, (449, 245), 20),
    ('eng', '机械', 254, 87, 0, 63, 254, 24, (82, 326), 20),
]
SHOW_BGND = [
    dict(text='车辆展示', w=270, h=32, x=6, y=58, size=26, rgb=(255, 100, 70), base_rgb=(15, 25, 110)),
    dict(text='下一辆车', w=155, h=28, x=228, y=427, size=20, base_rgb=(15, 25, 110), rgb=(255,250,235)),
]
for car in ['RX7', 'NSX', 'SUPRA', '911', 'VETTE', 'VIPER', '512TR', 'DIABLO']:
    CONFIGS[f'FRONTEND/SHOW/{car}.QFS'] = dict(
        pairs=SHOW_PAIRS, bgnd_labels=SHOW_BGND,
        strips=[dict(tag=t, text=txt, w=sw, h=sh, sx=sx, sy=sy, sw=sw, sh=sh, at=at, size=sz)
                for t, txt, w, h, sx, sy, sw, sh, at, sz in SHOW_STRIPS],
    )


def build(rel, cfg):
    src = f'{DATA}/{rel}'
    tag = rel.replace('/', '_').replace('.', '_')
    ins = f'{WORK}/{tag}_inspect'
    os.makedirs(ins, exist_ok=True)
    subprocess.run([TOOL, 'inspect', src, ins], check=True, stdout=subprocess.DEVNULL)
    bank = Bank(ins)
    groups = []
    for row in cfg.get('pairs', []):
        l, d, t, s = row[:4]
        a = row[4] if len(row) > 4 else None
        groups.append(dict(lit=l, dark=d, text=t, size=s, at=a))
    # attach extras (e.g. disabled grey variants) to matching dark tag
    for tag_extra, tone in cfg.get('extras', []):
        for g in groups:
            pass
    localize(bank, groups, f'{WORK}/{tag}_render',
             bgnd_title=cfg.get('bgnd_title'), bgnd_labels=cfg.get('bgnd_labels'), strips=cfg.get('strips'))
    # localize() replaces shapes['bgnd'][0] with a fresh tuple; refresh the alias
    bank.bgnd = bank.first('bgnd')
    # handle disabled / third variants
    for extra_tag, tone in cfg.get('extras', []):
        # find partner dark/lit of same size & position from groups
        ex = bank.first(extra_tag)
        if ex is None: continue
        ref = None
        for g in groups:
            d = bank.first(g['dark'])
            if d and d[1] == ex[1] and d[2] == ex[2]:
                ref = g; break
        if ref is None: continue
        mk = open(f"{WORK}/{tag}_render/{ref['dark']}.mask", 'rb').read()
        col = bank.nearest_rgb if hasattr(bank, 'nearest_rgb') else None
        from patch_qfs_art import nearest_index
        c = nearest_index(bank.pal, tone)
        base = bytearray(ex[3])
        # keep patch's own background? use clean solid from border
        vals = []
        for x in range(ex[1]):
            vals.append(ex[3][x]); vals.append(ex[3][(ex[2] - 1) * ex[1] + x])
        def rgb(i): return tuple(bank.pal[i * 3 + k] for k in range(3))
        avg = tuple(sum(rgb(i)[k] for i in vals) / len(vals) for k in range(3))
        bi = min(range(256), key=lambda i: sum((rgb(i)[k] - avg[k]) ** 2 for k in range(3)))
        img = bytearray([bi]) * (ex[1] * ex[2])
        bank.draw_mask(img, ex[1], ex[2], mk, ex[1], ex[2], 0, 0, c, None)
        bank.shapes[extra_tag][0] = (extra_tag, ex[1], ex[2], img, ex[4])
        bank.mark(extra_tag)
    # Single labels burnt into bgnd (patched both as a standalone shape and on bgnd)
    from patch_qfs_art import nearest_index
    pal = bank.pal
    def rgb(i): return (pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2])
    def nearest_rgb(target):
        return min(range(256), key=lambda i: sum((pal[i * 3 + k] - target[k]) ** 2 for k in range(3)))
    for single_tag, text, sz, at in cfg.get('singles', []):
        s = bank.first(single_tag)
        if s is None: continue
        name, sw, sh, spix, meta = s
        ox, oy = at if at else bank.locate(s, bank.bgnd)
        mk = bank.render_all([dict(key='_s_' + single_tag, text=text, w=sw, h=sh, size=sz)],
                             f'{WORK}/{tag}_render')['_s_' + single_tag][0]
        # Smooth local background from the patch's own top/bottom border rows
        top = tuple(sum(rgb(spix[x])[k] for x in range(sw)) / sw for k in range(3))
        bot = tuple(sum(rgb(spix[(sh - 1) * sw + x])[k] for x in range(sw)) / sw for k in range(3))
        img = bytearray()
        for y in range(sh):
            t = y / max(sh - 1, 1)
            img.extend([nearest_rgb(tuple(top[k] * (1 - t) + bot[k] * t for k in range(3)))] * sw)
        col = nearest_index(pal, (245, 235, 215))
        shadow = nearest_index(pal, (0, 0, 0))
        bank.draw_mask(img, sw, sh, mk, sw, sh, 0, 0, col, shadow)
        bank.shapes[single_tag][0] = (single_tag, sw, sh, img, meta)
        bank.mark(single_tag)
        bg = bank.shapes['bgnd'][0]
        bw = bg[1]
        for y in range(sh):
            bg[3][(oy + y) * bw + ox:(oy + y) * bw + ox + sw] = img[y * sw:(y + 1) * sw]
        bank.mark('bgnd')
    tsv = f'{WORK}/{tag}.tsv'
    bank.write_patches(tsv)
    dst = f'{OUT}/{rel}'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.run([TOOL, 'patch', src, tsv, dst], check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    print('BUILT', rel)


# Secondary menus (only used for bilingual caption translation mapping)
CONFIGS['FRONTEND/ART/CHECK/CHKOPTS.QFS'] = dict(
    bgnd_title=dict(text='选 项', w=140, h=36, x=4, y=56, size=22),
    pairs=[
        ('audl', 'audd', '音频', 14), ('gral', 'grad', '画面细节', 14),
        ('conl', 'cond', '控制设置', 14), ('loal', 'load', '读取与保存', 14),
        ('donl', 'dond', '完成', 14), ('canl', 'cand', '取消', 14),
    ],
)
CONFIGS['FRONTEND/ART/CHECK/CHKCHAT.QFS'] = dict(
    bgnd_title=dict(text='聊天模式', w=210, h=36, x=4, y=56, size=22),
    pairs=[('donl', 'dond', '完成', 14)],
)
CONFIGS['FRONTEND/ART/CHECK/CHCONSET.QFS'] = dict(
    bgnd_title=dict(text='控制设置', w=280, h=36, x=4, y=56, size=22),
    pairs=[
        ('strl', 'strd', '转向', 12), ('lrtd', 'lrtl', '左/右', 12),
        ('stjl', 'stjd', '键盘', 11), ('stkl', 'stkd', '手柄', 11), ('stml', 'stmd', '鼠标', 11),
        ('accl', 'accd', '加速/刹车', 12),
        ('acjl', 'acjd', '键盘', 11), ('ackl', 'ackd', '手柄', 11), ('acml', 'acmd', '鼠标', 11),
        ('udnl', 'udnd', '上/下', 12), ('ubtl', 'ubtd', '按键', 12),
        ('shfl', 'shfd', '升/降挡', 12),
        ('shjl', 'shjd', '键盘', 11), ('shkl', 'shkd', '手柄', 11), ('shml', 'shmd', '鼠标', 11),
        ('lbtl', 'lbtd', '按键', 12), ('caml', 'camd', '视角', 12), ('cakl', 'cakd', '键盘', 11),
        ('hndl', 'hndd', '手刹', 12), ('hbkl', 'hbkd', '键盘', 11),
        ('hrnl', 'hrnd', '喇叭', 12), ('hnkl', 'hnkd', '键盘', 11),
        ('call', 'cald', '校准手柄', 12),
        ('donl', 'dond', '完成', 13), ('canl', 'cand', '取消', 13),
    ],
)
CONFIGS['FRONTEND/ART/OPTION/MODEMSET.QFS'] = dict(
    bgnd_title=dict(text='调制解调器设置', w=280, h=36, x=4, y=56, size=22),
    pairs=[
        ('Conl', 'Cond', '连接', 13), ('Modl', 'Modd', '调制解调器', 12), ('Dirl', 'Dird', '直连', 12),
        ('Setl', 'Setd', '设置号码', 13), ('Dial', 'Diad', '拨号', 13), ('Ansl', 'Ansd', '应答', 13),
        ('Cofl', 'Cofd', '配置调制解调器', 12), ('Dell', 'Deld', '删除号码', 12),
        ('Caal', 'Caad', '取消', 13),
    ],
)
CONFIGS['FRONTEND/ART/OPTION/NETSET.QFS'] = dict(
    bgnd_title=dict(text='网络设置', w=220, h=36, x=4, y=56, size=22),
    pairs=[
        ('Serl', 'Serd', '服务器', 13), ('Sell', 'Seld', '选择游戏', 12),
        ('Viel', 'Vied', '仅查看', 12), ('Nol', 'Nod', '否', 12), ('Yesl', 'Yesd', '是', 12),
    ],
)
CONFIGS['FRONTEND/ART/OPTION/MODCONF.QFS'] = dict(
    bgnd_title=dict(text='调制解调器配置', w=300, h=36, x=4, y=56, size=22),
    pairs=[
        ('modl', 'modd', '调制解调器', 13), ('irql', 'irqd', '中断', 13),
        ('coml', 'comd', '串口', 13), ('phol', 'phod', '电话', 13),
        ('dial', 'diad', '拨号', 13), ('inil', 'inid', '初始化', 13),
        ('donl', 'dond', '完成', 13), ('canl', 'cand', '取消', 13),
    ],
)

if __name__ == '__main__':
    targets = sys.argv[1:] if len(sys.argv) > 1 else list(CONFIGS.keys())
    for rel in targets:
        if rel in CONFIGS:
            build(rel, CONFIGS[rel])
