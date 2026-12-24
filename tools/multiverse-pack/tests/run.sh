#!/usr/bin/env bash
# Tests of the fighter pack: needs LuaJIT, Lua 5.1 or 5.2 (LUA=... names it) and Python 3 with Pillow.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=$(cd "$here/../../.." && pwd)
lua=${LUA:-}
for name in luajit lua5.2 lua5.1 lua; do lua=${lua:-$(command -v "$name" || true)}; done
[[ -n "$lua" ]] || { echo "no Lua found; name one with LUA=..." >&2; exit 1; }
"$lua" -e "ROOT='$root'" "$here/pack_test.lua" "$@"
python3 "$here/assets_test.py"
