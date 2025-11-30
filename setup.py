from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="drone-sfm-reconstruction",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Multi-Agent Autonomous Drone 3D Reconstruction System using Structure from Motion",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/drone-sfm-reconstruction",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/drone-sfm-reconstruction/issues",
        "Documentation": "https://drone-sfm-reconstruction.readthedocs.io",
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Operating System :: OS Independent",
    ],
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.2.0",
            "pytest-cov>=2.12.0",
            "black>=21.0",
            "flake8>=3.9.0",
            "isort>=5.9.0",
        ],
        "docs": [
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=0.5.2",
        ],
        "simulation": [
            "airsim>=1.6.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "drone-sfm=drone_sfm.cli:main",
        ],
    },
)
