import sys
import os
import json

# Add package to system path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from song_analyzer import SongAnalyzerManager

manager = SongAnalyzerManager()
print("Running analyze('Hotel California', 'Eagles')...")
res = manager.analyze("Hotel California", "Eagles")
print("\nConsolidated response:")
print(json.dumps(res, indent=2))
