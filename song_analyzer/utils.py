from typing import Dict, List, Optional, Tuple

# Normalization mapping for musical notes (enharmonics)
NOTE_NORMALIZATION = {
    "C": "C", "C#": "C#", "DB": "C#",
    "D": "D", "D#": "D#", "EB": "D#",
    "E": "E", "F": "F", "F#": "F#", "GB": "F#",
    "G": "G", "G#": "G#", "AB": "G#",
    "A": "A", "A#": "A#", "BB": "A#",
    "B": "B"
}

# Major keys to Camelot codes
MAJOR_CAMELOT = {
    "C": "8B", "C#": "3B", "D": "10B", "D#": "5B",
    "E": "12B", "F": "7B", "F#": "2B", "G": "9B",
    "G#": "4B", "A": "11B", "A#": "6B", "B": "1B"
}

# Minor keys to Camelot codes
MINOR_CAMELOT = {
    "C": "5A", "C#": "12A", "D": "7A", "D#": "2A",
    "E": "9A", "F": "4A", "F#": "11A", "G": "6A",
    "G#": "1A", "A": "8A", "A#": "3A", "B": "10A"
}

# Inverse mappings to retrieve key/scale from Camelot code
CAMELOT_TO_KEY = {}
for note, code in MAJOR_CAMELOT.items():
    CAMELOT_TO_KEY[code] = (note, "major")
for note, code in MINOR_CAMELOT.items():
    CAMELOT_TO_KEY[code] = (note, "minor")


def parse_key_scale(key_str: Optional[str], scale_str: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses and normalizes a key string and scale string.
    Supports input formats like "C# minor", "Db", "A min", "F#", etc.
    """
    if not key_str:
        return None, None

    key_str = key_str.strip().upper()
    scale = (scale_str or "").strip().lower()

    # If scale isn't explicitly provided, try to extract it from the key_str
    if not scale:
        if "MINOR" in key_str or "MIN" in key_str or key_str.endswith("M"):
            scale = "minor"
            # Strip minor descriptors
            for suffix in ["MINOR", "MIN", "M"]:
                if key_str.endswith(suffix):
                    key_str = key_str[:-len(suffix)].strip()
                    break
        elif "MAJOR" in key_str or "MAJ" in key_str:
            scale = "major"
            # Strip major descriptors
            for suffix in ["MAJOR", "MAJ"]:
                if key_str.endswith(suffix):
                    key_str = key_str[:-len(suffix)].strip()
                    break
        else:
            # Default to major if unspecified
            scale = "major"

    # Remove any stray characters (e.g. "C#:" -> "C#")
    key_str = "".join([c for c in key_str if c.isalnum() or c in ["#", "♭", "B"]])
    
    # Normalize flats written as 'b' or '♭'
    if len(key_str) > 1 and key_str[1] in ["B", "♭"]:
        # If it is 'B', check if it's the letter B or flat. E.g. "BB" -> Bb, "B" -> B.
        # But if the string is just "B", it's not a flat.
        if key_str == "BB":
            key_str = "A#" # Bb
        elif key_str.endswith("B"):
            key_str = key_str[0] + "B"
            
    # Standardize flat symbol to 'B'
    key_str = key_str.replace("♭", "B")

    normalized_note = NOTE_NORMALIZATION.get(key_str)
    if not normalized_note:
        return None, None

    return normalized_note, scale


def to_camelot(key_str: Optional[str], scale_str: Optional[str] = None) -> Optional[str]:
    """
    Converts a musical key and scale to its Camelot Wheel code (e.g., '8A').
    """
    note, scale = parse_key_scale(key_str, scale_str)
    if not note or not scale:
        return None

    if scale == "minor":
        return MINOR_CAMELOT.get(note)
    else:
        return MAJOR_CAMELOT.get(note)


def get_compatible_transitions(camelot_code: str) -> Dict[str, List[str]]:
    """
    Calculates compatible Camelot Wheel transition codes for a given code.
    
    Compatible keys:
    - Same Key: Perfect mix.
    - Relative Key: Swap letter A <-> B (mood shift).
    - Adjacent Keys: +/- 1 on the wheel (same letter).
    - Energy Boost: +2 on the wheel (same letter). Shifting up 2 semitones.
    """
    if not camelot_code or len(camelot_code) < 2:
        return {}

    # Parse code (e.g., '10A' -> number=10, letter='A')
    try:
        number = int(camelot_code[:-1])
        letter = camelot_code[-1].upper()
    except ValueError:
        return {}

    if letter not in ["A", "B"] or not (1 <= number <= 12):
        return {}

    # Calculate adjacent numbers (12 wraps to 1, 1 wraps to 12)
    prev_num = 12 if number == 1 else number - 1
    next_num = 1 if number == 12 else number + 1
    
    # Calculate energy boost (+2 numbers)
    boost_num = number + 2
    if boost_num > 12:
        boost_num -= 12

    other_letter = "B" if letter == "A" else "A"

    return {
        "same_key": [f"{number}{letter}"],
        "relative_key": [f"{number}{other_letter}"],
        "adjacent_keys": [f"{prev_num}{letter}", f"{next_num}{letter}"],
        "energy_boost": [f"{boost_num}{letter}"]
    }
