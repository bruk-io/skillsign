BUILD_DIR ?= _build

.PHONY: build clean serve

build:
	@uv run --locked --group docs mkdocs build --config-file ../mkdocs.yml --site-dir /tmp/skillsign-docs-build
	@rm -rf $(BUILD_DIR)
	@mv /tmp/skillsign-docs-build $(BUILD_DIR)
	@echo "docs: built to $(BUILD_DIR)/"

serve:
	@uv run --locked --group docs mkdocs serve --config-file ../mkdocs.yml

clean:
	@rm -rf $(BUILD_DIR)
