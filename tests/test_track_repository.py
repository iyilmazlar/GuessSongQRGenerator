"""
Tests for TrackRepository class.
"""
import json
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.track_repository import TrackRepository


@pytest.fixture
def sample_tracks():
    """Sample track data for testing."""
    return [
        {
            "id": "track1",
            "name": "Test Song 1",
            "artist": "Test Artist 1",
            "spotify_url": "https://open.spotify.com/track/1",
            "release_date": "2020-01-01",
            "album": "Test Album 1"
        },
        {
            "id": "track2",
            "name": "Test Song 2",
            "artist": "Test Artist 2",
            "spotify_url": "https://open.spotify.com/track/2",
            "release_date": "2021-01-01",
            "album": "Test Album 2"
        }
    ]


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


class TestTrackRepository:
    """Tests for TrackRepository class."""

    def test_save_tracks(self, sample_tracks, temp_dir):
        """Test saving tracks to JSON file."""
        json_path = temp_dir / "test_tracks.json"
        repo = TrackRepository(json_path)

        result = repo.save_tracks(sample_tracks)

        assert result is True
        assert json_path.exists()

        with open(json_path, 'r') as f:
            saved_data = json.load(f)

        assert len(saved_data) == 2
        assert saved_data[0]["id"] == "track1"

    def test_load_tracks(self, sample_tracks, temp_dir):
        """Test loading tracks from JSON file."""
        json_path = temp_dir / "test_tracks.json"

        # First save some tracks
        with open(json_path, 'w') as f:
            json.dump(sample_tracks, f)

        repo = TrackRepository(json_path)
        loaded_tracks = repo.load_tracks()

        assert loaded_tracks is not None
        assert len(loaded_tracks) == 2
        assert loaded_tracks[0]["name"] == "Test Song 1"

    def test_load_tracks_nonexistent_file(self, temp_dir):
        """Test loading from a file that doesn't exist."""
        json_path = temp_dir / "nonexistent.json"
        repo = TrackRepository(json_path)

        loaded_tracks = repo.load_tracks()

        assert loaded_tracks is None

    def test_deduplicate_tracks(self):
        """Test deduplication of tracks."""
        tracks_with_duplicates = [
            {"id": "track1", "name": "Song 1"},
            {"id": "track2", "name": "Song 2"},
            {"id": "track1", "name": "Song 1 Duplicate"},  # Duplicate ID
        ]

        unique_tracks = TrackRepository.deduplicate_tracks(tracks_with_duplicates)

        assert len(unique_tracks) == 2
        assert all(t["id"] in ["track1", "track2"] for t in unique_tracks)

    def test_save_and_load_roundtrip(self, sample_tracks, temp_dir):
        """Test that saving and loading preserves data."""
        json_path = temp_dir / "roundtrip.json"
        repo = TrackRepository(json_path)

        # Save
        repo.save_tracks(sample_tracks)

        # Load
        loaded = repo.load_tracks()

        assert loaded == sample_tracks

