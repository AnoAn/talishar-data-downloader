#!/usr/bin/env python3
"""
Example script to download Talishar data for a single day.

It uses the /download_csv endpoint, which provides pre-generated CSV files,
one per game format and day.

By default it downloads yesterday's games (the most recent complete day).
Just change the format below, or set a specific date within the last 180 days.
"""

import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from dotenv import load_dotenv

# Add the parent directory to the path so we can import from src
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.talishar_downloader import TalisharDownloader

# The emoji in this script's messages crash on Windows when output is redirected
# (to a file or another program): Python then writes in cp1252, which has no emoji.
# Writing UTF-8 fixes that. Interactive terminals already handle emoji, so they're unaffected.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):  # missing in some notebooks/IDEs and before Python 3.7
        _stream.reconfigure(encoding="utf-8")


def main() -> None:
    """Download Talishar data for a single day with simple configuration."""
    # Load environment variables from .env file
    load_dotenv()

    # Get API key from environment variable
    api_key = os.getenv("FUNCTION_API_KEY")
    if not api_key:
        print("❌ Error: Please set your FUNCTION_API_KEY in a .env file")
        print("   Create a .env file with: FUNCTION_API_KEY=your_api_key_here")
        return

    # ===== CONFIGURATION - MODIFY THESE VALUES =====
    # Date: yesterday, by default. Today's file keeps changing until midnight UTC,
    # so yesterday is the most recent complete day. It's computed in UTC because the
    # data's days follow UTC, not your local time zone.
    # To pick a specific day instead, use a date within the last 180 days:
    #   DATE = "2026-11-20"
    DATE = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    FORMAT_CODE = "0"  # Change this to your desired format (see list below)
    OUTPUT_DIR = "data"  # Directory to save the downloaded file
    # ===============================================

    # Show available formats
    print("Available formats:")
    downloader = TalisharDownloader(api_key)
    downloader.list_formats()
    print()

    # Download the data
    success = downloader.download_csv_single_day(
        date=DATE, format_code=FORMAT_CODE, output_dir=OUTPUT_DIR
    )

    if success:
        print("🎉 All done! Check your data folder for the downloaded file.")
    else:
        print("❌ Download failed. Please check your API key and try again.")


if __name__ == "__main__":
    main()
