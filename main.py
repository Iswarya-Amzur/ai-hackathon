#!/usr/bin/env python3
"""
Main entry point for Hackathon in a Box CLI.

This script provides the command-line interface for running the hackathon
project generator.
"""

import sys
import os

# Add the package to Python path
package_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, package_dir)

from hackathon_in_a_box.cli import cli

if __name__ == "__main__":
    cli()
