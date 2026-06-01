.PHONY: install dev-setup test clean run-tui run-gui

PYTHON = python3
PIP = pip3

install:
	@echo "Installing Production Build Configurations..."
	$(PIP) install .

dev-setup:
	@echo "Bootstrapping development virtual isolation framework..."
	$(PYTHON) -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -e .
	@echo "Initialization Completed. Activate using: source .venv/bin/activate"

test:
	@echo "Launching Regression Validation Verification Suites..."
	$(PYTHON) -m unittest discover -s tests

run-tui:
	@echo "Launching Autonomous Engine in TUI Mode..."
	gaze autonomous --objective "Verify environment and build setup.py file"

run-gui:
	@echo "Launching Desktop Control GUI Panel..."
	gaze --gui

clean:
	@echo "Vaporizing file runtime residues and caching traces..."
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info/ .venv/
