#!/usr/bin/env python3
"""Package the Simplified Chinese standalone .app bundle from the built engine + user's own CD."""
import os, shutil, subprocess, sys, plistlib

from paths import ROOT, CD, SRC, TOOLS, WORK, OUTDIR
APP = os.path.abspath(os.environ.get('NFSSE_APP', os.path.join(ROOT, 'output/极品飞车SE 汉化版.app')))
SDL3 = os.path.abspath(os.environ.get('SDL3_LIB', '/opt/homebrew/opt/sdl3/lib/libSDL3.0.dylib'))
ICNS = os.path.abspath(os.environ.get('TNFS_ICNS', ICNS))
CONTENTS = os.path.join(APP, 'Contents')
MACOS = os.path.join(CONTENTS, 'MacOS')
RES = os.path.join(CONTENTS, 'Resources')
FRAMEWORKS = os.path.join(CONTENTS, 'Frameworks')

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        print('FAILED:', ' '.join(cmd))
        print(p.stdout, p.stderr)
        sys.exit(1)
    return p.stdout.strip()

def main():
    if os.path.exists(APP): shutil.rmtree(APP)
    for d in (MACOS, RES, FRAMEWORKS): os.makedirs(d, exist_ok=True)

    # 1. engine + launcher
    shutil.copy2(f'{SRC}/build/tnfs', os.path.join(MACOS, 'tnfs'))
    shutil.copy2(f'{SRC}/NOTICE.md', os.path.join(RES, 'NOTICE.md'))
    shutil.copy2(f'{SRC}/LICENSE', os.path.join(RES, 'LICENSE'))
    shutil.copytree(f'{SRC}/LICENSES', os.path.join(RES, 'LICENSES'), dirs_exist_ok=True)
    shutil.copy2(ICNS, os.path.join(RES, 'tnfs.icns'))
    shutil.copytree(f'{SRC}/data', os.path.join(RES, 'data'), dirs_exist_ok=True)

    # 2. user's own CD data, with CJK font overlayed
    orig = os.path.join(RES, 'original')
    print('copying original CD data...')
    shutil.copytree(CD, orig)
    font_dst = os.path.join(orig, 'FRONTEND', 'ART', 'FONTS', 'GRAVER18.FFN')
    shutil.copy2(f'{WORK}/graver18_zh.ffn', font_dst)
    print('installed CJK font:', font_dst)
    # 2b. Bilingual QFS art banks: original English artwork is kept pixel-for-pixel,
    #     borderless Chinese captions are added in free gaps beside each label.
    zh_qfs = OUTDIR
    if os.path.isdir(zh_qfs):
        count = 0
        for dp, _, fs in os.walk(zh_qfs):
            for f in fs:
                rel = os.path.relpath(os.path.join(dp, f), zh_qfs)
                shutil.copy2(os.path.join(dp, f), os.path.join(orig, rel))
                count += 1
        print('installed bilingual QFS banks:', count)
        # 2c. Some menus load the uncompressed SHPI bank directly (e.g. check/pause.fsh
        # for the pause menu, option/audio.fsh, check/graphics.fsh). Their .QFS twin is
        # byte-for-byte the same bank compressed, so decompress each localized QFS whose
        # matching .FSH exists on the CD.
        tool = TOOL
        for dp, _, fs in os.walk(zh_qfs):
            for f in fs:
                if not f.endswith('.QFS'):
                    continue
                rel = os.path.relpath(os.path.join(dp, f), zh_qfs)
                fsh = os.path.join(orig, rel[:-4] + '.FSH')
                if not os.path.exists(fsh):
                    continue
                run([tool, 'raw', os.path.join(orig, rel), fsh])
                print('synced uncompressed bank:', rel[:-4] + '.FSH')

    # 3. SDL3 framework, self-contained
    sdl = SDL3
    dst_sdl = os.path.join(FRAMEWORKS, 'libSDL3.0.dylib')
    shutil.copy2(sdl, dst_sdl)
    run(['install_name_tool', '-id', '@rpath/libSDL3.0.dylib', dst_sdl])
    bin_tnfs = os.path.join(MACOS, 'tnfs')
    run(['install_name_tool', '-change', sdl, '@rpath/libSDL3.0.dylib', bin_tnfs])
    # Remove any build-machine absolute rpath so the app never loads a host SDL3
    dump = subprocess.check_output(['otool', '-l', bin_tnfs], text=True).splitlines()
    for i, line in enumerate(dump):
        if line.strip() == 'cmd LC_RPATH' and i + 2 < len(dump):
            p = dump[i + 2].strip().split(' ', 1)[1].split(' (offset')[0]
            if not p.startswith('@'):
                run(['install_name_tool', '-delete_rpath', p, bin_tnfs])
    run(['install_name_tool', '-add_rpath', '@executable_path/../Frameworks', bin_tnfs])

    # 4. compile launcher (low deployment target for portability)
    run(['clang', '-O2', '-mmacosx-version-min=11.0', '-o',
         os.path.join(MACOS, 'nfsse-zh'), f'{TOOLS}/launcher_zh.c'])

    # 5. Info.plist
    info = {
        'CFBundleName': '极品飞车SE 汉化版',
        'CFBundleDisplayName': '极品飞车SE 汉化版',
        'CFBundleExecutable': 'nfsse-zh',
        'CFBundleIconFile': 'tnfs.icns',
        'CFBundleIdentifier': 'com.local.nfsse-zh',
        'CFBundlePackageType': 'APPL',
        'CFBundleShortVersionString': '0.22.0-zh',
        'CFBundleVersion': '0.22.0-zh',
        'LSMinimumSystemVersion': '11.0',
        'LSApplicationCategoryType': 'public.app-category.racing-games',
        'NSHighResolutionCapable': True,
        'NSHumanReadableCopyright': '引擎 © 2026 Bytes & Rust (GPL-3.0-or-later)；原版游戏数据 © Electronic Arts，由玩家自备。',
    }
    with open(os.path.join(CONTENTS, 'Info.plist'), 'wb') as f:
        plistlib.dump(info, f)

    # 6. Chinese readme / licence notice
    with open(os.path.join(RES, '汉化说明.txt'), 'w', encoding='utf-8') as f:
        f.write('''极品飞车 SE 汉化版（基于 Spirited Drive 开源引擎）
================================================

启动方式：双击本 App 即可直接进入 Restomod '26（复刻改装版）模式，
无需启动器、无需挂载 ISO、无需再次选择光盘目录。

汉化内容：引擎绘制的游戏菜单、设置、对话与提示已翻译为简体中文；
原版 QFS/SHPI 美术位图中的英文全部原样保留，仅在旁边空隙处
以同色、无背景的简体中文小字作双语注释（85 个资源包，含开场标题页、暂停页、赛段成绩页、15 张赛道地图、4 种比赛类型与 9 条赛道卡片；同步更新暂停页等直接读取的未压缩 FSH）；
字体在原版 graver18 字形图集基础上扩充了简体中文字符。

手柄：延续 SDL3 手柄配置，Xbox 手柄震动（力反馈）与线性油门/转向可用。
兼容已安装的 Spirited Drive 用户配置与成绩记录。

画面：比赛画面放大默认启用线性平滑以减轻像素块感，菜单与双语旁注仍保持
最近邻锐利；原版 640×480 画面内容不做改动。若想恢复原版像素风，可用
TNFS_SMOOTH=0 启动；菜单也一起平滑用 TNFS_SMOOTH=2；提高 3D 渲染倍率
可用 TNFS_RENDER_SCALE=3（默认 Restomod '26 为 2）。

构成与许可：
- 引擎源码：BytesNRust/spirited-drive，GPL-3.0-or-later（见 LICENSE、NOTICE.md）
- 中文字形：系统 Hiragino Sans GB 光栅化生成，仅含本汉化所需字符
- 原版游戏数据：来自你自己的《The Need for Speed SE》(1996) 光盘，
  版权归 Electronic Arts Inc. 及其各自权利人所有；本 App 仅供你本机个人使用，请勿分发其中的原版数据。

版本：0.22.0-zh
''')

    # 7. ad-hoc sign
    run(['codesign', '--force', '--deep', '--sign', '-', APP])
    print('PACKAGED:', APP)
    print('SIZE:', run(['du', '-sh', APP]))

if __name__ == '__main__':
    main()
