"""
PDF card generation with QR codes and track information.
"""
import logging
import textwrap
from pathlib import Path
from typing import List, Dict, Any

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from config import Config

logger = logging.getLogger(__name__)


class PDFCardGenerator:
    """Generates printable PDF cards with QR codes and track information."""

    def __init__(self, output_dir: Path, qr_dir: Path, font_name: str = Config.FONT_NAME):
        """
        Initialize the PDF card generator.

        Args:
            output_dir: Directory to save PDF files
            qr_dir: Directory containing QR code images
            font_name: Name of the registered font to use
        """
        self.output_dir = output_dir
        self.qr_dir = qr_dir
        self.font_name = font_name
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Layout constants
        self.card_width = Config.CARD_WIDTH_MM * mm
        self.card_height = Config.CARD_HEIGHT_MM * mm
        self.qr_size = Config.QR_SIZE_MM * mm
        self.cols = Config.CARD_COLS
        self.rows = Config.CARD_ROWS
        self.margin_x = Config.MARGIN_X_MM * mm
        self.margin_y = Config.MARGIN_Y_MM * mm
        self.spacing = Config.SPACING_MM * mm
        self.page_width, self.page_height = A4
        self.page_size = self.cols * self.rows

        # Font sizes
        self.font_size_small = Config.FONT_SIZE_SMALL
        self.font_size_mid = Config.FONT_SIZE_MID
        self.font_size_large = Config.FONT_SIZE_LARGE
        self.wrap_width = Config.WRAP_WIDTH

    def generate(self, tracks: List[Dict[str, Any]], output_filename: str = "cards_printable.pdf") -> bool:
        """
        Generate a double-sided printable PDF with fronts and backs.

        Args:
            tracks: List of track dictionaries
            output_filename: Name of the output PDF file

        Returns:
            True if PDF was successfully generated, False otherwise
        """
        output_path = self.output_dir / output_filename
        logger.info("Generating printable PDF for %d tracks...", len(tracks))

        try:
            c = canvas.Canvas(str(output_path), pagesize=A4)
            c.setFont(self.font_name, 9)

            num_tracks = len(tracks)
            for page_index in range(0, num_tracks, self.page_size):
                page_tracks = tracks[page_index: page_index + self.page_size]

                # Draw front page (odd page)
                self._draw_front_page(c, page_tracks)
                c.showPage()

                # Draw back page (even page)
                self._draw_back_page(c, page_tracks)

                # Only add new page if not the last page
                if page_index + self.page_size < num_tracks:
                    c.showPage()

            c.save()
            logger.info("PDF saved to %s", output_path)
            return True

        except Exception as e:
            logger.error("Failed to generate PDF: %s", e)
            return False

    def _draw_front_page(self, c: canvas.Canvas, tracks: List[Dict[str, Any]]) -> None:
        """
        Draw the front page with QR codes.

        Args:
            c: ReportLab canvas object
            tracks: List of tracks for this page
        """
        for card_index, track in enumerate(tracks):
            qr_path = self.qr_dir / f"{track['id']}.png"

            if not qr_path.exists():
                logger.warning("QR code not found for track %s", track['id'])
                continue

            x, y = self._calculate_card_position(card_index)

            # Draw card border
            c.setDash(3, 2)
            c.rect(x, y, self.card_width, self.card_height)
            c.setDash()

            # Draw QR code centered
            qr_x = x + (self.card_width - self.qr_size) / 2
            qr_y = y + (self.card_height - self.qr_size) / 2

            c.drawImage(
                str(qr_path), qr_x, qr_y,
                width=self.qr_size, height=self.qr_size,
                preserveAspectRatio=True
            )

    def _draw_back_page(self, c: canvas.Canvas, tracks: List[Dict[str, Any]]) -> None:
        """
        Draw the back page with track information (horizontally flipped).

        Args:
            c: ReportLab canvas object
            tracks: List of tracks for this page
        """
        for card_index, track in enumerate(tracks):
            x, y = self._calculate_card_position(card_index, flipped=True)

            # Draw card border
            c.setDash(3, 2)
            c.rect(x, y, self.card_width, self.card_height)
            c.setDash()

            # Draw track information
            self._draw_track_info(c, track, x, y)

    def _draw_track_info(self, c: canvas.Canvas, track: Dict[str, Any], x: float, y: float) -> None:
        """
        Draw track information on the back of a card.

        Args:
            c: ReportLab canvas object
            track: Track dictionary
            x: X position of card
            y: Y position of card
        """
        card_center_x = x + self.card_width / 2
        card_center_y = y + self.card_height / 2

        line_height_mid = self.font_size_mid * 1.2
        line_height_small = self.font_size_small * 1.2

        # Extract track data
        song_name = track["name"]
        artist_name = track["artist"]
        album_name = track["album"]
        year = track["release_date"][:4]

        # 1. Song Name (Top, centered)
        c.setFont(self.font_name, self.font_size_mid)
        wrapped_song = textwrap.wrap(song_name, width=self.wrap_width)
        current_y_top = y + self.card_height - (8 * mm)
        for line in wrapped_song:
            c.drawCentredString(card_center_x, current_y_top, line)
            current_y_top -= line_height_mid

        # 2. Year (Middle, centered)
        c.setFont(self.font_name, self.font_size_large)
        year_y_pos = card_center_y - (self.font_size_large / 3.5)
        c.drawCentredString(card_center_x, year_y_pos, year)

        # 3. & 4. Artist & Album (from bottom up)
        wrapped_album = textwrap.wrap(album_name, width=self.wrap_width)
        wrapped_artist = textwrap.wrap(artist_name, width=self.wrap_width)
        current_y_bottom = y + 8 * mm

        # Album
        c.setFont(self.font_name, self.font_size_small)
        for line in reversed(wrapped_album):
            c.drawCentredString(card_center_x, current_y_bottom, line)
            current_y_bottom += line_height_small

        current_y_bottom += (2 * mm)

        # Artist
        c.setFont(self.font_name, self.font_size_mid)
        for line in reversed(wrapped_artist):
            c.drawCentredString(card_center_x, current_y_bottom, line)
            current_y_bottom += line_height_mid

    def _calculate_card_position(self, card_index: int, flipped: bool = False) -> tuple[float, float]:
        """
        Calculate the position of a card on the page.

        Args:
            card_index: Index of the card on the page (0-based)
            flipped: Whether to flip horizontally for back page

        Returns:
            Tuple of (x, y) coordinates
        """
        col_idx = card_index % self.cols
        row_idx = card_index // self.cols

        if flipped:
            col_idx = (self.cols - 1) - col_idx

        x = self.margin_x + col_idx * (self.card_width + self.spacing)
        y = self.page_height - self.margin_y - self.card_height - row_idx * (self.card_height + self.spacing)

        return x, y

