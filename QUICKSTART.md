# Quick Start Guide

Get started with the Multi-Agent Autonomous Drone 3D Reconstruction System in 5 minutes!

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/drone-sfm-reconstruction.git
cd drone-sfm-reconstruction

# Create and activate virtual environment
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate

# Install the package
pip install -e .
```

## Run Your First Simulation

### Option 1: Using the CLI

```bash
# Simulate a building inspection mission
drone-sfm simulate --config config/structure_building.yaml --visualize

# Simulate a bridge inspection mission
drone-sfm simulate --config config/structure_bridge.yaml --output output/bridge
```

### Option 2: Using Python Scripts

```bash
# Run building simulation
python examples/simulate_mission.py --config config/structure_building.yaml --visualize

# Run bridge simulation
python examples/simulate_mission.py --config config/structure_bridge.yaml
```

### Option 3: Using Python Code

```python
from drone_sfm.agents import MissionController

# Load and execute mission
controller = MissionController.from_config('config/structure_building.yaml')
controller.initialize_drones()
controller.plan_mission()
controller.execute()
controller.generate_3d_model(output_dir='output')
```

## Understanding the Output

After running a simulation, you'll find these files in the output directory:

```
output/
├── waypoints_preview.png    # Visualization of planned waypoints
├── mission_XXXXX/           # Mission-specific directory
│   ├── point_cloud.ply      # Generated 3D point cloud
│   └── colmap/              # COLMAP reconstruction data
└── telemetry/               # Mission telemetry logs
```

## Customize Your Mission

### Create a Custom Structure Configuration

Create `config/my_structure.yaml`:

```yaml
structure:
  name: "My Custom Building"
  type: "building"
  dimensions:
    length: 40
    width: 25
    height: 30
  center: [0, 0, 0]

mission:
  num_drones: 2
  altitude_range: [5, 25]
  overlap_percentage: 70
  photo_interval: 2
  altitude_levels: 3
```

Run your custom mission:

```bash
drone-sfm simulate --config config/my_structure.yaml --visualize
```

## Visualize Results

```python
from drone_sfm.vision import Reconstruction3D

# Visualize point cloud
recon = Reconstruction3D()
recon.visualize_point_cloud('output/mission_XXXXX/point_cloud.ply')

# Generate mesh
recon.point_cloud_to_mesh(
    'output/mission_XXXXX/point_cloud.ply',
    'output/mission_XXXXX/mesh.ply',
    method='poisson'
)
```

## Process Your Own Images

If you have your own drone images:

```bash
drone-sfm reconstruct --input path/to/images --output output/my_reconstruction
```

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Explore the [examples/](examples/) directory for more use cases
3. Check out [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
4. Review the [API documentation](docs/) for advanced usage

## Troubleshooting

### COLMAP Not Found

If you get a COLMAP error:

```bash
# Ubuntu/Debian
sudo apt-get install colmap

# Using conda
conda install -c conda-forge colmap
```

### Import Errors

Make sure you installed the package:

```bash
pip install -e .
```

### Simulation Runs Too Fast

This is normal! The simulation uses time compression. Real drone missions will take actual physical time.

## Need Help?

- Check the [documentation](docs/)
- Open an [issue](https://github.com/yourusername/drone-sfm-reconstruction/issues)
- Read the [FAQ](docs/FAQ.md)

Happy flying! 🚁
