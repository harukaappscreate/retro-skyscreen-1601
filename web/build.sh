#!/bin/bash
# Builds docs/index.html. The node modules go to BUILD_DIR (default: web/node_modules).   ./build.sh
set -e; cd "$(dirname "$0")"; D=${BUILD_DIR:-$PWD}; [ -d "$D/node_modules/three" ] || (mkdir -p "$D" && cd "$D" && npm install --no-save --no-package-lock three@0.186.1 esbuild@0.25); MODULES=$D/node_modules node src/build.mjs
