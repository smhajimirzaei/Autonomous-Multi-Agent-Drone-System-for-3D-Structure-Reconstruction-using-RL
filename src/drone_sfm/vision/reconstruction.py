"""
3D reconstruction utilities and mesh generation.
"""

import numpy as np
from pathlib import Path
from typing import Optional
from loguru import logger

try:
    import open3d as o3d
    OPEN3D_AVAILABLE = True
except ImportError:
    OPEN3D_AVAILABLE = False
    logger.warning("Open3D not available - mesh generation disabled")


class Reconstruction3D:
    """
    3D reconstruction and mesh generation utilities.
    """

    def __init__(self):
        """Initialize 3D reconstruction."""
        if not OPEN3D_AVAILABLE:
            logger.warning("Open3D not installed - limited functionality")

    def point_cloud_to_mesh(
        self,
        point_cloud_path: str,
        output_path: str,
        method: str = "poisson"
    ) -> bool:
        """
        Convert point cloud to mesh.

        Args:
            point_cloud_path: Path to input point cloud (PLY)
            output_path: Path to output mesh
            method: Reconstruction method ('poisson' or 'ball_pivoting')

        Returns:
            True if successful
        """
        if not OPEN3D_AVAILABLE:
            logger.error("Open3D required for mesh generation")
            return False

        try:
            logger.info(f"Loading point cloud from {point_cloud_path}")
            pcd = o3d.io.read_point_cloud(point_cloud_path)

            # Estimate normals
            logger.info("Estimating normals")
            pcd.estimate_normals(
                search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.1, max_nn=30)
            )

            if method == "poisson":
                logger.info("Performing Poisson surface reconstruction")
                mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
                    pcd, depth=9
                )
            elif method == "ball_pivoting":
                logger.info("Performing Ball Pivoting reconstruction")
                radii = [0.005, 0.01, 0.02, 0.04]
                mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(
                    pcd,
                    o3d.utility.DoubleVector(radii)
                )
            else:
                logger.error(f"Unknown reconstruction method: {method}")
                return False

            # Save mesh
            o3d.io.write_triangle_mesh(output_path, mesh)
            logger.info(f"Mesh saved to {output_path}")

            return True

        except Exception as e:
            logger.error(f"Mesh generation failed: {e}")
            return False

    def create_textured_mesh(
        self,
        mesh_path: str,
        images_path: str,
        output_path: str
    ) -> bool:
        """
        Create textured mesh from images.

        Args:
            mesh_path: Path to input mesh
            images_path: Path to directory with images
            output_path: Path to output textured mesh

        Returns:
            True if successful
        """
        logger.info("Texture mapping not yet implemented")
        # This would require camera poses and texture projection
        return False

    def visualize_point_cloud(self, point_cloud_path: str):
        """
        Visualize point cloud interactively.

        Args:
            point_cloud_path: Path to point cloud file
        """
        if not OPEN3D_AVAILABLE:
            logger.error("Open3D required for visualization")
            return

        try:
            pcd = o3d.io.read_point_cloud(point_cloud_path)
            o3d.visualization.draw_geometries([pcd])
        except Exception as e:
            logger.error(f"Visualization failed: {e}")

    def visualize_mesh(self, mesh_path: str):
        """
        Visualize mesh interactively.

        Args:
            mesh_path: Path to mesh file
        """
        if not OPEN3D_AVAILABLE:
            logger.error("Open3D required for visualization")
            return

        try:
            mesh = o3d.io.read_triangle_mesh(mesh_path)
            mesh.compute_vertex_normals()
            o3d.visualization.draw_geometries([mesh])
        except Exception as e:
            logger.error(f"Visualization failed: {e}")
