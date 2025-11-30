#!/usr/bin/env python3
"""
Process captured images and generate 3D model.

This script processes a directory of images and creates a 3D reconstruction.
"""

import argparse
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from drone_sfm.vision import SfMPipeline, Reconstruction3D
from loguru import logger


def main():
    parser = argparse.ArgumentParser(description="Process images for 3D reconstruction")
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Input directory containing images"
    )
    parser.add_argument(
        "--output",
        type=str,
        required=True,
        help="Output directory for 3D model"
    )
    parser.add_argument(
        "--method",
        type=str,
        choices=["colmap", "opencv"],
        default="colmap",
        help="Reconstruction method"
    )
    parser.add_argument(
        "--generate-mesh",
        action="store_true",
        help="Generate mesh from point cloud"
    )
    parser.add_argument(
        "--mesh-method",
        type=str,
        choices=["poisson", "ball_pivoting"],
        default="poisson",
        help="Mesh reconstruction method"
    )

    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info("3D Reconstruction Pipeline")
    logger.info("=" * 60)

    # Initialize SfM pipeline
    use_colmap = args.method == "colmap"
    sfm = SfMPipeline(use_colmap=use_colmap)

    # Load images
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"Input directory does not exist: {args.input}")
        return 1

    image_files = list(input_path.glob("*.jpg")) + list(input_path.glob("*.png"))
    logger.info(f"Found {len(image_files)} images")

    if len(image_files) == 0:
        logger.error("No images found in input directory")
        return 1

    # Create image metadata
    images = [
        {
            'filename': str(img),
            'image_id': idx
        }
        for idx, img in enumerate(image_files)
    ]

    # Run reconstruction
    logger.info(f"Running {args.method} reconstruction...")
    success = sfm.run_reconstruction(images, args.output)

    if not success:
        logger.error("Reconstruction failed")
        return 1

    logger.info("Reconstruction completed successfully!")

    # Generate mesh if requested
    if args.generate_mesh:
        logger.info("Generating mesh...")
        reconstruction = Reconstruction3D()

        point_cloud_path = Path(args.output) / "point_cloud.ply"
        mesh_output_path = Path(args.output) / "mesh.ply"

        if point_cloud_path.exists():
            success = reconstruction.point_cloud_to_mesh(
                str(point_cloud_path),
                str(mesh_output_path),
                method=args.mesh_method
            )

            if success:
                logger.info(f"Mesh saved to {mesh_output_path}")
            else:
                logger.warning("Mesh generation failed")
        else:
            logger.warning("Point cloud not found, skipping mesh generation")

    logger.info(f"Results saved to {args.output}")
    logger.info("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
