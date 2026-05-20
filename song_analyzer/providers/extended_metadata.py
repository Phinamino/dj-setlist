import requests
import base64
from typing import Dict, Any, Optional
from .base import BaseProvider

class ExtendedMetadataProvider(BaseProvider):
    """
    Provider that fetches popularity, album art, and artist genres 
    from Spotify Web API. Requires Client ID and Client Secret.
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.client_id = config.get("spotify_client_id", "")
        self.client_secret = config.get("spotify_client_secret", "")
        self.token_url = "https://accounts.spotify.com/api/token"
        self.search_url = "https://api.spotify.com/v1/search"
        self.artist_url = "https://api.spotify.com/v1/artists"
        self._access_token = None
        super().__init__(config)

    def is_configured(self) -> bool:
        # Requires both client ID and client secret
        return bool(self.client_id and self.client_secret)

    def _get_access_token(self) -> Optional[str]:
        """
        Authenticates with Spotify using client credentials flow and retrieves token.
        """
        if self._access_token:
            return self._access_token

        if not self.is_configured():
            return None

        try:
            # Base64 encode the client ID and secret
            auth_str = f"{self.client_id}:{self.client_secret}"
            auth_bytes = auth_str.encode("utf-8")
            auth_b64 = base64.b64encode(auth_bytes).decode("utf-8")
            
            headers = {
                "Authorization": f"Basic {auth_b64}",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            data = {"grant_type": "client_credentials"}
            
            response = requests.post(self.token_url, headers=headers, data=data, timeout=10)
            if response.status_code == 200:
                self._access_token = response.json().get("access_token")
                return self._access_token
        except Exception:
            pass
            
        return None

    def query(self, title: str, artist: str, mbid: Optional[str] = None) -> Dict[str, Any]:
        """
        Query Spotify for track details, popularity, cover art, and genres.
        """
        token = self._get_access_token()
        if not token:
            return {}

        headers = {"Authorization": f"Bearer {token}"}
        
        # 1. Search for the track
        # E.g. track:Hotel California artist:Eagles
        query_str = f"track:{title} artist:{artist}"
        params = {
            "q": query_str,
            "type": "track",
            "limit": 1
        }
        
        try:
            response = requests.get(self.search_url, headers=headers, params=params, timeout=10)
            if response.status_code != 200:
                return {"error": f"Spotify search API returned status code {response.status_code}"}
                
            data = response.json()
            tracks = data.get("tracks", {}).get("items", [])
            if not tracks:
                return {"error": "No track found on Spotify matching query."}
                
            track = tracks[0]
            result = self._parse_track(track)
            
            # 2. If track has an artist ID, look up artist details to get genres
            artist_id = track.get("artists", [{}])[0].get("id")
            if artist_id:
                artist_response = requests.get(f"{self.artist_url}/{artist_id}", headers=headers, timeout=10)
                if artist_response.status_code == 200:
                    artist_data = artist_response.json()
                    result.update(self._parse_artist(artist_data))
                    
            return result
            
        except requests.exceptions.RequestException as e:
            return {"error": f"HTTP request failed: {str(e)}"}
        except Exception as e:
            return {"error": f"An unexpected error occurred: {str(e)}"}

    def _parse_track(self, track: Dict[str, Any]) -> Dict[str, Any]:
        """
        Helper to parse Spotify track JSON.
        """
        album = track.get("album", {})
        images = album.get("images", [])
        cover_art = images[0].get("url", "") if images else ""
        
        return {
            "spotify_id": track.get("id", ""),
            "popularity": track.get("popularity", 0),
            "preview_url": track.get("preview_url", ""),
            "spotify_url": track.get("external_urls", {}).get("spotify", ""),
            "release_date_spotify": album.get("release_date", ""),
            "artwork": {
                "cover_art_spotify": cover_art
            }
        }

    def _parse_artist(self, artist_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Helper to parse Spotify artist JSON.
        """
        images = artist_data.get("images", [])
        artist_image = images[0].get("url", "") if images else ""
        
        return {
            "genres_spotify": artist_data.get("genres", []),
            "spotify_artist_image": artist_image
        }
