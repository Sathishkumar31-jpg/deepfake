"""
Video Detection Model
Extracts frames using OpenCV, runs ImageDetector on each frame,
then aggregates predictions temporally.
"""

import io
import os
import tempfile
import numpy as np

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

from models.image_model import get_image_detector


class VideoDetector:
    def __init__(self, max_frames: int = 20):
        self.max_frames = max_frames
        self.img_detector = get_image_detector()

    def analyze(self, video_bytes: bytes, filename: str = "") -> dict:
        if not CV2_AVAILABLE:
            raise RuntimeError("opencv-python-headless is not installed. Run: pip install opencv-python-headless")

        # Write to temp file (OpenCV needs a path)
        suffix = os.path.splitext(filename)[-1] or ".mp4"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(video_bytes)
            tmp_path = tmp.name

        try:
            return self._process_video(tmp_path, filename)
        finally:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass

    def _process_video(self, path: str, filename: str) -> dict:
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            raise ValueError("Cannot open video file. Check format (mp4, avi, mov, webm).")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        duration = total_frames / fps

        # Sample evenly spaced frames
        frame_indices = np.linspace(0, max(total_frames - 1, 1), self.max_frames, dtype=int)
        frame_results = []

        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
            ret, frame = cap.read()
            if not ret:
                continue
            # Convert BGR → RGB → JPEG bytes
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            from PIL import Image
            img_pil = Image.fromarray(rgb)
            buf = io.BytesIO()
            img_pil.save(buf, format="JPEG", quality=85)
            frame_bytes = buf.getvalue()

            try:
                result = self.img_detector.analyze(frame_bytes, f"frame_{idx}.jpg")
                frame_results.append(result)
            except Exception:
                continue

        cap.release()

        if not frame_results:
            raise ValueError("No frames could be extracted from the video.")

        return self._aggregate(frame_results, duration, fps, total_frames)

    def _aggregate(self, results: list, duration: float, fps: float, total_frames: int) -> dict:
        confidences = [r["confidence"] for r in results]
        fake_scores  = [r["confidence"] / 100.0 if r["result"] == "Fake" else 1 - r["confidence"] / 100.0 for r in results]

        fake_ratio = sum(1 for r in results if r["result"] == "Fake") / len(results)
        avg_confidence = float(np.mean(confidences))
        temporal_consistency = 1 - float(np.std(fake_scores))  # 1 = fully consistent

        if fake_ratio > 0.3:
            result = "Fake"
            confidence = min(98, avg_confidence * (0.6 + fake_ratio))
            reasons = [f"{fake_ratio*100:.0f}% of sampled frames flagged as suspicious"]
            if temporal_consistency < 0.7:
                reasons.append("unclear temporal transitions between frames")
            reason = "Video deepfake indicators: " + ", ".join(reasons)
        else:
            result = "Real"
            # More balanced confidence
            confidence = min(95, avg_confidence * (1 - fake_ratio * 0.7))
            reason = f"Most frames ({100-fake_ratio*100:.0f}%) appear authentic. No major deepfake patterns found."

        return {
            "result": result,
            "confidence": round(confidence, 2),
            "reason": reason,
            "details": {
                "frames_analyzed": len(results),
                "total_frames": total_frames,
                "duration_sec": round(duration, 2),
                "fps": round(fps, 2),
                "fake_frame_ratio": round(fake_ratio, 4),
                "temporal_consistency": round(temporal_consistency, 4),
                "per_frame_summary": [
                    {"frame": i, "result": r["result"], "confidence": r["confidence"]}
                    for i, r in enumerate(results)
                ],
            },
        }


_detector: VideoDetector = None

def get_video_detector() -> VideoDetector:
    global _detector
    if _detector is None:
        _detector = VideoDetector()
    return _detector
