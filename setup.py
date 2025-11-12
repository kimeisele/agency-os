"""
GRAND AGENCY OS - Setup
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = ""
if readme_file.exists():
    long_description = readme_file.read_text(encoding='utf-8')

setup(
    name="grand-agency-os",
    version="1.0.0",
    description="Production-ready Betriebssystem für Agentur-Workflows",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="GRAND AGENCY",
    author_email="info@grandagency.example",
    url="https://github.com/example/agency-os",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    install_requires=[
        "pyyaml>=6.0",
        "click>=8.1.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
        "extended": [
            "pillow>=10.0.0",
            "markdown>=3.4.0",
            "fpdf2>=2.7.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "agency-os=cli:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Office/Business",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
