#!/usr/bin/env python3
"""Build a macOS DMG installer for the Simplified Chinese NFS1 SE standalone app.

Requires: pip install dmgbuild pillow
The disk image contains the app, an `Applications -> /Applications` symlink for
drag-and-drop installation, a custom volume icon and a Finder background.

Environment variables:
  NFSSE_APP, NFSSE_DMG, NFSSE_WORK, NFSSE_TITLE_ART (optional official artwork)
"""
import os
from PIL import Image, ImageDraw, ImageFont

import dmgbuild
from paths import ROOT

APP = os.environ.get('NFSSE_APP', os.path.join(ROOT, 'output', '极品飞车SE 汉化版.app'))
OUT = os.environ.get('NFSSE_DMG', os.path.join(ROOT, 'output', '极品飞车SE 汉化版.dmg'))
ART = os.environ.get('NFSSE_TITLE_ART', '')
WORK = os.environ.get('NFSSE_WORK', os.path.join(ROOT, 'work'))
BG = os.path.join(WORK, 'dmg_background.png')

FONT = '/System/Library/Fonts/STHeiti Medium.ttc'
W, H = 1200, 720
INK = (42, 32, 30)
MUTED = (112, 96, 92)
RED = (176, 26, 22)
PAPER = (247, 244, 239)


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def make_background():
    os.makedirs(WORK, exist_ok=True)
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    d.rectangle((16, 16, W - 16, H - 16), outline=(224, 214, 206), width=2)
    d.rectangle((16, 16, W - 16, 22), fill=RED)

    d.text((64, 62), '极品飞车 SE', font=font(44), fill=INK, anchor='la')
    d.text((330, 70), '简体中文独立版', font=font(28), fill=RED, anchor='la')
    d.text((66, 130), '1996 · macOS 原生移植 · 双语菜单 · Xbox 手柄支持',
           font=font(18), fill=MUTED, anchor='la')
    d.line([(64, 172), (760, 172)], fill=(216, 204, 196), width=1)

    if ART and os.path.exists(ART):
        art = Image.open(ART).convert('RGB').resize((300, 225), Image.Resampling.LANCZOS)
        d.rectangle((W - 364, 46, W - 64, 271), outline=(206, 194, 184), width=1)
        im.paste(art, (W - 364, 46))

    d.line([(494, 438), (704, 438)], fill=RED, width=3)
    d.polygon([(704, 438), (688, 429), (688, 447)], fill=RED)
    d.text((599, 402), '拖到此处完成安装', font=font(18), fill=RED, anchor='mm')
    d.text((330, 564), '双击打开镜像后，把左侧应用图标拖进 Applications',
           font=font(16), fill=MUTED, anchor='mm')
    d.text((870, 564), '即 macOS 的「应用程序」文件夹',
           font=font(15), fill=MUTED, anchor='mm')

    d.line([(64, 626), (W - 64, 626)], fill=(216, 204, 196), width=1)
    d.text((64, 652), '光盘数据 / SDL3 / 中文字库已内嵌，无需启动器或挂载 ISO',
           font=font(16), fill=INK, anchor='la')
    d.text((64, 680), 'github.com/ayumusic01/nfs1se-zh-mac',
           font=font(15), fill=MUTED, anchor='la')
    d.text((W - 64, 680), '基于 Spirited Drive 开源引擎 · 原版数据需自备正版光盘',
           font=font(14), fill=MUTED, anchor='ra')

    im.save(BG)
    return BG


def main():
    assert os.path.isdir(APP), APP
    bg = make_background()
    icon = os.path.join(APP, 'Contents/Resources/tnfs.icns')
    settings = {
        'files': [APP],
        'symlinks': {'Applications': '/Applications'},
        'background': bg,
        'icon': icon if os.path.exists(icon) else None,
        'icon_locations': {
            os.path.basename(APP): (330, 440),
            'Applications': (870, 440),
        },
        'window_rect': ((100, 80), (W, H)),
        'icon_size': 128.0,
        'text_size': 16.0,
        'show_status_bar': False,
        'show_tab_view': False,
        'show_toolbar': False,
        'show_pathbar': False,
        'show_sidebar': False,
        'default_view': 'icon-view',
        'format': 'UDZO',
        'filesystem': 'HFS+',
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if os.path.exists(OUT):
        os.remove(OUT)
    dmgbuild.build_dmg(OUT, '极品飞车SE 汉化版', settings=settings)
    print('DMG:', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
