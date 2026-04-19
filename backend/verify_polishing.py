import sys
import os
import io
import json

def verify_text():
    sys.path.insert(0, os.path.join(os.getcwd(), "backend"))
    from routers.text_router import detect_text, TextInput
    
    # CASE 1: Professional Human Email
    class MockPayload:
        text = "It is worth noting that the innovative approach we discussed pave the way for a more robust landscape. Ultimately, the synergy between teams is essential."
    
    # Since detect_text is async, we'll run it manually
    import asyncio
    
    async def run_test():
        from models.text_model import get_text_detector
        detector = get_text_detector()
        
        text = MockPayload.text
        # Mocking the detector result to 'Real' with 85% confidence (statistical model)
        # We want to see if our keywords turn it 'Uncertain' or leave it 'Real'
        
        # In text_router line 67: moderate_hits = sum(...)
        # Innovative (1), robust (1), it is worth (1), pave the way (1), synergy (1), landscape (1).
        # Total = 6 hits.
        # But I removed 'significant', 'essential', 'important' etc.
        # Let's see what's left in the text: synergy, robust, innovative, pave the way, it is worth.
        # Total = 5 hits.
        
        print("-" * 50)
        print("VERIFYING TEXT POLISHING (PROFESSIONAL HUMAN)")
        print("-" * 50)
        # We'll call the actual router logic (mocking the payload)
        from routers.text_router import TextInput
        p = TextInput(text=MockPayload.text)
        res = await detect_text(p)
        print(f"Result: {res.result} (Confidence: {res.confidence}%)")
        print(f"Reason: {res.reason}")
        print("-" * 50)

    asyncio.run(run_test())

if __name__ == "__main__":
    verify_text()
