import sqlite3

from app.db.conn import DB_PATH

conn = sqlite3.connect(DB_PATH)
rows = conn.execute(
    "SELECT id, conversation_id, role, content FROM messages ORDER BY id"
).fetchall()

for r in rows:
    print(r[0], r[1], r[2], repr(r[3])[:60])
