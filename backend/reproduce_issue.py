import io
import numpy as np
from PIL import Image
import sys
import os

# Create a mock AI image that contains TWO 'camera' keywords
def create_tricky_ai_image():
    # Use non-standard resolution
    pixels = np.random.randint(0, 255, (1337, 1337, 3), dtype=np.uint8)
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    data = bytearray(buf.getvalue())
    
    # Add TWO keywords from CAMERA_MAKE_SIGS
    # This simulates an AI image mentioning multiple brands
    data += b" Copyright: google, samsung " 
    return bytes(data)

def verify():
    sys.path.insert(0, os.path.join(os.getcwd(), "backend"))
    from models.advanced_ai_detector import get_advanced_ai_detector
    
    detector = get_advanced_ai_detector()
    data = create_tricky_ai_image()
    
    result = detector.detect_ai_image(data)
    
    print("-" * 50)
    print("REPRODUCTION RESULTS (TWO MARKERS)")
    print("-" * 50)
    print(f"AI Score:  {result['ai_score']:.3f}")
    print(f"Verdict:   {result['is_ai']}")
    print(f"Details:   {result['details']}")
    print("-" * 50)
    
    if result['ai_score'] < 0.50:
        print("RESULT: FAILURE REPRODUCED! AI image is incorrectly labeled as Real/Uncertain.")
    else:
        print("RESULT: SUCCESS! AI image correctly identified as Fake.")

if __name__ == "__main__":
    verify()
