"""
Spotify API client for fetching playlist tracks.
"""
import logging
import sys
from typing import List, Dict, Any, Optional

import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

from config import Config

logger = logging.getLogger(__name__)


class SpotifyClient:
    """Handles interactions with the Spotify API."""

    def __init__(self, client_id: Optional[str] = None, client_secret: Optional[str] = None):
        """
        Initialize the Spotify client.

        Args:
            client_id: Spotify API client ID (defaults to Config value)
            client_secret: Spotify API client secret (defaults to Config value)
        """
        self.client_id = client_id or Config.SPOTIFY_CLIENT_ID
        self.client_secret = client_secret or Config.SPOTIFY_CLIENT_SECRET
        self._sp: Optional[spotipy.Spotify] = None

    def connect(self) -> bool:
        """
        Establish connection to Spotify API.

        Returns:
            True if connection successful, False otherwise
        """
        if not self._validate_credentials():
            logger.error(
                "Spotify credentials not found. "
                "Please set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET in .env file."
            )
            return False

        try:
            auth = SpotifyClientCredentials(
                client_id=self.client_id,
                client_secret=self.client_secret
            )
            self._sp = spotipy.Spotify(auth_manager=auth)
            logger.info("Successfully connected to Spotify API.")
            return True
        except Exception as e:
            logger.error("Failed to connect to Spotify API: %s", e)
            return False

    def _validate_credentials(self) -> bool:
        """Validate that credentials are present."""
        return bool(self.client_id and self.client_secret)

    def get_playlist_tracks(self, playlist_id: str) -> List[Dict[str, Any]]:
        """
        Fetch all tracks from a given Spotify playlist.

        Args:
            playlist_id: Spotify playlist ID

        Returns:
            List of track dictionaries with id, name, artist, url, release_date, album
        """
        if not self._sp:
            logger.error("Spotify client not connected. Call connect() first.")
            return []

        tracks = []
        try:
            results = self._sp.playlist_tracks(playlist_id)
        except spotipy.exceptions.SpotifyException as e:
            logger.warning("Error fetching playlist %s: %s. Skipping.", playlist_id, e)
            return []

        while results:
            for item in results["items"]:
                track = item.get("track")

                if not self._is_valid_track(track):
                    continue

                tracks.append(self._extract_track_data(track))

            results = self._sp.next(results) if results["next"] else None

        return tracks

    def get_tracks_from_playlists(self, playlist_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Fetch tracks from multiple playlists, removing duplicates.

        Args:
            playlist_ids: List of Spotify playlist IDs

        Returns:
            Dictionary mapping track IDs to track data
        """
        all_tracks = {}
        for playlist_id in playlist_ids:
            logger.info("Processing playlist: %s", playlist_id)
            tracks = self.get_playlist_tracks(playlist_id)
            for track in tracks:
                all_tracks[track["id"]] = track

        return all_tracks

    @staticmethod
    def _is_valid_track(track: Optional[Dict[str, Any]]) -> bool:
        """
        Check if track data is valid.

        Args:
            track: Track data from Spotify API

        Returns:
            True if track has all required fields
        """
        if not track:
            return False

        required_fields = [
            track.get("id"),
            track.get("external_urls", {}).get("spotify"),
            track.get("album"),
            track.get("album", {}).get("release_date")
        ]

        return all(required_fields)

    @staticmethod
    def _extract_track_data(track: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant track data from Spotify API response.

        Args:
            track: Raw track data from Spotify API

        Returns:
            Cleaned track dictionary
        """
        return {
            "id": track["id"],
            "name": track["name"],
            "artist": ", ".join([a["name"] for a in track["artists"]]),
            "spotify_url": track["external_urls"]["spotify"],
            "release_date": track["album"]["release_date"],
            "album": track["album"]["name"],
        }

