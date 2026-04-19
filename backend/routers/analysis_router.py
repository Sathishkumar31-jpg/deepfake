"""
Deep Analysis Router – POST /analyze/deep
Integrates LLM-based comprehensive analysis with detection results
"""

import asyncio
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from models.llm_analyzer import get_llm_analyzer
from utils.schemas import DetectionResponse
from utils.database import save_detection

router = APIRouter()


class AnalysisInput(BaseModel):
    """Input for deep analysis endpoint"""
    content: str                    # The actual content to analyze
    content_type: str               # "text" | "image" | "audio" | "video"
    initial_result: Optional[str] = None  # "Real" | "Fake" from model
    initial_confidence: Optional[float] = None  # 0-100
    hard_ai_signal: Optional[bool] = False     # Bypass deep analysis override
    filename: Optional[str] = None
    source: str = "manual"          # "manual" | "extension" | "api"


@router.post("/deep", response_model=DetectionResponse)
async def perform_deep_analysis(payload: AnalysisInput):
    """
    Perform comprehensive LLM-based analysis
    Returns: AI%, Real%, Fake%, detailed reasoning
    """
    
    if not payload.content or not payload.content.strip():
        raise HTTPException(400, "Content cannot be empty")
    
    if payload.content_type not in ["text", "image", "audio", "video"]:
        raise HTTPException(400, f"Invalid content_type: {payload.content_type}")
    
    try:
        analyzer = get_llm_analyzer()
        
        # Perform comprehensive analysis with timeout
        try:
            analysis_result = await asyncio.wait_for(
                analyzer.comprehensive_analysis(
                    content=payload.content[:5000],
                    content_type=payload.content_type
                ),
                timeout=30.0
            )
        except asyncio.TimeoutError:
            raise HTTPException(504, "Analysis took too long. Using default assessment.")
        except Exception as e:
            print(f"Analysis error: {e}")
            raise HTTPException(500, f"Analysis failed: {str(e)}")
        
        # Combine with initial detection results if available
        initial_conf = payload.initial_confidence or 50
        ai_pct = analysis_result.get("ai_percentage", 0)
        real_pct = analysis_result.get("real_percentage", 100)
        fake_pct = analysis_result.get("fake_percentage", 0)
        
        # PHASE 7 FINAL LOCKDOWN
        # NEVER override a "Fake" result from the initial router to "Real"
        if payload.initial_result == "Fake" or payload.hard_ai_signal:
            verdict = "Fake"
            confidence = max(ai_pct, fake_pct, payload.initial_confidence or 90.0)
            reason_prefix = "[LOCKED FAKE]" if payload.initial_result == "Fake" else "(Hard Signal Locked)"
            analysis_result["analysis"] = f"{reason_prefix} {analysis_result.get('analysis', '')}"
        elif ai_pct > 70 or fake_pct > 70:
            verdict = "Fake"
            confidence = max(ai_pct, fake_pct)
        elif real_pct > 65: # Higher threshold for Real to be safe
            verdict = "Real"
            confidence = real_pct
        elif ai_pct > 40:
            verdict = "Uncertain"
            confidence = ai_pct
        else:
            verdict = payload.initial_result or "Real"
            confidence = payload.initial_confidence or (real_pct if verdict == "Real" else 50.0)
        
        # Prepare response
        response_data = {
            "type": payload.content_type,
            "result": verdict,
            "confidence": round(confidence, 1),
            "reason": analysis_result.get("analysis", "Analysis complete"),
            "ai_percentage": round(ai_pct, 1),
            "real_percentage": round(real_pct, 1),
            "fake_percentage": round(fake_pct, 1),
            "analysis": analysis_result.get("analysis", ""),
            "details": {
                "ai_markers": ai_pct,
                "authenticity_score": real_pct,
                "deepfake_indicators": fake_pct,
                "analysis_type": "llm_comprehensive"
            }
        }
        
        # Save to database
        db_payload = {
            "filename": payload.filename or f"{payload.content_type}_analysis",
            "source": payload.source,
            **response_data
        }
        doc_id = await save_detection(db_payload)
        response_data["id"] = doc_id
        
        return DetectionResponse(**response_data)
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Unhandled error in analysis: {e}")
        raise HTTPException(500, f"Analysis failed: {str(e)}")
