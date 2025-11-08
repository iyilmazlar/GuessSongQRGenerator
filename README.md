# Spotify QR Card Generator

A Python application that generates printable QR code cards for Spotify tracks from your playlists. Perfect for creating physical music collections, party games, or interactive music experiences.

## Features

- 🎵 Fetch tracks from multiple Spotify playlists
- 🔲 Generate QR codes for each track
- 📄 Create printable PDF cards with track information
- 📊 Generate statistics and visualizations
- 💾 Cache tracks locally to avoid repeated API calls

## Configuration

The application uses a modular configuration system organized into logical groups for better maintainability.

### Configuration Structure

The `Config` class provides access to all settings through nested configuration classes:

#### 1. **SpotifyConfig** - Spotify API Settings
Access via `Config.Spotify` or directly via `Config` (backward compatible)

```python
Config.Spotify.CLIENT_ID          # Spotify API client ID
Config.Spotify.CLIENT_SECRET      # Spotify API client secret
Config.Spotify.PLAYLIST_IDS       # List of playlist IDs to process
```

#### 2. **PathConfig** - File and Directory Paths
Access via `Config.Path` or directly via `Config` (backward compatible)

```python
Config.Path.OUTPUT_DIR      # Main output directory (default: "output/")
Config.Path.QR_DIR          # QR codes directory (default: "output/qrcodes/")
Config.Path.ASSETS_DIR      # Assets directory (default: "assets/")
Config.Path.FONTS_DIR       # Fonts directory (default: "assets/fonts/")
Config.Path.FONT_PATH       # Path to font file
Config.Path.JSON_OUTPUT_FILE # JSON output file path
```

#### 3. **FontConfig** - Font Settings
Access via `Config.Font` or directly via `Config` (backward compatible)

```python
Config.Font.FONT_NAME       # Font name (default: "DejaVuSans")
Config.Font.FONT_ZIP_URL    # URL to download font if missing
Config.Font.SIZE_SMALL      # Small font size in points (default: 8)
Config.Font.SIZE_MID        # Medium font size in points (default: 10)
Config.Font.SIZE_LARGE      # Large font size in points (default: 28)
```

#### 4. **CardLayoutConfig** - Card Design Settings
Access via `Config.CardLayout` or directly via `Config` (backward compatible)

```python
Config.CardLayout.CARD_WIDTH_MM   # Card width in mm (default: 52.5)
Config.CardLayout.CARD_HEIGHT_MM  # Card height in mm (default: 74.25)
Config.CardLayout.QR_SIZE_MM      # QR code size in mm (default: 35)
Config.CardLayout.CARD_COLS       # Cards per row (default: 4)
Config.CardLayout.CARD_ROWS       # Cards per page (default: 4)
Config.CardLayout.MARGIN_X_MM     # Horizontal margin in mm (default: 0)
Config.CardLayout.MARGIN_Y_MM     # Vertical margin in mm (default: 0)
Config.CardLayout.SPACING_MM      # Spacing between cards in mm (default: 0)
Config.CardLayout.WRAP_WIDTH      # Text wrap width (default: 25)
```

### Environment Variables

Create a `.env` file in the project root with your Spotify API credentials:

```env
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here
```

### Backward Compatibility

The refactored configuration maintains full backward compatibility. All existing code using direct access (e.g., `Config.SPOTIFY_CLIENT_ID`) continues to work without modifications.

**Both approaches work:**
```python
# New nested approach (recommended for new code)
font_name = Config.Font.FONT_NAME
card_width = Config.CardLayout.CARD_WIDTH_MM

# Old direct approach (still supported)
font_name = Config.FONT_NAME
card_width = Config.CARD_WIDTH_MM
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure your Spotify API credentials (see Configuration section above)

3. Add your playlist IDs to `config.py` in the `SpotifyConfig.PLAYLIST_IDS` list

## Usage

Run the application:
```bash
python main.py
```

Or use the Makefile targets:
```bash
make run    # Run the application
make test   # Run tests
```

## Output

The application generates:
- **QR Codes**: Individual PNG files for each track in `output/qrcodes/`
- **PDF Cards**: Printable cards in `output/cards_printable.pdf`
- **JSON Data**: Track information in `output/spotify_tracks.json`
- **Statistics**: Charts and visualizations in the output directory

## Project Structure

```
├── config.py              # Configuration management
├── main.py               # Application entry point
├── requirements.txt      # Python dependencies
├── src/
│   ├── card_generator_app.py    # Main application orchestrator
│   ├── font_manager.py          # Font handling
│   ├── pdf_generator.py         # PDF generation
│   ├── qr_generator.py          # QR code generation
│   ├── spotify_client.py        # Spotify API client
│   ├── statistics_plotter.py    # Statistics and charts
│   └── track_repository.py      # Track data management
├── tests/                 # Unit tests
├── assets/               # Static assets (fonts, etc.)
└── output/               # Generated files
```

## License

See LICENSE file for details.

