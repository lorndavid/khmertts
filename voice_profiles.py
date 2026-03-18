# ── Voice Profiles ────────────────────────────────────────────────────────────
# Each profile uses numpy pitch-shifting + model speaking_rate to simulate
# different voice types: man, woman, boy, girl, funny laugh.
#
# Parameters:
#   speaking_rate  → speed of speech (default=1.0, lower=slower, higher=faster)
#   noise_scale    → randomness/expressiveness (default=0.667)
#   pitch_shift    → semitones to shift pitch AFTER generation
#                    positive = higher pitch, negative = lower pitch

VOICE_PROFILES = {
    "man": {
        "label":        "👨 បុរស / Man",
        "speaking_rate": 0.9,
        "noise_scale":   0.5,
        "pitch_shift":  -4,        # Deeper voice
        "description":  "ជ្រៅ និងយឺត / Deep & slow",
    },
    "woman": {
        "label":        "👩 នារី / Woman",
        "speaking_rate": 1.0,
        "noise_scale":   0.6,
        "pitch_shift":   2,        # Slightly higher
        "description":  "ស្រាល និងធម្មតា / Soft & natural",
    },
    "boy": {
        "label":        "👦 កុមារប្រុស / Boy",
        "speaking_rate": 1.15,
        "noise_scale":   0.7,
        "pitch_shift":   5,        # Higher pitch, faster
        "description":  "លឿន និងខ្ពស់ / Fast & high",
    },
    "girl": {
        "label":        "👧 កុមារស្រី / Girl",
        "speaking_rate": 1.2,
        "noise_scale":   0.8,
        "pitch_shift":   8,        # Highest pitch
        "description":  "ស្រែក និងរីករាយ / Bright & cheerful",
    },
    "laugh": {
        "label":        "😂 សំណើច / Funny Laugh",
        "speaking_rate": 1.4,
        "noise_scale":   0.9,
        "pitch_shift":   6,        # Fast + high = funny
        "description":  "ហាហា! សំណើចខ្លាំង / HAHAHA! Super funny",
        "prefix":        "ហាហាហា! ",   # Add laugh prefix to text
        "suffix":        " ហាហាហា!",   # Add laugh suffix to text
    },
}

# Default voice if user hasn't selected one
DEFAULT_VOICE = "woman"

# Voice selection keyboard layout (for Telegram inline keyboard)
VOICE_KEYBOARD = [
    ("👨 Man",   "voice_man"),
    ("👩 Woman", "voice_woman"),
    ("👦 Boy",   "voice_boy"),
    ("👧 Girl",  "voice_girl"),
    ("😂 Funny", "voice_laugh"),
]