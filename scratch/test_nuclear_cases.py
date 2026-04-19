import sys
import os

# Align paths
sys.path.insert(0, os.getcwd())

from backend.models.text_model import get_text_detector

def test_nuclear_prevention():
    detector = get_text_detector()
    
    # Generic AI texts that might have slipped through before
    nuclear_cases = [
        {
            "name": "Generic Chat Response",
            "text": "Hello! I am happy to assist you with your project. Please let me know if you have any other questions or if there is anything else I can do for you today."
        },
        {
            "name": "Generic Explainer",
            "text": "The solar system consists of the sun and everything that orbits around it. This includes the eight planets, their moons, dwarf planets, and countless asteroids and comets."
        },
        {
            "name": "Formal Balanced Sentence",
            "text": "Natural language processing is not only about understanding words, but also about capturing the context and intent behind human communication. It serves as a testament to the advancements in modern computer science."
        }
    ]
    
    print("=" * 100)
    print("NUCLEAR VERIFICATION TEST")
    print("=" * 100)
    for case in nuclear_cases:
        res = detector.analyze(case["text"])
        print(f"CASE: {case['name']}")
        print(f"RESULT: {res['result']}")
        print(f"CONFIDENCE: {res['confidence']}")
        print(f"REASON: {res['reason']}")
        print(f"DETAILS: {res['details']}")
        print("-" * 50)
    print("=" * 100)

if __name__ == "__main__":
    test_nuclear_prevention()
