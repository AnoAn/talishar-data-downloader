#!/usr/bin/env python3
"""
Example script to download Talishar data for several days in a row.

The API serves one CSV file per game format and day, so this script downloads
each day in the range in turn. By default it downloads the last 3 complete days.
Every file counts toward your daily download limit (2 GB per API key per UTC
day), so keep the range small.
"""

import os
import sys
from datetime import date, datetime, timedelta, timezone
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
    """Download Talishar data for a range of days."""
    # Load environment variables from .env file
    load_dotenv()

    # Get API key from environment variable
    api_key = os.getenv("FUNCTION_API_KEY")
    if not api_key:
        print("❌ Error: Please set your FUNCTION_API_KEY in a .env file")
        print("   Create a .env file with: FUNCTION_API_KEY=your_api_key_here")
        return

    # ===== CONFIGURATION - MODIFY THESE VALUES =====
    # By default: the last 3 complete days. Days follow UTC, and today's file keeps
    # changing until midnight UTC, so the range ends yesterday.
    # To pick specific days instead, use dates within the last 180 days:
    #   START_DATE = "2026-11-18"
    #   END_DATE = "2026-11-20"
    yesterday = datetime.now(timezone.utc).date() - timedelta(days=1)
    START_DATE = (yesterday - timedelta(days=2)).isoformat()
    END_DATE = yesterday.isoformat()
    FORMAT_CODE = "0"  # Change this to your desired format (see list below)
    OUTPUT_DIR = "data"  # Directory to save the downloaded files
    # ===============================================

    start = date.fromisoformat(START_DATE)
    end = date.fromisoformat(END_DATE)
    if end < start:
        print("❌ END_DATE must be the same as or after START_DATE")
        return

    # Show available formats
    print("Available formats:")
    downloader = TalisharDownloader(api_key)
    downloader.list_formats()
    print()

    # Download one file per day
    failed = []
    day = start
    while day <= end:
        if not downloader.download_csv_single_day(
            date=day.isoformat(), format_code=FORMAT_CODE, output_dir=OUTPUT_DIR
        ):
            failed.append(day.isoformat())
        print()
        day += timedelta(days=1)

    if not failed:
        print("🎉 All done! Check your data folder for the downloaded files.")
    else:
        print(f"❌ Some days failed: {', '.join(failed)}")
        print("   Check the messages above, then run the script again for those days.")


if __name__ == "__main__":
    main()
