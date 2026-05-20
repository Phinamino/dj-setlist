import sys
import os

# Add package to system path for running scratch script directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from song_analyzer.utils import to_camelot, get_compatible_transitions
from song_analyzer import SongAnalyzerManager

def test_camelot_mapping():
    print("Testing Camelot Wheel mappings...")
    # Test major keys
    assert to_camelot("C", "major") == "8B", f"Expected C Major to be 8B, got {to_camelot('C', 'major')}"
    assert to_camelot("C major") == "8B"
    assert to_camelot("C# major") == "3B"
    assert to_camelot("Db", "major") == "3B"
    assert to_camelot("A", "major") == "11B"
    
    # Test minor keys
    assert to_camelot("A", "minor") == "8A", f"Expected A Minor to be 8A, got {to_camelot('A', 'minor')}"
    assert to_camelot("A minor") == "8A"
    assert to_camelot("Amin") == "8A"
    assert to_camelot("B minor") == "10A"
    assert to_camelot("F#", "minor") == "11A"
    
    print("✅ Camelot mappings test passed.")

def test_camelot_transitions():
    print("Testing Camelot Wheel transitions...")
    t = get_compatible_transitions("8A")  # A minor
    assert "8A" in t["same_key"]
    assert "8B" in t["relative_key"]
    assert "7A" in t["adjacent_keys"]
    assert "9A" in t["adjacent_keys"]
    assert "10A" in t["energy_boost"]
    print("✅ Camelot transitions test passed.")

def test_live_search():
    print("\nTesting Live Search & Analysis (Eagles - Hotel California)...")
    manager = SongAnalyzerManager()
    res = manager.analyze("Hotel California", "Eagles")
    
    # Check fields are populated
    assert res.get("title") == "Hotel California", f"Expected Hotel California, got {res.get('title')}"
    assert "Eagles" in res.get("artist"), f"Expected artist to contain Eagles, got {res.get('artist')}"
    assert res.get("mbid") is not None, "MusicBrainz ID (MBID) should be resolved"
    
    print("MusicBrainz ID resolved:", res.get("mbid"))
    print("Album:", res.get("album"))
    print("Release Date:", res.get("release_date"))
    print("BPM:", res.get("bpm"))
    print("Key:", res.get("key"), res.get("scale"))
    print("Camelot Code:", res.get("camelot"))
    print("Compatible transitions:", res.get("transitions"))
    
    # Check if AcousticBrainz returned low/high-level fields
    if "AcousticBrainz" in res.get("sources_queried", []):
        print("AcousticBrainz mood profile found!")
        print("Danceability:", res.get("danceability"))
        print("Moods:", res.get("moods"))
    else:
        print("⚠️ Warning: AcousticBrainz data could not be verified (possibly timed out or not found)")
        
    # Check Biography Details
    if "TheAudioDB" in res.get("sources_queried", []):
        print("TheAudioDB details found!")
        bio = res.get("artist_details", {}).get("bio", "")
        print("Bio Excerpt:", bio[:100] + "...")
        print("Country:", res.get("artist_details", {}).get("country"))
    else:
        print("⚠️ Warning: TheAudioDB details could not be verified")

    print("✅ Live search test completed successfully.")

if __name__ == "__main__":
    print("=== STARTING SONG ANALYZER VERIFICATION TESTS ===")
    test_camelot_mapping()
    test_camelot_transitions()
    try:
        test_live_search()
        print("\n🎉 ALL TESTS PASSED SUCCESSFULLY!")
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
        sys.exit(1)
