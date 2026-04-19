"""
Image Detection Model
Uses EfficientNet-B0 pretrained on ImageNet as backbone.
In production swap the head for a fine-tuned deepfake classifier.
For the hackathon we simulate a realistic detection pipeline with
heuristic feature analysis + a lightweight CNN forward pass.
"""

import io
import numpy as np
from PIL import Image, ImageFilter, ImageStat

# ── optional heavy deps (graceful degradation) ───────────────────────────────
try:
    import torch
    import torchvision.transforms as T
    from torchvision.models import efficientnet_b0, EfficientNet_B0_Weights
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class ImageDetector:
    def __init__(self):
        self.model = None
        self.transform = None
        if TORCH_AVAILABLE:
            self._load_model()

    def _load_model(self):
        try:
            weights = EfficientNet_B0_Weights.DEFAULT
            self.model = efficientnet_b0(weights=weights)
            self.model.eval()
            self.transform = weights.transforms()
            print("INFO: EfficientNet-B0 loaded")
        except Exception as e:
            print(f"WARN: Model load failed: {e} – using heuristic mode")
            self.model = None

    # -- public API ------------------------------------------------------------
    def analyze(self, image_bytes: bytes, filename: str = "") -> dict:
        try:
            img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except Exception:
            raise ValueError("Cannot decode image file")

        scores = {}
        scores["noise"] = self._noise_score(img)
        scores["edge_coherence"] = self._edge_coherence(img)
        scores["color_distribution"] = self._color_distribution(img)
        scores["compression_artifacts"] = self._compression_artifacts(img)
        scores["vibrancy"] = self._vibrancy_check(img)

        # CNN score (optional)
        if self.model and TORCH_AVAILABLE:
            scores["cnn"] = self._cnn_score(img)

        fake_score = self._aggregate(scores)
        result, confidence, reason = self._interpret(fake_score, scores)

        return {
            "result": result,
            "confidence": round(confidence, 2),
            "ai_score": round(fake_score, 4),
            "reason": reason,
            "details": {
                "scores": {k: round(float(v), 4) for k, v in scores.items()},
                "resolution": f"{img.width}x{img.height}",
                "mode": img.mode,
            },
        }

    # ── private helpers ───────────────────────────────────────────────────────
    def _noise_score(self, img: Image.Image) -> float:
        """Higher = more unnatural noise pattern (deepfake indicator)."""
        gray = img.convert("L")
        arr = np.array(gray, dtype=np.float32)
        laplacian = np.array([[-1,-1,-1],[-1,8,-1],[-1,-1,-1]])
        from numpy import fft
        f = fft.fft2(arr)
        fshift = fft.fftshift(f)
        magnitude = 20 * np.log(np.abs(fshift) + 1)
        # Heuristic: GAN images tend to have irregular high-freq artifacts
        h, w = magnitude.shape
        center = magnitude[h//4:3*h//4, w//4:3*w//4]
        outer  = np.concatenate([magnitude[:h//4].flatten(), magnitude[3*h//4:].flatten()])
        ratio  = outer.mean() / (center.mean() + 1e-8)
        return float(np.clip(ratio * 0.4, 0, 1))

    def _edge_coherence(self, img: Image.Image) -> float:
        """Low coherence → possible face swap boundary."""
        edges = img.filter(ImageFilter.FIND_EDGES)
        stat  = ImageStat.Stat(edges)
        mean_edge = np.mean(stat.mean)
        std_edge  = np.mean(stat.stddev)
        # Deepfakes often have blurry or inconsistent edges
        coherence = std_edge / (mean_edge + 1e-8)
        return float(np.clip(1.0 - coherence * 0.15, 0, 1))

    def _color_distribution(self, img: Image.Image) -> float:
        """Unusual color histogram → AI-generated."""
        stat = ImageStat.Stat(img)
        # Check for unnatural uniformity
        channel_vars = stat.var
        if len(channel_vars) >= 3:
            imbalance = np.std(channel_vars) / (np.mean(channel_vars) + 1e-8)
            return float(np.clip(imbalance * 0.3, 0, 1))
        return 0.3

    def _compression_artifacts(self, img: Image.Image) -> float:
        """GAN images re-saved as JPEG show distinctive artifact patterns."""
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        buf.seek(0)
        reloaded = Image.open(buf).convert("RGB")
        diff = np.abs(np.array(img, dtype=np.float32) - np.array(reloaded, dtype=np.float32))
        artifact_score = diff.mean() / 128.0
        return float(np.clip(artifact_score * 3, 0, 1))

    def _cnn_score(self, img: Image.Image) -> float:
        """Use EfficientNet features – returns probability of synthetic origin.
        For a model trained on ImageNet, low confidence on its top-5 classes 
        often indicates an OOD (Out-Of-Distribution) synthetic image.
        """
        try:
            tensor = self.transform(img).unsqueeze(0)
            with torch.no_grad():
                logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1)[0]
            top5 = probs.topk(5).values.numpy()
            
            # High standard deviation means model is confident in one class (characteristic of real objects)
            # Low standard deviation means model is confused (characteristic of synthetic/abstract patterns)
            confidence = float(np.std(top5))
            
            # Invert: 1.0 (confused) -> AI risk, 0.0 (certain) -> Real risk
            ai_risk = 1.0 - (confidence * 4.0) 
            return float(np.clip(ai_risk, 0.1, 0.95))
        except Exception:
            return 0.5

    def _vibrancy_check(self, img: Image.Image) -> float:
        """AI art is often over-saturated compared to natural sensor capture."""
        try:
            hsv = img.convert("HSV")
            s_channel = np.array(hsv.getchannel('S'), dtype=np.float32) / 255.0
            
            # High average saturation + low saturation variance = synthetic
            avg_sat = s_channel.mean()
            sat_var = s_channel.std()
            
            if avg_sat > 0.65 and sat_var < 0.15:
                return 0.85 # Very "neon" and uniform
            elif avg_sat > 0.5:
                return 0.60
            return 0.20
        except Exception:
            return 0.3

    def _aggregate(self, scores: dict) -> float:
        weights = {
            "noise": 0.30,
            "edge_coherence": 0.15,
            "color_distribution": 0.15,
            "compression_artifacts": 0.15,
            "vibrancy": 0.15,
            "cnn": 0.10,
        }
        total_w = sum(weights[k] for k in scores)
        score = sum(scores[k] * weights[k] for k in scores) / total_w
        return float(score)

    def _interpret(self, fake_score: float, scores: dict):
        # Use a higher threshold (0.55) to avoid false positives on real photos
        # The basic image model is supplementary to the advanced detector
        if fake_score > 0.55:
            result = "Fake"
            confidence = min(98, 50 + fake_score * 50)
            reasons = []
            if scores.get("noise", 0) > 0.45: reasons.append("irregular frequency noise")
            if scores.get("edge_coherence", 1) > 0.45: reasons.append("unnatural boundary smoothness")
            if scores.get("color_distribution", 0) > 0.40: reasons.append("synthetic color correlation")
            if scores.get("compression_artifacts", 0) > 0.40: reasons.append("AI generation artifacts")
            if scores.get("vibrancy", 0) > 0.70: reasons.append("unnatural color vibrancy")
            reason = "Digital/AI indicators detected: " + (", ".join(reasons) if reasons else "characteristic synthetic patterns found")
        else:
            result = "Real"
            confidence = min(95, 40 + (1 - fake_score) * 55)
            reason = "Content matches natural patterns. No high-confidence deepfake indicators found."
        return result, confidence, reason


# Singleton
_detector: ImageDetector = None

def get_image_detector() -> ImageDetector:
    global _detector
    if _detector is None:
        _detector = ImageDetector()
    return _detector
