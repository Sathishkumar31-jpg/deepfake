#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LIVE TEST: Test with actual user files from the file manager.
Tests:
1. Real Camera Photo (Windows webcam) -> Should be REAL
2. ChatGPT AI Generated Image         -> Should be FAKE
"""

import sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from models.advanced_ai_detector import get_advanced_ai_detector

REAL_PHOTO = r"C:\Users\sathish kumar\Pictures\Camera Roll\WIN_20250629_11_19_20_Pro.jpg"
AI_IMAGE   = r"C:\Users\sathish kumar\Downloads\ChatGPT Image Dec 26, 2025, 03_28_28 PM.png"

def test_file(label, filepath):
    print(f"\n{'='*70}")
    print(f"  TEST: {label}")
    print(f"  File: {os.path.basename(filepath)}")
    print(f"{'='*70}")
    
    if not os.path.exists(filepath):
        print(f"  [ERROR] FILE NOT FOUND: {filepath}")
        return None

    with open(filepath, 'rb') as f:
        image_bytes = f.read()
    
    print(f"  File size: {len(image_bytes) / 1024:.1f} KB")

    detector = get_advanced_ai_detector()
    result = detector.detect_ai_image(image_bytes)
    
    verdict  = result.get('is_ai', '?')
    score    = result.get('ai_score', 0)
    conf     = result.get('confidence', 0)
    analysis = result.get('analysis', '')
    details  = result.get('details', {})

    status = "[PASS]" if (verdict == "Real" and "REAL" in label) or (verdict == "Fake" and "AI" in label) else "[FAIL]"
    
    print(f"\n  VERDICT:    {verdict}  {status}")
    print(f"  AI Score:   {score:.3f}")
    print(f"  Confidence: {conf:.1f}%")
    print(f"  Analysis:   {analysis}")
    print(f"\n  Signal Breakdown:")
    print(f"    EXIF Score:      {details.get('exif', '?')}")
    print(f"    Signature:       {details.get('signature_type', '?')}")
    print(f"    Dimensions:      {details.get('dimensions', '?')}")
    print(f"    Color:           {details.get('color', '?')}")
    print(f"    Noise:           {details.get('noise', '?')}")
    exif_info = details.get('exif_info', {})
    if exif_info:
        print(f"    EXIF Camera:     {exif_info.get('Make', 'N/A')} {exif_info.get('Model', '')}")
    
    return verdict

if __name__ == "__main__":
    print("="*70)
    print("  TRUTHLENS AI - LIVE FILE DETECTION TEST")
    print("="*70)

    r1 = test_file("REAL CAMERA PHOTO (Windows Webcam)", REAL_PHOTO)
    r2 = test_file("AI-GENERATED IMAGE (ChatGPT)", AI_IMAGE)
    
    print(f"\n{'='*70}")
    print("  FINAL SUMMARY")
    print(f"{'='*70}")
    
    real_ok = r1 == "Real"
    fake_ok = r2 == "Fake"
    
    print(f"  Real Photo --> {r1}   {'[PASS]' if real_ok else '[FAIL] Expected: Real'}")
    print(f"  AI Image   --> {r2}   {'[PASS]' if fake_ok else '[FAIL] Expected: Fake'}")
    
    if real_ok and fake_ok:
        print("\n  ALL TESTS PASSED! Detection is working correctly.")
    else:
        print("\n  SOME TESTS FAILED. Checking signals above for clues...")
    print(f"{'='*70}\n")
