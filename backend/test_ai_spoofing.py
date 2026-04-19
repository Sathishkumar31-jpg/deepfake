import io
import numpy as np
from PIL import Image
import sys
import os
import requests

def test_spoofing():
    # 1. Create a mock AI image (No metadata, but AI signature)
    pixels = np.zeros((1024, 1024, 3), dtype=np.uint8)
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    data = bytearray(buf.getvalue())
    data += b" Powered by Gemini AI " # AI Signature
    
    # 2. Upload with a tricky filename 'IMG_8888.jpg'
    url = "http://127.0.0.1:8000/api/image/detect"
    files = {'file': ('IMG_8888.jpg', bytes(data), 'image/jpeg')}
    
    try:
        response = requests.post(url, files=files)
        result = response.json()
        
        print("-" * 50)
        print("SPOOFING TEST: AI renamed to IMG_8888.jpg")
        print("-" * 50)
        print(f"Final Verdict: {result['result']}")
        print(f"Confidence:    {result['confidence']}%")
        print(f"Reason:        {result['reason']}")
        print("-" * 50)
        
        if result['result'] == "Fake":
            print("RESULT: SUCCESS! Renaming AI to IMG_ did NOT trick the system.")
        else:
            print("RESULT: FAILURE! AI image successfully spoofed as Real.")
            
    except Exception as e:
        print(f"Server error: {e}")

if __name__ == "__main__":
    test_spoofing()
