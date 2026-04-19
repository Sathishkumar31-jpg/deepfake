import requests
import os

BASE_URL = "http://localhost:8000"

def test_text():
    print("--- Testing Text Endpoint ---")
    url = f"{BASE_URL}/detect/text"
    
    # 1. AI generated informative text
    payload1 = {
        "text": "The process of photosynthesis is essential for life on Earth. It involves plants converting sunlight into chemical energy, which is then stored as sugar. This process also releases oxygen into the atmosphere.",
        "source": "manual"
    }
    
    # 2. ChatGPT trademark
    payload2 = {
        "text": "As an AI language model, I can help you understand the nuances of machine learning algorithms. I am developed by OpenAI.",
        "source": "manual"
    }
    
    # 3. Human text (with slang/personal markers)
    payload3 = {
        "text": "lol idk what ur talking about btw. I think I'm gonna go to the store, anyways yeah that's chill.",
        "source": "manual"
    }

    for i, payload in enumerate([payload1, payload2, payload3], 1):
        try:
            res = requests.post(url, json=payload)
            data = res.json()
            print(f"Test {i}: {payload['text'][:50]}...")
            print(f"  Result: {data['result']} | Confidence: {data['confidence']}%")
            print(f"  Reason: {data['reason']}")
            print()
        except Exception as e:
            print(f"Text test {i} failed: {e}\n")

def test_image():
    print("--- Testing Image Endpoint ---")
    url = f"{BASE_URL}/detect/image"
    
    # We need a sample image. Let's create a dummy blank image if none exists.
    test_img = "test_image.jpg"
    if not os.path.exists(test_img):
        from PIL import Image
        img = Image.new('RGB', (100, 100), color = 'red')
        img.save(test_img)
        print(f"(Created {test_img} for testing)")
        
    try:
        with open(test_img, 'rb') as f:
            files = {'file': (test_img, f, 'image/jpeg')}
            res = requests.post(url, files=files)
            data = res.json()
            print(f"Image Test:")
            print(f"  Result: {data['result']} | Confidence: {data['confidence']}%")
            print(f"  Reason: {data['reason']}")
    except Exception as e:
        print(f"Image test failed: {e}")

if __name__ == "__main__":
    test_text()
    test_image()
