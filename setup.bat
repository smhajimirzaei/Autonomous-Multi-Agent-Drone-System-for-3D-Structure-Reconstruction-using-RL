@echo off
REM Setup script for drone-sfm-reconstruction (Windows)

echo ==========================================
echo Drone SfM Reconstruction - Setup
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install package in development mode
echo.
echo Installing package and dependencies...
pip install -e .

REM Install development dependencies
echo.
echo Installing development dependencies...
pip install -e .[dev]

REM Create output directories
echo.
echo Creating output directories...
if not exist output mkdir output
if not exist telemetry mkdir telemetry

echo.
echo ==========================================
echo Setup complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Activate the virtual environment: venv\Scripts\activate
echo 2. Run a simulation: python examples\simulate_mission.py --config config\structure_building.yaml
echo 3. Or use the CLI: drone-sfm simulate --config config\structure_building.yaml --visualize
echo.
echo For more information, see QUICKSTART.md
echo.
pause
