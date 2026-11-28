# B3/S23 on a Superchip. `make` builds the ROM and runs the checks that need no person.

ROM     := build/b3s23sc.bin
SYM     := build/b3s23sc.sym
LST     := build/b3s23sc.lst
SHARED  := ../../shared
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
SRC     := $(wildcard src/*.asm src/*.inc) $(wildcard $(SHARED)/*.inc)
DASM    = dasm src/main.asm -Isrc -I$(SHARED) -I$(DASM_INC) -f3 -v0
PY      := python3
GATES   := $(PY) $(SHARED)/tools/gates.py --rom $(ROM) --sym $(SYM) --lst $(LST) --rules tools/timing.py
export GOPHER2600 ?= $(abspath ../../.tools/gopher2600)

all: $(ROM) life gates

src/tables0.inc: tools/make_tables.py
	$(PY) tools/make_tables.py src

# Gate 1 is here too: the ROM must be exactly 8,192 bytes.
$(ROM): $(SRC) src/tables0.inc
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 8192 ]; then echo "gate 1 FAIL: ROM is $$size bytes, not 8192"; exit 1; fi

# The test card: the same ROM, starting on a pattern that shows every edge.
build/testcard.bin: $(SRC) src/tables0.inc
	@mkdir -p build
	$(DASM) -DTESTCARD=1 -obuild/testcard.bin -lbuild/testcard.lst -sbuild/testcard.sym

# The game's own checks: patterns, generations against a reference, controls.
life: $(ROM)
	$(PY) tools/check_life.py $(ROM) $(SYM)

# Gates 1 to 5: 20 seeds of 5,000 frames of random input.
gates: $(ROM)
	$(GATES)

quick: $(ROM)
	$(GATES) --frames 1000 --seeds 4

# Gate 6: pictures from Gopher2600. The test card is checked cell by cell.
pictures: $(ROM) build/testcard.bin
	$(PY) tools/check_picture.py build/testcard.bin
	$(PY) $(SHARED)/tools/scenes.py --rom $(ROM) --scenes tools/scenes.txt --out build/scenes

run: $(ROM)
	stella $(ROM)

.PHONY: all life gates quick pictures run
