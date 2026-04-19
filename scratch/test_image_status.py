import sys
import os

# Align paths
backend_path = os.path.join(os.getcwd(), "backend")
sys.path.insert(0, backend_path)

# Import correctly relative to the sys.path
from models.advanced_ai_detector import get_advanced_ai_detector

def verify_images():
    detector = get_advanced_ai_detector()
    
    files = [
        {"name": "Fake Image", "path": "fake_image.jpg"},
        {"name": "Real Image", "path": "real_image.jpg"}
    ]
    
    print("=" * 100)
    print("IMAGE VERIFICATION TEST")
    print("=" * 100)
    
    for f in files:
        if not os.path.exists(f["path"]):
            print(f"Error: {f['path']} not found")
            continue
            
        with open(f["path"], "rb") as image_file:
            data = image_file.read()
            res = detector.detect_ai_image(data)
            
            print(f"FILE: {f['path']}")
            print(f"VERDICT: {res['is_ai']}")
            print(f"AI SCORE: {res['ai_score']}")
            print(f"CONFIDENCE: {res['confidence']}")
            print(f"ANALYSIS: {res['analysis']}")
            print("-" * 50)
    print("=" * 100)

if __name__ == "__main__":
    verify_images()
