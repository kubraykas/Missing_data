"""In-memory session store for FastAPI backend."""
import uuid
from typing import Dict, Any, Optional
import pandas as pd

_sessions: Dict[str, Dict[str, Any]] = {}


def new_session() -> str:
    sid = str(uuid.uuid4())[:12]
    _sessions[sid] = {
        "df": None,
        "result_df": None,
        "result_metadata": None,
        "result_info": None,
        "selected_method": None,
    }
    return sid


def get(sid: str) -> Optional[Dict[str, Any]]:
    return _sessions.get(sid)


def update(sid: str, **kwargs):
    if sid in _sessions:
        _sessions[sid].update(kwargs)
