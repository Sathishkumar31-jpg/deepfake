#!/usr/bin/env python3
"""
Test script to verify advanced AI detection
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from models.advanced_ai_detector import get_advanced_ai_detector
from PIL import Image
import io

def test_ai_detection():
    """Test the advanced AI detector"""
    
    print("=" * 60)
    print("Advanced AI Detection Test")
    print("=" * 60)
    
    detector = get_advanced_ai_detector()
    
    # Create a test image
    print("\n[1] Creating test image...")
    test_img = Image.new('RGB', (256, 256), color='red')
    img_bytes = io.BytesIO()
    test_img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    data = img_bytes.getvalue()
    
    print(f"    Image size: {len(data)} bytes")
    
    # Test detection
    print("\n[2] Running AI detection...")
    result = detector.detect_ai_image(data)
    
    print(f"    AI Score: {result.get('ai_score', 0):.3f}")
    print(f"    Verdict: {result.get('is_ai', 'Unknown')}")
    print(f"    Confidence: {result.get('confidence', 0):.1f}%")
    print(f"    Analysis: {result.get('analysis', 'N/A')}")
    
    print("\n[3] Detailed Breakdown:")
    for key, value in result.get('details', {}).items():
        print(f"    - {key}: {value:.3f}")
    
    print("\n" + "=" * 60)
    print("✅ AI Detection working!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_ai_detection()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


