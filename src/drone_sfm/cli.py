"""
Command-line interface for drone-sfm-reconstruction.
"""

import click
from pathlib import Path
from loguru import logger

from drone_sfm.agents import MissionController
from drone_sfm.utils.visualization import Visualizer


@click.group()
@click.version_option(version="0.1.0")
def main():
    """Multi-Agent Autonomous Drone 3D Reconstruction System."""
    pass


@main.command()
@click.option(
    "--config",
    type=click.Path(exists=True),
    required=True,
    help="Path to mission configuration file"
)
@click.option(
    "--output",
    type=click.Path(),
    default="output",
    help="Output directory"
)
@click.option(
    "--visualize/--no-visualize",
    default=False,
    help="Visualize waypoints before execution"
)
def simulate(config, output, visualize):
    """Run a simulated mission."""
    logger.info("Starting simulated mission")

    controller = MissionController.from_config(config)
    controller.initialize_drones()
    controller.plan_mission()

    if visualize:
        waypoints_per_drone = [drone.waypoints for drone in controller.drones]
        structure = controller.config.get('structure', {})
        Visualizer.plot_waypoints_3d(
            waypoints_per_drone,
            structure=structure,
            save_path=f"{output}/waypoints_preview.png"
        )

    success = controller.execute()

    if success:
        controller.generate_3d_model(output_dir=output)
        click.echo(f"Mission completed! Results saved to {output}")
    else:
        click.echo("Mission failed!", err=True)


@main.command()
@click.option(
    "--config",
    type=click.Path(exists=True),
    required=True,
    help="Path to mission configuration file"
)
@click.option(
    "--output",
    type=click.Path(),
    default="output",
    help="Output directory"
)
@click.option(
    "--dry-run/--execute",
    default=False,
    help="Plan mission but don't execute"
)
def mission(config, output, dry_run):
    """Run a real drone mission."""
    click.echo(click.style("WARNING: Real drone mission mode!", fg="red", bold=True))
    click.echo("Ensure all safety protocols are followed!")

    if not click.confirm("Do you want to continue?"):
        return

    controller = MissionController.from_config(config)
    controller.simulation_mode = False
    controller.initialize_drones()

    if not controller.connect_drones():
        click.echo("Failed to connect to drones", err=True)
        return

    controller.plan_mission()

    if dry_run:
        click.echo("Dry run complete - mission not executed")
        return

    if click.confirm("Start mission?"):
        success = controller.execute()
        if success:
            controller.generate_3d_model(output_dir=output)
            click.echo(f"Mission completed! Results saved to {output}")
        else:
            click.echo("Mission failed!", err=True)


@main.command()
@click.option(
    "--input",
    type=click.Path(exists=True),
    required=True,
    help="Input directory with images"
)
@click.option(
    "--output",
    type=click.Path(),
    required=True,
    help="Output directory"
)
@click.option(
    "--method",
    type=click.Choice(["colmap", "opencv"]),
    default="colmap",
    help="Reconstruction method"
)
def reconstruct(input, output, method):
    """Generate 3D model from images."""
    from drone_sfm.vision import SfMPipeline

    click.echo(f"Processing images from {input}")

    sfm = SfMPipeline(use_colmap=(method == "colmap"))

    # Find images
    input_path = Path(input)
    image_files = list(input_path.glob("*.jpg")) + list(input_path.glob("*.png"))

    if not image_files:
        click.echo("No images found!", err=True)
        return

    images = [{'filename': str(img), 'image_id': idx} for idx, img in enumerate(image_files)]

    success = sfm.run_reconstruction(images, output)

    if success:
        click.echo(f"Reconstruction complete! Results saved to {output}")
    else:
        click.echo("Reconstruction failed!", err=True)


if __name__ == "__main__":
    main()
