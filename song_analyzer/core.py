import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

from .providers import (
    MetadataProvider,
    AudioAnalysisProvider,
    BiographyProvider,
    TempoProvider,
    ExtendedMetadataProvider
)
from .utils import to_camelot, get_compatible_transitions, CAMELOT_TO_KEY

class SongAnalyzerManager:
    """
    Main manager that orchestrates the song search and analysis process.
    Loads configurations and queries all enabled providers.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        # Load environment variables from .env if present
        load_dotenv()
        
        # Build config dictionary
        self.config = config or {}
        self._load_env_config()
        
        # Instantiate providers
        self.metadata_provider = MetadataProvider(self.config)
        self.audio_analysis_provider = AudioAnalysisProvider(self.config)
        self.biography_provider = BiographyProvider(self.config)
        self.tempo_provider = TempoProvider(self.config)
        self.extended_metadata_provider = ExtendedMetadataProvider(self.config)
        
    def _load_env_config(self):
        """Loads configuration from environment variables if not already provided."""
        defaults = {
            "getsongbpm_api_key": os.getenv("GETSONGBPM_API_KEY", ""),
            "spotify_client_id": os.getenv("SPOTIFY_CLIENT_ID", ""),
            "spotify_client_secret": os.getenv("SPOTIFY_CLIENT_SECRET", ""),
            "theaudiodb_api_key": os.getenv("THEAUDIODB_API_KEY", "2"),
        }
        for key, val in defaults.items():
            if key not in self.config or not self.config[key]:
                self.config[key] = val

    def analyze(self, title: str, artist: str) -> Dict[str, Any]:
        """
        Search and analyze a song across all enabled providers.
        Consolidates the results into a single structured response.
        """
        # 1. Search MusicBrainz for primary metadata and MBID
        meta_res = self.metadata_provider.query(title, artist)
        
        # If core metadata search completely fails, initialize empty meta
        if "error" in meta_res:
            consolidated = {
                "title": title,
                "artist": artist,
                "album": "Unknown",
                "release_date": "Unknown",
                "duration_ms": 0,
                "tags": [],
                "errors": {"metadata": meta_res["error"]}
            }
            mbid = None
        else:
            consolidated = {
                "title": meta_res.get("title", title),
                "artist": meta_res.get("artist", artist),
                "album": meta_res.get("album", "Unknown"),
                "release_date": meta_res.get("release_date", "Unknown"),
                "duration_ms": meta_res.get("duration_ms", 0),
                "tags": meta_res.get("tags", []),
                "mbid": meta_res.get("mbid"),
                "artist_mbid": meta_res.get("artist_mbid"),
                "errors": {}
            }
            mbid = meta_res.get("mbid")

        # 2. Query Audio Analysis (AcousticBrainz) - requires MBID
        analysis_res = {}
        if mbid:
            analysis_res = self.audio_analysis_provider.query(consolidated["title"], consolidated["artist"], mbid)
            if "error" in analysis_res:
                consolidated["errors"]["audio_analysis"] = analysis_res["error"]
        else:
            consolidated["errors"]["audio_analysis"] = "Skipped (No MusicBrainz ID resolved)"

        # 3. Query Biography (TheAudioDB)
        bio_res = self.biography_provider.query(consolidated["title"], consolidated["artist"])
        if "artist_error" in bio_res:
            consolidated["errors"]["biography_artist"] = bio_res["artist_error"]
        if "track_error" in bio_res:
            consolidated["errors"]["biography_track"] = bio_res["track_error"]

        # 4. Query Tempo & Key (GetSongBPM)
        tempo_res = {}
        if self.tempo_provider.enabled:
            tempo_res = self.tempo_provider.query(consolidated["title"], consolidated["artist"])
            if "error" in tempo_res:
                consolidated["errors"]["tempo_lookup"] = tempo_res["error"]
        else:
            consolidated["errors"]["tempo_lookup"] = "Skipped (GetSongBPM API key not configured)"

        # 5. Query Spotify Extended Metadata (Spotify)
        spotify_res = {}
        if self.extended_metadata_provider.enabled:
            spotify_res = self.extended_metadata_provider.query(consolidated["title"], consolidated["artist"])
            if "error" in spotify_res:
                consolidated["errors"]["spotify_lookup"] = spotify_res["error"]
        else:
            consolidated["errors"]["spotify_lookup"] = "Skipped (Spotify credentials not configured)"

        # --- Consolidate & Merge Fields ---
        
        # Merge BPM (Priority: GetSongBPM -> AcousticBrainz)
        bpm = tempo_res.get("bpm") or analysis_res.get("bpm")
        if bpm:
            consolidated["bpm"] = round(bpm, 2)
        else:
            consolidated["bpm"] = None

        # Merge Key & Scale
        key = tempo_res.get("key") or analysis_res.get("key")
        scale = tempo_res.get("scale") or analysis_res.get("scale")
        
        # Check if we got a Camelot code directly from GetSongBPM
        camelot_getsong = tempo_res.get("key_camelot_getsongbpm")
        
        camelot = None
        if key and scale:
            camelot = to_camelot(key, scale)
        elif camelot_getsong:
            camelot = camelot_getsong
            # Resolve key & scale back from Camelot code
            resolved_key, resolved_scale = CAMELOT_TO_KEY.get(camelot, (None, None))
            if resolved_key:
                key, scale = resolved_key, resolved_scale

        consolidated["key"] = key
        consolidated["scale"] = scale
        consolidated["camelot"] = camelot

        # Compute transitions if Camelot key is resolved
        if camelot:
            consolidated["transitions"] = get_compatible_transitions(camelot)
        else:
            consolidated["transitions"] = {}

        # Merge Artist Details & Bio
        consolidated["artist_details"] = bio_res.get("artist_details", {
            "bio": "", "country": "", "formed_year": "", "disbanded_year": "", "style": "", "genre": ""
        })

        # Merge Artwork (Spotify takes priority for cover, TheAudioDB for artist thumbnails)
        cover_art = spotify_res.get("artwork", {}).get("cover_art_spotify") or bio_res.get("track_thumb", "")
        artist_thumb = bio_res.get("artwork", {}).get("artist_thumb", "")
        artist_logo = bio_res.get("artwork", {}).get("artist_logo", "")
        artist_banner = bio_res.get("artwork", {}).get("artist_banner", "")
        
        consolidated["artwork"] = {
            "cover_art": cover_art,
            "artist_thumb": artist_thumb,
            "artist_logo": artist_logo,
            "artist_banner": artist_banner
        }

        # Track description / Review
        consolidated["track_description"] = bio_res.get("track_description", "")

        # Merge Genres (merge Spotify and TheAudioDB genres)
        genres = set()
        if consolidated["artist_details"].get("genre"):
            genres.add(consolidated["artist_details"]["genre"])
        if bio_res.get("genre_audiodb"):
            genres.add(bio_res["genre_audiodb"])
        if "genres_spotify" in spotify_res:
            genres.update(spotify_res["genres_spotify"])
        consolidated["genres"] = sorted(list(genres))

        # Spotify specifics
        consolidated["spotify_id"] = spotify_res.get("spotify_id")
        consolidated["spotify_url"] = spotify_res.get("spotify_url")
        consolidated["popularity"] = spotify_res.get("popularity")
        consolidated["preview_url"] = spotify_res.get("preview_url")

        # Merge Moods and Danceability
        consolidated["danceability"] = analysis_res.get("danceability")
        consolidated["moods"] = analysis_res.get("moods", {})

        # List providers successfully queried
        sources = []
        if "mbid" in consolidated and consolidated["mbid"]:
            sources.append("MusicBrainz")
        if "bpm" in analysis_res or "key" in analysis_res or "moods" in analysis_res:
            sources.append("AcousticBrainz")
        if "artist_details" in bio_res or "track_description" in bio_res:
            sources.append("TheAudioDB")
        if "bpm" in tempo_res or "key_camelot_getsongbpm" in tempo_res:
            sources.append("GetSongBPM")
        if "spotify_id" in spotify_res:
            sources.append("Spotify")
            
        consolidated["sources_queried"] = sources

        return consolidated
