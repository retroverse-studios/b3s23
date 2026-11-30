# B3/S23 in high resolution. `make` builds the ROM and runs the checks that need no person.

ROM     := build/hires.bin
SYM     := build/hires.sym
LST     := build/hires.lst
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc)
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py
export GOPHER2600 ?= $(abspath ../../.tools/gopher2600)

all: $(ROM) life gates

GEN     := src/tables.inc src/digits.inc src/patterns.inc src/fast2.inc src/fast3.inc src/fast4.inc \
           src/dueltab.inc src/dueltab6.inc src/duelstrip.inc src/setuptab.inc src/setupstrip.inc src/setupfont.inc

# Each script writes three files. The first stands for all three.
src/tables.inc: tools/make_tables.py
	$(PY) tools/make_tables.py src
src/digits.inc src/patterns.inc: src/tables.inc

src/fast2.inc: tools/make_fast.py
	$(PY) tools/make_fast.py src
src/fast3.inc src/fast4.inc: src/fast2.inc

src/dueltab.inc: tools/make_duel.py $(wildcard $(SHARED)/*.inc)
	$(PY) tools/make_duel.py src $(SHARED)
src/dueltab6.inc src/duelstrip.inc: src/dueltab.inc

src/setuptab.inc: tools/make_setup.py tools/make_duel.py $(wildcard $(SHARED)/*.inc)
	$(PY) tools/make_setup.py src $(SHARED)
src/setupstrip.inc src/setupfont.inc: src/setuptab.inc

# Gate 1 is here too: the ROM must be exactly 16,384 bytes.
$(ROM): $(SRC) $(GEN)
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 16384 ]; then echo "gate 1 FAIL: ROM is $$size bytes, not 16384"; exit 1; fi

# The test card: the same ROM, showing a still picture that tests every edge.
build/card.bin: $(SRC) $(GEN)
	@mkdir -p build
	$(DASM) -DCARD=1 -obuild/card.bin -lbuild/card.lst -sbuild/card.sym

# The 40 by 38 game's test card: the same ROM, starting in that game on its card.
build/card40.bin: $(SRC) $(GEN)
	@mkdir -p build
	$(DASM) -DCARD40=1 -obuild/card40.bin -lbuild/card40.lst -sbuild/card40.sym

# Red v Blue's test card: the same ROM, starting in that game on its card.
build/cardd.bin: $(SRC) $(GEN)
	@mkdir -p build
	$(DASM) -DCARDD=1 -obuild/cardd.bin -lbuild/cardd.lst -sbuild/cardd.sym

# The four-colour game's test card: the same ROM, starting in that game on its card.
build/cardq.bin: $(SRC) $(GEN)
	@mkdir -p build
	$(DASM) -DCARDQ=1 -obuild/cardq.bin -lbuild/cardq.lst -sbuild/cardq.sym

# The games' own checks: patterns, generations against a reference, controls.
life: $(ROM)
	$(PY) tools/check_fast.py $(ROM) $(SYM)
	$(PY) tools/check_setup.py $(ROM) $(SYM)
	$(PY) tools/check_duel.py $(ROM) $(SYM)
	$(PY) tools/check_quad.py $(ROM) $(SYM)
	$(PY) tools/check_rules.py $(ROM) $(SYM)
	$(PY) tools/check_life.py $(ROM) $(SYM)

# Gates 1 to 5: 20 seeds of 5,000 frames of random input.
gates: $(ROM)
	$(GATES)

quick: $(ROM)
	$(GATES) --frames 1000 --seeds 4

# Gate 6: pictures from Gopher2600. The test card is checked cell by cell,
# cursor and walls too. The scenes are compared with approved pictures; a
# scene is one frame, so it shows half of the columns.
pictures: build/card.bin build/card40.bin build/cardd.bin build/cardq.bin $(ROM)
	$(PY) tools/check_picture.py build/card.bin build/card.sym
	$(PY) tools/check_fast_picture.py build/card40.bin
	$(PY) tools/check_duel_picture.py build/cardd.bin build/cardd.sym
	$(PY) tools/check_quad_picture.py build/cardq.bin
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes
	$(PY) $(SHARED)/tools/scenes.py --rom build/cardd.bin --scenes tools/scenes-duel.txt --out build/scenes

# Two frames laid over each other, which is nearer to what the eye sees.
look: $(ROM)
	$(PY) tools/look.py $(ROM) build/look.png 430

run: $(ROM)
	stella $(ROM)

# The released ROM: a copy of the build, named with its version.
VERSION := v1.1-rc6
release: $(ROM)
	cp $(ROM) ../../downloads/b3s23-$(VERSION).bin

.PHONY: all life gates quick pictures look run release
