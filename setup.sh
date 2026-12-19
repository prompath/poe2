#!/usr/bin/env bash
# Fetch Path of Building, build the LuaJIT version it needs, and install the `poe2` command in .venv
set -euo pipefail
cd "$(dirname "$0")"
git submodule update --init --depth 1

# PoB uses syntax that distro LuaJIT packages reject, so build the commit its Dockerfile pins
commit=$(grep -oP 'LuaJIT && git checkout \K[0-9a-f]{40}' vendor/PathOfBuilding-PoE2/Dockerfile)
if [ "$(cat vendor/luajit/.built 2>/dev/null)" != "$commit" ]; then
  mkdir -p vendor/luajit
  git -C vendor/luajit init -q
  git -C vendor/luajit fetch -q --depth 1 https://github.com/LuaJIT/LuaJIT.git "$commit"
  git -C vendor/luajit checkout -qf FETCH_HEAD
  make -C vendor/luajit -j"$(nproc)" >/dev/null
  echo "$commit" > vendor/luajit/.built
fi

[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -e .
echo "Ready: .venv/bin/poe2 --help"
