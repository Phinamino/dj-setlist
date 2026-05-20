# Providers package initialization
from .base import BaseProvider
from .metadata import MetadataProvider
from .audio_analysis import AudioAnalysisProvider
from .biography import BiographyProvider
from .tempo import TempoProvider
from .extended_metadata import ExtendedMetadataProvider

__all__ = [
    "BaseProvider",
    "MetadataProvider",
    "AudioAnalysisProvider",
    "BiographyProvider",
    "TempoProvider",
    "ExtendedMetadataProvider",
]
