#!/usr/bin/env python3
"""
PR Review Agent - Main Entry Point

A comprehensive pull request analysis tool that provides automated code review
for multiple git platforms (GitHub, GitLab, Bitbucket) with AI-powered suggestions.

Usage:
    python main.py analyze github owner/repo 123
    python main.py setup
    python main.py config-check
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.cli import cli

if __name__ == '__main__':
    cli()
