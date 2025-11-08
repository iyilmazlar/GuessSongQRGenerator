"""
Configuration management for the Spotify QR Card Generator.
"""
import os
from pathlib import Path
from typing import List

# Load environment variables from .env file if python-dotenv is available
_dotenv_available = False
try:
    from dotenv import load_dotenv
    _dotenv_available = True
except ImportError:
    pass  # python-dotenv is optional

if _dotenv_available:
    load_dotenv()


class SpotifyConfig:
    """Spotify API configuration."""

    # Spotify API Credentials
    CLIENT_ID: str = os.getenv("SPOTIFY_CLIENT_ID", "")
    CLIENT_SECRET: str = os.getenv("SPOTIFY_CLIENT_SECRET", "")

    # Playlist IDs - Add your playlist IDs here
    PLAYLIST_IDS: List[str] = [
        "07EyZF71NDJAKe9yJfJ7H8",  # Turkish metalcore
        "3qhVkXTkGkzaNQzgXJgdL1",  # 80s and 90s Turkish
        "0Ma7Keqo0zCmMQTWqt8YNB",  # 60s and 70s Turkish
        "5pNNCxNEhl5tKxkI9kFAoW",  # Turkish Efsaneler
        "3WZaJeRfxz0NtHOXrTaKlI",  # 2000s and 2010s
        "5ub7SIJOQoNwm7X6NG53mR",  # Turkish Rock Efsaneler
        "5L4YXB485AlMcOAbs0SoQQ",  # Turkish 45lik Nostalji
        "086ca7juconhyMUXE3w9Vx",  # Turkish 50s
        "1MZlRcgW0BZZQRSngRAHKf",  # Turkish classics best of best
        "04pD8tfcwmeKBUjWfdpFkj",  # Raki sofrasi
        "0PHRvtN2pjSm4BRaPAynsm",  # Turkish alternative best of best
        "5pNNCxNEhl5tKxkI9kFAoW",  # Turkish pop efsaneler
        "4oh0roWGw05VwX141cSEhG",  # Old school turkish rap
    ]


class PathConfig:
    """File and directory path configuration."""

    # Base directories
    OUTPUT_DIR = Path("output")
    QR_DIR = OUTPUT_DIR / "qrcodes"
    ASSETS_DIR = Path("assets")
    FONTS_DIR = ASSETS_DIR / "fonts"

    # Font paths
    FONT_PATH = FONTS_DIR / "DejaVuSans.ttf"

    # Output files
    JSON_OUTPUT_FILE = OUTPUT_DIR / "spotify_tracks.json"


class FontConfig:
    """Font-related configuration."""

    # Font name
    FONT_NAME = "DejaVuSans"

    # Font download URL
    FONT_ZIP_URL = "https://downloads.sourceforge.net/project/dejavu/dejavu/2.37/dejavu-fonts-ttf-2.37.zip"

    # Font sizes (in points)
    SIZE_SMALL = 8
    SIZE_MID = 10
    SIZE_LARGE = 28


class CardLayoutConfig:
    """Card layout and design configuration."""

    # Card dimensions (in mm)
    CARD_WIDTH_MM = 52.5
    CARD_HEIGHT_MM = 74.25
    QR_SIZE_MM = 35

    # Grid layout
    CARD_COLS = 4
    CARD_ROWS = 4

    # Margins and spacing (in mm)
    MARGIN_X_MM = 0
    MARGIN_Y_MM = 0
    SPACING_MM = 0

    # Text wrapping
    WRAP_WIDTH = 25


class Config:
    """
    Main configuration class providing access to all configuration groups.

    This class serves as a unified interface to all configuration settings,
    organized by category for better maintainability.
    """

    # Configuration groups
    Spotify = SpotifyConfig
    Path = PathConfig
    Font = FontConfig
    CardLayout = CardLayoutConfig

    # Backward compatibility - Direct access to commonly used attributes
    SPOTIFY_CLIENT_ID: str = SpotifyConfig.CLIENT_ID
    SPOTIFY_CLIENT_SECRET: str = SpotifyConfig.CLIENT_SECRET
    PLAYLIST_IDS: List[str] = SpotifyConfig.PLAYLIST_IDS

    OUTPUT_DIR = PathConfig.OUTPUT_DIR
    QR_DIR = PathConfig.QR_DIR
    FONT_PATH = PathConfig.FONT_PATH
    FONT_NAME = FontConfig.FONT_NAME
    JSON_OUTPUT_FILE = PathConfig.JSON_OUTPUT_FILE

    FONT_ZIP_URL = FontConfig.FONT_ZIP_URL

    CARD_WIDTH_MM = CardLayoutConfig.CARD_WIDTH_MM
    CARD_HEIGHT_MM = CardLayoutConfig.CARD_HEIGHT_MM
    QR_SIZE_MM = CardLayoutConfig.QR_SIZE_MM
    CARD_COLS = CardLayoutConfig.CARD_COLS
    CARD_ROWS = CardLayoutConfig.CARD_ROWS
    MARGIN_X_MM = CardLayoutConfig.MARGIN_X_MM
    MARGIN_Y_MM = CardLayoutConfig.MARGIN_Y_MM
    SPACING_MM = CardLayoutConfig.SPACING_MM

    FONT_SIZE_SMALL = FontConfig.SIZE_SMALL
    FONT_SIZE_MID = FontConfig.SIZE_MID
    FONT_SIZE_LARGE = FontConfig.SIZE_LARGE
    WRAP_WIDTH = CardLayoutConfig.WRAP_WIDTH

    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration."""
        if not cls.SPOTIFY_CLIENT_ID or not cls.SPOTIFY_CLIENT_SECRET:
            return False
        return True

    @classmethod
    def set_json_output_file(cls, playlist_name: str = "") -> None:
        """Set the JSON output filename based on playlist name."""
        if playlist_name:
            filename = f"spotify_tracks_{playlist_name}.json"
        else:
            filename = "spotify_tracks.json"
        cls.JSON_OUTPUT_FILE = cls.Path.OUTPUT_DIR / filename
        PathConfig.JSON_OUTPUT_FILE = cls.JSON_OUTPUT_FILE

