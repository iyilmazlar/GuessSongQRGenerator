"""
Tests for QRCodeGenerator class.
"""
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.qr_generator import QRCodeGenerator


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


class TestQRCodeGenerator:
    """Tests for QRCodeGenerator class."""

    def test_generate_qr_code(self, temp_dir):
        """Test generating a single QR code."""
        generator = QRCodeGenerator(temp_dir)

        qr_path = generator.generate("test_track_id", "https://open.spotify.com/track/123")

        assert qr_path.exists()
        assert qr_path.name == "test_track_id.png"

    def test_generate_qr_code_skip_existing(self, temp_dir):
        """Test that existing QR codes are not regenerated."""
        generator = QRCodeGenerator(temp_dir)

        # Generate first time
        qr_path1 = generator.generate("test_id", "https://spotify.com/track/1")
        mtime1 = qr_path1.stat().st_mtime

        # Generate again - should skip
        qr_path2 = generator.generate("test_id", "https://spotify.com/track/1")
        mtime2 = qr_path2.stat().st_mtime

        assert mtime1 == mtime2  # File was not modified

    def test_generate_batch(self, temp_dir):
        """Test batch QR code generation."""
        generator = QRCodeGenerator(temp_dir)

        tracks = [
            {"id": "track1", "spotify_url": "https://spotify.com/track/1"},
            {"id": "track2", "spotify_url": "https://spotify.com/track/2"},
            {"id": "track3", "spotify_url": "https://spotify.com/track/3"},
        ]

        qr_paths = generator.generate_batch(tracks)

        assert len(qr_paths) == 3
        assert all(path.exists() for path in qr_paths.values())

    def test_cleanup(self, temp_dir):
        """Test cleanup of generated QR codes."""
        generator = QRCodeGenerator(temp_dir)

        # Generate some QR codes
        generator.generate("track1", "https://spotify.com/track/1")
        generator.generate("track2", "https://spotify.com/track/2")

        assert len(list(temp_dir.glob("*.png"))) == 2

        # Cleanup
        generator.cleanup()

        assert len(list(temp_dir.glob("*.png"))) == 0

