import io
import numpy as np
from PIL import Image
import sys
import os

# Create a mock AI image with an EMPTY EXIF header
# This is common in some AI generators that include the segment but no camera data
def create_empty_exif_ai():
    pixels = np.zeros((1337, 1337, 3), dtype=np.uint8)
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    jpeg_data = bytearray(buf.getvalue())
    
    # Inject Hollow EXIF header (String 'Exif' but no tags)
    exif_marker = b'\xff\xe1'
    exif_content = b'Exif\x00\x00'
    exif_content += b'MM\x00\x2a\x00\x00\x00\x08'
    exif_content += b'\x00\x00' # 0 IFD entries
    
    size = len(exif_content) + 2
    exif_block = exif_marker + size.to_bytes(2, 'big') + exif_content
    
    result = io.BytesIO()
    result.write(jpeg_data[:2]) # FFD8
    result.write(exif_block)
    result.write(jpeg_data[2:])
    return result.getvalue()

def verify():
    sys.path.insert(0, os.path.join(os.getcwd(), "backend"))
    from models.advanced_ai_detector import get_advanced_ai_detector
    
    detector = get_advanced_ai_detector()
    data = create_empty_exif_ai()
    
    result = detector.detect_ai_image(data)
    
    print("-" * 50)
    print("REPRODUCTION: EMPTY EXIF CASE")
    print("-" * 50)
    print(f"AI Score:  {result['ai_score']:.3f}")
    print(f"Verdict:   {result['is_ai']}")
    print(f"Markers:   {result['details'].get('exif', 'N/A')}")
    print("-" * 50)
    
    if result['is_ai'] == "Real":
        print("RESULT: FAILURE REPRODUCED! Hollow EXIF tricked the detector into saying 'Real'.")
    else:
        print("RESULT: SUCCESS! Hollow EXIF correctly identified as suspicious.")

if __name__ == "__main__":
    verify()
