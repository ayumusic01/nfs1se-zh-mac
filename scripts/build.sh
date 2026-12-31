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

echo "== 2. Build SDL3 3.4.22 with macOS 11.0 deployment target =="
SDL3_VER="${SDL3_VER:-3.4.22}"
SDL3_SRC="${SDL3_SRC:-$WORK/SDL3-$SDL3_VER}"
SDL3_BUILD="${SDL3_BUILD:-$WORK/sdl3-build}"
if [ ! -d "$SDL3_SRC" ]; then
    curl -fL -o "$WORK/SDL3-$SDL3_VER.tar.gz" \
        "https://github.com/libsdl-org/SDL/releases/download/release-$SDL3_VER/SDL3-$SDL3_VER.tar.gz"
    tar -xzf "$WORK/SDL3-$SDL3_VER.tar.gz" -C "$WORK"
fi
cmake -S "$SDL3_SRC" -B "$SDL3_BUILD" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0 -DSDL_SHARED=ON -DSDL_STATIC=OFF \
    -DSDL_TESTS=OFF -DSDL_EXAMPLES=OFF -DSDL_TEST_LIBRARY=OFF
cmake --build "$SDL3_BUILD" --target SDL3-shared -j"$(sysctl -n hw.ncpu)"
export SDL3_LIB="${SDL3_LIB:-$SDL3_BUILD/libSDL3.0.dylib}"

echo "== 3. Build tnfs =="
cmake -S "$UPSTREAM" -B "$UPSTREAM/build" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_OSX_DEPLOYMENT_TARGET=11.0 -DSDL3_DIR="$SDL3_BUILD"
cmake --build "$UPSTREAM/build" --target tnfs -j"$(sysctl -n hw.ncpu)"

echo "== 4. Compile qfs_tool =="
F="$UPSTREAM/core/formats"
cc -O2 -I"$UPSTREAM/core" -o "$TOOLS/qfs_tool" "$TOOLS/qfs_tool.c" \
    "$F/qfs.c" "$F/qfs_btree.c" "$F/qfs_huffman.c" "$F/qfs_refpack.c" \
    "$F/qfs_inplace.c" "$F/qfs_encode.c" "$F/fsh.c" "$F/fileset.c" "$F/shpi_build.c"

echo "== 5. Regenerate Chinese dictionary, glyphs and FFN font =="
python3 "$TOOLS/gen_zh_c.py"
mkdir -p "$WORK"
swift "$TOOLS/rasterize_cjk.swift" "$TOOLS/zh_chars.txt" "$WORK/zh_glyphs.bin"
python3 "$TOOLS/build_ffn.py" "$WORK/zh_glyphs.bin" "$WORK/graver18_zh.ffn"

echo "== 6. Build bilingual QFS banks =="
python3 "$REPO/scripts/build_bilingual.py"

echo "== 7. Package standalone .app =="
export TNFS_ICNS="${TNFS_ICNS:-/Applications/Spirited Drive.app/Contents/Resources/tnfs.icns}"
python3 "$TOOLS/package_app.py"

echo "== 8. Optional: build drag-and-drop DMG (needs dmgbuild + pillow) =="
if python3 -c "import dmgbuild, PIL" 2>/dev/null; then
    python3 "$TOOLS/make_dmg.py"
else
    echo "skipping DMG: pip install dmgbuild pillow to enable"
fi
