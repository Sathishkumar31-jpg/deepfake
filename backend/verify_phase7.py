
import requests

def test_hard_lockdown():
    url = "http://localhost:8000/detect/text"
    
    # Test case: Biogas (Informative tone, no personal markers)
    payload = {
        "text": "The implementation of a biogas plant is a sustainable method for waste management. It converts organic matter into methane gas for energy use and digestate for fertilizer. This process reduces environmental pollution and provides renewable energy.",
        "source": "manual"
    }
    
    try:
        response = requests.post(url, json=payload)
        data = response.json()
        print(f"Verdict: {data['result']}")
        print(f"Confidence: {data['confidence']}%")
        print(f"Reason: {data['reason']}")
        print(f"Percentages: Fake={data['fake_percentage']}%, Real={data['real_percentage']}%")
        
        if data['result'] == "Fake" and "v7.0.FINAL_LOCKDOWN" in data['reason']:
            print("\n✅ SUCCESS: Phase 7 Lockdown is ACTIVE and correctly flagging informative content as Fake.")
        else:
            print("\n❌ FAILURE: Check version and logic.")
            
    except Exception as e:
        print(f"Error connecting to backend: {e}")

if __name__ == "__main__":
    test_hard_lockdown()
