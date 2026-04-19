import io
import numpy as np
from PIL import Image
import sys
import os

# Create a mock ChatGPT image
def create_chatgpt_mock():
    pixels = np.zeros((1024, 1024, 3), dtype=np.uint8)
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    data = bytearray(buf.getvalue())
    
    # ChatGPT often has 'OpenAI' or 'DALL-E' in metadata
    data += b" Creator: OpenAI, Tool: DALL-E 3 " 
    return bytes(data)

# Create a mock Gemini image
def create_gemini_mock():
    pixels = np.zeros((1024, 1024, 3), dtype=np.uint8)
    img = Image.fromarray(pixels)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    data = bytearray(buf.getvalue())
    
    # Gemini often has 'Gemini' or 'Google' in specific fields
    data += b" Powered by Gemini, Google AI Generation " 
    return bytes(data)

def verify():
    sys.path.insert(0, os.path.join(os.getcwd(), "backend"))
    from models.advanced_ai_detector import get_advanced_ai_detector
    
    detector = get_advanced_ai_detector()
    
    # Test ChatGPT
    chatgpt_data = create_chatgpt_mock()
    res1 = detector.detect_ai_image(chatgpt_data)
    
    # Test Gemini
    gemini_data = create_gemini_mock()
    res2 = detector.detect_ai_image(gemini_data)
    
    print("-" * 50)
    print("REPRODUCTION: ChatGPT & Gemini")
    print("-" * 50)
    print(f"ChatGPT Result: {res1['is_ai']} (Score: {res1['ai_score']:.3f})")
    print(f"Gemini Result:  {res2['is_ai']} (Score: {res2['ai_score']:.3f})")
    print("-" * 50)

if __name__ == "__main__":
    verify()
