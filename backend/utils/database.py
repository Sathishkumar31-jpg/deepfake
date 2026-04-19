"""
Database utility – MongoDB via Motor (async) with graceful fallback to in-memory store.
"""

import os
import time
from typing import List, Dict, Any, Optional
from bson import ObjectId

# ── optional motor import ────────────────────────────────────────────────────
try:
    import motor.motor_asyncio as motor
    MOTOR_AVAILABLE = True
except ImportError:
    MOTOR_AVAILABLE = False

load_dotenv_done = False
_client = None
_db = None

# In-memory fallback store
_memory_store: List[Dict] = []
_use_memory = False


def _cfg():
    from dotenv import load_dotenv
    global load_dotenv_done
    if not load_dotenv_done:
        load_dotenv()
        load_dotenv_done = True


async def init_db():
    global _client, _db, _use_memory
    _cfg()
    if not MOTOR_AVAILABLE:
        print("[WARN] motor not installed - using in-memory store")
        _use_memory = True
        return
    uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    db_name = os.getenv("DATABASE_NAME", "truthlens")
    try:
        _client = motor.AsyncIOMotorClient(uri, serverSelectionTimeoutMS=3000)
        await _client.server_info()
        _db = _client[db_name]
        print(f"[SUCCESS] MongoDB connected -> {db_name}")
    except Exception as e:
        print(f"[WARN] MongoDB unavailable ({e}) - falling back to in-memory store")
        _use_memory = True


async def save_detection(record: Dict[str, Any]) -> str:
    record["timestamp"] = time.time()
    if _use_memory or _db is None:
        record["_id"] = str(len(_memory_store) + 1)
        _memory_store.append(record)
        return record["_id"]
    result = await _db.detections.insert_one(record)
    return str(result.inserted_id)


async def get_history(limit: int = 50) -> List[Dict]:
    if _use_memory or _db is None:
        data = sorted(_memory_store, key=lambda x: x.get("timestamp", 0), reverse=True)
        return data[:limit]
    cursor = _db.detections.find().sort("timestamp", -1).limit(limit)
    docs = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        docs.append(doc)
    return docs


async def get_stats() -> Dict:
    if _use_memory or _db is None:
        total = len(_memory_store)
        fake = sum(1 for r in _memory_store if r.get("result") == "Fake")
        return {"total": total, "fake": fake, "real": total - fake}
    total = await _db.detections.count_documents({})
    fake = await _db.detections.count_documents({"result": "Fake"})
    return {"total": total, "fake": fake, "real": total - fake}
