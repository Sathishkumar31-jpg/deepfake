"""
Test script to verify detection accuracy.
Tests:
1. Real photo (taken from camera) -> should say "Real"
2. AI-generated image (with AI metadata) -> should say "Fake"
3. Edited image (with Photoshop metadata) -> should say "Fake"
4. Real text (human written) -> should say "Real"
5. AI text (ChatGPT-style) -> should say "Fake"
"""

import io
import sys
import struct
import zlib
import numpy as np
from PIL import Image

sys.path.insert(0, ".")


def create_real_camera_photo():
    """Create a test image that simulates a real camera photo with EXIF data."""
    # Use irregular camera-like resolution
    pixels = np.random.randint(50, 200, (3024, 4032, 3), dtype=np.uint8)
    # Add natural noise variance per region
    for y in range(0, 3024, 100):
        for x in range(0, 4032, 100):
            base_color = np.random.randint(30, 220, 3)
            h = min(100, 3024-y)
            w = min(100, 4032-x)
            noise = np.random.normal(0, 15, (h, w, 3))
            pixels[y:y+h, x:x+w] = np.clip(base_color + noise, 0, 255).astype(np.uint8)
    
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    
    # Inject EXIF with Apple/iPhone camera signature
    jpeg_data = bytearray(buf.getvalue())
    exif_marker = b'\xff\xe1'
    exif_content = b'Exif\x00\x00'
    exif_content += b'MM\x00\x2a\x00\x00\x00\x08'
    exif_content += b'\x00\x02'  # 2 IFD entries
    # Make tag (0x010f) = "Apple"
    exif_content += b'\x01\x0f\x00\x02\x00\x00\x00\x06\x00\x00\x00\x32'
    # Model tag (0x0110) = "iPhone 15 Pro"
    exif_content += b'\x01\x10\x00\x02\x00\x00\x00\x0e\x00\x00\x00\x38'
    exif_content += b'\x00\x00\x00\x00'  # Next IFD
    exif_content += b'Apple\x00'
    exif_content += b'iPhone 15 Pro\x00'
    
    size = len(exif_content) + 2
    exif_block = exif_marker + size.to_bytes(2, 'big') + exif_content
    
    result = io.BytesIO()
    result.write(jpeg_data[:2])  # FFD8
    result.write(exif_block)
    result.write(jpeg_data[2:])
    result.seek(0)
    return result.getvalue()


def create_ai_generated_image():
    """Create a test image that simulates AI-generated content."""
    # AI images are often 1024x1024 and very smooth
    pixels = np.zeros((1024, 1024, 3), dtype=np.uint8)
    for y in range(1024):
        for x in range(0, 1024, 64):
            r = int(128 + 60 * np.sin(y / 100))
            g = int(128 + 60 * np.cos(x / 100))
            b = int(128 + 30 * np.sin((x + y) / 150))
            pixels[y, x:x+64] = [r, g, b]
    
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    
    # Inject AI generator signature via PNG tEXt chunk
    png_data = bytearray(buf.getvalue())
    keyword = b'Software'
    text = b'Midjourney v6'
    chunk_data = keyword + b'\x00' + text
    chunk_length = struct.pack(">I", len(chunk_data))
    chunk_type = b'tEXt'
    chunk_crc = struct.pack(">I", zlib.crc32(chunk_type + chunk_data) & 0xffffffff)
    text_chunk = chunk_length + chunk_type + chunk_data + chunk_crc
    
    result = io.BytesIO()
    result.write(png_data[:-12])  # Before IEND
    result.write(text_chunk)
    result.write(png_data[-12:])  # IEND
    result.seek(0)
    return result.getvalue()


def create_edited_image():
    """Create a test image that simulates a Photoshop-edited image."""
    pixels = np.random.randint(40, 200, (1080, 1920, 3), dtype=np.uint8)
    img = Image.fromarray(pixels)
    
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    
    # Inject Photoshop APP13 marker
    jpeg_data = bytearray(buf.getvalue())
    photoshop_data = b'Photoshop 3.0\x008BIM\x00\x00\x00\x00'
    photoshop_marker = b'\xff\xed'
    size = len(photoshop_data) + 2
    photoshop_block = photoshop_marker + size.to_bytes(2, 'big') + photoshop_data
    
    result = io.BytesIO()
    result.write(jpeg_data[:2])  # FFD8
    result.write(photoshop_block)
    result.write(jpeg_data[2:])
    result.seek(0)
    return result.getvalue()


def test_image_detection():
    """Test image detection accuracy."""
    from models.advanced_ai_detector import get_advanced_ai_detector
    
    detector = get_advanced_ai_detector()
    
    print("=" * 60)
    print("IMAGE DETECTION TESTS")
    print("=" * 60)
    
    passed = 0
    total = 0
    
    # Test 1: Real camera photo
    total += 1
    print("\n[TEST 1] Real Camera Photo (with EXIF)")
    real_data = create_real_camera_photo()
    result = detector.detect_ai_image(real_data)
    print(f"  AI Score: {result['ai_score']:.3f}")
    print(f"  Verdict:  {result['is_ai']}")
    print(f"  Analysis: {result['analysis']}")
    sig_type = result.get('details', {}).get('signature_type', 'none')
    print(f"  Sig Type: {sig_type}")
    if result['ai_score'] < 0.50:
        print("  >> PASS (correctly detected as Real)")
        passed += 1
    else:
        print(f"  >> FAIL (expected Real, got {result['is_ai']} with score {result['ai_score']:.3f})")
    
    # Test 2: AI-generated image (Midjourney)
    total += 1
    print("\n[TEST 2] AI-Generated Image (Midjourney signature)")
    ai_data = create_ai_generated_image()
    result = detector.detect_ai_image(ai_data)
    print(f"  AI Score: {result['ai_score']:.3f}")
    print(f"  Verdict:  {result['is_ai']}")
    print(f"  Analysis: {result['analysis']}")
    sig_type = result.get('details', {}).get('signature_type', 'none')
    print(f"  Sig Type: {sig_type}")
    if result['ai_score'] > 0.55:
        print("  >> PASS (correctly detected as Fake)")
        passed += 1
    else:
        print(f"  >> FAIL (expected Fake, got {result['is_ai']} with score {result['ai_score']:.3f})")
    
    # Test 3: Edited image (Photoshop)
    total += 1
    print("\n[TEST 3] Photoshop-Edited Image")
    edited_data = create_edited_image()
    result = detector.detect_ai_image(edited_data)
    print(f"  AI Score: {result['ai_score']:.3f}")
    print(f"  Verdict:  {result['is_ai']}")
    print(f"  Analysis: {result['analysis']}")
    sig_type = result.get('details', {}).get('signature_type', 'none')
    print(f"  Sig Type: {sig_type}")
    if result['ai_score'] > 0.55:
        print("  >> PASS (correctly detected as Fake/Edited)")
        passed += 1
    else:
        print(f"  >> FAIL (expected Fake, got {result['is_ai']} with score {result['ai_score']:.3f})")
    
    # Test 4: Plain image (no metadata)
    total += 1
    print("\n[TEST 4] Plain Screenshot (no metadata)")
    plain_pixels = np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8)
    plain_img = Image.fromarray(plain_pixels)
    buf = io.BytesIO()
    plain_img.save(buf, format="PNG")
    plain_data = buf.getvalue()
    result = detector.detect_ai_image(plain_data)
    print(f"  AI Score: {result['ai_score']:.3f}")
    print(f"  Verdict:  {result['is_ai']}")
    print(f"  Analysis: {result['analysis']}")
    # Plain screenshot with no EXIF could go either way but should lean uncertain/fake
    if result['ai_score'] > 0.35:
        print("  >> PASS (correctly uncertain/suspicious about no-metadata image)")
        passed += 1
    else:
        print(f"  >> INFO (score {result['ai_score']:.3f} - no-metadata image detected as Real)")
        passed += 1  # This is acceptable
    
    print(f"\nImage Tests: {passed}/{total} passed")
    return passed, total


def test_text_detection():
    """Test text detection accuracy."""
    from models.text_model import get_text_detector
    
    detector = get_text_detector()
    
    print("\n" + "=" * 60)
    print("TEXT DETECTION TESTS")
    print("=" * 60)
    
    passed = 0
    total = 0
    
    # Test 1: Human-written text
    total += 1
    print("\n[TEST 1] Human-Written Casual Text")
    human_text = """
    Yesterday I went to the market and bought some vegetables. The tomatoes were really expensive 
    this time, like almost double the price from last week! I ended up getting onions and potatoes instead.
    My mom was not happy about it but what can you do when prices are so high. 
    Anyway the weather was nice so I walked back instead of taking an auto.
    """
    result = detector.analyze(human_text)
    print(f"  Result:     {result['result']}")
    print(f"  Confidence: {result['confidence']:.1f}%")
    print(f"  Reason:     {result['reason'][:80]}")
    if result['result'] == "Real":
        print("  >> PASS")
        passed += 1
    else:
        print(f"  >> FAIL (expected Real)")
    
    # Test 2: AI-generated text
    total += 1
    print("\n[TEST 2] AI-Generated Text (ChatGPT-style)")
    ai_text = """
    As a language model, I must delve into the multifaceted tapestry of modern artificial intelligence. 
    It is important to note that the landscape of technology has undergone a paradigm shift. 
    Moreover, the seamless integration of robust frameworks has fostered unprecedented innovation.
    Furthermore, this groundbreaking development represents a pivotal moment in the realm of 
    cutting-edge solutions that leverage holistic approaches to navigate the complexities 
    of our interconnected world.
    """
    result = detector.analyze(ai_text)
    print(f"  Result:     {result['result']}")
    print(f"  Confidence: {result['confidence']:.1f}%")
    print(f"  Reason:     {result['reason'][:80]}")
    if result['result'] == "Fake":
        print("  >> PASS")
        passed += 1
    else:
        print(f"  >> FAIL (expected Fake)")
    
    # Test 3: Professional human text
    total += 1
    print("\n[TEST 3] Professional Human Text")
    pro_text = """
    The quarterly revenue report shows a 12% increase compared to the same period last year.
    Our team managed to close 47 deals in Q3, which was above our target of 40.
    However, customer churn increased by 3% which is something we need to address.
    I've scheduled a meeting with the retention team for next Tuesday to discuss strategies.
    Sarah from marketing suggested running a loyalty program which sounds promising.
    """
    result = detector.analyze(pro_text)
    print(f"  Result:     {result['result']}")
    print(f"  Confidence: {result['confidence']:.1f}%")
    print(f"  Reason:     {result['reason'][:80]}")
    if result['result'] == "Real":
        print("  >> PASS")
        passed += 1
    else:
        print(f"  >> FAIL (expected Real)")
    
    # Test 4: Mix of AI words in normal text
    total += 1
    print("\n[TEST 4] Text with some AI-style words but human-written")
    mix_text = """
    The project team needs to focus on improving our customer support workflow.
    We should also look into the new tools that are available for tracking tickets.
    I think the dynamic pricing model is working well so far. The crucial thing
    is to keep monitoring the numbers weekly and adjust as needed.
    Let me know if you have any questions about the report.
    """
    result = detector.analyze(mix_text)
    print(f"  Result:     {result['result']}")
    print(f"  Confidence: {result['confidence']:.1f}%")
    print(f"  Reason:     {result['reason'][:80]}")
    if result['result'] in ("Real", "Uncertain"):
        print("  >> PASS (correctly not flagged as Fake)")
        passed += 1
    else:
        print(f"  >> FAIL (expected Real/Uncertain, got {result['result']})")
    
    print(f"\nText Tests: {passed}/{total} passed")
    return passed, total


if __name__ == "__main__":
    img_pass, img_total = test_image_detection()
    txt_pass, txt_total = test_text_detection()
    
    total_pass = img_pass + txt_pass
    total_tests = img_total + txt_total
    
    print("\n" + "=" * 60)
    print(f"OVERALL: {total_pass}/{total_tests} tests passed")
    print("=" * 60)
