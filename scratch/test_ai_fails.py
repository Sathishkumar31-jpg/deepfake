import sys
import os

# Align paths
sys.path.insert(0, os.getcwd())

from backend.models.text_model import get_text_detector

def test_reproduction():
    detector = get_text_detector()
    
    # Example of AI text that might be flagged as REAL due to "don't" or lack of "delve"
    # This is typical GPT-4 style output
    ai_texts = [
        {
            "name": "GPT-4 Informal",
            "text": "I don't think there's a simple answer to that question. It really depends on how you look at the situation. Most people would agree that balance is key, but finding that balance isn't always easy. You just have to keep trying and see what works for you."
        },
        {
            "name": "Standard AI Explanation",
            "text": "The photosynthesis process is how plants convert light energy into chemical energy. This energy is then used to fuel the organism's activities. The process occurs in the chloroplasts of the plant cells and involves several key stages including the light-dependent reactions."
        },
        {
            "name": "AI with one contraction",
            "text": "This research paper explores the impact of climate change on biodiversity. It's clear that rising temperatures are causing significant shifts in ecosystems worldwide. We must act now to mitigate these effects before they become irreversible."
        }
    ]
    
    print("=" * 100)
    for case in ai_texts:
        res = detector.analyze(case["text"])
        print(f"TEST CASE: {case['name']}")
        print(f"VERDICT: {res['result']}")
        print(f"CONFIDENCE: {res['confidence']}")
        print(f"REASON: {res['reason']}")
        print(f"DETAILS: {res['details']}")
        print("-" * 50)
    print("=" * 100)

if __name__ == "__main__":
    test_reproduction()
