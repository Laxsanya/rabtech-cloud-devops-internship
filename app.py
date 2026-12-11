import os
import psycopg
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("POSTGRES_DB", "service_db"),
        user=os.getenv("POSTGRES_USER", "service_user"),
        password=os.getenv("POSTGRES_PASSWORD", "change-me"),
        connect_timeout=3,
    )

@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        return jsonify(status="ok", database="reachable"), 200
    except Exception:
        return jsonify(status="degraded", database="unreachable"), 503

@app.get("/")
def index():
    return jsonify(
        service="sample-two-tier-api",
        version=os.getenv("APP_VERSION", "1.0.0"),
        endpoints=["GET /health", "GET /items", "POST /items"]
    )

@app.get("/items")
def list_items():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("SELECT id, name, created_at FROM items ORDER BY id DESC LIMIT 100")
            rows = cur.fetchall()
    return jsonify(items=[
        {"id": r[0], "name": r[1], "created_at": r[2].isoformat()} for r in rows
    ])

@app.post("/items")
def create_item():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()
    if not name or len(name) > 120:
        return jsonify(error="name is required and must be at most 120 characters"), 400
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("INSERT INTO items(name) VALUES (%s) RETURNING id, name, created_at", (name,))
            row = cur.fetchone()
    return jsonify(id=row[0], name=row[1], created_at=row[2].isoformat()), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
