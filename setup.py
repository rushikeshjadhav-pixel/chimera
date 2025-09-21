#!/usr/bin/env python3
"""
Project Chimera - AI-Native Robotic Additive Manufacturing Platform
Following 8090 Software Factory methodology
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "Project Chimera - AI-Native Robotic Additive Manufacturing Platform"

# Read requirements
def read_requirements():
    requirements_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(requirements_path):
        with open(requirements_path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name="chimera",
    version="2.0.0",
    author="Project Chimera Team",
    author_email="team@chimera-ram.com",
    description="AI-Native Robotic Additive Manufacturing Platform",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/rushikeshjadhav-pixel/chimera",
    packages=find_packages(where="04-implementation/src"),
    package_dir={"": "04-implementation/src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Manufacturing",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Robotics",
        "Topic :: Scientific/Engineering :: Manufacturing",
    ],
    python_requires=">=3.10",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-benchmark>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "chimera=chimera.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)

