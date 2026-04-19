#!/usr/bin/env python3
"""
Test AI detection with various image scenarios
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from models.advanced_ai_detector import get_advanced_ai_detector
from PIL import Image, ImageDraw
import io
import numpy as np

def create_test_image(image_type):
    """Create different test images"""
    
    if image_type == "solid_red":
        # Very solid, unnaturally uniform
        img = Image.new('RGB', (256, 256), color='red')
        
    elif image_type == "gradient":
        # More natural looking gradient
        img = Image.new('RGB', (256, 256))
        draw = ImageDraw.Draw(img)
        for y in range(256):
            r = y
            for x in range(256):
                g = (x + y) // 2
                b = 128
                img.putpixel((x, y), (r, g, b))
    
    elif image_type == "noise":
        # Natural looking noise
        arr = np.random.randint(0, 256, (256, 256, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
    
    elif image_type == "smooth_gradient":
        # Very smooth (AI-like)
        img = Image.new('RGB', (256, 256))
        for y in range(256):
            for x in range(256):
                r = int(255 * x / 256)
                g = int(255 * y / 256)
                b = 128
                img.putpixel((x, y), (r, g, b))
    
    elif image_type == "perfect_colors":
        # Perfect color correlation (AI-like)
        img = Image.new('RGB', (256, 256))
        for y in range(256):
            for x in range(256):
                val = (x + y) // 2
                img.putpixel((x, y), (val, val, val))
    
    else:
        img = Image.new('RGB', (256, 256), color='blue')
    
    # Save to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes.getvalue()

def test_scenarios():
    """Test multiple scenarios"""
    
    print("=" * 70)
    print("AI Detection - Multiple Scenarios Test")
    print("=" * 70)
    
    detector = get_advanced_ai_detector()
    
    scenarios = [
        ("Solid Red (Unnatural)", "solid_red"),
        ("Gradient", "gradient"),
        ("Random Noise (Natural-like)", "noise"),
        ("Smooth Gradient (AI-like)", "smooth_gradient"),
        ("Perfect Gray Colors (AI-like)", "perfect_colors"),
    ]
    
    for scenario_name, scenario_type in scenarios:
        print(f"\n[TEST] {scenario_name}")
        print("-" * 70)
        
        img_data = create_test_image(scenario_type)
        result = detector.detect_ai_image(img_data)
        
        print(f"  AI Score: {result.get('ai_score', 0):.3f}")
        print(f"  Verdict: {result.get('is_ai', 'Unknown'):12} | Confidence: {result.get('confidence', 0):.1f}%")
        
        details = result.get('details', {})
        print(f"  Blur Score:  {details.get('blur', 0):.3f}")
        print(f"  Color Score: {details.get('color', 0):.3f}")
        print(f"  GAN Score:   {details.get('gan', 0):.3f}")
        print(f"  Analysis: {result.get('analysis', 'N/A')}")
    
    print("\n" + "=" * 70)
    print("DONE - All scenarios tested!")
    print("=" * 70)

if __name__ == "__main__":
    try:
        test_scenarios()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
