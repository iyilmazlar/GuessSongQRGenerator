"""
Main application orchestrator for the Spotify QR Card Generator.
"""
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from config import Config
from src.font_manager import FontManager
from src.qr_generator import QRCodeGenerator
from src.pdf_generator import PDFCardGenerator
from src.spotify_client import SpotifyClient
from src.statistics_plotter import StatisticsPlotter
from src.track_repository import TrackRepository

logger = logging.getLogger(__name__)


class CardGeneratorApp:
    """Main application for generating Spotify QR code cards."""

    def __init__(self):
        """Initialize the application with all required components."""
        # Setup directories
        Config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        Config.QR_DIR.mkdir(parents=True, exist_ok=True)

        # Initialize components
        self.font_manager = FontManager()
        self.spotify_client = SpotifyClient()
        self.track_repository = TrackRepository(Config.JSON_OUTPUT_FILE)
        self.qr_generator = QRCodeGenerator(Config.QR_DIR)
        self.pdf_generator = PDFCardGenerator(Config.OUTPUT_DIR, Config.QR_DIR)
        self.statistics_plotter = StatisticsPlotter(Config.OUTPUT_DIR)

    def setup(self) -> bool:
        """
        Setup the application environment.

        Returns:
            True if setup successful, False otherwise
        """
        logger.info("Setting up application environment...")

        if not self.font_manager.setup():
            logger.warning("Font setup failed. Continuing with default font.")

        return True

    def fetch_tracks_from_spotify(self, playlist_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Fetch tracks from Spotify playlists.

        Args:
            playlist_ids: List of playlist IDs (uses Config.PLAYLIST_IDS if not provided)

        Returns:
            List of unique track dictionaries
        """
        playlist_ids = playlist_ids or Config.PLAYLIST_IDS

        logger.info("Fetching tracks from Spotify API...")

        if not self.spotify_client.connect():
            logger.error("Failed to connect to Spotify. Cannot fetch tracks.")
            return []

        all_tracks_map = self.spotify_client.get_tracks_from_playlists(playlist_ids)
        unique_tracks = list(all_tracks_map.values())

        logger.info("Found %d unique tracks.", len(unique_tracks))
        return unique_tracks

    def load_tracks_from_file(self, file_path: Path) -> Optional[List[Dict[str, Any]]]:
        """
        Load tracks from a JSON file.

        Args:
            file_path: Path to JSON file

        Returns:
            List of track dictionaries, or None if load failed
        """
        logger.info("Loading tracks from file: %s", file_path)
        return self.track_repository.load_tracks(file_path)

    def save_tracks(self, tracks: List[Dict[str, Any]], file_path: Optional[Path] = None) -> bool:
        """
        Save tracks to a JSON file.

        Args:
            tracks: List of track dictionaries
            file_path: Optional custom path

        Returns:
            True if save successful
        """
        return self.track_repository.save_tracks(tracks, file_path)

    def generate_qr_codes(self, tracks: List[Dict[str, Any]]) -> None:
        """
        Generate QR codes for all tracks.

        Args:
            tracks: List of track dictionaries
        """
        self.qr_generator.generate_batch(tracks)

    def generate_pdf(self, tracks: List[Dict[str, Any]], output_filename: str = "cards_printable.pdf") -> bool:
        """
        Generate printable PDF cards.

        Args:
            tracks: List of track dictionaries
            output_filename: Name of output PDF file

        Returns:
            True if PDF generation successful
        """
        return self.pdf_generator.generate(tracks, output_filename)

    def generate_statistics(self, tracks: List[Dict[str, Any]]) -> bool:
        """
        Generate statistical plots for tracks.

        Args:
            tracks: List of track dictionaries

        Returns:
            True if plot generation successful
        """
        return self.statistics_plotter.plot_year_distribution(tracks)

    def run(self, input_file: Optional[Path] = None) -> None:
        """
        Run the complete card generation workflow.

        Args:
            input_file: Optional path to JSON file to load tracks from
        """
        # Setup environment
        if not self.setup():
            logger.error("Application setup failed.")
            return

        # Get tracks (either from file or Spotify)
        if input_file:
            tracks = self.load_tracks_from_file(input_file)
            if not tracks:
                logger.error("Failed to load tracks from file.")
                return
        else:
            tracks = self.fetch_tracks_from_spotify()
            if not tracks:
                logger.warning("No tracks found. Exiting.")
                return

            # Save tracks to JSON
            self.save_tracks(tracks)

        # Generate outputs
        logger.info("Processing %d tracks...", len(tracks))
        self.generate_qr_codes(tracks)
        self.generate_pdf(tracks)
        self.generate_statistics(tracks)

        logger.info(
            "Done! Check the '%s' folder for 'cards_printable.pdf' and 'track_distribution_by_decade.png'.",
            Config.OUTPUT_DIR
        )

