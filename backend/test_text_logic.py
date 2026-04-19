import sys
import os

# Setup paths
sys.path.insert(0, os.path.join(os.getcwd(), "backend"))

from models.text_model import get_text_detector

def test_text_detection():
    detector = get_text_detector()
    
    test_cases = [
        {
            "name": "Subtle ChatGPT Summary",
            "text": "The multifaceted landscape of modern technology plays a pivotal role in our daily lives. To summarize, the synergy between human innovation and digital tools creates a robust framework for progress. It is important to note that this evolution is essential for our future.",
            "expected": "Fake"
        },
        {
            "name": "Gemini-style Analysis",
            "text": "Based on the comprehensive research provided, the paradigm shift in renewable energy is quite notable. Furthermore, the meticulous attention to detail underscores the transformative nature of this project. Highly recommended.",
            "expected": "Fake"
        },
        {
            "name": "Professional Human Email",
            "text": "I'm writing to follow up on our meeting from yesterday. I've sent over the documents you requested. Let me know if you have any questions or need anything else. Thanks!",
            "expected": "Real"
        },
        {
            "name": "Casual Human Chat",
            "text": "hey sorry i missed ur call. i was busy with some stuff but i'm free now. wanna grab coffee later? let me know btw!",
            "expected": "Real"
        }
    ]
    
    print("-" * 80)
    print(f"{'Test Case':<40} | {'Verdict':<10} | {'Confidence':<10} | {'Result'}")
    print("-" * 80)
    
    passed = 0
    for case in test_cases:
        try:
            res = detector.analyze(case["text"])
            verdict = res["result"]
            status = "PASS" if verdict == case["expected"] else "FAIL"
            if status == "PASS": passed += 1
            print(f"{case['name']:<40} | {verdict:<10} | {res['confidence']}%  | {status}")
            if status == "FAIL":
                print(f"  Reason: {res['reason']}")
        except Exception as e:
            print(f"{case['name']:<40} | ERROR: {e}")
    
    print("-" * 80)
    print(f"SUMMARY: {passed}/{len(test_cases)} passed")
    print("-" * 80)

if __name__ == "__main__":
    test_text_detection()
