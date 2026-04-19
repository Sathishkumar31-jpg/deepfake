#!/usr/bin/env python3
"""
Test AI detection with balanced thresholds (catching AI while trusting stripped real photos)
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from models.advanced_ai_detector import get_advanced_ai_detector
from PIL import Image
import io
import numpy as np

def create_real_photo_pattern(with_exif=True):
    """Create an image with real photo characteristics"""
    img = Image.new('RGB', (400, 300)) # 4:3 Ratio
    pixels = img.load()
    
    np.random.seed(42)
    base_noise = np.random.normal(100, 30, (300, 400)) # (h, w)
    
    for y in range(300):
        for x in range(400):
            val = int(base_noise[y, x]) + (x + y) // 10
            val = max(0, min(255, val))
            # Natural sensor grain/noise
            r = val + np.random.normal(0, 5)
            g = val + np.random.normal(0, 5)
            b = val + np.random.normal(0, 5)
            pixels[x, y] = (max(0,min(255,int(r))), max(0,min(255,int(g))), max(0,min(255,int(b))))
    
    buf = io.BytesIO()
    if with_exif:
        exif = img.getexif()
        exif[0x010f] = "Canon"
        exif[0x0110] = "EOS R5"
        img.save(buf, format='JPEG', quality=90, exif=exif)
    else:
        img.save(buf, format='JPEG', quality=85) # Stripped metadata
    buf.seek(0)
    return buf.getvalue()

def create_ai_image_pattern():
    """Create a high-quality AI art simulation (Vibrant, No metadata, perfect gradients)"""
    img = Image.new('RGB', (512, 512)) # 1:1 Ratio (AI characteristic)
    pixels = img.load()
    for y in range(512):
        for x in range(512):
            r = int(128 + 127 * np.sin(x / 20))
            g = int(128 + 127 * np.cos(y / 20))
            b = 150
            pixels[x, y] = (r, g, b)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf.getvalue()

def test_balanced_logic():
    """Verify that we can distinguish stripped photos from AI"""
    detector = get_advanced_ai_detector()
    
    print("=" * 80)
    print("BALANCED DETECTION TEST (Real Stripped Photos vs AI Art)")
    print("=" * 80)
    
    # Test 1: Real Photo (With EXIF)
    print("\n[TEST 1] REAL PHOTO (WITH METADATA)")
    data1 = create_real_photo_pattern(with_exif=True)
    res1 = detector.detect_ai_image(data1)
    print(f"AI Score: {res1['ai_score']} | Verdict: {res1['is_ai']}")
    
    # Test 2: Real Photo (STRIPPED - Like WhatsApp)
    print("\n[TEST 2] REAL PHOTO (STRIPPED METADATA)")
    data2 = create_real_photo_pattern(with_exif=False)
    res2 = detector.detect_ai_image(data2)
    print(f"AI Score: {res2['ai_score']} | Verdict: {res2['is_ai']}")
    
    # Test 3: AI Art
    print("\n[TEST 3] HIGH-QUALITY AI ART")
    data3 = create_ai_image_pattern()
    res3 = detector.detect_ai_image(data3)
    print(f"AI Score: {res3['ai_score']} | Verdict: {res3['is_ai']}")
    
    print("\n" + "=" * 80)
    if res1['is_ai'] == "Real" and res2['is_ai'] != "Fake" and res3['is_ai'] == "Fake":
        print("SUCCESS: Balanced detection logic confirmed!")
    else:
        print("FAILURE: Thresholds still need adjustment")
    print("=" * 80)

if __name__ == "__main__":
    test_balanced_logic()
