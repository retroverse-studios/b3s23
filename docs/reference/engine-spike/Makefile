# Assemble the two engine spikes and measure them. Needs dasm and Python 3.
# The picture also needs Pillow.

BUILD = build

measure: $(BUILD)/engine.bin $(BUILD)/immigration.bin
	python3 measure.py $(BUILD)/engine.bin $(BUILD)/engine.sym
	python3 measure_immigration.py $(BUILD)/immigration.bin $(BUILD)/immigration.sym

$(BUILD)/%.bin: %.asm
	mkdir -p $(BUILD)
	dasm $< -f3 -o$@ -s$(BUILD)/$*.sym -l$(BUILD)/$*.lst

picture:
	python3 draw_modes.py ../../img/display-modes.png

clean:
	rm -rf $(BUILD)

.PHONY: measure picture clean
