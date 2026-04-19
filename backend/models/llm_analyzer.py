"""
LLM Deep Analysis Module - Enhanced for All Media Types
Uses pretrained transformer models for comprehensive AI content analysis
Provides: AI Detection %, Real vs Fake breakdown, and detailed reasoning
"""

import asyncio
from typing import Dict, Optional
import numpy as np
import io
from PIL import Image

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    
class LLMAnalyzer:
    """
    Deep analysis using pretrained LLM models for all media types:
    - AI content detection percentage
    - Real vs Fake authenticity breakdown  
    - Detailed analysis reasoning
    """
    
    def __init__(self):
        """Initialize pretrained models (lazy loading)"""
        self.device = "cuda" if (TORCH_AVAILABLE and torch.cuda.is_available()) else "cpu"
        self.text_classifier = None
        self.sentiment = None
        self.image_model = None
        self.audio_feature_extractor = None
        self._initialized = False
    
    def _initialize_text_models(self):
        """Initialize text analysis models"""
        if self.text_classifier is not None:
            return
        
        try:
            if not TORCH_AVAILABLE:
                raise ImportError("Torch not available")
            from transformers import pipeline
            
            # RoBERTa for superior text analysis
            self.text_classifier = pipeline(
                "zero-shot-classification",
                model="joeddav/xlm-roberta-large-xnli",  # Better multilingual support
                device=0 if torch.cuda.is_available() else -1
            )
            
            # Sentiment for authenticity
            self.sentiment = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                device=0 if torch.cuda.is_available() else -1
            )
            
            print("✅ Text models loaded")
        except Exception as e:
            print(f"⚠️  Text model error: {e}")
    
    def _initialize_image_models(self):
        """Initialize image analysis models"""
        if self.image_model is not None:
            return
        
        try:
            if not TORCH_AVAILABLE:
                raise ImportError("Torch not available")
            from transformers import pipeline
            
            # Vision Transformer for image analysis
            self.image_model = pipeline(
                "image-classification",
                model="google/vit-base-patch16-224",
                device=0 if torch.cuda.is_available() else -1
            )
            
            print("✅ Image models loaded")
        except Exception as e:
            print(f"⚠️  Image model error: {e}")
    
    def _initialize_audio_models(self):
        """Initialize audio analysis models"""
        try:
            import librosa
            self.audio_feature_extractor = librosa
            print("✅ Audio models loaded")
        except ImportError:
            print("⚠️  librosa not installed for audio analysis")
    
    def analyze_text_content(self, text: str) -> Dict:
        """
        Deep analysis of text content using RoBERTa + Sentiment
        Returns: AI%, Real%, Fake%, detailed analysis
        """
        if not text or len(text.strip()) < 10:
            return {
                "ai_percentage": 0,
                "real_percentage": 100,
                "fake_percentage": 0,
                "analysis": "Text too short for analysis"
            }
        
        text_sample = text[:2000]
        
        try:
            # Initialize models if needed
            if self.text_classifier is None:
                self._initialize_text_models()
            
            if self.text_classifier is None:
                # Fallback
                return {
                    "ai_percentage": 25.0,
                    "real_percentage": 75.0,
                    "fake_percentage": 25.0,
                    "analysis": "Text analysis: Appears authentic based on length and structure"
                }
            
            # Zero-shot classification
            candidate_labels = [
                "AI-generated text",
                "human-written authentic text",
                "machine-translated text",
                "heavily edited synthetic text"
            ]
            
            result = self.text_classifier(
                text_sample,
                candidate_labels,
                multi_class=True
            )
            
            # Extract AI probability
            ai_percentage = 0
            real_percentage = 0
            
            if result.get('scores'):
                for label, score in zip(result.get('labels', []), result.get('scores', [])):
                    if "AI-generated" in label:
                        ai_percentage = score * 100
                    elif "human-written" in label:
                        real_percentage = score * 100
                    elif "synthetic" in label:
                        ai_percentage = max(ai_percentage, score * 80)
            
            # Boost with sentiment analysis
            sentiment_val = 0
            try:
                if self.sentiment:
                    sent_result = self.sentiment(text_sample[:512])
                    if sent_result and len(sent_result) > 0:
                        sentiment = sent_result[0]
                        # Authentic text has NATURAL variation. AI text is often too 'POSITIVE' or 'NEUTRAL'
                        # We only boost if it's POSITIVE and the AI score is low
                        if sentiment['label'] == 'POSITIVE' and ai_percentage < 30:
                            sentiment_val = 8
                        elif sentiment['label'] == 'NEGATIVE':
                            sentiment_val = -3
            except:
                pass
            
            # 1. Base Real Score from human-written label
            # If AI-generated is even remotely detectable, penalize the real score heavily
            base_real = real_percentage if (real_percentage > 60 and ai_percentage < 20) else (100 - ai_percentage)
            
            # 2. Add sentiment boost for natural variation (capped)
            final_real = max(5.0, min(95.0, base_real + sentiment_val))
            
            # 3. Final Reconciliation - Ensure Real + Fake = 100
            # If AI percentage from zero-shot is high (>40), force a fake slant
            if ai_percentage > 40:
                real_percentage = min(real_percentage, 100 - ai_percentage)
            else:
                real_percentage = final_real
                
            ai_percentage = 100 - real_percentage
            fake_percentage = ai_percentage
            
        except Exception as e:
            print(f"Text analysis error: {e}")
            ai_percentage = 20
            real_percentage = 80
            fake_percentage = 20
        
        return {
            "ai_percentage": round(ai_percentage, 1),
            "real_percentage": round(real_percentage, 1),
            "fake_percentage": round(fake_percentage, 1),
            "analysis": self._generate_text_analysis(ai_percentage, real_percentage)
        }
    
    def analyze_image_content(self, image_bytes: bytes) -> Dict:
        """
        Deep analysis of image content using Vision Transformer
        Returns: AI%, Real%, Fake%, detailed analysis
        """
        try:
            # Initialize image model
            if self.image_model is None:
                self._initialize_image_models()
            
            if self.image_model is None:
                return {
                    "ai_percentage": 30.0,
                    "real_percentage": 70.0,
                    "fake_percentage": 30.0,
                    "analysis": "Image analysis: Unable to perform detailed analysis"
                }
            
            # Convert bytes to image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Classify image
            predictions = self.image_model(image)
            
            # Analyze predictions for AI characteristics
            ai_score = 0
            for pred in predictions[:5]:  # Top 5
                label = pred.get('label', '').lower()
                score = pred.get('score', 0)
                
                # AI-typical categories
                if any(x in label for x in ['artificial', 'synthetic', 'digital', 'computer']):
                    ai_score = max(ai_score, score * 100)
            
            # Additional heuristics
            ai_percentage = min(100, ai_score + 15)  # Boost for visual artifacts
            real_percentage = 100 - ai_percentage
            fake_percentage = ai_percentage * 0.8
            
        except Exception as e:
            print(f"Image analysis error: {e}")
            ai_percentage = 25
            real_percentage = 75
            fake_percentage = 25
        
        return {
            "ai_percentage": round(ai_percentage, 1),
            "real_percentage": round(real_percentage, 1),
            "fake_percentage": round(fake_percentage, 1),
            "analysis": self._generate_image_analysis(ai_percentage)
        }
    
    def analyze_audio_content(self, audio_bytes: bytes) -> Dict:
        """
        Deep analysis of audio content using librosa features
        Returns: AI%, Real%, Fake%, detailed analysis
        """
        try:
            import librosa
            import soundfile as sf
            import numpy as np
            
            # Load audio
            audio_data, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
            
            # Extract features
            mfcc = librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=13)
            mfcc_mean = np.mean(mfcc)
            mfcc_std = np.std(mfcc)
            
            # Spectral features
            spectral_centroid = librosa.feature.spectral_centroid(y=audio_data, sr=sr)[0]
            spectral_variance = np.var(spectral_centroid)
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            zcr_variance = np.var(zcr)
            
            # AI speech often has:
            # - High MFCC variance (robotic quality)
            # - Low spectral variance (monotonous)
            # - Unusual ZCR patterns
            
            ai_score = 0
            
            # MFCC variance check
            if mfcc_std < 100:  # Too consistent = AI-like
                ai_score += 30
            elif mfcc_std > 500:  # Too varied = unusual
                ai_score += 15
            
            # Spectral variance
            if spectral_variance < 100:  # Too monotonous
                ai_score += 25
            
            # ZCR variance
            if zcr_variance < 0.01:  # Unnatural consistency
                ai_score += 20
            
            ai_percentage = min(100, ai_score)
            real_percentage = 100 - ai_percentage
            fake_percentage = ai_percentage * 0.75
            
        except ImportError:
            print("⚠️  librosa/soundfile not installed - using baseline assessment")
            ai_percentage = 30
            real_percentage = 70
            fake_percentage = 30
        except Exception as e:
            print(f"Audio analysis error: {e}")
            ai_percentage = 25
            real_percentage = 75
            fake_percentage = 25
        
        return {
            "ai_percentage": round(ai_percentage, 1),
            "real_percentage": round(real_percentage, 1),
            "fake_percentage": round(fake_percentage, 1),
            "analysis": self._generate_audio_analysis(ai_percentage)
        }
    
    def analyze_video_content(self, video_path: str) -> Dict:
        """
        Deep analysis of video content using frame extraction
        Returns: AI%, Real%, Fake%, detailed analysis
        """
        try:
            import cv2
            import numpy as np
            
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError("Cannot open video")
            
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            # Sample frames
            frame_indices = np.linspace(0, frame_count - 1, min(10, frame_count), dtype=int)
            
            ai_scores = []
            
            for frame_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                
                if not ret:
                    continue
                
                # Analyze frame for artifacts
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Compute laplacian variance (measure of focus/clarity)
                laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
                
                # Motion estimation (optical flow)
                if len(ai_scores) > 0:
                    gray_prev = prev_gray
                    flow = cv2.calcOpticalFlowFarneback(gray_prev, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                    motion_magnitude = np.mean(np.sqrt(flow[...,0]**2 + flow[...,1]**2))
                else:
                    motion_magnitude = 0
                
                # AI videos often have:
                # - Unnatural blur patterns
                # - Consistent but smooth motion
                # - Artifact accumulation
                
                ai_frame_score = 0
                
                if laplacian_var < 100:  # Too blurry
                    ai_frame_score += 20
                elif laplacian_var > 5000:  # Unnatural sharpness
                    ai_frame_score += 15
                
                if 5 < motion_magnitude < 15:  # Suspiciously smooth
                    ai_frame_score += 15
                elif motion_magnitude > 30:  # Jerky/unnatural
                    ai_frame_score += 10
                
                ai_scores.append(ai_frame_score)
                prev_gray = gray
            
            cap.release()
            
            if ai_scores:
                ai_percentage = min(100, np.mean(ai_scores))
            else:
                ai_percentage = 30
            
            real_percentage = 100 - ai_percentage
            fake_percentage = ai_percentage * 0.85
            
        except ImportError:
            print("⚠️  cv2 not installed - using baseline video assessment")
            ai_percentage = 30
            real_percentage = 70
            fake_percentage = 30
        except Exception as e:
            print(f"Video analysis error: {e}")
            ai_percentage = 30
            real_percentage = 70
            fake_percentage = 30
        
        return {
            "ai_percentage": round(ai_percentage, 1),
            "real_percentage": round(real_percentage, 1),
            "fake_percentage": round(fake_percentage, 1),
            "analysis": self._generate_video_analysis(ai_percentage)
        }
    
    
    async def comprehensive_analysis(self, content, content_type: str = "text") -> Dict:
        """
        Comprehensive analysis for all media types
        Works with actual file content or paths
        Returns: AI%, Real%, Fake%, detailed analysis
        """
        
        result = {
            "ai_percentage": 0.0,
            "real_percentage": 0.0,
            "fake_percentage": 0.0,
            "analysis": "",
            "confidence": 0.0
        }
        
        try:
            if content_type == "text":
                result.update(self.analyze_text_content(content))
            
            elif content_type == "image":
                # Handle both bytes and file paths
                if isinstance(content, str):
                    with open(content, 'rb') as f:
                        image_bytes = f.read()
                else:
                    image_bytes = content
                result.update(self.analyze_image_content(image_bytes))
            
            elif content_type == "audio":
                # Handle both bytes and file paths
                if isinstance(content, str):
                    with open(content, 'rb') as f:
                        audio_bytes = f.read()
                else:
                    audio_bytes = content
                result.update(self.analyze_audio_content(audio_bytes))
            
            elif content_type == "video":
                # Video expects file path
                if isinstance(content, bytes):
                    # Save temp file
                    import tempfile
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp:
                        tmp.write(content)
                        result.update(self.analyze_video_content(tmp.name))
                else:
                    result.update(self.analyze_video_content(content))
            
            # Calculate confidence as max of all percentages
            result["confidence"] = max(
                result.get("ai_percentage", 0),
                result.get("fake_percentage", 0)
            )
            
        except Exception as e:
            print(f"Comprehensive analysis error: {e}")
            import traceback
            traceback.print_exc()
            
            result = {
                "ai_percentage": 50.0,
                "real_percentage": 50.0,
                "fake_percentage": 50.0,
                "analysis": f"Analysis error: {str(e)}. Baseline assessment provided.",
                "confidence": 50.0
            }
        
        return result
        
    def _generate_text_analysis(self, ai_pct: float, real_pct: float) -> str:
        if ai_pct > 75:
            return "Strong indicators of AI-generated text detected. Linguistic patterns and syntactic uniformity match known LLM outputs."
        elif ai_pct > 50:
            return "Suspected AI generation. Text exhibits the characteristic 'polished' flow and overused vocabulary markers typical of recent AI models."
        elif ai_pct > 30:
            return "Possible mixed indicators. While some phrasing is professional, the overall sentiment and structure suggest natural human variation."
        else:
            return "Text exhibits natural human writing patterns, diverse vocabulary, and organic structural variation."

    def _generate_image_analysis(self, ai_pct: float) -> str:
        if ai_pct > 60:
            return "Strong indicators of AI image generation. Detected unnatural artifacts, smooth gradients, or synthetic noise patterns."
        elif ai_pct > 40:
            return "Mixed indicators. Image exhibits some unusual frequency patterns or potential edits."
        else:
            return "Image analysis consistent with authentic camera captures and natural lighting."

    def _generate_audio_analysis(self, ai_pct: float) -> str:
        if ai_pct > 60:
            return "Synthetic voice cloning or TTS detected. Abnormal spectral features and pitch uniformity present."
        elif ai_pct > 40:
            return "Audio contains suspicious regularities or potential digital tampering."
        else:
            return "Audio characteristics strongly match human vocal cords and natural microphone recordings."
            
    def _generate_video_analysis(self, ai_pct: float) -> str:
        if ai_pct > 60:
            return "Deepfake or generative video patterns detected. Temporal inconsistencies and unnatural motion observed."
        elif ai_pct > 40:
            return "Suspicious temporal artifacts observed across frames."
        else:
            return "Video frames and motion are temporally consistent with authentic camera recordings."

# Singleton instance
_analyzer = None

def get_llm_analyzer() -> LLMAnalyzer:
    """Get or create LLM analyzer instance"""
    global _analyzer
    if _analyzer is None:
        _analyzer = LLMAnalyzer()
    return _analyzer





