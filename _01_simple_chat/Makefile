.PHONY: build install start clean

SNAP_FILE := $(wildcard demo-app*.snap)

# Build the project
build:
	@echo "Building project..."
	snapcraft pack

# Install the binary system-wide
install: $(SNAP_FILE)
	@echo "Installing binary..."
	sudo snap install demo-app*.snap --dangerous --devmode
	sudo snap connect demo-app:inference-snap-status gemma3:status

test:
	@echo "Testing speed..."
	curl -s http://localhost:8328/v1/chat/completions -H "Content-Type: application/json" -d '{"model": "gemma3","messages": [{"role": "user", "content": "Write a one-sentence bedtime story about a unicorn."}],"temperature": 0.7}' | jq

# Clean build artifacts
clean:
	@echo "Cleaning build artifacts..."
	rm $(SNAP_FILE) || true
	sudo snap remove demo-app || true