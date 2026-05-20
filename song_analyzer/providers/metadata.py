import requests
import urllib.parse
import time
from typing import Dict, Any, Optional
from .base import BaseProvider

class MetadataProvider(BaseProvider):
    """
    Provider that searches and retrieves track metadata from MusicBrainz.
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = "https://musicbrainz.org/ws/2/recording"
        # MusicBrainz requests require a meaningful User-Agent
        self.user_agent = self.config.get(
            "user_agent", 
            "SongAnalyzer/0.1.0 ( https://github.com/anthonytran/song-analyzer )"
        )

    def query(self, title: str, artist: str, mbid: Optional[str] = None) -> Dict[str, Any]:
        """
        Query MusicBrainz for track metadata.
        Queries by recording name and artist.
        """
        headers = {"User-Agent": self.user_agent, "Accept": "application/json"}
        
        # If we already have the MBID, we can query it directly
        if mbid:
            url = f"{self.base_url}/{mbid}?inc=releases+tags+artists&fmt=json"
            max_retries = 3
            retry_delay = 1.5
            for attempt in range(max_retries):
                try:
                    response = requests.get(url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        return self._parse_recording(data)
                    elif response.status_code in [429, 503]:
                        time.sleep(retry_delay * (attempt + 1))
                        continue
                except Exception:
                    time.sleep(retry_delay)
            # Fall back to search if direct query fails after retries

        # Build Lucene query for search
        # E.g. recording:"Hotel California" AND artist:"Eagles"
        escaped_title = title.replace('"', '\\"')
        escaped_artist = artist.replace('"', '\\"')
        query_str = f'recording:"{escaped_title}" AND artist:"{escaped_artist}"'
        
        params = {
            "query": query_str,
            "fmt": "json",
            "limit": 5
        }
        
        max_retries = 3
        retry_delay = 1.5
        for attempt in range(max_retries):
            try:
                response = requests.get(self.base_url, headers=headers, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    recordings = data.get("recordings", [])
                    if not recordings:
                        return {"error": "No tracks found on MusicBrainz matching query."}
                    
                    # Use the first match (highest score)
                    best_match = recordings[0]
                    return self._parse_recording(best_match)
                elif response.status_code in [429, 503]:
                    # Wait and retry (MusicBrainz rate-limiting)
                    time.sleep(retry_delay * (attempt + 1))
                    continue
                else:
                    return {"error": f"MusicBrainz API returned status code {response.status_code}"}
            except requests.exceptions.RequestException as e:
                if attempt == max_retries - 1:
                    return {"error": f"HTTP request failed: {str(e)}"}
                time.sleep(retry_delay)
            except Exception as e:
                return {"error": f"An unexpected error occurred: {str(e)}"}
        
        return {"error": "Failed to retrieve metadata from MusicBrainz after retries."}

    def _parse_recording(self, rec: Dict[str, Any]) -> Dict[str, Any]:
        """
        Helper to parse MusicBrainz recording JSON into a clean structure.
        """
        # Parse artist details
        artist_name = ""
        artist_mbid = ""
        artist_credits = rec.get("artist-credit", [])
        if artist_credits:
            artist_obj = artist_credits[0].get("artist", {})
            artist_name = artist_obj.get("name", "")
            artist_mbid = artist_obj.get("id", "")
        
        # Parse release (album) details
        album_name = ""
        release_date = ""
        releases = rec.get("releases", [])
        if releases:
            # Sort releases by date to get the earliest release (original album)
            # Some releases might not have a date
            dated_releases = [r for r in releases if r.get("date")]
            if dated_releases:
                # Sort alphabetically/numerically by date (YYYY-MM-DD or YYYY)
                dated_releases.sort(key=lambda r: r["date"])
                primary_release = dated_releases[0]
            else:
                primary_release = releases[0]
                
            album_name = primary_release.get("title", "")
            release_date = primary_release.get("date", "")
            
        # Parse tags (sorted by count descending, if count exists)
        tags = rec.get("tags", [])
        parsed_tags = []
        if tags:
            # Sort tags by count if available
            sorted_tags = sorted(tags, key=lambda t: t.get("count", 0), reverse=True)
            parsed_tags = [t.get("name", "") for t in sorted_tags if t.get("name")]
            
        return {
            "mbid": rec.get("id", ""),
            "title": rec.get("title", ""),
            "artist": artist_name,
            "artist_mbid": artist_mbid,
            "album": album_name,
            "release_date": release_date,
            "duration_ms": rec.get("length", 0),
            "tags": parsed_tags[:10]  # limit to top 10 tags
        }
