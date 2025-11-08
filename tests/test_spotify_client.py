"""
Tests for SpotifyClient class.
"""
import pytest
from unittest.mock import Mock, patch

from src.spotify_client import SpotifyClient


class TestSpotifyClient:
    """Tests for SpotifyClient class."""

    def test_validate_credentials_success(self):
        """Test credential validation with valid credentials."""
        client = SpotifyClient(client_id="test_id", client_secret="test_secret")

        assert client._validate_credentials() is True

    def test_validate_credentials_failure(self):
        """Test credential validation with missing credentials."""
        client = SpotifyClient(client_id="", client_secret="")

        assert client._validate_credentials() is False

    def test_is_valid_track_with_complete_data(self):
        """Test track validation with complete data."""
        track = {
            "id": "track123",
            "external_urls": {"spotify": "https://spotify.com/track/123"},
            "album": {"release_date": "2020-01-01"},
            "artists": [{"name": "Artist"}]
        }

        assert SpotifyClient._is_valid_track(track) is True

    def test_is_valid_track_with_missing_data(self):
        """Test track validation with missing data."""
        incomplete_tracks = [
            None,
            {},
            {"id": "track123"},  # Missing other fields
            {"id": "track123", "external_urls": {}},  # Missing spotify URL
        ]

        for track in incomplete_tracks:
            assert SpotifyClient._is_valid_track(track) is False

    def test_extract_track_data(self):
        """Test extraction of track data from Spotify API response."""
        raw_track = {
            "id": "track123",
            "name": "Test Song",
            "artists": [{"name": "Artist 1"}, {"name": "Artist 2"}],
            "external_urls": {"spotify": "https://spotify.com/track/123"},
            "album": {
                "name": "Test Album",
                "release_date": "2020-01-01"
            }
        }

        extracted = SpotifyClient._extract_track_data(raw_track)

        assert extracted["id"] == "track123"
        assert extracted["name"] == "Test Song"
        assert extracted["artist"] == "Artist 1, Artist 2"
        assert extracted["album"] == "Test Album"
        assert extracted["release_date"] == "2020-01-01"

    @patch('spotipy.Spotify')
    def test_get_playlist_tracks_without_connection(self, mock_spotify):
        """Test fetching playlist tracks without establishing connection first."""
        client = SpotifyClient(client_id="test", client_secret="test")
        # Don't call connect()

        tracks = client.get_playlist_tracks("playlist123")

        assert tracks == []

