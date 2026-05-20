import requests
import urllib.parse
from typing import Dict, Any, Optional
from .base import BaseProvider

class BiographyProvider(BaseProvider):
    """
    Provider that fetches artist biographies and track-specific reviews 
    from TheAudioDB API. Defaults to public developer key '2'.
    """

    def __init__(self, config: Dict[str, Any]):
        self.api_key = config.get("theaudiodb_api_key", "2")
        self.base_url = "https://www.theaudiodb.com/api/v1/json"
        super().__init__(config)

    def is_configured(self) -> bool:
        # Defaults to public key '2', so always considered configured
        return bool(self.api_key)

    def query(self, title: str, artist: str, mbid: Optional[str] = None) -> Dict[str, Any]:
        """
        Query TheAudioDB for biography and track descriptions.
        """
        if not self.enabled:
            return {}

        result = {}
        
        # 1. Query Artist Details
        artist_escaped = urllib.parse.quote(artist)
        artist_url = f"{self.base_url}/{self.api_key}/search.php?s={artist_escaped}"
        
        try:
            response = requests.get(artist_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                artists = data.get("artists", [])
                if artists and artists[0]:
                    result.update(self._parse_artist(artists[0]))
        except Exception as e:
            result["artist_error"] = f"Failed to fetch artist details: {str(e)}"

        # 2. Query Track Details
        title_escaped = urllib.parse.quote(title)
        track_url = f"{self.base_url}/{self.api_key}/searchtrack.php?s={artist_escaped}&t={title_escaped}"
        
        try:
            response = requests.get(track_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                tracks = data.get("track", [])
                if tracks and tracks[0]:
                    result.update(self._parse_track(tracks[0]))
        except Exception as e:
            result["track_error"] = f"Failed to fetch track details: {str(e)}"

        return result

    def _parse_artist(self, artist_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Helper to parse artist details.
        """
        return {
            "artist_details": {
                "bio": artist_data.get("strBiographyEN", ""),
                "country": artist_data.get("strCountry", ""),
                "formed_year": artist_data.get("intFormedYear", ""),
                "disbanded_year": artist_data.get("strDisbanded", "") or artist_data.get("intDisbandedYear", ""),
                "style": artist_data.get("strStyle", ""),
                "genre": artist_data.get("strGenre", "")
            },
            "artwork": {
                "artist_thumb": artist_data.get("strArtistThumb", ""),
                "artist_logo": artist_data.get("strArtistLogo", ""),
                "artist_banner": artist_data.get("strArtistBanner", "")
            }
        }

    def _parse_track(self, track_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Helper to parse track details.
        """
        parsed = {}
        
        # Track description / review
        desc = track_data.get("strDescriptionEN", "")
        if desc:
            parsed["track_description"] = desc
            
        # Album name if we need another source
        album = track_data.get("strAlbum", "")
        if album:
            parsed["album_audiodb"] = album
            
        # Genre
        genre = track_data.get("strGenre", "")
        if genre:
            parsed["genre_audiodb"] = genre
            
        # Thumb
        thumb = track_data.get("strTrackThumb", "")
        if thumb:
            # Add to artwork dict if it exists, otherwise create it
            parsed["track_thumb"] = thumb
            
        return parsed
