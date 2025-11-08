"""
Statistical visualization for track data.
"""
import logging
from pathlib import Path
from typing import List, Dict, Any

import matplotlib.pyplot as plt
import pandas as pd

logger = logging.getLogger(__name__)


class StatisticsPlotter:
    """Creates statistical plots for track collections."""

    def __init__(self, output_dir: Path):
        """
        Initialize the statistics plotter.

        Args:
            output_dir: Directory to save plot images
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def plot_year_distribution(self, tracks: List[Dict[str, Any]], output_filename: str = "track_distribution_by_decade.png") -> bool:
        """
        Generate a bar plot of track distribution by decade.

        Args:
            tracks: List of track dictionaries
            output_filename: Name of the output plot file

        Returns:
            True if plot was successfully created, False otherwise
        """
        logger.info("Generating track distribution plot...")

        years = self._extract_years(tracks)

        if not years:
            logger.warning("No valid year data found to plot.")
            return False

        df = pd.DataFrame(years, columns=["year"])
        decade_counts = self._calculate_decade_counts(df)

        if decade_counts.empty:
            logger.warning("No tracks found within the 1950s-2020s range.")
            return False

        return self._create_and_save_plot(decade_counts, output_filename)

    def _extract_years(self, tracks: List[Dict[str, Any]]) -> List[int]:
        """
        Extract valid years from track data.

        Args:
            tracks: List of track dictionaries

        Returns:
            List of valid year integers
        """
        years = []
        for track in tracks:
            try:
                year_str = track.get("release_date", "")[:4]
                if year_str.isdigit():
                    years.append(int(year_str))
            except (ValueError, TypeError):
                logger.debug("Skipping track with invalid release date: %s", track.get('name'))
                continue

        return years

    @staticmethod
    def _calculate_decade_counts(df: pd.DataFrame) -> pd.Series:
        """
        Calculate track counts by decade.

        Args:
            df: DataFrame with 'year' column

        Returns:
            Series with decade counts
        """
        bins = list(range(1950, 2031, 10))
        labels = [f"{year}s" for year in bins[:-1]]

        df["decade"] = pd.cut(df["year"], bins=bins, labels=labels, right=False)
        decade_counts = df["decade"].value_counts().sort_index()
        decade_counts = decade_counts[decade_counts > 0]

        return decade_counts

    def _create_and_save_plot(self, decade_counts: pd.Series, output_filename: str) -> bool:
        """
        Create and save the decade distribution plot.

        Args:
            decade_counts: Series with decade counts
            output_filename: Name of the output file

        Returns:
            True if plot was saved successfully, False otherwise
        """
        try:
            plt.figure(figsize=(10, 6))
            decade_counts.plot(kind='bar', color='skyblue', edgecolor='black')

            plt.title('Distribution of Tracks by Decade', fontsize=16)
            plt.xlabel('Decade', fontsize=12)
            plt.ylabel('Number of Tracks', fontsize=12)
            plt.xticks(rotation=45, ha='right')
            plt.grid(axis='y', linestyle='--', alpha=0.7)
            plt.tight_layout()

            plot_path = self.output_dir / output_filename
            plt.savefig(str(plot_path))
            logger.info("Plot saved to %s", plot_path)
            return True

        except Exception as e:
            logger.error("Could not save plot: %s", e)
            return False
        finally:
            plt.close()

