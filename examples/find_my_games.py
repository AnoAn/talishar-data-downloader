"""
Find your own games in the downloaded CSV files.

Every deck in the data has an `ownerTag`. For your decks, the tag is
HMAC-SHA256(your Talishar stats key, game_guid). Only you have the key, so only
you can tell which games are yours. Other players' tags (and the tags of games
without a key) are random and match nothing.

Usage:
    1. Copy your stats key: Talishar → your profile → "Stats key" → "Copy key".
    2. Download some days first (download_csv_single_day.py or download_date_range.py).
    3. Run:  python examples/find_my_games.py
       or:   python examples/find_my_games.py data/talishar_games_2026-12-14_format_0.csv

Your games are printed and saved to data/my_games.csv.
Keep your stats key private: anyone who has it can find your games.
"""

import csv
import glob
import hashlib
import hmac
import json
import os
import sys
from getpass import getpass

from dotenv import load_dotenv

OUTPUT_FILE = os.path.join("data", "my_games.csv")


def get_stats_key() -> str:
    """Read TALISHAR_STATS_KEY from .env, or ask for it (typing is hidden)."""
    load_dotenv()
    key = os.getenv("TALISHAR_STATS_KEY", "").strip()
    if not key or key == "your_stats_key_here":
        key = getpass("Paste your Talishar stats key (hidden): ").strip()
    return key


def my_tag(stats_key: str, game_guid: str) -> str:
    return hmac.new(stats_key.encode(), game_guid.encode(), hashlib.sha256).hexdigest()


def find_my_games(paths: list[str], stats_key: str) -> list[dict]:
    # Deck columns can be larger than Python's default CSV field limit.
    csv.field_size_limit(2**31 - 1)
    found = []
    for path in paths:
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                game_guid = row.get("game_guid") or ""
                if not game_guid:
                    continue
                expected = my_tag(stats_key, game_guid)
                for side in ("deck1_json", "deck2_json"):
                    deck = json.loads(row.get(side) or "{}")
                    tag = deck.get("ownerTag") or ""
                    if tag and hmac.compare_digest(tag, expected):
                        found.append({
                            "created_at": row["created_at"],
                            "format": row["format"],
                            "game_guid": game_guid,
                            "my_side": side.replace("_json", ""),
                            "my_hero": deck.get("playerHero", ""),
                            "opponent_hero": deck.get("opposingHero", ""),
                            "won": deck.get("result") == 1,
                            "turns": deck.get("turns", ""),
                        })
    return sorted(found, key=lambda g: g["created_at"])


def main() -> None:
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join("data", "talishar_games_*.csv")))
    if not paths:
        print("No CSV files found. Download some days first, or pass file names.")
        return

    stats_key = get_stats_key()
    if not stats_key:
        print("No stats key given.")
        return

    games = find_my_games(paths, stats_key)
    print(f"Searched {len(paths)} file(s): found {len(games)} of your games.")
    if not games:
        print("None found. Check that:")
        print("  - the files cover days you played (games from December 10, 2026 on),")
        print("  - you copied the whole key,")
        print("  - you played logged in, with both 'Share Stats With FaB Insights & FaBlazing'")
        print("    and 'Share Stats With FaBrary' on in your Talishar settings.")
        return

    for g in games:
        result = "won " if g["won"] else "lost"
        print(f'{g["created_at"]}  format {g["format"]:>2}  {result}  '
              f'{g["my_hero"]}  vs  {g["opponent_hero"]}')

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(games[0].keys()))
        writer.writeheader()
        writer.writerows(games)
    print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
