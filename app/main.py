import httpx
from datetime import datetime, timezone
from fastapi.responses import JSONResponse
from fastapi import FastAPI
from pydantic import BaseModel
from app.db.conn import get_conn, init_db
from app.llm import chat_once


class MessageIn(BaseModel):
    conversation_id: int
    content: str


class MessageOut(BaseModel):
    id: int
    role: str
    content: str


app = FastAPI()
init_db()


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/api/messages", response_model=list[MessageOut])
def post_message(msg: MessageIn):
    now = datetime.now(timezone.utc).isoformat()

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO messages (conversation_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (msg.conversation_id, "user", msg.content, now),
        )
        user_id = cur.lastrowid

    with get_conn() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
            (msg.conversation_id,),
        ).fetchall()
    history = [{"role": r["role"], "content": r["content"]} for r in rows]

    try:
        result = chat_once(history)
    except httpx.HTTPError:
        return JSONResponse(status_code=502, content={"detail": "upstream failed"})

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO messages (conversation_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (
                msg.conversation_id,
                "assistant",
                result["content"],
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        assistant_id = cur.lastrowid

    return [
        {"id": user_id, "role": "user", "content": msg.content},
        {"id": assistant_id, "role": "assistant", "content": result["content"]},
    ]
