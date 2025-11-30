# Contributing to Drone SfM Reconstruction

Thank you for your interest in contributing to this project!

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/drone-sfm-reconstruction.git`
3. Create a virtual environment: `python -m venv venv`
4. Install dependencies: `pip install -r requirements.txt`
5. Install development dependencies: `pip install -e .[dev]`

## Development Workflow

1. Create a new branch for your feature: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Run tests: `pytest`
4. Format code: `black src/ tests/`
5. Check linting: `flake8 src/ tests/`
6. Commit your changes: `git commit -m "Add your feature"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Open a Pull Request

## Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to all public functions and classes
- Keep functions focused and modular

## Testing

- Write tests for new features
- Ensure all tests pass before submitting PR
- Aim for high test coverage

## Documentation

- Update README.md if adding new features
- Add docstrings to all new code
- Update examples if changing APIs

## Areas for Contribution

- Additional drone platform support
- Real-time visualization
- Performance optimizations
- Bug fixes
- Documentation improvements
- Test coverage
- Example missions

## Questions?

Open an issue for discussion before starting major changes.
