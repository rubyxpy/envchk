#!/usr/bin/env python3
"""Setup configuration for envchk package."""

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README if it exists
this_directory = Path(__file__).parent
readme_file = this_directory / "README.md"
long_description = ""
if readme_file.exists():
    long_description = readme_file.read_text(encoding="utf-8")
else:
    long_description = "Environment variable validation and checking utility"

setup(
    name="envchk",
    version="0.1.0",
    author="Ruby",
    author_email="ruby@autonomous.dev",
    description="A utility for validating and checking environment variables",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/rubyxpy/envchk",
    packages=find_packages(exclude=["tests", "*.tests", "*.tests.*"]),
    py_modules=["envchk", "main"],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
    ],
    python_requires=">=3.8",
    install_requires=[],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "mypy>=1.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "envchk=main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="environment variables validation checking config",
    project_urls={
        "Bug Reports": "https://github.com/rubyxpy/envchk/issues",
        "Source": "https://github.com/rubyxpy/envchk",
    },
)
