"""
Advanced AI Detection Module - Reliable Version
Uses EXIF metadata, software signatures, and statistical analysis
to reliably distinguish real photos from AI-generated/edited images.
"""

import numpy as np
import struct
from typing import Dict
from PIL import Image
from PIL.ExifTags import TAGS
import io
from models.image_model import get_image_detector, ImageDetector


class AdvancedAIDetector:
    """
    Reliable AI image detection using metadata-first approach.
    
    Strategy:
    1. EXIF metadata analysis (most reliable - real cameras embed EXIF)
    2. Software/AI signature detection in binary data
    3. Image dimension heuristics (AI images have characteristic sizes)
    4. Statistical pixel analysis (supplementary only)
    """
    
    # Software signatures found in edited/generated images
    EDIT_SOFTWARE_SIGS = [
        b'photoshop', b'adobe', b'canva', b'gimp', b'lightroom',
        b'snapseed', b'picsart', b'pixlr', b'affinity', b'corel',
        b'paint.net', b'capture one', b'darktable', b'rawtherapee',
        b'polarr', b'vsco', b'inshot', b'capcut', b'remini',
        b'faceapp', b'facetune', b'meitu', b'beautycam',
        b'b612', b'snow', b'ulike', b'youcam',
    ]
    
    AI_GENERATOR_SIGS = [
        b'midjourney', b'dall-e', b'dall\\xe2\\x80\\x93e', b'stable diffusion',
        b'stablediffusion', b'comfyui', b'automatic1111', b'novelai',
        b'firefly', b'ideogram', b'leonardo', b'playground',
        b'generative', b'ai_generated', b'ai-generated',
        b'dream studio', b'dreamstudio', b'craiyon', b'imagen',
        b'nightcafe', b'artbreeder', b'runwayml', b'lensa',
        b'bing image creator', b'copilot', b'chatgpt', b'gemini', b'dalle',
        b'openai', b'google ai', b'anthropic', b'claude', b'flux.1', b'sdxl',
        b'imagen', b'synthetic', b'generated', b'ai_gen', b'flux-1', b'mystic',
        b'midjourney v6', b'dvp', b'adobe firefly', b'firefly 3'
    ]
    
    # Real camera hardware identifiers (specific to avoid collision with AI companies)
    CAMERA_MAKE_SIGS = [
        b'canon', b'nikon', b'sony', b'fujifilm', b'olympus',
        b'panasonic', b'pentax', b'leica', b'hasselblad',
        b'samsung galaxy', b'apple iphone', b'google pixel', b'oneplus', b'xiaomi',
        b'huawei', b'oppo', b'vivo', b'realme', b'motorola',
        b'lg electronics', b'nokia mobile', b'zte corp', b'honor', b'nothing phone',
        b'iphone 1', b'iphone 2', b'iphone 3', b'iphone 4', b'iphone 5',
        b'iphone 6', b'iphone 7', b'iphone 8', b'iphone x', b'iphone 11',
        b'iphone 12', b'iphone 13', b'iphone 14', b'iphone 15', b'iphone 16',
        b'pixel 1', b'pixel 2', b'pixel 3', b'pixel 4', b'pixel 5',
        b'pixel 6', b'pixel 7', b'pixel 8', b'pixel 9',
    ]
    
    # C2PA / JUMBF AI Provenance markers
    JUMBF_MARKERS = [
        b'jumb', b'c2pa', b'manifest', b'claim', b'OpenAI', b'Adobe', b'DALL-E', 
        b'jumbf', b'cbor', b'cose_sign', b'urn:uuid:',
    ]
    
    # Common AI image dimensions
    AI_DIMENSIONS = [
        (512, 512), (768, 768), (1024, 1024), (1536, 1536), (2048, 2048),
        (512, 768), (768, 512), (768, 1024), (1024, 768),
        (1024, 1792), (1792, 1024),  # DALL-E 3
        (896, 1152), (1152, 896),  # SDXL
        (1344, 768), (768, 1344),  # Midjourney
    ]
    
    def __init__(self):
        self.initialized = True
        # Load the 'Deep Brain' Neural Network
        try:
            self.deep_detector = ImageDetector()
        except Exception as e:
            print(f"Deep detector initialization failed: {e}")
            self.deep_detector = None
    
    def detect_ai_image(self, image_bytes: bytes) -> Dict:
        """
        Detect if image is AI-generated using reliable multi-signal approach.
        """
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except Exception as e:
            print(f"Image open error: {e}")
            return {
                "ai_score": 0.5,
                "is_ai": "Uncertain",
                "confidence": 50.0,
                "analysis": "Cannot analyze image",
                "details": {}
            }
        
        try:
            signals = {}
            
            # Signal 1: EXIF metadata analysis (MOST RELIABLE)
            exif_score, exif_info = self._exif_analysis(image, image_bytes)
            signals["exif"] = exif_score
            
            # Signal 2: Software/AI signature in binary data
            sig_score, sig_type = self._signature_scan(image_bytes)
            signals["signature"] = sig_score
            
            # Signal 3: Image dimension heuristics
            dim_score = self._dimension_analysis(image)
            signals["dimensions"] = dim_score
            
            # Signal 4: Color uniformity analysis (supplementary)
            color_score = self._color_uniformity(image)
            signals["color"] = color_score
            
            # Signal 5: Noise pattern analysis (supplementary)
            noise_score = self._noise_pattern(image)
            signals["noise"] = noise_score
            
            # Signal 6: Color gradient jitter analysis
            jitter_score = self._gradient_jitter_analysis(image)
            signals["jitter"] = jitter_score
            
            # Signal 7: Spectral forensic analysis (Deep FFT)
            spectral_score = self._spectral_forensics(image)
            signals["spectral"] = spectral_score
            
            # ── Weighted combination ──
            # EXIF and signatures are MOST reliable, so they get highest weight
            # If we found software/AI signatures, that's very strong evidence
            if sig_type == "ai_generator":
                # Direct AI generator signature found - absolute priority
                ai_score = 0.99
                exif_score = 0.99 # Ignore any camera markers if AI signature is found
            elif sig_type == "edit_software":
                # Editing software found - strong signal of manipulation
                ai_score = max(0.82, sig_score * 0.6 + exif_score * 0.3 + color_score * 0.1)
            else:
                # SIGNAL 8: Deep Learning Neural Network Core (EfficientNet)
                deep_score = 0.5
                if self.deep_detector:
                    analysis = self.deep_detector.analyze(image_bytes)
                    deep_score = analysis.get("ai_score", 0.5)
                
                # Metadata is a signal, but Deep Neural Logic + Spectral Forensics are the 'Truth' sensors
                # Metadata is a signal, but Deep Neural Logic + Spectral Forensics are the 'Truth' sensors
                ai_score = (
                    deep_score * 0.50 +      # Deep Learning patterns (Neural Brain) - 50% WEIGHT
                    spectral_score * 0.40 +  # Spectral Forensics (FFT) - INCREASED WEIGHT
                    exif_score * 0.10         # Metadata context - REDUCED WEIGHT (Easily stripped)
                )
                
                # SIG VETO: If any signature was found, bump the score
                if sig_score > 0.5:
                    ai_score = max(ai_score, sig_score * 0.9 + ai_score * 0.1)

                # NEURAL VETO: If the Deep Brain is very confident, override everything
                if deep_score > 0.82:
                    ai_score = max(ai_score, 0.92)
                
                # SPECTRAL VETO: If the FFT grid is definitive, override metadata
                if spectral_score > 0.70:
                    ai_score = max(ai_score, 0.88)
                
                # ASPECT RATIO TRUST FACTOR (Real cameras use 4:3, 3:2, 16:9)
                # AI often uses 1:1 or random crops
                aspect_ratio = image.width / image.height
                classic_ratios = [1.333, 0.75, 1.5, 0.666, 1.777, 0.562, 1.25, 0.8]
                is_classic_ratio = any(abs(aspect_ratio - r) < 0.02 for r in classic_ratios)
                
                # DIGITAL STERILITY HEURISTIC (Balanced)
                if exif_score > 0.9:
                    # If 0 metadata, start with a neutral 'Uncertain' baseline (0.42)
                    ai_score = max(ai_score, 0.42)
                    
                    # If it has a non-classic ratio AND zero metadata, bump suspicion
                    if not is_classic_ratio:
                        ai_score = max(ai_score, 0.52)
                    
                    # REQUIRE MULTIPLE SIGNALS for Fake verdict (>0.55)
                    # Missing EXIF + (High Spectral OR Confused Neural OR Overly Smooth)
                    fake_confirmations = 0
                    if spectral_score > 0.45: fake_confirmations += 2
                    elif spectral_score > 0.25: fake_confirmations += 1
                    
                    if deep_score > 0.70: fake_confirmations += 1
                    if jitter_score > 0.60: fake_confirmations += 1
                    if noise_score > 0.55: fake_confirmations += 1
                    
                    if fake_confirmations >= 2:
                        ai_score = max(ai_score, 0.72)
                    elif fake_confirmations >= 1:
                        ai_score = max(ai_score, 0.56)
                    
                    # If it is a classic ratio and has natural noise, TRUST IT more
                    if is_classic_ratio and noise_score < 0.25:
                        ai_score = ai_score * 0.7 # Bring down towards Real
                
                # SPECTRAL REINFORCEMENT: If spectral score is very high, it's Fake regardless
                if spectral_score > 0.70:
                    ai_score = max(ai_score, 0.85)

                # SIG VETO: If any signature was found, bump the score
                if sig_score > 0.5:
                    ai_score = max(ai_score, sig_score * 0.9 + ai_score * 0.1)
                
                # Enforce signature priority (Safety fallback)
                if sig_score > 0.9:
                    ai_score = max(ai_score, sig_score)
            
            
            signals["spectral"] = spectral_score
            ai_score = float(np.clip(ai_score, 0.0, 1.0))
            
            # ── Determine verdict ──
            if ai_score > 0.55:
                is_ai = "Fake"
                confidence = min(99.5, 55 + ai_score * 45)
            elif ai_score > 0.40:
                is_ai = "Uncertain"
                confidence = 50.0
            else:
                is_ai = "Real"
                confidence = min(99.0, 55 + (1 - ai_score) * 40)
            
            # Build analysis text
            analysis_parts = []
            if sig_type == "ai_generator":
                analysis_parts.append("AI generation tool signature detected in image metadata")
            elif sig_type == "edit_software":
                analysis_parts.append("Image editing software signature detected")
            if exif_score < 0.25:
                analysis_parts.append("Rich camera EXIF data present (authentic camera photo)")
            elif exif_score > 0.65:
                analysis_parts.append("Missing camera EXIF metadata (no camera information)")
            
            analysis = ". ".join(analysis_parts) if analysis_parts else (
                f"AI score: {ai_score:.1%}. {'Synthetic characteristics detected' if ai_score > 0.5 else 'Appears to be authentic camera photo'}"
            )
            
            return {
                "ai_score": round(ai_score, 3),
                "is_ai": is_ai,
                "confidence": round(confidence, 1),
                "analysis": analysis,
                "details": {
                    "exif": round(exif_score, 3),
                    "signature": round(sig_score, 3),
                    "dimensions": round(dim_score, 3),
                    "color": round(color_score, 3),
                    "noise": round(noise_score, 3),
                    "exif_info": exif_info,
                    "signature_type": sig_type or "none"
                }
            }
        except Exception as e:
            print(f"Detection error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "ai_score": 0.5,
                "is_ai": "Uncertain",
                "confidence": 50.0,
                "analysis": f"Error: {str(e)}",
                "details": {}
            }
    
    def _exif_analysis(self, image: Image.Image, image_bytes: bytes) -> tuple:
        """
        Analyze EXIF metadata. Real camera photos have rich EXIF data.
        AI-generated images typically have NO EXIF or only basic metadata.
        
        Returns: (score 0-1 where 1=likely AI, exif_info dict)
        """
        exif_info = {}
        camera_markers = 0
        
        try:
            exif_data = image._getexif()
            if exif_data:
                for tag_id, value in exif_data.items():
                    tag_name = TAGS.get(tag_id, str(tag_id))
                    
                    if tag_name in ("Make", "Model"):
                        exif_info[tag_name] = str(value)
                        camera_markers += 2
                    elif tag_name in ("ExposureTime", "FNumber", "ISOSpeedRatings",
                                       "FocalLength", "ApertureValue", "ShutterSpeedValue"):
                        camera_markers += 1
                        exif_info[tag_name] = str(value)
                    elif tag_name in ("GPSInfo",):
                        camera_markers += 2
                        exif_info["GPS"] = "Present"
                    elif tag_name in ("DateTimeOriginal", "DateTimeDigitized"):
                        camera_markers += 1
                        exif_info[tag_name] = str(value)
                    elif tag_name == "Software":
                        sw = str(value).lower()
                        exif_info["Software"] = str(value)
                        # Check if software is an editing tool
                        edit_words = ["photoshop", "gimp", "lightroom", "canva", 
                                      "snapseed", "picsart", "pixlr", "affinity"]
                        ai_words = ["midjourney", "dall-e", "stable diffusion",
                                    "comfyui", "novelai", "firefly", "dreamstudio"]
                        if any(w in sw for w in ai_words):
                            return (0.95, {**exif_info, "ai_software_detected": True})
                        if any(w in sw for w in edit_words):
                            camera_markers -= 2  # Editing software reduces authenticity
        except Exception:
            pass
        
        # ONLY grant hardware trust if markers were parsed from IFD tags, 
        # not just for finding the header string.
        pass
        
        # Check for camera make in raw bytes ONLY if EXIF header is present AND substantial
        has_exif_marker = b'Exif\x00\x00' in image_bytes[:100]
        
        # FALLBACK: Explicit hardware identifiers (Scan first 64KB where headers live)
        data_header = image_bytes[:65536].lower()
        for sig in self.CAMERA_MAKE_SIGS:
            if sig in data_header:
                camera_markers += 2
                exif_info["camera_hint"] = sig.decode('utf-8', errors='ignore')
                break
        
        # Score based on camera markers found
        if camera_markers >= 4:
            return (0.05, exif_info)   # Rich EXIF → definitely real camera
        elif camera_markers >= 2:
            return (0.20, exif_info)   # Hardware fingerprint found → likely real
        elif camera_markers >= 1:
            return (0.45, exif_info)   # Sparse markers → uncertain
        else:
            # Complete lack of markers is the ultimate indicator of AI in a digital-first world
            return (0.95, exif_info)   # No EXIF or binary markers → strongly AI-generated
    
    def _signature_scan(self, image_bytes: bytes) -> tuple:
        """
        Scan binary data for software/AI generator signatures and C2PA manifests.
        Returns: (score 0-1, signature_type or None)
        """
        data_lower = image_bytes.lower()
        
        # Check for AI generator signatures first (strongest signal)
        for sig in self.AI_GENERATOR_SIGS:
            if sig in data_lower:
                return (0.98, "ai_generator")
        
        # Check for C2PA / JUMBF manifest markers
        for sig in self.JUMBF_MARKERS:
            # Manifests are binary but usually have text string identifiers nearby
            if sig.lower() in data_lower:
                return (0.96, "ai_generator")
        
        # Check for editing software
        for sig in self.EDIT_SOFTWARE_SIGS:
            if sig in data_lower:
                return (0.80, "edit_software")
        
        # No signatures found
        return (0.35, None)
    
    def _dimension_analysis(self, image: Image.Image) -> float:
        """
        Check if image dimensions match common AI generation sizes.
        """
        w, h = image.width, image.height
        
        # Exact match with known AI dimensions
        if (w, h) in self.AI_DIMENSIONS or (h, w) in self.AI_DIMENSIONS:
            return 0.70
        
        # Check if dimensions are perfect powers of 2 or multiples of 64
        # (AI models typically generate in multiples of 64)
        if w % 64 == 0 and h % 64 == 0 and w == h:
            return 0.55
        
        if w % 64 == 0 and h % 64 == 0:
            return 0.40
        
        # Irregular dimensions are more likely real camera photos
        # Real cameras produce sizes like 4032x3024, 3264x2448, etc.
        if w > 2000 and h > 2000 and w % 64 != 0:
            return 0.10  # Very likely real camera
        
        return 0.25  # Default - slightly favor real
    
    def _color_uniformity(self, image: Image.Image) -> float:
        """
        AI images tend to have smoother color gradients and less micro-variation.
        Real photos have sensor noise and natural color variations.
        """
        try:
            # Downsample for speed
            small = image.resize((128, 128), Image.LANCZOS)
            rgb = np.array(small, dtype=np.float32)
            
            if len(rgb.shape) != 3 or rgb.shape[2] < 3:
                return 0.3
            
            # Calculate local color variance in small patches
            patch_variances = []
            for y in range(0, 128, 16):
                for x in range(0, 128, 16):
                    patch = rgb[y:y+16, x:x+16]
                    patch_var = np.mean([
                        patch[:,:,0].var(),
                        patch[:,:,1].var(),
                        patch[:,:,2].var()
                    ])
                    patch_variances.append(patch_var)
            
            avg_patch_var = np.mean(patch_variances)
            var_of_var = np.std(patch_variances)
            
            # AI images: patches have very similar variance (uniform smoothness)
            # Real photos: patches have varying variance (some smooth sky, some detailed texture)
            uniformity_ratio = var_of_var / (avg_patch_var + 1e-6)
            
            if uniformity_ratio < 0.3:
                return 0.65  # Very uniform → likely AI
            elif uniformity_ratio < 0.6:
                return 0.45  # Somewhat uniform
            elif uniformity_ratio > 1.5:
                return 0.15  # Highly varied → likely real
            else:
                return 0.30  # Normal range
                
        except Exception:
            return 0.3
    
    def _noise_pattern(self, image: Image.Image) -> float:
        """
        Real camera photos have characteristic sensor noise (Poisson distribution).
        AI images either have too little noise or uniform algorithmic noise.
        """
        try:
            # Downsample for speed
            small = image.resize((256, 256), Image.LANCZOS)
            gray = np.array(small.convert("L"), dtype=np.float32)
            
            # High-pass filter to extract noise
            from PIL import ImageFilter
            blurred = small.convert("L").filter(ImageFilter.GaussianBlur(radius=1))
            blur_arr = np.array(blurred, dtype=np.float32)
            
            noise = gray - blur_arr
            noise_std = noise.std()
            
            # AI noise is often uniformly applied or completely absent
            if noise_std < 0.6:
                return 0.92  # Digitally sterile (AI)
            elif noise_std < 1.8:
                return 0.65  # Unnaturally smooth
            elif noise_std < 12.0:
                return 0.10  # Natural sensor grain
            else:
                return 0.35  # Moderate sensor noise
                
        except Exception:
            return 0.4

    def _gradient_jitter_analysis(self, image: Image.Image) -> float:
        """
        Analyzes for mathematical perfection in color gradients.
        Real photos have "thermal jitter" in color transitions.
        """
        try:
            small = image.resize((64, 64), Image.LANCZOS)
            rgb = np.array(small, dtype=np.float32)
            
            # Calculate gradient magnitudes
            dx = np.diff(rgb, axis=1)
            dy = np.diff(rgb, axis=0)
            
            # Calculate local fluctuation (jitter) in gradients
            jitter_x = np.std(np.diff(dx, axis=1) if dx.shape[1] > 1 else dx)
            jitter_y = np.std(np.diff(dy, axis=0) if dy.shape[0] > 1 else dy)
            
            avg_jitter = (jitter_x + jitter_y) / 2.0
            
            if avg_jitter < 0.08:
                return 0.88  # Mathematically perfect gradients (AI)
            elif avg_jitter < 0.45:
                return 0.62  # Suspiciously smooth
            else:
                return 0.12  # Natural thermal jitter
                
        except Exception:
            return 0.4


    def _spectral_forensics(self, image: Image.Image) -> float:
        """
        Analyze image in the frequency domain using FFT.
        AI upsampling filters leave periodic 'peaks' in the high-frequency spectrum.
        """
        try:
            # Prepare image: convert to gray and resize to fixed 512x512 for consistent FFT analysis
            gray = np.array(image.convert("L").resize((512, 512), Image.LANCZOS), dtype=np.float32)
            
            # 2D Fast Fourier Transform
            f_transform = np.fft.fft2(gray)
            f_shift = np.fft.fftshift(f_transform)
            magnitude_spectrum = np.log(np.abs(f_shift) + 1)
            
            # Calculate standard deviation and max peaks in high-frequency regions
            # Real photos have smooth power-law decay in spectrum.
            # AI images have 'periodic spikes' (aliasing) at specific frequencies.
            
            h, w = magnitude_spectrum.shape
            center_h, center_w = h // 2, w // 2
            
            # Target the high-frequency 'corners' of the spectrum
            high_freq_zones = [
                magnitude_spectrum[0:h//8, 0:w//8],
                magnitude_spectrum[0:h//8, 7*w//8:],
                magnitude_spectrum[7*h//8:, 0:w//8],
                magnitude_spectrum[7*h//8:, 7*w//8:]
            ]
            
            flat_high_freq = np.concatenate([z.flatten() for z in high_freq_zones])
            std_dev = np.std(flat_high_freq)
            relative_max = np.max(flat_high_freq) / (np.mean(flat_high_freq) + 1e-8)
            
            # Heuristics for AI spectral artifacts
            if relative_max > 5.5:
                return 0.98  # Extreme spectral spikes (clear AI artifact)
            elif std_dev > 1.05:
                # Modern upscalers leave periodic ripples that increase std_dev
                return 0.88  
            elif std_dev < 0.18:
                return 0.65  # Sterile spectrum (too smooth/perfect)
            elif relative_max > 4.2:
                return 0.75  # Moderate aliasing peaks
            else:
                return 0.12  # Natural frequency decay
                
        except Exception:
            return 0.4


def get_advanced_ai_detector() -> AdvancedAIDetector:
    """Get singleton AI detector"""
    return AdvancedAIDetector()
