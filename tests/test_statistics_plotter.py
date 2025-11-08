"""
Tests for StatisticsPlotter class.
"""
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.statistics_plotter import StatisticsPlotter


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_tracks():
    """Sample tracks with various release dates."""
    return [
        {"name": "Song 1", "release_date": "1985-06-12"},
        {"name": "Song 2", "release_date": "1990-03-15"},
        {"name": "Song 3", "release_date": "1995-11-20"},
        {"name": "Song 4", "release_date": "2000-07-04"},
        {"name": "Song 5", "release_date": "2010-02-14"},
        {"name": "Song 6", "release_date": "2020-08-30"},
        {"name": "Song 7", "release_date": "2020-12-25"},
    ]


class TestStatisticsPlotter:
    """Tests for StatisticsPlotter class."""

    def test_extract_years(self, sample_tracks):
        """Test extraction of years from track data."""
        plotter = StatisticsPlotter(Path("output"))

        years = plotter._extract_years(sample_tracks)

        assert len(years) == 7
        assert 1985 in years
        assert 2020 in years

    def test_extract_years_with_invalid_data(self):
        """Test year extraction with invalid data."""
        plotter = StatisticsPlotter(Path("output"))

        invalid_tracks = [
            {"name": "Song 1", "release_date": ""},
            {"name": "Song 2", "release_date": "invalid"},
            {"name": "Song 3"},  # Missing release_date
        ]

        years = plotter._extract_years(invalid_tracks)

        assert len(years) == 0

    def test_plot_year_distribution(self, sample_tracks, temp_dir):
        """Test creating year distribution plot."""
        plotter = StatisticsPlotter(temp_dir)

        result = plotter.plot_year_distribution(sample_tracks, "test_plot.png")

        assert result is True
        assert (temp_dir / "test_plot.png").exists()

    def test_plot_with_no_valid_data(self, temp_dir):
        """Test plotting with no valid year data."""
        plotter = StatisticsPlotter(temp_dir)

        tracks = [{"name": "Song", "release_date": "invalid"}]
        result = plotter.plot_year_distribution(tracks)

        assert result is False
"""
Unit tests for the Spotify QR Card Generator.

Run with: pytest tests/
"""

