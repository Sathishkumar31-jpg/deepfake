import sys
import os
import re

# Mock the database save function to avoid errors
sys.path.insert(0, os.path.join(os.getcwd(), "backend"))

from models.text_model import get_text_detector

def test_text_detection():
    detector = get_text_detector()
    
    test_cases = [
        {
            "name": "Manual human with typos and lowercase i",
            "text": "this is a test of the text detection system. i am typing this manually to see if it works correctly. hope it does! idk why it would fail tbh.",
            "expected": "Real"
        }
    ]
    
    print("-" * 80)
    for case in test_cases:
        res = detector.analyze(case["text"])
        print(f"Name: {case['name']}")
        print(f"Result: {res['result']}")
        print(f"Confidence: {res['confidence']}")
        print(f"Reason: {res['reason']}")
        print(f"Details: {res['details']}")
        
        # Check vocab specifically
        vocab = detector._vocabulary_analysis(case["text"])
        print(f"Vocab analysis: {vocab}")
        
        # Check stats specifically
        stats = detector._statistical_analysis(case["text"])
        print(f"Stats analysis: {stats}")
        
    print("-" * 80)

if __name__ == "__main__":
    test_text_detection()
