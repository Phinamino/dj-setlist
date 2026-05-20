import requests
import urllib.parse
from typing import Dict, Any, Optional
from .base import BaseProvider

class TempoProvider(BaseProvider):
    """
    Provider that fetches tempo (BPM) and musical key from the GetSongBPM API.
    Under the hood, queries https://api.getsong.co/
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.api_key = config.get("getsongbpm_api_key", "")
        self.base_url = "https://api.getsong.co/search/"
        super().__init__(config)

    def is_configured(self) -> bool:
        # Requires an API key to be set
        return bool(self.api_key)

    def query(self, title: str, artist: str, mbid: Optional[str] = None) -> Dict[str, Any]:
        """
        Query GetSongBPM for key, BPM, and camelot code.
        """
        if not self.enabled:
            return {}

        # Lookup format: song:Title artist:Artist
        lookup_str = f"song:{title} artist:{artist}"
        
        params = {
            "api_key": self.api_key,
            "type": "both",
            "lookup": lookup_str
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            if response.status_code != 200:
                return {"error": f"GetSongBPM API returned status code {response.status_code}"}
                
            data = response.json()
            # If data is returned, it is typically a list of matching songs
            if not isinstance(data, list) or len(data) == 0:
                # GetSongBPM sometimes returns a dictionary with error or empty list
                if isinstance(data, dict):
                    error_msg = data.get("error", "No track found")
                    return {"error": f"GetSongBPM: {error_msg}"}
                return {"error": "No track found on GetSongBPM matching query."}
                
            best_match = data[0]
            return self._parse_match(best_match)
            
        except requests.exceptions.RequestException as e:
            return {"error": f"HTTP request failed: {str(e)}"}
        except Exception as e:
            return {"error": f"An unexpected error occurred: {str(e)}"}

    def _parse_match(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Helper to parse GetSongBPM song item into a clean structure.
        """
        parsed = {}
        
        # Extract tempo
        tempo = item.get("tempo")
        if tempo:
            try:
                parsed["bpm"] = float(tempo)
            except ValueError:
                pass
                
        # Extract key and open key/camelot
        key = item.get("key")
        if key:
            parsed["key_raw"] = key
            # GetSongBPM keys are formatted like "C Major", "A Minor"
            parts = key.split()
            if len(parts) >= 2:
                parsed["key"] = parts[0]
                parsed["scale"] = parts[1].lower()
                
        # Extract key camelot
        key_camelot = item.get("key_camelot") or item.get("open_key")
        if key_camelot:
            parsed["key_camelot_getsongbpm"] = key_camelot
            
        return parsed
