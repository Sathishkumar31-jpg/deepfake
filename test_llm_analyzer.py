# #!/usr/bin/env python3
# """
# Quick test script for LLM Deep Analysis Feature
# Run this to verify the LLM analyzer is working correctly
# """

# import asyncio
# from backend.models.llm_analyzer import LLMAnalyzer

# async def test_llm_analyzer():
#     """Test the LLM analyzer with sample data"""
    
#     analyzer = LLMAnalyzer()
    
#     print("=" * 60)
#     print("TruthLens AI - LLM Deep Analysis Test")
#     print("=" * 60)
    
#     # Test 1: Text Analysis
#     print("\n[TEST 1] Text Analysis")
#     print("-" * 60)
#     sample_text = """
#     This is a test document to analyze. It contains various linguistic patterns 
#     that the LLM analyzer will examine to determine authenticity. The analysis 
#     includes zero-shot classification and sentiment analysis.
#     """
    
#     result = await analyzer.comprehensive_analysis(sample_text, "text")
#     print(f"AI Percentage:     {result.get('ai_percentage')}%")
#     print(f"Real Percentage:   {result.get('real_percentage')}%")
#     print(f"Fake Percentage:   {result.get('fake_percentage')}%")
#     print(f"Analysis: {result.get('analysis')}")
    
#     # Test 2: Image Analysis
#     print("\n[TEST 2] Image Analysis")
#     print("-" * 60)
    
#     result = await analyzer.comprehensive_analysis("test_image.jpg", "image")
#     print(f"AI Percentage:     {result.get('ai_percentage')}%")
#     print(f"Real Percentage:   {result.get('real_percentage')}%")
#     print(f"Fake Percentage:   {result.get('fake_percentage')}%")
#     print(f"Analysis: {result.get('analysis')}")
    
#     # Test 3: Audio Analysis
#     print("\n[TEST 3] Audio Analysis")
#     print("-" * 60)
    
#     result = await analyzer.comprehensive_analysis("test_audio.mp3", "audio")
#     print(f"AI Percentage:     {result.get('ai_percentage')}%")
#     print(f"Real Percentage:   {result.get('real_percentage')}%")
#     print(f"Fake Percentage:   {result.get('fake_percentage')}%")
#     print(f"Analysis: {result.get('analysis')}")
    
#     # Test 4: Video Analysis
#     print("\n[TEST 4] Video Analysis")
#     print("-" * 60)
    
#     result = await analyzer.comprehensive_analysis("test_video.mp4", "video")
#     print(f"AI Percentage:     {result.get('ai_percentage')}%")
#     print(f"Real Percentage:   {result.get('real_percentage')}%")
#     print(f"Fake Percentage:   {result.get('fake_percentage')}%")
#     print(f"Analysis: {result.get('analysis')}")
    
#     print("\n" + "=" * 60)
#     print("✅ All tests completed successfully!")
#     print("=" * 60)

# if __name__ == "__main__":
#     asyncio.run(test_llm_analyzer())






#!/usr/bin/env python3
"""
TruthLens AI - Advanced LLM Analyzer Test Script
Improved version with logging, timing, and error handling
"""

import asyncio
import time
import traceback
from backend.models.llm_analyzer import LLMAnalyzer


class Colors:
    """Terminal colors for better output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_header(title):
    print(f"\n{Colors.HEADER}{'=' * 60}{Colors.END}")
    print(f"{Colors.BOLD}{title.center(60)}{Colors.END}")
    print(f"{Colors.HEADER}{'=' * 60}{Colors.END}")


def print_section(title):
    print(f"\n{Colors.BLUE}[{title}]{Colors.END}")
    print("-" * 60)


def print_result(result, elapsed_time):
    try:
        print(f"{Colors.CYAN}AI Percentage:   {Colors.END}{result.get('ai_percentage', 'N/A')}%")
        print(f"{Colors.GREEN}Real Percentage: {Colors.END}{result.get('real_percentage', 'N/A')}%")
        print(f"{Colors.RED}Fake Percentage: {Colors.END}{result.get('fake_percentage', 'N/A')}%")
        
        print(f"\n{Colors.BOLD}Analysis:{Colors.END}")
        print(result.get("analysis", "No analysis available"))

        print(f"\n⏱️ Time Taken: {round(elapsed_time, 2)} sec")

        # Verdict logic
        fake = result.get('fake_percentage', 0)
        if fake > 70:
            verdict = "🚨 HIGHLY FAKE"
        elif fake > 50:
            verdict = "⚠️ SUSPICIOUS"
        else:
            verdict = "✅ LIKELY REAL"

        print(f"\n🎯 Verdict: {verdict}")

    except Exception as e:
        print(f"{Colors.RED}Error printing result: {e}{Colors.END}")


async def run_test(analyzer, input_data, data_type, test_name):
    print_section(test_name)

    try:
        start = time.time()

        result = await analyzer.comprehensive_analysis(input_data, data_type)

        end = time.time()

        print_result(result, end - start)

    except Exception as e:
        print(f"{Colors.RED}❌ Test Failed: {e}{Colors.END}")
        traceback.print_exc()


async def test_llm_analyzer():
    """Main test runner"""

    print_header("TruthLens AI - LLM Deep Analysis Test")

    analyzer = LLMAnalyzer()

    # -------------------------------
    # TEST INPUTS (More realistic)
    # -------------------------------

    sample_text_real = """
    The Indian Space Research Organisation (ISRO) successfully launched a satellite
    into orbit today. Scientists confirmed all systems are functioning normally.
    """

    sample_text_fake = """
    Scientists have confirmed that humans can now teleport instantly using quantum
    portals developed in secret labs. This breakthrough changes everything forever.
    """

    # -------------------------------
    # RUN TESTS
    # -------------------------------

    await run_test(analyzer, sample_text_real, "text", "TEST 1A - Real Text")
    await run_test(analyzer, sample_text_fake, "text", "TEST 1B - Fake Text")

    await run_test(analyzer, "test_image.jpg", "image", "TEST 2 - Image Analysis")
    await run_test(analyzer, "test_audio.mp3", "audio", "TEST 3 - Audio Analysis")
    await run_test(analyzer, "test_video.mp4", "video", "TEST 4 - Video Analysis")

    print_header("✅ ALL TESTS COMPLETED")


if __name__ == "__main__":
    try:
        asyncio.run(test_llm_analyzer())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")