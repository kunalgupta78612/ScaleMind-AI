"""Package setup for server-monitor-sdk."""

from setuptools import find_packages, setup

setup(
    name="server-monitor-sdk",
    version="0.1.0",
    description="Python monitoring SDK for the AI-Powered Predictive Auto-Scaling System",
    packages=find_packages(exclude=("tests", "examples")),
    python_requires=">=3.10",
    install_requires=[
        "psutil>=5.9,<7.0",
        "requests>=2.31,<3.0",
    ],
)
