#!/usr/bin/env python3
"""Caption specs for bilingual QFS localization.

Each spec places a borderless Chinese caption near the English original:
  en=(x,y,w,h)  search box for the English ink (used to measure its exact centre/colour)
  kind='red'|'cream'|'gold'|'white'
  zh='中文'      caption text
  size=N         font size in points
  place='below'|'above'|'right'|'left'
  py / px        fixed top / left coordinate for 'below'/'above' / 'right'/'left'
  pw / ph        caption box size (renderer centres text inside it)
"""

CREAM_C = (238, 222, 198)
WHITE_C = (245, 245, 245)
RED_C = (238, 0, 0)
MAGENTA_C = (232, 70, 160)  # brighter same-hue tone for dark magenta dial-up titles

# Common car-showcase layout, shared by all 8 SHOW/*.QFS banks
def show_specs(car_zh):
    return [
        dict(en=(0, 10, 560, 36), kind='white', col=(245, 245, 245), zh=car_zh,
             size=16, place='below', py=44, pw=320, ph=18),
        dict(en=(0, 62, 280, 32), kind='red', col=(238, 0, 0), zh='车辆展示',
             size=16, place='below', py=94, pw=180, ph=18),
        dict(en=(170, 258, 135, 26), kind='white', col=(238, 222, 198), zh='概览',
             size=12, place='below', py=286, pw=70, ph=15, cx=237),
        dict(en=(305, 178, 165, 24), kind='white', col=(238, 222, 198), zh='性能',
             size=12, place='right', px=470, pw=56, ph=16, cy=191),
        dict(en=(305, 296, 80, 22), kind='white', col=(238, 222, 198), zh='视频',
             size=12, place='below', py=321, pw=70, ph=15, cx=342),
        dict(en=(450, 346, 100, 22), kind='white', col=(238, 222, 198), zh='历史',
             size=12, place='below', py=372, pw=70, ph=15, cx=497),
        dict(en=(85, 390, 145, 24), kind='white', col=(238, 222, 198), zh='机械',
             size=12, place='below', py=417, pw=70, ph=15),
        dict(en=(6, 438, 72, 22), kind='white', col=(238, 222, 198), zh='完成',
             size=12, place='below', py=459, pw=60, ph=16),
        dict(en=(248, 438, 136, 22), kind='white', col=(238, 222, 198), zh='下一辆车',
             size=12, place='below', py=459, pw=100, ph=16),
    ]


SPECS = {}

# ---- First batch: the pages the user pointed out ----
SPECS['FRONTEND/ART/CONTROL/CENTRAL.QFS'] = [
    dict(en=(0, 58, 330, 34), kind='red', col=(238, 0, 0), zh='控制中心',
         size=18, place='below', py=90, pw=314, ph=20, cx=162.5),
    dict(en=(18, 280, 80, 16), kind='cream', col=(232, 214, 182), zh='玩家',
         size=12, place='below', py=297, pw=50, ph=14, cx=48.5),
    dict(en=(338, 216, 90, 15), kind='cream', col=(232, 214, 182), zh='对手',
         size=12, place='below', py=229, pw=73, ph=14, cx=377.0),
    dict(en=(88, 383, 115, 16), kind='cream', col=(232, 214, 182), zh='比赛类型',
         size=12, place='below', py=398, pw=76, ph=14, cx=132.5),
    dict(en=(338, 383, 95, 16), kind='cream', col=(232, 214, 182), zh='赛道',
         size=12, place='below', py=398, pw=65, ph=14, cx=376.0),
    dict(en=(0, 440, 85, 20), kind='red', col=(238, 0, 0), zh='开赛',
         size=13, place='above', py=424, pw=61, ph=16, cx=38.0),
    dict(en=(150, 440, 130, 20), kind='cream', col=(238, 222, 198), zh='选项',
         size=13, place='above', py=424, pw=102, ph=16, cx=217.5),
    dict(en=(360, 440, 90, 20), kind='cream', col=(238, 222, 198), zh='聊天',
         size=13, place='above', py=424, pw=74, ph=16, cx=408.5),
    dict(en=(500, 440, 130, 20), kind='cream', col=(238, 222, 198), zh='取消',
         size=13, place='above', py=424, pw=122, ph=16, cx=560.5, outline=True),
]

# ---- Audio options page: same borderless centred style as CONTROL CENTRAL ----
SPECS['FRONTEND/ART/OPTION/AUDIO.QFS'] = [
    dict(en=(4, 60, 115, 26), kind='cream', col=(0, 157, 206), zh='音频',
         size=14, place='right', px=128, pw=64, ph=20, cy=74),
    dict(en=(3, 104, 72, 25), kind='cream', col=CREAM_C, zh='歌曲',
         size=12, place='right', px=80, pw=42, ph=16, cy=114),
    dict(en=(302, 104, 209, 27), kind='gold', col=(230, 165, 16), zh='随机播放',
         size=12, place='above', py=88, pw=66, ph=15, cx=449),
    dict(en=(4, 146, 144, 26), kind='cream', col=CREAM_C, zh='比赛音乐',
         size=12, place='right', px=155, pw=70, ph=16, cy=154),
    dict(en=(4, 189, 146, 25), kind='cream', col=CREAM_C, zh='菜单音乐',
         size=12, place='right', px=155, pw=70, ph=16, cy=199),
    dict(en=(4, 232, 184, 25), kind='cream', col=CREAM_C, zh='音效',
         size=12, place='right', px=195, pw=42, ph=16, cy=242),
    dict(en=(4, 276, 95, 26), kind='cream', col=CREAM_C, zh='语音',
         size=12, place='right', px=105, pw=42, ph=16, cy=283),
    dict(en=(448, 276, 59, 28), kind='cream', col=CREAM_C, zh='开/关',
         size=11, place='right', px=512, pw=44, ph=16, cy=283, outline=True),
    dict(en=(4, 319, 145, 26), kind='cream', col=CREAM_C, zh='音频模式',
         size=12, place='right', px=155, pw=68, ph=16, cy=326),
    dict(en=(336, 319, 176, 26), kind='cream', col=CREAM_C, zh='立体声/单声道（8/16位）',
         size=10, place='below', py=345, pw=140, ph=14, cx=424, outline=True),
    dict(en=(4, 362, 164, 28), kind='cream', col=CREAM_C, zh='3D增强',
         size=12, place='right', px=174, pw=58, ph=16, cy=371),
    dict(en=(446, 362, 69, 25), kind='cream', col=CREAM_C, zh='开/关',
         size=11, place='below', py=390, pw=44, ph=16, cx=480, outline=True),
    dict(en=(6, 442, 81, 26), kind='cream', col=CREAM_C, zh='完成',
         size=12, place='above', py=425, pw=42, ph=15, cx=40),
    dict(en=(521, 442, 110, 26), kind='cream', col=CREAM_C, zh='取消',
         size=12, place='left', px=470, pw=42, ph=16, cy=448, outline=True),
]

# ---- Pause menu: title + seven items, same borderless centred style ----
SPECS['FRONTEND/ART/CHECK/PAUSE.QFS'] = [
    dict(en=(0, 58, 160, 28), kind='red', col=(236, 0, 0), zh='暂停',
         size=14, place='right', px=118, pw=52, ph=20, cy=74),
    dict(en=(5, 110, 122, 23), kind='cream', col=(236, 220, 188), zh='继续',
         size=12, place='right', px=132, pw=42, ph=16, cy=121),
    dict(en=(5, 160, 93, 23), kind='cream', col=(236, 220, 188), zh='回放',
         size=12, place='right', px=102, pw=42, ph=16, cy=171),
    dict(en=(5, 208, 79, 22), kind='cream', col=(236, 220, 188), zh='音频',
         size=12, place='right', px=89, pw=42, ph=16, cy=218),
    dict(en=(5, 256, 201, 23), kind='cream', col=(236, 220, 188), zh='画面细节',
         size=12, place='right', px=211, pw=64, ph=16, cy=267),
    dict(en=(5, 304, 149, 23), kind='cream', col=(236, 220, 188), zh='聊天模式',
         size=12, place='right', px=159, pw=64, ph=16, cy=315),
    dict(en=(5, 352, 236, 25), kind='cream', col=(236, 220, 188), zh='退出当前比赛',
         size=12, place='below', py=379, pw=100, ph=16, cx=123),
]

# ---- Segment standings results page ----
SPECS['FRONTEND/ART/STATS/STANDSEG.QFS'] = [
    dict(en=(0, 140, 220, 16), kind='cream', col=(228, 212, 180), zh='当前排名',
         size=12, place='right', px=222, pw=66, ph=16, cy=149),
    dict(en=(0, 158, 180, 16), kind='cream', col=(228, 212, 180), zh='赛段用时',
         size=12, place='right', px=214, pw=60, ph=16, cy=166),
    dict(en=(0, 178, 220, 16), kind='cream', col=(228, 212, 180), zh='赛道总用时',
         size=12, place='right', px=214, pw=76, ph=16, cy=185),
    dict(en=(0, 204, 190, 16), kind='cream', col=(228, 212, 180), zh='平均速度',
         size=12, place='right', px=184, pw=64, ph=16, cy=215),
    dict(en=(0, 222, 140, 16), kind='cream', col=(228, 212, 180), zh='最高速度',
         size=12, place='right', px=129, pw=64, ph=16, cy=233),
    dict(en=(0, 280, 235, 16), kind='cream', col=(228, 212, 180), zh='最佳赛段用时',
         size=12, place='right', px=230, pw=100, ph=16, cy=288),
    dict(en=(0, 350, 240, 16), kind='cream', col=(228, 212, 180), zh='最高赛段速度',
         size=12, place='right', px=234, pw=100, ph=16, cy=359),
    dict(en=(0, 296, 80, 16), kind='red', col=(220, 0, 0), zh='车手',
         size=10, place='right', px=72, pw=32, ph=14, cy=304),
    dict(en=(295, 296, 60, 16), kind='red', col=(220, 0, 0), zh='用时',
         size=10, place='right', px=348, pw=32, ph=14, cy=304),
    dict(en=(460, 296, 60, 16), kind='red', col=(220, 0, 0), zh='车辆',
         size=10, place='right', px=507, pw=32, ph=14, cy=304, outline=True),
    dict(en=(0, 368, 80, 16), kind='red', col=(220, 0, 0), zh='车手',
         size=10, place='right', px=72, pw=32, ph=14, cy=376),
    dict(en=(295, 366, 70, 16), kind='red', col=(220, 0, 0), zh='速度',
         size=10, place='right', px=360, pw=32, ph=14, cy=375),
    dict(en=(460, 366, 60, 16), kind='red', col=(220, 0, 0), zh='车辆',
         size=10, place='right', px=507, pw=32, ph=14, cy=376, outline=True),
    dict(en=(0, 440, 80, 20), kind='cream', col=(228, 212, 180), zh='完成',
         size=12, place='right', px=78, pw=42, ph=16, cy=450),
]

SPECS['FRONTEND/ART/OPTION/GRAPHICS.QFS'] = [
    dict(en=(0, 58, 320, 32), kind='cream', col=(0, 172, 8), zh='画面细节',
         size=14, place='right', px=324, pw=70, ph=20, cy=75),
    dict(en=(5, 106, 234, 27), kind='cream', col=CREAM_C, zh='屏幕分辨率',
         size=12, place='right', px=245, pw=76, ph=16, cy=120),
    dict(en=(4, 159, 161, 26), kind='cream', col=CREAM_C, zh='窗口大小',
         size=12, place='right', px=172, pw=64, ph=16, cy=172),
    dict(en=(409, 157, 94, 28), kind='cream', col=CREAM_C, zh='全屏/小/中',
         size=10, place='above', py=142, pw=66, ph=14, cx=456, outline=True),
    dict(en=(5, 210, 170, 26), kind='cream', col=CREAM_C, zh='画质',
         size=12, place='right', px=182, pw=42, ph=16, cy=223),
    dict(en=(342, 209, 162, 28), kind='cream', col=CREAM_C, zh='高/中/低/自动',
         size=10, place='above', py=194, pw=84, ph=14, cx=423, outline=True),
    dict(en=(5, 262, 195, 25), kind='cream', col=CREAM_C, zh='视距',
         size=12, place='right', px=207, pw=42, ph=16, cy=274),
    dict(en=(408, 261, 96, 28), kind='cream', col=CREAM_C, zh='远/中/近',
         size=10, place='above', py=246, pw=56, ph=14, cx=456, outline=True),
    dict(en=(5, 315, 140, 26), kind='cream', col=CREAM_C, zh='车辆细节',
         size=12, place='right', px=152, pw=64, ph=16, cy=328),
    dict(en=(437, 313, 65, 27), kind='cream', col=CREAM_C, zh='高/低',
         size=10, place='above', py=298, pw=36, ph=14, cx=469, outline=True),
    dict(en=(5, 366, 104, 26), kind='cream', col=CREAM_C, zh='地平线',
         size=12, place='right', px=116, pw=50, ph=16, cy=379),
    dict(en=(449, 366, 53, 26), kind='cream', col=CREAM_C, zh='开/关',
         size=10, place='below', py=394, pw=36, ph=14, cx=475, outline=True),
    dict(en=(5, 442, 82, 27), kind='cream', col=CREAM_C, zh='完成',
         size=12, place='above', py=425, pw=42, ph=15, cx=46),
    dict(en=(521, 442, 112, 27), kind='cream', col=CREAM_C, zh='取消',
         size=12, place='left', px=470, pw=42, ph=16, cy=455, outline=True),
]

SPECS['FRONTEND/ART/OPTION/CNTRLSET.QFS'] = [
    dict(en=(0, 58, 350, 32), kind='cream', col=(70, 130, 240), zh='控制设置',
         size=14, place='right', px=326, pw=70, ph=20, cy=74),
    dict(en=(2, 106, 125, 27), kind='cream', col=CREAM_C, zh='转向',
         size=12, place='right', px=118, pw=42, ph=16, cy=118),
    dict(en=(274, 106, 121, 27), kind='cream', col=CREAM_C, zh='键盘',
         size=10, place='above', py=90, pw=36, ph=14, cx=334),
    dict(en=(398, 104, 130, 29), kind='cream', col=CREAM_C, zh='左/右',
         size=10, place='above', py=90, pw=44, ph=14, cx=463, outline=True),
    dict(en=(5, 146, 223, 28), kind='cream', col=CREAM_C, zh='加速/刹车',
         size=10, place='right', px=216, pw=58, ph=15, cy=158),
    dict(en=(398, 145, 116, 30), kind='cream', col=CREAM_C, zh='上/下',
         size=10, place='right', px=520, pw=44, ph=15, cy=160, outline=True),
    dict(en=(4, 186, 184, 28), kind='cream', col=CREAM_C, zh='升/降挡',
         size=11, place='right', px=180, pw=64, ph=16, cy=198),
    dict(en=(398, 186, 106, 28), kind='cream', col=CREAM_C, zh='按键',
         size=10, place='right', px=510, pw=36, ph=15, cy=200, outline=True),
    dict(en=(4, 226, 105, 25), kind='cream', col=CREAM_C, zh='视角',
         size=12, place='right', px=100, pw=42, ph=16, cy=238),
    dict(en=(274, 225, 123, 26), kind='cream', col=CREAM_C, zh='键盘',
         size=10, place='right', px=390, pw=36, ph=14, cy=238),
    dict(en=(5, 266, 143, 27), kind='cream', col=CREAM_C, zh='手刹',
         size=12, place='right', px=142, pw=42, ph=16, cy=278),
    dict(en=(274, 266, 125, 29), kind='cream', col=CREAM_C, zh='键盘',
         size=10, place='right', px=390, pw=36, ph=14, cy=278),
    dict(en=(6, 306, 77, 27), kind='cream', col=CREAM_C, zh='喇叭',
         size=12, place='right', px=80, pw=42, ph=16, cy=318),
    dict(en=(274, 306, 127, 27), kind='cream', col=CREAM_C, zh='键盘',
         size=10, place='right', px=390, pw=36, ph=14, cy=318),
    dict(en=(4, 346, 241, 29), kind='cream', col=CREAM_C, zh='校准手柄',
         size=12, place='right', px=250, pw=66, ph=16, cy=358),
    dict(en=(7, 443, 71, 22), kind='cream', col=CREAM_C, zh='完成',
         size=12, place='above', py=425, pw=42, ph=15, cx=42),
    dict(en=(523, 443, 104, 21), kind='cream', col=CREAM_C, zh='取消',
         size=12, place='left', px=470, pw=42, ph=16, cy=452, outline=True),
]

SPECS['FRONTEND/ART/OPTION/LOADSAVE.QFS'] = [
    dict(en=(0, 58, 300, 32), kind='red', col=(220, 72, 0), zh='读取与保存',
         size=14, place='right', px=298, pw=90, ph=20, cy=72),
    dict(en=(4, 109, 216, 32), kind='cream', col=CREAM_C, zh='保存锦标赛',
         size=12, place='right', px=225, pw=76, ph=16, cy=125),
    dict(en=(5, 150, 215, 28), kind='cream', col=CREAM_C, zh='读取锦标赛',
         size=12, place='right', px=225, pw=76, ph=16, cy=164),
    dict(en=(5, 190, 241, 27), kind='cream', col=CREAM_C, zh='删除锦标赛',
         size=12, place='right', px=251, pw=76, ph=16, cy=203),
    dict(en=(5, 230, 315, 29), kind='cream', col=CREAM_C, zh='保存回放/集锦',
         size=11, place='right', px=325, pw=100, ph=16, cy=244, outline=True),
    dict(en=(4, 270, 170, 30), kind='cream', col=CREAM_C, zh='观看回放',
         size=12, place='right', px=179, pw=64, ph=16, cy=285),
    dict(en=(5, 311, 210, 27), kind='cream', col=CREAM_C, zh='观看集锦',
         size=12, place='right', px=220, pw=64, ph=16, cy=324, outline=True),
    dict(en=(6, 351, 332, 28), kind='cream', col=CREAM_C, zh='删除回放/集锦',
         size=11, place='right', px=343, pw=100, ph=16, cy=365, outline=True),
    dict(en=(6, 442, 87, 28), kind='cream', col=CREAM_C, zh='完成',
         size=12, place='above', py=425, pw=42, ph=15, cx=48),
]

SPECS['FRONTEND/ART/CONTROL/GAMEMODE.QFS'] = [
    dict(en=(0, 62, 240, 32), kind='red', col=(238, 0, 0), zh='游戏模式',
         size=16, place='below', py=94, pw=220, ph=20),
    dict(en=(178, 133, 272, 29), kind='cream', col=(238, 222, 198), zh='单人游戏',
         size=14, place='below', py=165, pw=160, ph=16),
    dict(en=(189, 207, 253, 32), kind='cream', col=(238, 222, 198), zh='调制解调器/串口',
         size=12, place='below', py=241, pw=180, ph=16),
    dict(en=(232, 281, 170, 30), kind='cream', col=(238, 222, 198), zh='网络',
         size=14, place='below', py=313, pw=120, ph=16),
    dict(en=(274, 355, 83, 30), kind='cream', col=(238, 222, 198), zh='退出',
         size=14, place='below', py=387, pw=90, ph=16),
]

OPTIONS_MENU = [
    ((6, 107, 162, 26), '变速箱', 14),
    ((6, 140, 62, 25), '防抱死', 14),
    ((6, 175, 216, 25), '牵引力控制', 14),
    ((6, 208, 83, 27), '音频', 14),
    ((6, 243, 197, 25), '画面细节', 14),
    ((6, 277, 194, 27), '控制设置', 14),
    ((6, 313, 184, 26), '读取与保存', 14),
    ((6, 348, 100, 31), '制作人员', 14),
]
SPECS['FRONTEND/ART/OPTION/OPTIONS.QFS'] = [
    dict(en=(0, 62, 160, 32), kind='red', col=(238, 0, 0), zh='选项',
         size=16, place='right', px=165, pw=120, ph=22, cy=78),
] + [
    dict(en=en, kind='cream', col=(238, 222, 198), zh=zh,
         size=sz, place='right', px=200, pw=160, ph=26)
    for en, zh, sz in OPTIONS_MENU
] + [
    dict(en=(372, 107, 133, 25), kind='cream', col=(238, 222, 198), zh='自动/手动',
         size=11, place='right', px=510, pw=125, ph=25, cy=120),
    dict(en=(448, 139, 57, 26), kind='cream', col=(238, 222, 198), zh='开/关/不可用',
         size=10, place='right', px=510, pw=125, ph=25, cy=152),
    dict(en=(6, 442, 80, 24), kind='cream', col=(238, 222, 198), zh='完成',
         size=14, place='right', px=100, pw=110, ph=24),
    dict(en=(520, 442, 112, 24), kind='cream', col=(238, 222, 198), zh='取消',
         size=14, place='left', px=400, pw=110, ph=24, outline=True),
]

SPECS['FRONTEND/SHOW/RX7.QFS'] = show_specs('马自达 RX-7')
SPECS['FRONTEND/SHOW/NSX.QFS'] = show_specs('讴歌 NSX')
SPECS['FRONTEND/SHOW/SUPRA.QFS'] = show_specs('丰田 Supra')
SPECS['FRONTEND/SHOW/911.QFS'] = show_specs('保时捷 911')
SPECS['FRONTEND/SHOW/VETTE.QFS'] = show_specs('雪佛兰科尔维特')
SPECS['FRONTEND/SHOW/VIPER.QFS'] = show_specs('道奇蝰蛇 RT/10')
SPECS['FRONTEND/SHOW/512TR.QFS'] = show_specs('法拉利 512 TR')
SPECS['FRONTEND/SHOW/DIABLO.QFS'] = show_specs('兰博基尼 Diablo')

# ---- Track selection (9 pages share a layout, but their stat rows differ) ----
# Stage tracks: SEGMENT LENGTH / TRACK LENGTH / TIME OF DAY
STAGE_ROWS = (('路段长度', 338), ('赛道长度', 362), ('时段', 386))
# Circuit tracks: TRACK LENGTH / NUMBER OF LAPS / TIME OF DAY
CIRCUIT_ROWS = (('赛道长度', 338), ('圈数', 362), ('时段', 386))
# Lost Vegas: TRACK LENGTH / NUMBER OF LAPS (no time of day)
VEGAS_ROWS = (('赛道长度', 338), ('圈数', 362))


def tracksel_specs(name_zh, cx=70, rows=STAGE_ROWS, zh_x=180):
    s = [
        dict(en=(0, 4, 560, 32), kind='cream', col=WHITE_C, zh=name_zh,
             size=15, place='below', py=34, pw=len(name_zh)*15+14, ph=18, cx=cx, outline=True),
        dict(en=(0, 440, 60, 20), kind='cream', col=CREAM_C, zh='完成',
             size=10, place='right', px=70, pw=48, ph=14, cy=451, outline=True),
        dict(en=(515, 440, 105, 20), kind='cream', col=CREAM_C, zh='最佳成绩',
             size=10, place='left', px=425, pw=85, ph=14, cy=451),
    ]
    for zh, y in rows:
        s.append(dict(en=(0, y, 165, 16), kind='cream', col=CREAM_C, zh=zh,
                      size=10, place='right', px=zh_x, pw=max(44, len(zh) * 11 + 6),
                      ph=15, cy=y + 8, outline=True))
    return s


# zh_x keeps the captions clear of each page's preview window / track map.
for _stem, _zh, _cx, _rows, _zx in [
    ('ALP', '阿尔卑斯', 55, STAGE_ROWS, 200),
    ('AUT', '秋色山谷', 164, CIRCUIT_ROWS, 200),
    ('BRUN', '赤岩鬼镇', 99, CIRCUIT_ROWS, 430),
    ('CITY', '都市', 40, STAGE_ROWS, 200),
    ('COAST', '海岸公路', 69, STAGE_ROWS, 200),
    ('RUST', '荒漠锈泉', 159, CIRCUIT_ROWS, 430),
    ('TROP', '钢城都会', 92, CIRCUIT_ROWS, 200),
    ('VERT', '绝壁山脊', 84, CIRCUIT_ROWS, 460),
    ('LOST', '拉斯维加斯', 79, VEGAS_ROWS, 200),
]:
    SPECS[f'FRONTEND/ART/TRACKSEL/{_stem}SEL.QFS'] = tracksel_specs(_zh, _cx, _rows, _zx)

SPECS['FRONTEND/ART/WINNER.QFS'] = [
    dict(en=(300, 410, 330, 48), kind='cream', col=RED_C, zh='冠军',
         size=22, place='above', py=390, pw=70, ph=28, outline=True),
]

# ---- Secondary menu titles placed clear of the English header ----
EXTRA_TITLES = {
    'FRONTEND/ART/CHECK/CHKCHAT.QFS':
        dict(en=(0, 58, 210, 32), kind='red', col=RED_C, zh='聊天模式',
             size=15, place='right', px=242, pw=100, ph=22, cy=72),
    'FRONTEND/ART/CHECK/CHCONSET.QFS':
        dict(en=(0, 58, 280, 32), kind='red', col=(70, 130, 240), zh='控制设置',
             size=14, place='right', px=328, pw=85, ph=22, cy=72),
    'FRONTEND/ART/CHECK/CHKOPTS.QFS':
        dict(en=(0, 58, 160, 32), kind='red', col=RED_C, zh='选项',
             size=14, place='right', px=158, pw=50, ph=20, cy=72),
    'FRONTEND/ART/OPTION/MODEMSET.QFS':
        dict(en=(0, 58, 240, 32), kind='red', col=MAGENTA_C, zh='调制解调器设置',
             size=14, place='right', px=274, pw=120, ph=22, cy=72),
    'FRONTEND/ART/OPTION/NETSET.QFS':
        dict(en=(0, 58, 220, 32), kind='red', col=MAGENTA_C, zh='网络设置',
             size=14, place='right', px=264, pw=85, ph=22, cy=72),
    'FRONTEND/ART/OPTION/MODCONF.QFS':
        dict(en=(0, 58, 290, 32), kind='red', col=MAGENTA_C, zh='调制解调器配置',
             size=14, place='right', px=394, pw=120, ph=22, cy=72),
}

SPECS['FRONTEND/ART/CHECK/CHKCHAT.QFS'] = [
    EXTRA_TITLES['FRONTEND/ART/CHECK/CHKCHAT.QFS'],
    dict(en=(75, 88, 60, 14), kind='cream', col=CREAM_C, zh='发送中',
         size=10, place='right', px=140, pw=55, ph=14, cy=95),
    dict(en=(85, 258, 100, 14), kind='cream', col=CREAM_C, zh='接收中',
         size=10, place='right', px=205, pw=55, ph=14, cy=265),
    dict(en=(6, 440, 72, 20), kind='cream', col=CREAM_C, zh='完成',
         size=12, place='right', px=82, pw=50, ph=16, cy=451),
]

# ---- Opening title card (TITLE.QFS, shown right after the intro movies) ----
SPECS['FRONTEND/ART/TITLE.QFS'] = [
    dict(en=(205, 105, 220, 18), kind='cream', col=(250, 250, 250), zh='公路与赛道杂志呈献',
         size=15, place='below', cx=314, py=126, pw=200, ph=22, outline=False),
    dict(en=(95, 250, 450, 18), kind='cream', col=(250, 250, 250), zh='极品飞车 SE 特别版',
         size=20, place='below', cx=320, py=274, pw=240, ph=28, outline=False),
    dict(en=(200, 342, 230, 16), kind='cream', col=(250, 250, 250), zh='先锋制作室出品',
         size=14, place='below', cx=314, py=362, pw=140, ph=20, outline=False),
]

