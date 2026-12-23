# 無名英雄救公主 — build pipeline
PY := python3
NASM := nasm

.PHONY: all frames data exe bundle demo clean

all: data exe bundle

frames:
	$(PY) tools/movie.py

data: frames
	$(PY) tools/pack.py

exe:
	$(NASM) -f bin -o build/GAME.COM src/game.asm

bundle: exe data
	tools/mkbundle.sh

clean:
	rm -rf build
