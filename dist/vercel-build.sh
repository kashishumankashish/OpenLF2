#!/usr/bin/env bash
# Builds the web bundle inside Vercel's build container, which cannot run Docker.
# Keep the versions in step with dist/web/Dockerfile.
set -euo pipefail

emsdk_version=4.0.20
cmake_version=3.31.6
repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
work_root=/workspace
build_dir="$work_root/build/web"
site_dir="$repo_root/build/web/site"
tool_dir=/tmp/openlf2-toolchain
# Vercel keeps node_modules between builds, so the slow dependency builds are stored there.
cache_dir="$repo_root/node_modules/.cache/openlf2-web"
cache_key=$(cat "$repo_root"/dist/{vercel-build.sh,build-web.sh,web/build-inside.sh,web/Dockerfile} | sha256sum | cut -d' ' -f1)

if ! grep -q "emsdk:$emsdk_version@" "$repo_root/dist/web/Dockerfile" ||
    ! grep -q "cmake==$cmake_version" "$repo_root/dist/web/Dockerfile"; then
    echo "dist/web/Dockerfile uses other tool versions; update dist/vercel-build.sh" >&2
    exit 1
fi

if command -v dnf >/dev/null; then
    dnf install -y -q gcc gcc-c++ make tar xz bzip2 python3-pip
fi

# build-inside.sh uses /workspace, where the Docker build mounts the repository. This is a copy, not a symlink:
# Emscripten passes paths relative to the working directory, and they break when that is behind a symlink.
if [[ -e "$work_root" ]]; then
    echo "$work_root already exists" >&2
    exit 1
fi
mkdir "$work_root"
tar -C "$repo_root" --exclude=./.git --exclude=./node_modules --exclude=./build -cf - . | tar -C "$work_root" -xf -

mkdir -p "$tool_dir" "$build_dir/vendor"
python3 -m venv "$tool_dir/venv"

# Strips uploaded to raw_sprites/ become fighter sheets, in the copy only. This comes before the slow steps, so that a
# picture that cannot be packed stops the build early; its name and what is wrong are the last lines of the log.
PIP_CACHE_DIR="$repo_root/node_modules/.cache/openlf2-pip" \
    "$tool_dir/venv/bin/pip" install --quiet --only-binary=:all: 'Pillow>=11,<14' 'numpy>=2,<3'
(cd "$work_root" && "$tool_dir/venv/bin/python" tools/pack_sprites.py --all)

"$tool_dir/venv/bin/pip" install --quiet "cmake==$cmake_version"
git clone --quiet --depth 1 --branch "$emsdk_version" https://github.com/emscripten-core/emsdk.git "$tool_dir/emsdk"
"$tool_dir/emsdk/emsdk" install "$emsdk_version"
"$tool_dir/emsdk/emsdk" activate "$emsdk_version"
# shellcheck disable=SC1091
source "$tool_dir/emsdk/emsdk_env.sh"
export PATH="$tool_dir/venv/bin:$PATH"

if [[ -f "$cache_dir/key" && "$(<"$cache_dir/key")" == "$cache_key" ]]; then
    echo "Reusing cached web dependencies"
    cp -a "$cache_dir/vendor-archives/." "$build_dir/vendor/"
    cp -a "$cache_dir/prefix" "$cache_dir/emscripten-cache" "$build_dir/"
fi

OPENLF2_WEB_NO_DOCKER=1 bash "$work_root/dist/build-web.sh"

rm -rf "$site_dir"
mkdir -p "$site_dir"
python3 -m zipfile -e "$build_dir/OpenLF2-Web.zip" "$site_dir"
for file in index.html installer-store.js sprite-packer.js custom-sprites.js touch-pad.js openlf2.js openlf2.wasm openlf2.data licenses/LICENSE-OpenLF2.txt; do
    [[ -s "$site_dir/$file" ]] || { echo "Missing $file in the web bundle" >&2; exit 1; }
done
# Every mod in the repository must be in the preloaded filesystem, or the page cannot offer it.
for manifest in "$repo_root"/mods/*/package.manifest; do
    mod=$(basename "$(dirname "$manifest")")
    grep -qF "/mods/$mod/package.manifest" "$site_dir/openlf2.js" || { echo "Mod $mod is not in the web bundle" >&2; exit 1; }
done
[[ "$(head -c 4 "$site_dir/openlf2.wasm" | od -An -tx1 | tr -d ' \n')" == 0061736d ]] ||
    { echo "openlf2.wasm is not a WebAssembly module" >&2; exit 1; }

rm -rf "$cache_dir"
mkdir -p "$cache_dir/vendor-archives"
cp -a "$build_dir"/vendor/*.tar.* "$cache_dir/vendor-archives/"
cp -a "$build_dir/prefix" "$build_dir/emscripten-cache" "$cache_dir/"
printf '%s' "$cache_key" > "$cache_dir/key"
du -sh "$site_dir" "$cache_dir"
