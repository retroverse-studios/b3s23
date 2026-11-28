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

src/tables.inc: tools/make_tables.py
	$(PY) tools/make_tables.py $@

# Gate 1 is here too: the ROM must be exactly 16,384 bytes.
$(ROM): $(SRC) src/tables.inc
	@mkdir -p build
	$(DASM) -o$(ROM) -l$(LST) -s$(SYM)
	@size=$$(wc -c < $(ROM)); \
	if [ $$size -ne 16384 ]; then echo "gate 1 FAIL: ROM is $$size bytes, not 16384"; exit 1; fi

# The test card: the same ROM, showing a still picture that tests every edge.
build/card.bin: $(SRC) src/tables.inc
	@mkdir -p build
	$(DASM) -DCARD=1 -obuild/card.bin -lbuild/card.lst -sbuild/card.sym

# The game's own checks: patterns, generations against a reference, controls.
life: $(ROM)
	$(PY) tools/check_life.py $(ROM) $(SYM)

# Gates 1 to 5: 20 seeds of 5,000 frames of random input.
gates: $(ROM)
	$(GATES)

quick: $(ROM)
	$(GATES) --frames 1000 --seeds 4

# Gate 6: pictures from Gopher2600. The test card is checked cell by cell.
pictures: build/card.bin
	$(PY) tools/check_picture.py build/card.bin build/card.sym

run: $(ROM)
	stella $(ROM)

.PHONY: all life gates quick pictures run
