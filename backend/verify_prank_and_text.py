import requests

BASE_URL = "http://localhost:8001"

def test_endpoints():
    print("--- TEXT TESTS ---")
    payloads = [
        ("Normal Human Text", "I am going to the store today because my friend asked me to buy some groceries for the party."),
        ("AI Text", "The process of photosynthesis is essential for life on Earth. It involves plants converting sunlight into energy."),
        ("Blatant AI", "As an AI language model, I don't have personal feelings.")
    ]
    for name, txt in payloads:
        res = requests.post(f"{BASE_URL}/detect/text", json={"text": txt, "source": "manual"})
        print(f"[{name}] Result: {res.json()['result']} | Reason: {res.json().get('reason', '')}")
        
    print("\n--- AUDIO TESTS ---")
    import os
    audio_files = ["whatsapp_audio.mp3", "whatsapp_prank_call.mp3"]
    for fname in audio_files:
        with open(fname, 'wb') as f: f.write(os.urandom(1024))
        with open(fname, 'rb') as f:
            res = requests.post(f"{BASE_URL}/detect/audio", files={'file': (fname, f, 'audio/mpeg')})
            print(f"[{fname}] Result: {res.json()['result']} | Reason: {res.json().get('reason', '')}")
        os.remove(fname)

if __name__ == "__main__":
    test_endpoints()
