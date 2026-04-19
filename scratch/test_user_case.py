import sys
import os

# Align paths
sys.path.insert(0, os.getcwd())

from backend.models.text_model import get_text_detector

def test_deceptive_ai():
    detector = get_text_detector()
    
    # Common short AI responses that might bypass
    deceptive_texts = [
        {
            "name": "Helpful Assistant Style",
            "text": "Sure! I can definitely help you with that. To calculate the area of a circle, simple use the formula pi times the radius squared. Let me know if you need anything else!"
        },
        {
            "name": "Professional AI summary",
            "text": "This report provides a comprehensive overview of the current market trends. It is important to note that the data suggests a significant shift in consumer behavior over the last quarter."
        },
        {
            "name": "AI with 'I don't'",
            "text": "I don't have personal opinions, but I can share some common perspectives on this topic. Many experts suggest that renewable energy is the future of the power industry."
        }
    ]
    
    print("=" * 100)
    for case in deceptive_texts:
        res = detector.analyze(case["text"])
        print(f"TEST CASE: {case['name']}")
        print(f"VERDICT: {res['result']}")
        print(f"CONFIDENCE: {res['confidence']}")
        print(f"REASON: {res['reason']}")
        print(f"DETAILS: {res['details']}")
        print("-" * 50)
    print("=" * 100)

if __name__ == "__main__":
    test_deceptive_ai()
