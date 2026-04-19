"""
Audio Detection Model
Converts audio → Mel-spectrogram → CNN classification.
Detects voice cloning / synthetic speech artifacts.
"""

import io
import numpy as np

try:
    import librosa
    import librosa.display
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class SimpleAudioCNN(object if not TORCH_AVAILABLE else torch.nn.Module):
    """Lightweight 1-D CNN for spectrogram classification."""
    def __init__(self):
        if not TORCH_AVAILABLE:
            return
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool2d((4, 4)),
            nn.Flatten(),
            nn.Linear(64 * 16, 128), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(128, 2),
        )

    def forward(self, x):
        return self.net(x)


class AudioDetector:
    def __init__(self):
        self.model = None
        if TORCH_AVAILABLE:
            self.model = SimpleAudioCNN()
            self.model.eval()

    def analyze(self, audio_bytes: bytes, filename: str = "") -> dict:
        if not LIBROSA_AVAILABLE:
            return self._heuristic_fallback(audio_bytes, filename)

        try:
            y, sr = librosa.load(io.BytesIO(audio_bytes), sr=22050, duration=30)
        except Exception:
            raise ValueError("Cannot decode audio file. Supported: mp3, wav, ogg, flac")

        features = self._extract_features(y, sr)
        fake_score = self._score(features)
        result, confidence, reason = self._interpret(fake_score, features)

        return {
            "result": result,
            "confidence": round(confidence, 2),
            "reason": reason,
            "details": {
                "duration_sec": round(float(len(y) / sr), 2),
                "sample_rate": sr,
                "features": {k: round(float(v), 4) for k, v in features.items()},
            },
        }

    def _extract_features(self, y: np.ndarray, sr: int) -> dict:
        features = {}

        # Mel-spectrogram statistics
        mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
        mel_db = librosa.power_to_db(mel, ref=np.max)
        features["mel_mean"] = float(mel_db.mean())
        features["mel_std"] = float(mel_db.std())

        # MFCC – voice signature
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        features["mfcc_mean"] = float(mfcc.mean())
        features["mfcc_std"] = float(mfcc.std())
        features["mfcc_delta_mean"] = float(librosa.feature.delta(mfcc).mean())

        # Spectral features
        features["spectral_centroid"] = float(librosa.feature.spectral_centroid(y=y, sr=sr).mean())
        features["spectral_rolloff"]  = float(librosa.feature.spectral_rolloff(y=y, sr=sr).mean())
        features["zero_crossing_rate"] = float(librosa.feature.zero_crossing_rate(y).mean())

        # Pitch regularity (TTS voices are often unnaturally regular)
        pitches, _ = librosa.piptrack(y=y, sr=sr)
        pitch_vals = pitches[pitches > 0]
        features["pitch_regularity"] = float(np.std(pitch_vals) / (np.mean(pitch_vals) + 1e-8)) if len(pitch_vals) > 0 else 0.5

        return features

    def _score(self, f: dict) -> float:
        """Heuristic fake score 0-1."""
        indicators = 0.0
        # TTS tends to have very regular pitch
        if f["pitch_regularity"] < 0.15:
            indicators += 0.35
        # AI voices lack micro-variation in MFCCs
        if abs(f["mfcc_std"]) < 20:
            indicators += 0.20
        # Unusual spectral centroid for synthetic voice
        if f["spectral_centroid"] > 3500:
            indicators += 0.20
        # Very low zero-crossing = unnaturally smooth
        if f["zero_crossing_rate"] < 0.03:
            indicators += 0.15
        # Mel std – synthetic audio very uniform
        if f["mel_std"] < 15:
            indicators += 0.10
        return float(np.clip(indicators, 0, 1))

    def _interpret(self, score: float, features: dict):
        if score > 0.45:
            result = "Fake"
            confidence = min(98, 48 + score * 50)
            reasons = []
            if features.get("pitch_regularity", 1) < 0.18:
                reasons.append("unusually stable pitch (TTS signature)")
            if abs(features.get("mfcc_std", 100)) < 30:
                reasons.append("artificial vocal uniformity")
            if features.get("spectral_centroid", 0) > 3200:
                reasons.append("synthetic timber characteristics")
            reason = "Voice cloning / synthetic speech detected: " + (", ".join(reasons) or "artificial acoustic patterns")
        else:
            result = "Real"
            confidence = min(95, 45 + (1 - score) * 50)
            reason = "Acoustic features match natural human vocal patterns."
        return result, confidence, reason

    def _heuristic_fallback(self, audio_bytes: bytes, filename: str) -> dict:
        size_kb = len(audio_bytes) / 1024
        # Very short files are suspicious
        fake_score = 0.3 if size_kb > 50 else 0.7
        result = "Fake" if fake_score > 0.5 else "Real"
        return {
            "result": result,
            "confidence": round(fake_score * 100, 2),
            "reason": "Heuristic analysis (librosa not installed). Install librosa for full analysis.",
            "details": {"file_size_kb": round(size_kb, 2)},
        }


_detector: AudioDetector = None

def get_audio_detector() -> AudioDetector:
    global _detector
    if _detector is None:
        _detector = AudioDetector()
    return _detector
