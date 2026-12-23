#!/bin/bash
# Build a .jsdos bundle from a freshly built GAME.COM + GAME.DAT
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
rm -rf build/bundle
mkdir -p build/bundle/.jsdos
cp build/GAME.COM build/GAME.DAT build/bundle/
cat > build/bundle/.jsdos/dosbox.conf << 'CONF'
[sdl]
[dosbox]
machine=svga_s3
memsize=16
[cpu]
core=auto
cycles=20000
[mixer]
nosound=true
[autoexec]
@echo off
mount c .
c:
GAME.COM
CONF
( cd build/bundle && zip -r -X ../princess_rescue.jsdos .jsdos GAME.COM GAME.DAT >/dev/null )
cp build/princess_rescue.jsdos demo/princess_rescue.jsdos
echo "built demo/princess_rescue.jsdos"
