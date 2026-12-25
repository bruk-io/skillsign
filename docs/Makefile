BUILD_DIR ?= _build

.PHONY: build clean serve

# mkdocs refuses a site inside docs/, so it builds in a new temporary directory,
# which no other build shares
build:
	@tmp="$$(mktemp -d)" && trap 'rm -rf "$$tmp"' EXIT && \
		uv run --locked --group docs mkdocs build --config-file ../mkdocs.yml --site-dir "$$tmp/site" && \
		rm -rf $(BUILD_DIR) && \
		mv "$$tmp/site" $(BUILD_DIR)
	@echo "docs: built to $(BUILD_DIR)/"

serve:
	@uv run --locked --group docs mkdocs serve --config-file ../mkdocs.yml

clean:
	@rm -rf $(BUILD_DIR)
