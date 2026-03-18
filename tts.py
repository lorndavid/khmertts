import io
import torch
import numpy as np
import struct
import wave
from transformers import VitsModel, AutoTokenizer
from config import MODEL_NAME
from voice_profiles import VOICE_PROFILES, DEFAULT_VOICE

# ── Load model once at startup ─────────────────────────────────────────────────
print("[TTS] 🔄 Loading Khmer TTS model...")
print("[TTS] First time takes 1-2 min to download. Cached after that.")

try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model     = VitsModel.from_pretrained(MODEL_NAME)
    model.eval()
    print("[TTS] ✅ Model loaded successfully!")
except Exception as e:
    print(f"[TTS] ❌ Failed to load model: {e}")
    raise


def _pitch_shift(waveform: np.ndarray, semitones: float) -> np.ndarray:
    if semitones == 0:
        return waveform
    speed        = 2 ** (semitones / 12.0)
    original_len = len(waveform)
    new_len      = int(original_len / speed)
    x_orig       = np.linspace(0, original_len - 1, original_len)
    x_new        = np.linspace(0, original_len - 1, new_len)
    resampled    = np.interp(x_new, x_orig, waveform)
    x_s          = np.linspace(0, new_len - 1, new_len)
    x_f          = np.linspace(0, new_len - 1, original_len)
    return np.interp(x_f, x_s, resampled).astype(np.float32)


def _to_ogg_opus(waveform_int16: np.ndarray, sample_rate: int) -> io.BytesIO:
    """
    Convert int16 waveform to OGG format using wave + raw bytes.
    Telegram reads this as a proper voice message with built-in waveform.
    """
    try:
        import subprocess, tempfile, os

        # Write WAV to temp file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_wav:
            wav_path = tmp_wav.name
            with wave.open(tmp_wav, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(waveform_int16.tobytes())

        ogg_path = wav_path.replace(".wav", ".ogg")

        # Try ffmpeg conversion
        result = subprocess.run([
            "ffmpeg", "-y",
            "-i", wav_path,
            "-c:a", "libopus",
            "-b:a", "64k",
            "-vbr", "on",
            ogg_path
        ], capture_output=True)

        if result.returncode == 0 and os.path.exists(ogg_path):
            with open(ogg_path, "rb") as f:
                ogg_bytes = f.read()
            os.unlink(wav_path)
            os.unlink(ogg_path)
            buf = io.BytesIO(ogg_bytes)
            buf.name = "voice.ogg"
            buf.seek(0)
            return buf

        os.unlink(wav_path)
        return None

    except Exception:
        return None


def _to_wav_buf(waveform_int16: np.ndarray, sample_rate: int) -> io.BytesIO:
    """Fallback: return WAV buffer."""
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(waveform_int16.tobytes())
    buf.seek(0)
    buf.name = "voice.wav"
    return buf


def generate_khmer_speech(text: str, voice: str = DEFAULT_VOICE) -> io.BytesIO | None:
    """
    Convert Khmer text to speech with selected voice profile.
    Returns OGG/WAV BytesIO ready for Telegram reply_voice().
    """
    try:
        profile = VOICE_PROFILES.get(voice, VOICE_PROFILES[DEFAULT_VOICE])
        print(f"[TTS] 🎙️ Voice: {profile['label']} | Text: {text[:50]}")

        # Add laugh prefix/suffix for funny voice
        final_text = text
        if "prefix" in profile:
            final_text = profile["prefix"] + text + profile.get("suffix", "")

        # Apply voice settings
        model.speaking_rate = profile["speaking_rate"]
        model.noise_scale   = profile["noise_scale"]

        # Tokenize + generate
        inputs = tokenizer(final_text, return_tensors="pt")
        with torch.no_grad():
            output = model(**inputs)

        waveform    = output.waveform[0].numpy()
        sample_rate = model.config.sampling_rate

        # Pitch shift
        pitch = profile.get("pitch_shift", 0)
        if pitch != 0:
            waveform = _pitch_shift(waveform, pitch)

        # Normalize
        max_val = np.max(np.abs(waveform))
        if max_val > 0:
            waveform = waveform / max_val

        # Convert to int16
        waveform_int16 = np.int16(waveform * 32767)

        # Try OGG first (best for Telegram voice waveform)
        buf = _to_ogg_opus(waveform_int16, sample_rate)

        # Fallback to WAV
        if buf is None:
            print("[TTS] ffmpeg not found — using WAV fallback")
            buf = _to_wav_buf(waveform_int16, sample_rate)

        print(f"[TTS] ✅ Done! Format: {buf.name} | Size: {buf.getbuffer().nbytes} bytes")
        return buf

    except Exception as e:
        print(f"[TTS] ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None