.PHONY: all install build test clean dev lint format check docs release

# Default target
all: install

# Install all dependencies and build
install:
	@echo "==> Installing Python dependencies..."
	pip install -e ".[all]"
	@echo "==> Installing Node.js dependencies..."
	npm install
	@echo "==> Building Rust module..."
	cd rust && cargo build --release
	@echo "==> CodeGuardian installed successfully!"

# Build all components
build:
	@echo "==> Building TypeScript CLI..."
	npm run build
	@echo "==> Building Rust module..."
	cd rust && cargo build --release
	@echo "==> Build complete!"

# Run all tests
test:
	@echo "==> Running Python tests..."
	cd python && python -m pytest tests/ -v --tb=short
	@echo "==> Running TypeScript tests..."
	npm test
	@echo "==> Running Rust tests..."
	cd rust && cargo test
	@echo "==> All tests passed!"

# Clean build artifacts
clean:
	rm -rf dist/
	rm -rf python/build/ python/dist/ python/*.egg-info/
	rm -rf rust/target/
	rm -rf node_modules/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

# Development mode
dev:
	npm run dev

# Lint all code
lint:
	@echo "==> Linting Python..."
	cd python && ruff check src/ tests/
	@echo "==> Linting TypeScript..."
	npm run lint
	@echo "==> Linting Rust..."
	cd rust && cargo clippy -- -D warnings

# Format all code
format:
	@echo "==> Formatting Python..."
	cd python && ruff format src/ tests/
	@echo "==> Formatting TypeScript..."
	npm run format
	@echo "==> Formatting Rust..."
	cd rust && cargo fmt

# Type checking
check:
	@echo "==> Type checking Python..."
	cd python && mypy src/
	@echo "==> Type checking TypeScript..."
	npx tsc --noEmit

# Generate documentation
docs:
	@echo "==> Generating documentation..."
	npx typedoc --out docs/api src/
	cd python && pdoc --output-dir ../../docs/api/python src/codeguardian/

# Create a release
release: clean build test
	@echo "==> Creating release..."
	npm version patch
	cd python && python -m build
	@echo "==> Release created!"

# Quick self-check
self-check:
	@echo "==> Running self-check..."
	@echo "- Checking project structure..."
	@test -f README.md || (echo "ERROR: README.md missing" && exit 1)
	@test -f LICENSE || (echo "ERROR: LICENSE missing" && exit 1)
	@test -f package.json || (echo "ERROR: package.json missing" && exit 1)
	@test -f pyproject.toml || (echo "ERROR: pyproject.toml missing" && exit 1)
	@echo "- Checking directory structure..."
	@test -d src || (echo "ERROR: src/ missing" && exit 1)
	@test -d python/src || (echo "ERROR: python/src/ missing" && exit 1)
	@test -d skills || (echo "ERROR: skills/ missing" && exit 1)
	@test -d docs || (echo "ERROR: docs/ missing" && exit 1)
	@echo "==> Self-check passed!"
