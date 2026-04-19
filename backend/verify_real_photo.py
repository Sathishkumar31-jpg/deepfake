import io
import numpy as np
from PIL import Image
import sys
import os

# Create a mock REAL photo with basic metadata
def create_basic_real_photo():
    # Large camera-like resolution
    pixels = np.random.randint(100, 200, (3000, 4000, 3), dtype=np.uint8)
    
    # Add natural noise grain (Real indicator)
    noise = np.random.normal(0, 8, (3000, 4000, 3))
    pixels = np.clip(pixels + noise, 0, 255).astype(np.uint8)
    
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=95)
    data = bytearray(buf.getvalue())
    
    # Inject specific hardware signature at the START of the file
    # (Mocking an Exif segment where hardware info lives)
    marker = b" apple iphone 15 pro "
    # Insert it early in the binary
    data[100:100+len(marker)] = marker
    
    return bytes(data)

def verify():
    sys.path.insert(0, os.path.join(os.getcwd(), "backend"))
    from models.advanced_ai_detector import get_advanced_ai_detector
    
    detector = get_advanced_ai_detector()
    data = create_basic_real_photo()
    
    result = detector.detect_ai_image(data)
    
    print("-" * 50)
    print("VERIFYING ORIGINAL PHOTO (RESTORED BALANCE)")
    print("-" * 50)
    print(f"AI Score:  {result['ai_score']:.3f}")
    print(f"Verdict:   {result['is_ai']}")
    print(f"Details:   {result['details']}")
    print("-" * 50)
    
    if result['ai_score'] < 0.35:
        print("RESULT: SUCCESS! Original photo is correctly identified as Real.")
    else:
        print(f"RESULT: FAILURE! Original photo is still {result['is_ai']}. Score: {result['ai_score']}")

if __name__ == "__main__":
    verify()
