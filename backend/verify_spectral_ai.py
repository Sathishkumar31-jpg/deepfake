import io
import numpy as np
from PIL import Image
import sys
import os

# Create a mock AI image with a 'Spectral Spike'
# This simulates the periodic artifacts from AI upsampling filters
def create_ai_spectral_image():
    # 1024x1024
    size = 1024
    pixels = np.zeros((size, size, 3), dtype=np.uint8)
    
    # Add a high-frequency checkerboard pattern (characteristic of AI generation artifacts)
    # This creates spikes in the frequency domain
    x = np.arange(size)
    y = np.arange(size)
    xv, yv = np.meshgrid(x, y)
    
    # Pattern that creates high-frequency peaks
    pattern = (xv % 2 == 0) & (yv % 2 == 0)
    pixels[pattern] = [200, 200, 200]
    
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()

def verify():
    sys.path.insert(0, os.path.join(os.getcwd(), "backend"))
    from models.advanced_ai_detector import get_advanced_ai_detector
    
    detector = get_advanced_ai_detector()
    data = create_ai_spectral_image()
    
    result = detector.detect_ai_image(data)
    
    print("-" * 50)
    print("VERIFYING SPECTRAL DETECTION (AI ARTIFICIAL GRID)")
    print("-" * 50)
    print(f"AI Score:  {result['ai_score']:.3f}")
    print(f"Verdict:   {result['is_ai']}")
    print(f"Spectral:  {result['details'].get('spectral', 'N/A')}")
    print("-" * 50)
    
    if result['ai_score'] > 0.80:
        print("RESULT: SUCCESS! AI spectral artifacts correctly identified.")
    else:
        print(f"RESULT: FAILURE! AI artifacts not detected. Score: {result['ai_score']}")

if __name__ == "__main__":
    verify()
