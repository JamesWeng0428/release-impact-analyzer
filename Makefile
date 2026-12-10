BUILD_DIR ?= build-py
PYTHON ?= $(shell sed -n 's/^Python_EXECUTABLE:[^=]*=//p' "$(BUILD_DIR)/CMakeCache.txt" 2>/dev/null)

.PHONY: demo
demo:
	@PYTHONPATH="$(abspath $(BUILD_DIR))" "$(or $(PYTHON),python3)" -m demo
