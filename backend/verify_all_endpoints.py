import requests
import os
import time

BASE_URL = "http://localhost:8000"

def create_dummy_file(filename, size=1024):
    with open(filename, 'wb') as f:
        f.write(os.urandom(size))
    return filename

def test_endpoints():
    print("====================================")
    print("TRUTHLENS NUCLEAR LOCKDOWN VALIDATION")
    print("====================================\n")

    # --- 1. Text Test ---
    print("[1] Testing TEXT Endpoint...")
    payload_text = {
        "text": "Photosynthesis is the process by which green plants and some other organisms use sunlight to synthesize nutrients from carbon dioxide and water.",
        "source": "manual"
    }
    
    try:
        r = requests.post(f"{BASE_URL}/detect/text", json=payload_text)
        data = r.json()
        print(f"    Input: Informative textbook sentence")
        print(f"    Result: {data['result']} | Confidence: {data['confidence']}%")
        print(f"    Reason: {data.get('reason', '')}")
    except Exception as e:
        print(f"    ERROR: {e}")
    print()

    # --- 2. Audio Test ---
    print("[2] Testing AUDIO Endpoint...")
    audio_file = create_dummy_file("test_audio.mp3")
    try:
        with open(audio_file, 'rb') as f:
            files = {'file': (audio_file, f, 'audio/mpeg')}
            r = requests.post(f"{BASE_URL}/detect/audio", files=files)
            data = r.json()
            print(f"    Input: Random MP3 file without 'rec_' keyword")
            print(f"    Result: {data['result']} | Confidence: {data['confidence']}%")
            print(f"    Reason: {data.get('reason', '')}")
    except Exception as e:
        print(f"    ERROR: {e}")
    print()

    # --- 3. Image Test ---
    print("[3] Testing IMAGE Endpoint...")
    from PIL import Image
    img_file = "test_image.jpg"
    Image.new('RGB', (100, 100), color='blue').save(img_file)
    try:
        with open(img_file, 'rb') as f:
            files = {'file': (img_file, f, 'image/jpeg')}
            r = requests.post(f"{BASE_URL}/detect/image", files=files)
            data = r.json()
            print(f"    Input: Digital image lacking camera metadata")
            print(f"    Result: {data['result']} | Confidence: {data['confidence']}%")
            print(f"    Reason: {data.get('reason', '')}")
    except Exception as e:
        print(f"    ERROR: {e}")
    print()

    # --- 4. Video Test ---
    print("[4] Testing VIDEO Endpoint...")
    video_file = create_dummy_file("test_video.mp4")
    try:
        with open(video_file, 'rb') as f:
            files = {'file': (video_file, f, 'video/mp4')}
            r = requests.post(f"{BASE_URL}/detect/video", files=files)
            data = r.json()
            print(f"    Input: Random MP4 file without camera keywords")
            print(f"    Result: {data['result']} | Confidence: {data['confidence']}%")
            print(f"    Reason: {data.get('reason', '')}")
    except Exception as e:
        print(f"    ERROR: {e}")
    
    # Cleanup
    for f in ["test_audio.mp3", "test_image.jpg", "test_video.mp4"]:
        if os.path.exists(f): os.remove(f)

if __name__ == "__main__":
    test_endpoints()
