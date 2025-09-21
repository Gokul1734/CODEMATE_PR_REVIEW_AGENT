"""Setup script for PR Review Agent."""
from setuptools import setup, find_packages
import os

# Read README file
readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
if os.path.exists(readme_path):
    with open(readme_path, 'r', encoding='utf-8') as f:
        long_description = f.read()
else:
    long_description = "A comprehensive PR review agent with AI-powered suggestions"

# Read requirements
requirements_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
with open(requirements_path, 'r') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="pr-review-agent",
    version="1.0.0",
    author="PR Review Agent Team",
    author_email="contact@prreviewagent.com",
    description="Multi-platform PR review agent with AI-powered feedback",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/pr-review-agent",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: Version Control :: Git",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "pr-review=src.cli:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.yml", "*.json"],
    },
    keywords="pull-request review code-quality github gitlab bitbucket ai",
    project_urls={
        "Bug Reports": "https://github.com/your-username/pr-review-agent/issues",
        "Source": "https://github.com/your-username/pr-review-agent",
        "Documentation": "https://github.com/your-username/pr-review-agent/wiki",
    },
)
