"""
Session store — in-memory for the prototype.

To scale: replace with Redis (e.g. via redis-py + JSON serialisation)
or a proper database (SQLite → Postgres).  The rest of the app only
calls the four functions below, so swapping the backend is trivial.
"""

from fastapi import HTTPException

_sessions: dict[str, dict] = {}


def create_session(session_id: str, data: dict) -> None:
    _sessions[session_id] = data


def get_session(session_id: str) -> dict:
    session = _sessions.get(session_id)
    if not session:
        raise HTTPException(404, "Session not found. Please upload a file first.")
    return session


def update_session(session_id: str, **kwargs) -> None:
    session = get_session(session_id)
    session.update(kwargs)


def all_sessions() -> dict[str, dict]:
    """Debug helper — returns all active sessions."""
    return _sessions
