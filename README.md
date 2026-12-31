# 极品飞车 SE 简体中文独立版（macOS）

基于开源引擎 [BytesNRust/spirited-drive](https://github.com/BytesNRust/spirited-drive)（`0.22.0-dev`，GPL-3.0-or-later）制作的《The Need for Speed SE》(PC, 1996) 简体中文独立 `.app` 移植配方。**本仓库不含任何游戏资源、光盘镜像或第三方二进制**，只保存引擎补丁、汉化词典、双语排版配置与构建脚本；运行时由玩家提供自己的原版光盘数据。

## 特性

- **独立运行**：光盘数据、SDL3 运行库与中文字体内嵌于 `.app`，无需启动器、无需挂载 ISO，双击直接进入 Restomod '26 模式；ad-hoc 签名。
- **引擎级简体中文**：`zh_cn()` 集中翻译表（约 675 条）覆盖引擎绘制的菜单、设置、对话与提示；`FFN` 字体解码扩展为 UTF-8，并新增按码点排序的二分查找；中文字形由系统黑体光栅化后合入原版 `GRAVER18.FFN` 图集（约 799 字形 / 577 非 ASCII）。
- **位图菜单双语旁注**：85 个 QFS/FSH 资源保留原版英文与照片像素不动，仅在空隙处以同色、居中、无背景、1px 暗投影的简体中文小字补注。覆盖开场标题页、控制中心、比赛类型与 9 条赛道卡片、4 种比赛模式、9 张赛道选择页、15 张赛道地图、暂停页（各赛道独立）、成绩页、选项各子页与 8 张车展页；同步更新被直接读取的未压缩 `.FSH`。
- **画面与手柄**：新增 `TNFS_SMOOTH`——比赛帧最终放大使用线性平滑以减轻像素块感，菜单与双语旁注仍保持最近邻锐利；沿用 SDL3 手柄配置，Xbox 手柄震动与线性油门/转向可用，复用已安装的 Spirited Drive 用户配置与成绩。

## 目录结构

```
patches/0001-simplified-chinese-engine.patch   对上游 171620d 的完整引擎补丁
tools/paths.py                                 环境变量路径配置
tools/gen_zh_c.py, zh_dict.json, zh_chars.txt  词典、哈希表与字形字符表
tools/rasterize_cjk.swift, build_ffn.py        中文字形光栅化与 FFN 合成
tools/qfs_tool.c                               QFS / SHPI / FSH 检查与回填工具
tools/build_bilingual_qfs.py, *_specs.py       双语旁注渲染与逐页手工排版
tools/auto_bilingual.py, bilingual_maps.py,
tools/bilingual_control.py                     自动排版、15 张地图、比赛类型与赛道卡片
tools/launcher_zh.c, package_app.py            独立启动器与 .app 打包
tools/make_dmg.py                              带 Applications 拖放快捷方式的 DMG 打包
scripts/build_bilingual.py                     一键重建全部双语资源
scripts/build.sh                               从上游到成品 .app / .dmg 的完整构建配方
```

## 构建

前置条件：macOS（Apple Silicon）、Xcode Command Line Tools、Swift、以及**你自己合法持有的**《The Need for Speed SE》PC 版光盘数据；如需 App 图标，另需已安装的 Spirited Drive 的 `tnfs.icns`（也可用 `TNFS_ICNS` 指定任意图标）。脚本会自行下载 SDL3 3.4.22 源码并以 `CMAKE_OSX_DEPLOYMENT_TARGET=11.0` 编译，无需 Homebrew 的 `sdl3`。

```bash
export NFSSE_CD=/path/to/your/NFSSE      # 已从自己的光盘提取的数据目录
./scripts/build.sh
```

脚本会依次：拉取并 checkout 上游固定提交 → 应用引擎补丁 → 自编低系统版本 SDL3 → 编译 `tnfs` → 编译 `qfs_tool` → 生成中文词典/字形/FFN → 重建 85 个双语资源包 → 打包并 ad-hoc 签名 `.app` → 若已安装 `dmgbuild`、`pillow` 则打包带 `Applications` 拖放快捷方式的 `.dmg`。

**跨机兼容性**：`tnfs`、启动器与内嵌 SDL3 均为 arm64 / `minos 11.0`（macOS 11+ Apple Silicon），`LC_RPATH` 仅含 `@executable_path/../Frameworks`，运行时自动在 `$HOME/Library/Application Support/NFSSE-ZH` 建立独立存档，不依赖构建机路径。因使用 ad-hoc 签名（无 Developer ID / 公证），经网络下载的副本首次打开需右键 →「打开」放行；Intel Mac 需另行编译 x86_64 并合成 universal 二进制。

可覆盖的环境变量：

| 变量 | 默认 | 用途 |
|---|---|---|
| `NFSSE_CD` | `<repo>/cd` | 玩家自备光盘数据目录 |
| `SPIRITED_DRIVE_SRC` | `<repo>/upstream` | 上游源码检出目录 |
| `UPSTREAM_REF` | `171620d` | 上游提交 |
| `NFSSE_WORK` | `<repo>/work` | 中间产物与双语资源输出 |
| `NFSSE_APP` | `<repo>/output/极品飞车SE 汉化版.app` | 成品 `.app` 路径 |
| `NFSSE_DMG` | `<repo>/output/极品飞车SE 汉化版.dmg` | 成品 `.dmg` 路径 |
| `SDL3_VER` | `3.4.22` | 自编 SDL3 版本 |
| `SDL3_LIB` | `<NFSSE_WORK>/sdl3-build/libSDL3.0.dylib` | 内嵌 SDL3 动态库 |
| `TNFS_ICNS` | `/Applications/Spirited Drive.app/.../tnfs.icns` | App 图标 |
| `NFSSE_TITLE_ART` | 空 | 可选：官方标题页原画，用于 DMG 背景角标 |

运行时环境变量（写入 App 后仍可用 `tnfs` 命令行覆盖）：`TNFS_SMOOTH=0` 还原原版像素风，`=1` 仅平滑比赛帧（默认），`=2` 全平滑；`TNFS_RENDER_SCALE=3` 提高 3D 渲染倍率。

## 许可与声明

- 本仓库的引擎补丁、工具与汉化配置遵循 **GPL-3.0-or-later**（见 `LICENSE`）；上游引擎 © 2026 Bytes & Rust and contributors（见 `NOTICE.md`）。
- *The Need for Speed* / *Need for Speed* 与相关商标归 Electronic Arts Inc. 所有；原版游戏数据、美术、音乐、视频与赛道归 Electronic Arts Inc. 及各自权利人所有。本项目不分发、不提供、不支持获取任何原版游戏数据，请仅使用自己合法拥有的光盘副本。
