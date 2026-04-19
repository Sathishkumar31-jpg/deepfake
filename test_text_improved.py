import requests
import json
import time

API = "http://localhost:8000/detect/text"

TEST_CASES = [
    {
        "name": "ChatGPT - Delve Pattern",
        "text": "Delve into the intricate tapestry of modern innovation. It is important to note that this paradigm shift leverages synergy across multifaceted industries.",
        "expected": "Fake"
    },
    {
        "name": "Gemini - Happy to help Pattern",
        "text": "Certainly! I'm happy to help with that. Based on the information provided, here are the key steps you can take to ensure a robust and nuanced outcome.",
        "expected": "Fake"
    },
    {
        "name": "Organic Human - Informal",
        "text": "i don't really know what to say honestly... the movie was kind of mid but i liked the music pretty much. maybe the sequel will be better?",
        "expected": "Real"
    },
    {
        "name": "Organic Human - Professional",
        "text": "I will send the reports by tomorrow morning. I've finished the draft but need to check the numbers one more time before finishing it up.",
        "expected": "Real"
    },
    {
        "name": "Short AI Snippet",
        "text": "The tapestry of human experience is multifaceted and nuanced.",
        "expected": "Fake"
    }
]

def run_tests():
    print("=" * 60)
    print("TruthLens AI - Improved Text Detection Verification")
    print("=" * 60)
    
    passed = 0
    for case in TEST_CASES:
        print(f"\n[TEST] {case['name']}")
        print(f"Input: {case['text'][:50]}...")
        
        try:
            res = requests.post(API, json={"text": case["text"], "source": "test"})
            data = res.json()
            
            result = data.get("result")
            confidence = data.get("confidence")
            reason = data.get("analysis")
            
            status = "PASS" if result == case["expected"] else "FAIL"
            if result == case["expected"]: passed += 1
            
            color = "\033[92m" if status == "PASS" else "\033[91m"
            END_C = "\033[0m"
            print(f"Result: {color}{result}{END_C} (Conf: {confidence}%)")
            print(f"Reason: {reason}")
            print(f"Verdict: {color}{status}{END_C}")
            
        except Exception as e:
            print(f"Error: {e}")
            
    print("\n" + "=" * 60)
    print(f"SUMMARY: {passed}/{len(TEST_CASES)} tests passed")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
