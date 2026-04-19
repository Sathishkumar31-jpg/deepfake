"""History router – GET /history"""

from fastapi import APIRouter, Query, HTTPException
from utils.database import get_history, get_stats
from utils.schemas import HistoryResponse, HistoryItem

router = APIRouter()


@router.get("/history", response_model=HistoryResponse)
async def history(limit: int = Query(50, ge=1, le=200)):
    try:
        items = await get_history(limit)
        stats = await get_stats()
    except Exception as e:
        raise HTTPException(500, f"Database error: {e}")

    history_items = [
        HistoryItem(
            id=str(item.get("_id", item.get("id", ""))),
            filename=item.get("filename"),
            type=item.get("type", "unknown"),
            result=item.get("result", "Unknown"),
            confidence=float(item.get("confidence", 0)),
            reason=item.get("reason", ""),
            ai_percentage=item.get("ai_percentage"),
            analysis=item.get("analysis"),
            timestamp=float(item.get("timestamp", 0)),
        )
        for item in items
    ]

    return HistoryResponse(items=history_items, total=len(history_items), stats=stats)
