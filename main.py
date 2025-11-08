#!/usr/bin/env python3
"""
Main entry point for the Spotify QR Card Generator.

Usage:
  Default (Fetch from Spotify):
    python main.py

  From JSON (Skip Spotify fetch):
    python main.py -i output/spotify_tracks.json
"""
import argparse
import logging
from pathlib import Path

from src.card_generator_app import CardGeneratorApp

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate printable QR code cards from Spotify playlists."
    )
    parser.add_argument(
        "-i", "--input_file",
        type=Path,
        help="Optional. Path to a previously saved .json file to load tracks from, "
             "skipping the Spotify API fetch."
    )
    return parser.parse_args()


def main() -> None:
    """Main entry point."""
    args = parse_arguments()

    app = CardGeneratorApp()
    app.run(input_file=args.input_file)


if __name__ == "__main__":
    main()
"""
Spotify QR Card Generator - Object-Oriented Implementation
"""

