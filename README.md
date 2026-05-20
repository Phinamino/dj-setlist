# Song Analyzer Python Package

A lightweight, robust Python package and command-line interface (CLI) to search for tracks and retrieve key musical features—such as Key, scale, BPM, Camelot Wheel notation, mood profiles, danceability, and artist biographies.

This package serves as **Phase 1 of a DJ playlist generator**, enabling DJs to perform harmonic mixing by checking track details and recommending compatible transitions using the Camelot Wheel.

---

## Features
- **Key & BPM Extraction**: Queries track analysis to fetch exact BPM and musical keys.
- **Camelot Wheel Mapping**: Automatically converts standard musical keys into Camelot notation (e.g. `10A` for B minor).
- **DJ Transition Recommendations**: Displays compatible keys for smooth mixing (Same Key, Relative Key, Adjacent Keys, and Energy Boost shifts).
- **Acoustic Mood Profile**: Extracts classifier probabilities for moods like `happy`, `sad`, `aggressive`, `relaxed`, `party`, `electronic`, `acoustic`, and `danceability`.
- **Rich Artist Biographies**: Fetches detailed artist biographies, country of origin, active years, and artwork.
- **Extended Spotify Info (Optional)**: Fetches track popularity score (0–100), preview audio URLs, and precise genres.

---

## Functional Architecture & APIs Used
To ensure data coverage without expensive paid plans, the package wraps several free endpoints inside functional modules:
1. **Core Metadata Lookup (`metadata.py`)** -> Queries the **MusicBrainz API** (Free, no key required).
2. **Audio Analysis (`audio_analysis.py`)** -> Queries the **AcousticBrainz API** (Free, no key required) for historical low-level features (Key, BPM) and high-level classifiers (moods, danceability).
3. **Artist Biography & Review (`biography.py`)** -> Queries **TheAudioDB API** (Free test key `2` configured by default).
4. **Tempo & Key lookup (`tempo.py` - Optional)** -> Queries the **GetSongBPM API** (Free, requires key).
5. **Streaming Popularity & Art (`extended_metadata.py` - Optional)** -> Queries the **Spotify Web API** (Free developer account, requires credentials).

---

## Setup & Development (Using `uv`)

This project uses `uv` for lightning-fast environment setup and dependency management.

### Prerequisites
Make sure you have `uv` installed. If you don't, install it via:
```bash
curl -sSf https://rye.astral.sh/get | bash  # Or check your OS package manager
```

### Installation
1. Clone this repository.
2. Initialize the environment and install dependencies:
```bash
uv sync
```
This command automatically creates a virtual environment (`.venv`) and installs all necessary packages.

### Environment Configuration
Copy the `.env.example` file to `.env`:
```bash
cp .env.example .env
```
Fill in the optional keys if you wish to enable Spotify or GetSongBPM providers. If left empty, the package will gracefully default to the free/public APIs (MusicBrainz, AcousticBrainz, TheAudioDB).

---

## Usage

### 1. Command-Line Interface (CLI)
You can run the CLI using `uv run`. It features a beautifully formatted interface designed with the `rich` library:

```bash
uv run python -m song_analyzer.cli --title "Hotel California" --artist "Eagles"
```

This prints a comprehensive terminal report detailing:
- Key, scale, BPM, and Camelot code in a dedicated panel.
- Compatible transition guidelines for DJ mixing.
- Progress bars indicating the song's moods/vibes (e.g. relaxed, happy, electronic).
- Artist biography (origin, active years, and brief bio).

### 2. Python Library Usage
You can integrate this directly into your DJ playlist generator code:

```python
from song_analyzer import SongAnalyzerManager

# Initialize the manager (automatically loads credentials from .env)
manager = SongAnalyzerManager()

# Run the analysis
track_data = manager.analyze(title="Billie Jean", artist="Michael Jackson")

# Access the compiled fields
print(f"Title: {track_data['title']}")
print(f"BPM: {track_data['bpm']}")
print(f"Camelot Key: {track_data['camelot']}")
print(f"Compatible relative key: {track_data['transitions']['relative_key']}")
print(f"Danceability: {track_data['danceability'] * 100}%")
```

---

## Acquiring API Keys

### 1. Spotify Credentials (Client ID & Client Secret)
Used to retrieve popularity metrics, subgenres, and cover art.
1. Go to the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard).
2. Log in with your Spotify account.
3. Click **Create app**.
4. Give your app a name (e.g. `DJ Playlist Generator`) and description.
5. In the **Redirect URIs** field, you can enter `http://localhost:8080` (this is required by Spotify but not used by our backend-credentials flow).
6. Agree to the developer terms and click **Save**.
7. In your newly created App settings, click **Show client secret**.
8. Copy the **Client ID** and **Client Secret** into your `.env` file:
   ```env
   SPOTIFY_CLIENT_ID=your_client_id_here
   SPOTIFY_CLIENT_SECRET=your_client_secret_here
   ```

### 2. GetSongBPM API Key
Acts as a dedicated key and tempo lookup backup.
1. Visit [GetSongBPM.com](https://getsongbpm.com/).
2. Register for a free user account.
3. Navigate to the [Developer Portal / API page](https://getsongbpm.com/api).
4. Register your application. (Note: Using the API requires giving a backlink/credit to GetSongBPM in your project description).
5. Copy your generated API key into your `.env` file:
   ```env
   GETSONGBPM_API_KEY=your_api_key_here
   ```

---

## Development & Testing
Run the verification test suite:
```bash
uv run python -m scratch.test_analyzer
```
