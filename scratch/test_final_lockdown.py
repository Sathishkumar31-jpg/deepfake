import sys
import os

# Align paths
sys.path.insert(0, os.getcwd())

from backend.models.text_model import get_text_detector

def test_final_lockdown():
    detector = get_text_detector()
    
    # Generic AI texts that previously were dangerous
    lockdown_cases = [
        {
            "name": "Polite AI Greeting",
            "text": "Hello there! I hope you're having a great day. I'd be absolutely happy to help you with your inquiry. Please let me know how I can assist you further."
        },
        {
            "name": "Informative Contextless",
            "text": "Artificial intelligence is a branch of computer science that aims to create machines capable of performing tasks that typically require human intelligence."
        },
        {
            "name": "Creative Descriptive AI",
            "text": "The ancient forest stood silent, its towering trees reaching for the twilight sky like gnarled fingers. A soft mist clung to the damp earth, whispering secrets of ages long forgotten."
        }
    ]
    
    print("=" * 100)
    print("FINAL LOCKDOWN VERIFICATION")
    print("=" * 100)
    for case in lockdown_cases:
        res = detector.analyze(case["text"])
        print(f"CASE: {case['name']}")
        print(f"RESULT: {res['result']}")
        print(f"CONFIDENCE: {res['confidence']}")
        print(f"REASON: {res['reason']}")
        print(f"DETAILS: {res['details']}")
        print("-" * 50)
    print("=" * 100)

if __name__ == "__main__":
    test_final_lockdown()
