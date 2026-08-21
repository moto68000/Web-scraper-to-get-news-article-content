#!/usr/bin/env python3
"""
Entry point for the News Article Web Scraper.
"""
import sys
from src.cli import run_cli


def main():
    sys.exit(run_cli())


if __name__ == "__main__":
    main()
