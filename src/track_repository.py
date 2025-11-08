"""
Track data persistence and management.
"""
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class TrackRepository:
    """Manages loading and saving track data."""

    def __init__(self, output_path: Optional[Path] = None):
        """
        Initialize the track repository.

        Args:
            output_path: Path to save/load JSON file
        """
        self.output_path = output_path

    def save_tracks(self, tracks: List[Dict[str, Any]], file_path: Optional[Path] = None) -> bool:
        """
        Save tracks to a JSON file.

        Args:
            tracks: List of track dictionaries
            file_path: Optional custom path (uses self.output_path if not provided)

        Returns:
            True if save successful, False otherwise
        """
        save_path = file_path or self.output_path

        if not save_path:
            logger.error("No output path specified for saving tracks.")
            return False

        try:
            save_path.parent.mkdir(parents=True, exist_ok=True)

            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(tracks, f, indent=2, ensure_ascii=False)

            logger.info("Saved %d tracks to %s", len(tracks), save_path)
            return True

        except Exception as e:
            logger.error("Could not save tracks to JSON: %s", e)
            return False

    def load_tracks(self, file_path: Optional[Path] = None) -> Optional[List[Dict[str, Any]]]:
        """
        Load tracks from a JSON file.

        Args:
            file_path: Path to JSON file (uses self.output_path if not provided)

        Returns:
            List of track dictionaries, or None if load failed
        """
        load_path = file_path or self.output_path

        if not load_path:
            logger.error("No input path specified for loading tracks.")
            return None

        if not load_path.exists():
            logger.error("Input file not found: %s", load_path)
            return None

        try:
            with open(load_path, 'r', encoding='utf-8') as f:
                tracks = json.load(f)

            if not tracks or not isinstance(tracks, list):
                logger.error("JSON file is empty or not a valid list: %s", load_path)
                return None

            logger.info("Loaded %d tracks from %s", len(tracks), load_path)
            return tracks

        except json.JSONDecodeError:
            logger.error("Could not decode JSON from %s", load_path)
            return None
        except Exception as e:
            logger.error("Error reading file: %s", e)
            return None

    @staticmethod
    def deduplicate_tracks(tracks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate tracks based on track ID.

        Args:
            tracks: List of track dictionaries

        Returns:
            List of unique tracks
        """
        seen = {}
        for track in tracks:
            track_id = track.get("id")
            if track_id and track_id not in seen:
                seen[track_id] = track

        return list(seen.values())

