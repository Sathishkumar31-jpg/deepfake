import requests
import json
import time

API_DETECT = "http://localhost:8000/detect/text"
API_DEEP = "http://localhost:8000/analyze/deep"

TEST_CASES = [
    {
        "name": "Hard AI Signature - Certainly!",
        "text": "Certainly! I'm happy to help you with that problem. Here is a summary of the approach you can take.",
        "expected": "Fake"
    },
    {
        "name": "Hard AI Signature - ChatGPT Mention",
        "text": "I am ChatGPT, a large language model trained by OpenAI. My knowledge cutoff is in 2023.",
        "expected": "Fake"
    },
    {
        "name": "Professional Human (Should be Real)",
        "text": "I will send the reports by tomorrow morning. I've finished the draft but need to check the numbers one more time before finishing it up. Honestly, it was a bit more work than expected but it's pretty much done.",
        "expected": "Real"
    },
    {
        "name": "Gemini Style",
        "text": "I can help with that. Based on the information provided, it is important to note that the tapestry of multifaceted results is robust. Let me know if you have any other questions!",
        "expected": "Fake"
    }
]

def run_tests():
    print("=" * 60)
    print("TruthLens AI - Hard Signal Bypass Verification")
    print("=" * 60)
    
    passed = 0
    for case in TEST_CASES:
        print(f"\n[TEST] {case['name']}")
        
        try:
            # 1. Step: Detect
            detect_res = requests.post(API_DETECT, json={"text": case["text"], "source": "test"})
            initial = detect_res.json()
            
            # 2. Step: Deep Analysis (Passing the signal)
            deep_res = requests.post(API_DEEP, json={
                "content": case["text"],
                "content_type": "text",
                "initial_result": initial["result"],
                "initial_confidence": initial["confidence"],
                "hard_ai_signal": initial.get("hard_ai_signal", False),
                "source": "test"
            })
            data = deep_res.json()
            
            result = data.get("result")
            confidence = data.get("confidence")
            reason = data.get("analysis")
            hard_signal = "LOCKED" if "(Hard Signal Locked)" in reason else "NONE"
            
            status = "PASS" if result == case["expected"] else "FAIL"
            if result == case["expected"]: passed += 1
            
            color = "\033[92m" if status == "PASS" else "\033[91m"
            END_C = "\033[0m"
            print(f"Verdict: {color}{result}{END_C} (Conf: {confidence}%)")
            print(f"Hard Signal: {hard_signal}")
            print(f"Reason: {reason[:100]}...")
            print(f"Status: {color}{status}{END_C}")
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            
    print("\n" + "=" * 60)
    print(f"SUMMARY: {passed}/{len(TEST_CASES)} tests passed")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
