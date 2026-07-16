"""Audio file utilities."""
from __future__ import annotations

import io
import mimetypes

def get_audio_mime_type(filename: str) -> str:
    mime_type, _ = mimetypes.guess_type(filename)
    if mime_type and mime_type.startswith("audio/"):
        return mime_type
    
    # Fallback checks
    ext = filename.lower().split(".")[-1]
    ext_map = {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "ogg": "audio/ogg",
        "webm": "audio/webm",
    }
    return ext_map.get(ext, "application/octet-stream")

def get_audio_extension(mime_type: str) -> str:
    ext_map = {
        "audio/wav": "wav",
        "audio/x-wav": "wav",
        "audio/mpeg": "mp3",
        "audio/ogg": "ogg",
        "audio/webm": "webm",
    }
    return ext_map.get(mime_type.lower(), "bin")
