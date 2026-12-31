#!/bin/bash
# Rebuild the standalone Simplified Chinese .app from upstream Spirited Drive
# and the player's own The Need for Speed SE (1996) CD data.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
export NFSSE_ZH_ROOT="${NFSSE_ZH_ROOT:-$REPO}"
UPSTREAM="${SPIRITED_DRIVE_SRC:-$REPO/upstream}"
CD="${NFSSE_CD:-$REPO/cd}"
WORK="${NFSSE_WORK:-$REPO/work}"
TOOLS="$REPO/tools"
export NFSSE_WORK="$WORK"

echo "== 1. Upstream engine (BytesNRust/spirited-drive) =="
if [ ! -d "$UPSTREAM/.git" ]; then
    git clone https://github.com/BytesNRust/spirited-drive.git "$UPSTREAM"
fi
git -C "$UPSTREAM" checkout "${UPSTREAM_REF:-171620d}"
if git -C "$UPSTREAM" apply --check "$REPO/patches/0001-simplified-chinese-engine.patch" 2>/dev/null; then
    git -C "$UPSTREAM" apply "$REPO/patches/0001-simplified-chinese-engine.patch"
else
    echo "patch already applied"
fi

echo "== 2. Build tnfs =="
cmake -S "$UPSTREAM" -B "$UPSTREAM/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$UPSTREAM/build" --target tnfs -j"$(sysctl -n hw.ncpu)"

echo "== 3. Compile qfs_tool =="
F="$UPSTREAM/core/formats"
cc -O2 -I"$UPSTREAM/core" -o "$TOOLS/qfs_tool" "$TOOLS/qfs_tool.c" \
    "$F/qfs.c" "$F/qfs_btree.c" "$F/qfs_huffman.c" "$F/qfs_refpack.c" \
    "$F/qfs_inplace.c" "$F/qfs_encode.c" "$F/fsh.c" "$F/fileset.c" "$F/shpi_build.c"

echo "== 4. Regenerate Chinese dictionary, glyphs and FFN font =="
python3 "$TOOLS/gen_zh_c.py"
mkdir -p "$WORK"
swift "$TOOLS/rasterize_cjk.swift" "$TOOLS/zh_chars.txt" "$WORK/zh_glyphs.bin"
python3 "$TOOLS/build_ffn.py" "$WORK/zh_glyphs.bin" "$WORK/graver18_zh.ffn"

echo "== 5. Build bilingual QFS banks =="
python3 "$REPO/scripts/build_bilingual.py"

echo "== 6. Package standalone .app =="
export SDL3_LIB="${SDL3_LIB:-/opt/homebrew/opt/sdl3/lib/libSDL3.0.dylib}"
export TNFS_ICNS="${TNFS_ICNS:-/Applications/Spirited Drive.app/Contents/Resources/tnfs.icns}"
python3 "$TOOLS/package_app.py"
