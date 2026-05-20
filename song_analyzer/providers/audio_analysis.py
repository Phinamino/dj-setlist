import requests
from typing import Dict, Any, Optional
from .base import BaseProvider

class AudioAnalysisProvider(BaseProvider):
    """
    Provider that fetches low-level (key, BPM) and high-level (mood, danceability) 
    audio descriptors from AcousticBrainz using a MusicBrainz Recording ID (MBID).
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = "https://acousticbrainz.org"

    def query(self, title: str, artist: str, mbid: Optional[str] = None) -> Dict[str, Any]:
        """
        Query AcousticBrainz for audio analysis.
        This provider REQUIRES a MusicBrainz ID (MBID).
        """
        if not mbid:
            return {"error": "AcousticBrainz requires a MusicBrainz ID (MBID) to query."}

        result = {}
        
        # 1. Fetch Low-level Data (BPM, Key, Scale)
        low_level_url = f"{self.base_url}/{mbid}/low-level"
        try:
            response = requests.get(low_level_url, timeout=10)
            if response.status_code == 200:
                low_level_data = response.json()
                result.update(self._parse_low_level(low_level_data))
            elif response.status_code == 404:
                result["low_level_status"] = "No low-level analysis found in AcousticBrainz."
            else:
                result["low_level_status"] = f"AcousticBrainz returned status code {response.status_code}."
        except Exception as e:
            result["low_level_status"] = f"Failed to fetch low-level analysis: {str(e)}"

        # 2. Fetch High-level Data (Moods, Danceability)
        high_level_url = f"{self.base_url}/{mbid}/high-level"
        try:
            response = requests.get(high_level_url, timeout=10)
            if response.status_code == 200:
                high_level_data = response.json()
                result.update(self._parse_high_level(high_level_data))
            elif response.status_code == 404:
                result["high_level_status"] = "No high-level analysis found in AcousticBrainz."
            else:
                result["high_level_status"] = f"AcousticBrainz returned status code {response.status_code}."
        except Exception as e:
            result["high_level_status"] = f"Failed to fetch high-level analysis: {str(e)}"

        return result

    def _parse_low_level(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses low-level data for rhythm (BPM) and tonal (key, scale) characteristics.
        """
        parsed = {}
        
        # Extract rhythm (BPM)
        rhythm = data.get("rhythm", {})
        if "bpm" in rhythm:
            parsed["bpm"] = rhythm["bpm"]
        
        # Extract tonal (key, scale, strength)
        tonal = data.get("tonal", {})
        if tonal:
            parsed["key"] = tonal.get("key_key")
            parsed["scale"] = tonal.get("key_scale")
            parsed["key_confidence"] = tonal.get("key_strength")
            
        return parsed

    def _parse_high_level(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses high-level data for moods and danceability classification.
        """
        parsed = {}
        high_level = data.get("highlevel", {})
        if not high_level:
            return parsed
            
        # Parse danceability
        danceability = high_level.get("danceability", {})
        if danceability:
            danceable_prob = danceability.get("all", {}).get("danceable", 0.0)
            parsed["danceability"] = danceable_prob

        # Parse moods
        moods = {}
        for mood_key in ["mood_acoustic", "mood_aggressive", "mood_electronic", 
                         "mood_happy", "mood_party", "mood_relaxed", "mood_sad"]:
            mood_data = high_level.get(mood_key, {})
            if mood_data:
                # E.g., for mood_happy, we want to extract value for key 'happy'
                mood_name = mood_key.replace("mood_", "")
                prob = mood_data.get("all", {}).get(mood_name, 0.0)
                moods[mood_name] = prob
                
        if moods:
            parsed["moods"] = moods
            
        return parsed
