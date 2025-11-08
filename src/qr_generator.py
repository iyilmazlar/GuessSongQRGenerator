"""
QR code generation for Spotify track URLs.
"""
import logging
from pathlib import Path
from typing import Dict, Any, List

import qrcode

logger = logging.getLogger(__name__)


class QRCodeGenerator:
    """Generates QR codes for Spotify track URLs."""

    def __init__(self, output_dir: Path):
        """
        Initialize the QR code generator.

        Args:
            output_dir: Directory to save QR code images
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, track_id: str, url: str) -> Path:
        """
        Generate a QR code for a track URL.

        Args:
            track_id: Spotify track ID (used for filename)
            url: Spotify URL to encode

        Returns:
            Path to the generated QR code image
        """
        qr_path = self.output_dir / f"{track_id}.png"

        if qr_path.exists():
            return qr_path

        try:
            img = qrcode.make(url)
            img.save(str(qr_path))
            logger.debug("Generated QR code for track %s", track_id)
        except Exception as e:
            logger.error("Failed to generate QR code for track %s: %s", track_id, e)

        return qr_path

    def generate_batch(self, tracks: List[Dict[str, Any]]) -> Dict[str, Path]:
        """
        Generate QR codes for multiple tracks.

        Args:
            tracks: List of track dictionaries

        Returns:
            Dictionary mapping track IDs to QR code paths
        """
        qr_paths = {}
        logger.info("Generating %d QR codes...", len(tracks))

        for track in tracks:
            track_id = track.get("id")
            url = track.get("spotify_url")

            if not track_id or not url:
                logger.warning("Skipping track with missing ID or URL")
                continue

            qr_paths[track_id] = self.generate(track_id, url)

        logger.info("QR code generation complete.")
        return qr_paths

    def cleanup(self) -> None:
        """Remove all generated QR codes."""
        try:
            for qr_file in self.output_dir.glob("*.png"):
                qr_file.unlink()
            logger.info("Cleaned up QR codes from %s", self.output_dir)
        except Exception as e:
            logger.error("Error during QR code cleanup: %s", e)

