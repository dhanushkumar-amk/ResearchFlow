import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4


class Store:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY, name TEXT NOT NULL, embedding_model TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS chunks (
                    id TEXT PRIMARY KEY, document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    ordinal INTEGER NOT NULL, page INTEGER, text TEXT NOT NULL, vector TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS chunks_document ON chunks(document_id);
                CREATE TABLE IF NOT EXISTS corpus (version INTEGER NOT NULL);
                INSERT INTO corpus SELECT 0 WHERE NOT EXISTS (SELECT 1 FROM corpus);
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def add(self, name, parts, vectors, model):
        identifier = str(uuid4())
        with self.connection() as db:
            db.execute("INSERT INTO documents (id,name,embedding_model) VALUES (?,?,?)", (identifier, name, model))
            db.executemany("INSERT INTO chunks VALUES (?,?,?,?,?,?)", [
                (str(uuid4()), identifier, ordinal, page, text, json.dumps(vector))
                for ordinal, ((page, text), vector) in enumerate(zip(parts, vectors, strict=True), 1)
            ])
            db.execute("UPDATE corpus SET version = version + 1")
        return {"id": identifier, "name": name, "chunks": len(parts)}

    def documents(self):
        with self.connection() as db:
            return [dict(r) for r in db.execute("""
                SELECT d.id, d.name, d.created_at, COUNT(c.id) AS chunks
                FROM documents d LEFT JOIN chunks c ON c.document_id = d.id
                GROUP BY d.id ORDER BY d.created_at DESC, d.id
            """)]

    def delete(self, identifier):
        with self.connection() as db:
            removed = db.execute("DELETE FROM documents WHERE id=?", (identifier,)).rowcount
            if removed:
                db.execute("UPDATE corpus SET version = version + 1")
        return bool(removed)

    def snapshot(self, known_version):
        with self.connection() as db:
            db.execute("BEGIN")
            version = db.execute("SELECT version FROM corpus").fetchone()[0]
            if version == known_version:
                return version, None
            rows = db.execute("""
                SELECT c.id, c.document_id, c.ordinal, c.page, c.text, c.vector, d.name, d.embedding_model
                FROM chunks c JOIN documents d ON d.id = c.document_id ORDER BY c.document_id, c.ordinal
            """)
            return version, [dict(row) for row in rows]
