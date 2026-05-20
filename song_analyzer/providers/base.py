from typing import Dict, Any, Optional

class BaseProvider:
    """
    Base class for song analyzer providers.
    """
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the provider with configuration.
        """
        self.config = config
        self.enabled = self.is_configured()

    def is_configured(self) -> bool:
        """
        Checks if the provider is properly configured (e.g., API keys are present).
        """
        return True

    def query(self, title: str, artist: str, mbid: Optional[str] = None) -> Dict[str, Any]:
        """
        Query this provider for song details and analysis.
        
        Args:
            title: The title of the song.
            artist: The artist of the song.
            mbid: Optional MusicBrainz ID, if already resolved.
            
        Returns:
            A dictionary containing the parsed data from this provider.
        """
        raise NotImplementedError("Subclasses must implement the query method")
