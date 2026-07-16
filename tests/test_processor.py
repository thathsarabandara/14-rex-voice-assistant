import numpy as np
from app.audio.processor import AudioProcessor

def test_audio_normalization_empty():
    processor = AudioProcessor()
    res = processor.validate(b"")
    assert not res.valid
    assert res.reason == "Empty audio bytes"

def test_audio_normalization_stub():
    # In a real test, we would load a tiny fixture wav file.
    pass
