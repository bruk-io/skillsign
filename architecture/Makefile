BUILD_DIR ?= _build

.PHONY: build clean validate

build: validate
	@../node_modules/.bin/likec4 build -o $(BUILD_DIR) --base ./ --use-hash-history
	@echo "architecture: built to $(BUILD_DIR)/"

validate:
	@../node_modules/.bin/likec4 validate

clean:
	@rm -rf $(BUILD_DIR)
