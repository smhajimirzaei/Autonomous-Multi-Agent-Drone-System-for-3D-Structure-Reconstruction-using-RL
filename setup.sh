#!/bin/bash
# Setup script for drone-sfm-reconstruction

echo "=========================================="
echo "Drone SfM Reconstruction - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install package in development mode
echo ""
echo "Installing package and dependencies..."
pip install -e .

# Install development dependencies
echo ""
echo "Installing development dependencies..."
pip install -e ".[dev]"

# Create output directories
echo ""
echo "Creating output directories..."
mkdir -p output
mkdir -p telemetry

echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Run a simulation: python examples/simulate_mission.py --config config/structure_building.yaml"
echo "3. Or use the CLI: drone-sfm simulate --config config/structure_building.yaml --visualize"
echo ""
echo "For more information, see QUICKSTART.md"
echo ""
