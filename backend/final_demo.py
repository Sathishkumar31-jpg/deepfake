import sys
import os
import json

# Setup paths
sys.path.insert(0, os.path.join(os.getcwd(), "backend"))

# Import the detector
from models.text_model import get_text_detector

# Mock the TextInput and result structure as handled in text_router.py
def simulate_router_logic(text, source="manual"):
    text_lower = text.lower()
    detector = get_text_detector()
    
    # 1. Base model analysis
    result = detector.analyze(text)
    
    # 2. Router logic (copied from text_router.py)
    strong_ai_phrases = [
        "as a language model", "as an ai", "i'm an ai", "i am an ai",
        "as a large language model", "i cannot provide",
        "i don't have personal", "i don't have feelings",
        "i was trained by", "openai", "chatgpt", "developed by openai",
        "i'm chatgpt", "i am chatgpt", "as an artificial intelligence",
        "gemini", "developed by google", "claude", "meta ai", "llama",
        "certainly! i can help", "is there anything else", "i encounter errors",
        "i'm here to assist", "your request", "as per your instructions",
        "i apologize, but i", "knowledge cutoff", "how can i assist"
    ]
    
    moderate_ai_words = [
        "delve", "tapestry", "multifaceted", "holistic",
        "paradigm", "leverage", "seamless", "nuanced",
        "in the realm", "it is important to note", "it's important to note",
        "in conclusion", "testament", "intricate", "demystify", 
        "unleash", "elevate", "cutting-edge", "state-of-the-art",
        "revolutionize", "harness", "navigate the complexities",
        "embark on", "shed light on", "transformative", 
        "delving", "to summarize", "unwavering", "essential",
        "catalyst", "underscore", "pivotal", "furthermore"
    ]
    
    has_strong_ai = any(phrase in text_lower for phrase in strong_ai_phrases)
    moderate_hits = sum(1 for w in moderate_ai_words if w in text_lower)
    
    is_fake = result["result"] == "Fake"
    confidence = result["confidence"]
    
    if has_strong_ai:
        is_fake = True
        confidence = max(confidence, 98.0)
        result["result"] = "Fake"
        result["reason"] = "[ROUTER] Direct AI signature detected."
    
    elif moderate_hits >= 4:
        is_fake = True
        confidence = max(confidence, 92.0)
        result["result"] = "Fake"
        result["reason"] = f"[ROUTER] Strong evidence of AI generation ({moderate_hits} hits)."

    human_markers = [
        "!", "?", "...", "i'm", "don't", "can't", "isn't", "won't", 
        "actually", "honestly", "maybe", "pretty much", "kind of",
        "lol", "idk", "btw", "tbh", "imho", "anyways", "gonna", "wanna",
        "yeah", "nope", "wait", "cool"
    ]
    has_lowercase_i = " i " in " " + text + " "
    has_human_marker = any(m in text_lower for m in human_markers) or has_lowercase_i
    
    if not has_strong_ai and not is_fake and len(text) < 1000:
        if has_human_marker or moderate_hits == 0:
            result["result"] = "Real"
            if source == "manual":
                confidence = max(confidence, 90.0)
            else:
                confidence = max(confidence, 88.0)
            result["reason"] = "[ROUTER] Organic writing markers suggest human authorship."

    result["confidence"] = round(confidence, 2)
    return result

def run_demo():
    print("=" * 80)
    print("TRUTHLENS AI - TEXT DETECTION DEMO")
    print("=" * 80)
    
    scenarios = [
        {
            "title": "COPY-PASTED FROM CHATGPT",
            "text": "As an AI language model developed by OpenAI, I don't have personal feelings, but I can certainly help you with your request! Is there anything else you'd like to know?",
            "source": "api"
        },
        {
            "title": "COPY-PASTED FROM GEMINI",
            "text": "I am Gemini, a large language model, trained by Google. Based on the information provided, it is important to note the multifaceted tapestry of results.",
            "source": "api"
        },
        {
            "title": "MANUAL TYPING (CASUAL)",
            "text": "hey i was just typing this to see if it works lol. i think the new update is pretty cool btw! let me know what u think?",
            "source": "manual"
        },
        {
            "title": "MANUAL TYPING (BUSINESS)",
            "text": "Please find the attached invoice for the month of April. I've already updated the spreadsheet with the latest figures. Honestly, it took longer than I expected but it's done now.",
            "source": "manual"
        }
    ]
    
    for s in scenarios:
        print(f"\n[SCENARIO] {s['title']}")
        print(f"Input: \"{s['text'][:100]}...\"")
        res = simulate_router_logic(s["text"], s["source"])
        
        color = "\033[91m" if res['result'] == 'Fake' else "\033[92m"
        reset = "\033[0m"
        
        print(f"VERDICT: {color}{res['result']}{reset} ({res['confidence']}%)")
        print(f"REASON: {res['reason']}")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    run_demo()
