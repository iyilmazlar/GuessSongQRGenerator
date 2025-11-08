"""
Font management for PDF generation.
"""
import certifi
import io
import logging
import ssl
import urllib.request
import zipfile
from pathlib import Path
from typing import Optional

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from config import Config

logger = logging.getLogger(__name__)


class FontManager:
    """Manages font download and registration for PDF generation."""

    def __init__(self, font_name: str = Config.FONT_NAME, font_path: Optional[Path] = None):
        """
        Initialize the FontManager.

        Args:
            font_name: Name of the font to use
            font_path: Path to the font file (defaults to Config.FONT_PATH)
        """
        self.font_name = font_name
        self.font_path = font_path or Config.FONT_PATH
        self._is_registered = False

    def setup(self) -> bool:
        """
        Download (if needed) and register the font.

        Returns:
            True if font was successfully set up, False otherwise
        """
        if not self._download_font_if_needed():
            return False

        return self._register_font()

    def _download_font_if_needed(self) -> bool:
        """
        Download the font if it doesn't exist locally.

        Returns:
            True if font exists (either already present or successfully downloaded)
        """
        if self.font_path.exists():
            logger.info("Font '%s' already exists.", self.font_path.name)
            return True

        logger.info("Downloading %s for Unicode character support...", self.font_name)
        try:
            ssl_context = ssl.create_default_context(cafile=certifi.where())

            with urllib.request.urlopen(Config.FONT_ZIP_URL, context=ssl_context) as response:
                zip_data = response.read()

            with zipfile.ZipFile(io.BytesIO(zip_data)) as z:
                for name in z.namelist():
                    if name.endswith("DejaVuSans.ttf"):
                        with open(self.font_path, "wb") as f:
                            f.write(z.read(name))
                        logger.info("Font downloaded successfully.")
                        return True

            logger.error("Font file not found in downloaded archive.")
            return False

        except Exception as e:
            logger.error("Could not download or extract font: %s", e)
            logger.warning("Proceeding without custom font. Special characters may not render.")
            return False

    def _register_font(self) -> bool:
        """
        Register the font with ReportLab.

        Returns:
            True if font was successfully registered
        """
        if self._is_registered:
            return True

        try:
            pdfmetrics.registerFont(TTFont(self.font_name, str(self.font_path)))
            self._is_registered = True
            logger.debug("Font '%s' registered successfully.", self.font_name)
            return True
        except Exception as e:
            logger.error("Could not register font: %s", e)
            return False

    @property
    def is_available(self) -> bool:
        """Check if the font is available and registered."""
        return self._is_registered

