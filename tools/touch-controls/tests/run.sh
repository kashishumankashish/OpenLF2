#!/usr/bin/env bash
# Tests of the on-screen controls: needs LuaJIT, Lua 5.1 or 5.2 (LUA=... names it).
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=$(cd "$here/../../.." && pwd)
lua=${LUA:-}
for name in luajit lua5.2 lua5.1 lua; do lua=${lua:-$(command -v "$name" || true)}; done
[[ -n "$lua" ]] || { echo "no Lua found; name one with LUA=..." >&2; exit 1; }
# Optional arguments: a part and the number of parts, to share the fighters' moves between runs.
"$lua" -e "ROOT='$root'" "$here/touch_test.lua" "$@"
