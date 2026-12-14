# FaB Insights Talishar Data Downloader

A **community-supported** Python tool to download public Flesh and Blood game data from [Talishar](https://talishar.net).

> **No data is sold.** This project runs on **voluntary cost-sharing** via [Metafy](https://metafy.gg/@fabinsights) — to cover the server costs (Azure for the API + Hetzner for hosting the database).  
> Every supporter keeps the data flowing for the entire FaB community.

> **📅 Data Availability:** You can download the **last 180 days** of games. That's plenty of data: Classic Constructed and Competitive CC alone have **more than 3,000 games per day**. Older games are archived, since meta changes make them less interesting for most analyses. If you need older data, [send me a message on Metafy](https://metafy.gg/@fabinsights).

> **📦 Daily Download Limit:** Each API key can download up to **2 GB of CSV files per day** (resets at 00:00 UTC). That's roughly 15 full days of Classic Constructed.

> **📢 Stay up to date:** Every change to the data (for example a removed or renamed column) is listed under [Data changes](#data-changes) and announced as a [release](https://github.com/AnoAn/talishar-data-downloader/releases). To get an email for each one, click **Watch → Custom → Releases** at the top of this page (needs a GitHub account). Or add this feed to any RSS reader: `https://github.com/AnoAn/talishar-data-downloader/releases.atom`

---

## 🚀 Quick Start (4 Steps)
### 1. Get API Access

Support the project and get started with your **personal API key**:  
👉 [**Join on Metafy →**](https://metafy.gg/@fabinsights)  

Your support helps cover server costs and keeps the API and data freely available for the community.

**Supporters typically receive:**
- Faster API key access  
- Priority support  

After reaching out, please fill this quick form so I can track usage and send your key:  
[Submit Email, Username, purpose →](https://forms.gle/dPkc5iUeiS8DzL4W8)

💡 API access is available to anyone interested - if you’re not supporting, just send me a message on Metafy and I’ll get you set up. Supporting simply helps prioritize requests and keep the service running.

### 2. Set Up the Project
```bash
# Download this repository
git clone https://github.com/AnoAn/talishar-data-downloader.git
cd talishar-data-downloader

# Install Python dependencies
pip install -r requirements.txt

# Set up your API key
cp .env.example .env
# Edit .env and add your API key
```

### 3. Choose Your Format and Date
Open `examples/download_csv_single_day.py`. By default it downloads **yesterday's** games (the most recent complete day), so you only need to pick a format. To get a different day, set `DATE` to any date within the last 180 days:
```python
DATE = "2026-11-20"  # Optional: defaults to yesterday (UTC)
FORMAT_CODE = "0"    # Game format (see table below)
```

### 4. Download Data
```bash
# Download one day
python examples/download_csv_single_day.py

# Or download several days in a row
python examples/download_date_range.py
```

That's it! Your data will be saved in the `data/` folder.


## 📁 What's Included

```
talishar-data-downloader/
├── examples/
│   ├── download_csv_single_day.py  # 👈 Start here: downloads one day
│   ├── download_date_range.py      # Downloads several days in a row
│   └── find_my_games.py            # Finds your own games in the downloaded files
├── src/
│   └── talishar_downloader/        # The main code (you don't need to touch this)
├── data/                           # Your downloaded files go here (created on first download)
├── .env.example                    # Template for your API key
├── requirements.txt                # Python dependencies
├── setup.py                        # Optional: installs dependencies and creates .env
├── test_setup.py                   # Optional: checks your setup
└── README.md                       # This file
```

## 🔌 The API

All downloads use one endpoint, `/v1/download_csv`. It serves pre-generated CSV files, one per game format and day.

### `/v1/download_csv`

It accepts:
- `format` (optional): Game format identifier (e.g., "0", "1", "2"). Defaults to "0"
- `date` (optional): Date in YYYY-MM-DD format (e.g., "2026-11-20"), within the last 180 days. If not provided, returns the latest available date for the format

**Response includes:**
- `download_url`: Temporary SAS URL for downloading the CSV file
- `expires_at`: ISO 8601 timestamp when the URL expires. Links are valid for **2 minutes**, so download right away
- `blob_name`: Name of the blob file
- `format`: Game format identifier
- `date`: Requested or latest available date
- `version`: API version

> **📅 Current Day Updates:** For the current day only, the file is refreshed every 5 minutes. If you query the same date multiple times throughout the day, the file will be updated with new data until midnight. After midnight, the data for that date becomes final and will no longer be updated.

> **📦 Daily Download Limit:** Each API key can download up to **2 GB of CSV files per day**, and the counter resets at **00:00 UTC**. Every download link you request counts the file's full size, even if you request the same file twice, so keep the files you've downloaded instead of fetching them again. Once you're over the limit, the API responds with `429` until the reset.

**Quick Start:**

```bash
# Use the example script
python examples/download_csv_single_day.py
```

Or modify the script:
```python
DATE = "2026-11-20"  # Single date (within the last 180 days)
FORMAT_CODE = "0"    # Format code
```

**Direct API Call Example:**

```python
import requests

api_key = "YOUR_API_KEY"
response = requests.get(
    "https://fab-insights.azurewebsites.net/api/v1/download_csv",
    params={"format": "0", "date": "2026-11-20"},
    headers={"x-functions-key": api_key}
)

if response.status_code == 200:
    data = response.json()
    download_url = data["download_url"]
    
    # Download the CSV
    csv_response = requests.get(download_url)
    with open("talishar_data.csv", "wb") as f:
        f.write(csv_response.content)
```

**cURL Example:**

```bash
# Get download URL
curl -X GET "https://fab-insights.azurewebsites.net/api/v1/download_csv?format=0&date=2026-11-20" \
     -H "x-functions-key: YOUR_API_KEY" \
     --output response.json

# Extract and download CSV
DOWNLOAD_URL=$(cat response.json | grep -o '"download_url":"[^"]*"' | cut -d'"' -f4)
curl -X GET "$DOWNLOAD_URL" --output talishar_data.csv
```

## 🎮 Game Formats

Choose any format you want:

| Code | Format Name |
|------|---------|
| "0" | Classic Constructed (CC) |
| "1" | Competitive CC |
| "2" | Blitz |
| "3" | Competitive Blitz |
| "4" | Open Format CC |
| "5" | Commoner |
| "6" | Sealed ->> DISABLED |
| "7" | Draft ->> DISABLED  |
| "8" | Living Legend CC |
| "9" | Living Legend Blitz |
| "10" | Open Format Blitz |
| "11" | Open Format Living Legend CC |
| "12" | Open Format Living Legend Blitz |
| "13" | Competitive LL |
| "14" | Silver Age |
| "15" | Competitive Silver Age |
| "16" | Open Silver Age |
| "-1" | Clash ->> NO CSV FILES |

## 📝 How to Use

### Option 1: Download One Day

1. Open `examples/download_csv_single_day.py`
2. Pick your format. The date defaults to yesterday (UTC), the most recent complete day; to choose another day, set it to any date within the last 180 days:
   ```python
   DATE = "2026-11-20"  # Optional: defaults to yesterday (UTC)
   FORMAT_CODE = "0"    # Format code (see table above)
   ```
   _Note:_ Downloads pre-generated CSV for a single day. If date is not provided, returns the latest available date for the format.

3. Run: `python examples/download_csv_single_day.py`

### Option 2: Download Several Days

1. Open `examples/download_date_range.py`
2. Pick your format. By default it downloads the last 3 complete days; to choose other days, set dates within the last 180 days:
   ```python
   START_DATE = "2026-11-18"
   END_DATE = "2026-11-20"
   FORMAT_CODE = "0"    # Format code (see table above)
   ```
   _Note:_ The script downloads one file per day, and each file counts toward your daily download limit (2 GB), so keep the range small.

3. Run: `python examples/download_date_range.py`

### Option 3: Use the API in Your Own Script

```python
import requests
import os
from dotenv import load_dotenv

# Load your API key
load_dotenv()
api_key = os.getenv("FUNCTION_API_KEY")

# Get download URL from new endpoint
response = requests.get(
    "https://fab-insights.azurewebsites.net/api/v1/download_csv",
    params={"format": "0", "date": "2026-11-20"},
    headers={"x-functions-key": api_key}
)

if response.status_code == 200:
    data = response.json()
    download_url = data["download_url"]
    
    # Download the CSV
    csv_response = requests.get(download_url)
    with open("talishar_data.csv", "wb") as f:
        f.write(csv_response.content)
    print("Download complete!")
```

### Option 4: Use the Python Library

```python
from src.talishar_downloader import TalisharDownloader
import os
from dotenv import load_dotenv

# Load your API key
load_dotenv()
api_key = os.getenv("FUNCTION_API_KEY")

# Create downloader
downloader = TalisharDownloader(api_key)

# Download one day
success = downloader.download_csv_single_day(
    date="2026-11-20",
    format_code="0",  # Classic Constructed
    output_dir="my_data"
)

if success:
    print("Download complete!")
```

## 📊 What Data Do You Get?

Each CSV file has 13 columns:
- `game_id`: Talishar's game number. **Empty for games since November 29, 2026**,
  so use `game_guid` instead.
- `game_name`: Talishar's game name. **Empty for games since November 29, 2026.**
- `game_guid`: **Unique game identifier.** Use this to identify games. Older
  games have a UUID here; games since November 29, 2026 have a 64-character hash.
- `format`: Game format code (see the Game Formats table above)
- `deck1_id`, `deck2_id`: **Not available.** These columns are always `-`.
  The data contains no deck IDs (since March 2026), so you can ignore them.
- `deck1_json`: First player's deck (JSON). Since December 10, 2026 it includes
  `ownerTag`, which lets you find your own games (see below).
- `deck2_json`: Second player's deck (JSON), same fields
- `created_at`: When the game was played
- `count_winner_deck`: Cards left in the winner's deck when the game ended
- `count_loser_deck`: Cards left in the loser's deck when the game ended
- `is_public`: `True` for a public game, `False` for a private one
- `conceded`: `True` if the game ended with a player conceding

> **🔒 Player IDs have been removed.** Since November 29, 2026, the CSV files no
> longer include the `player1_name` and `player2_name` columns. Those columns
> held hashed player names, but a hash stays the same from game to game. Even
> without seeing a real name, anyone could follow the same player across days
> and months. We removed them to protect players' privacy. Files created before
> that date may still include the two columns, so if your code reads them, make
> it work without them.

### Find your own games (`ownerTag`)

The data has no player names, but you can still find **your own** games. Every
deck in `deck1_json` and `deck2_json` has an `ownerTag`: a 64-character code. On
your decks, it's computed from your personal **stats key**, which only you have.
It's different in every game, so nobody else can link your games together.

1. **Copy your stats key:** on Talishar, open your profile, find the
   **Stats key** section, and click **Copy key**. Your games are only tagged
   when you play logged in and **both** of these Talishar settings are on:
   **Share Stats With FaB Insights & FaBlazing** and **Share Stats With
   FaBrary**. If either one is off, your games get a random tag that never
   matches.
2. **Download the days you played** (games from December 10, 2026 on), with
   `download_csv_single_day.py` or `download_date_range.py`.
3. **Run:**
   ```bash
   python examples/find_my_games.py
   ```
   It asks for your key (the typing is hidden), searches every file in `data/`,
   prints your games, and saves them to `data/my_games.csv`. To skip the prompt,
   add `TALISHAR_STATS_KEY=your_key` to your `.env` file. To search only some
   files, pass them: `python examples/find_my_games.py data/talishar_games_2026-12-14_format_0.csv`.

> **🔑 Keep your stats key private.** Anyone who has it can find your games.
> Don't paste it into issues, chats or shared code.

**In your own code**, a deck is yours when its tag matches
HMAC-SHA256 of the row's `game_guid`, keyed with your stats key:

```python
import hashlib, hmac, json

def is_mine(row, deck_column, stats_key):
    deck = json.loads(row[deck_column])
    expected = hmac.new(stats_key.encode(), row["game_guid"].encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(deck.get("ownerTag", ""), expected)
```

Decks of guests, of players who turned stats sharing off, and of games played
before December 10, 2026 have a random tag or none, so they never match.

### Data changes

Changes to the data, newest first. Each one is also announced as a
[release](https://github.com/AnoAn/talishar-data-downloader/releases). To get
notified, see "Stay up to date" at the top of this page.

| Date | Change |
|---|---|
| December 10, 2026 | New field `ownerTag` in `deck1_json` and `deck2_json`: find your own games with your Talishar stats key (see "Find your own games"). |
| November 29, 2026 | `player1_name` and `player2_name` removed (see the note above). |
| November 29, 2026 | `game_id` and `game_name` are empty for new games, because Talishar changed how it sends game IDs. Use `game_guid` to identify games. |
| March 2026 | `deck1_id` and `deck2_id` are always `-`. Talishar stopped providing deck IDs. |

### Example of a Game Row

Example of a game row:

```python
game_data_example = {
    "created_at": "2025-11-03 02:00:29",
    
    "deck1_id": "-",  # always "-": deck IDs are not available
    "deck1_json": {
        "turns": 5,
        "gameId": 1457651,
        "result": 0,
        "winner": 2,
        "gameName": "3046621",
        "yourTime": "550",
        "character": [
            {"cardId": "cindra_dracai_of_retribution", "cardName": "Cindra, Dracai of Retribution", "numCopies": 1},
            ...
        ],
        "cardResults": [
            {"cardId": "ancestral_empowerment_red", "played": 0, "hits": 0},
            ...
        ],
        "turnResults": {
            "0": {"cardsUsed": 0, "damageDealt": 0, "damageTaken": 4},
            ...
        },
        "playerHero": "cindra_dracai_of_retribution",
        "opposingHero": "oscilio_constella_intelligence",
        "totalDamageDealt": 36,
        "ownerTag": "9c1e...",  # 64 characters; games since December 10, 2026 (see "Find your own games")
        ...
    },
    
    "deck2_id": "-",
    "deck2_json": {
        "turns": 5,
        "gameId": 1457651,
        "result": 1,
        "winner": 2,
        "gameName": "3046621",
        "yourTime": "610",
        "character": [
            {"cardId": "oscilio_constella_intelligence", "cardName": "Oscilio, Constella Intelligence", "numCopies": 1},
            ...
        ],
        "cardResults": [
            {"cardId": "blast_to_oblivion_red", "played": 0, "hits": 0},
            ...
        ],
        "turnResults": {
            "0": {"cardsUsed": 2, "damageDealt": 4, "damageTaken": 0},
            ...
        },
        "playerHero": "oscilio_constella_intelligence",
        "opposingHero": "cindra_dracai_of_retribution",
        "totalDamageDealt": 40,
        ...
    },
    
    "format": 0,
    "game_id": 1457651,
    "game_name": "3046621",
    "game_guid": "3f2b9c1e-8a4d-4c6e-9b1a-2d5e7f8a9c0b",  # a 64-character hash for games since November 29, 2026
    "count_winner_deck": 23,
    "count_loser_deck": 19,
    "is_public": True,
    "conceded": False
}
```

## ⚙️ Configuration

### Setting Your API Key

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your API key:
   ```
   FUNCTION_API_KEY=your_actual_api_key_here
   ```

### Date Format
Always use `YYYY-MM-DD` format:
- ✅ `"2026-11-20"`
- ❌ `"1/15/2025"` or `"15-01-2025"`

**Important:** Only the **last 180 days** of data can be downloaded. For older data, [send me a message on Metafy](https://metafy.gg/@fabinsights).

## 🆘 Troubleshooting

### "FUNCTION_API_KEY not found"
- Make sure you created a `.env` file
- Check that your API key is correct
- Make sure there are no extra spaces in your `.env` file

### "API Error: 401" 
- Your API key is wrong or expired
- Contact the maintainer for a new key

### "API Error: 429"
- You've reached the daily download limit (2 GB of CSV files per API key)
- The limit resets at 00:00 UTC, so try again after that
- Requesting the same file again counts again, so reuse files you've already downloaded

### "API Error: 503"
- The API couldn't check your key for a moment (the response says `AUTH_UNAVAILABLE`)
- Your key is fine: wait a minute and try again

### "No data found"
- **Make sure your date is within the last 180 days.** Older games are archived; if you need them, send me a message on Metafy
- Try a different date
- Check that the format code is correct
- Make sure there were games played on those dates

### "Download failed"
- Check your internet connection
- Download links expire **2 minutes** after you request them. Run the script again to get a new link

## 📋 Requirements

- Python 3.8 or higher
- Internet connection
- Valid API key

## 🤝 Getting Help

1. Check the examples in the `examples/` folder
2. Look at the error messages - they usually tell you what's wrong
3. Contact the repository maintainer for API key issues

## 📄 License

This project is for educational and research purposes. Please respect data usage terms and privacy considerations.
This API is in no way affiliated with Legend Story Studios.  
Legend Story Studios®, Flesh and Blood™, and set names are trademarks of Legend Story Studios.  
Flesh and Blood characters, cards, logos, and art are property of Legend Story Studios.

---

**Ready to download data?** Start with `examples/download_csv_single_day.py`! 🎉
