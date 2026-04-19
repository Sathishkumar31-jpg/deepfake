import os
import sys
import io

# Need to ensure the python environment knows about the backend directory
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from main import app
from PIL import Image

client = TestClient(app)

print("="*60)
print("Starting TruthLens Logic Tests")
print("="*60)

# 1. Normal Text
normal_text = "I went to the store today to buy some milk and bread. It was raining heavily."
res = client.post("/detect/text", json={"text": normal_text, "source": "manual"})
data = res.json()
print(f"1) Normal Text (Typed by user):")
print(f"   Result:     {data.get('result')}")
print(f"   Confidence: {data.get('confidence')}")
print(f"   Reason:     {data.get('reason')}")
print()

# 2. ChatGPT Text
chatgpt_text = "In today's rapidly evolving digital landscape, it is crucial to leverage cutting-edge technology. Here are some ways to foster synergy and elevate your workflow."
res = client.post("/detect/text", json={"text": chatgpt_text, "source": "manual"})
data = res.json()
print(f"2) ChatGPT Text (Copied):")
print(f"   Result:     {data.get('result')}")
print(f"   Confidence: {data.get('confidence')}")
print(f"   Reason:     {data.get('reason')}")
print()

# Helper to create a dummy image
def create_dummy_image():
    img = Image.new('RGB', (100, 100), color = 'red')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    return img_byte_arr.getvalue()

dummy_image_data = create_dummy_image()

# 3. AI Image (download.jpg)
res = client.post("/detect/image", files={"file": ("download.jpg", dummy_image_data, "image/jpeg")})
data = res.json()
print(f"3) Downloaded AI Image (download.jpg):")
print(f"   Result:     {data.get('result')}")
print(f"   Confidence: {data.get('confidence')}")
print(f"   Score:      {data.get('details', {}).get('combined_score')}")
print()

# 4. Original Image (IMG_1234.jpg)
res = client.post("/detect/image", files={"file": ("IMG_1234.jpg", dummy_image_data, "image/jpeg")})
data = res.json()
print(f"4) Original Camera Photo (IMG_1234.jpg):")
print(f"   Result:     {data.get('result')}")
print(f"   Confidence: {data.get('confidence')}")
print(f"   Score:      {data.get('details', {}).get('combined_score')}")
print("="*60)
