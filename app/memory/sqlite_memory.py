# =============================================================================
#  Filename: app/memory/sqlite_memory.py
#
#  Short Description: Async SQLite vector memory store powered by FastEmbed.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Asynchronous SQLite vector memory repository using local ONNX FastEmbed embeddings."""

import json
from typing import Any

import aiosqlite
import numpy as np
from fastembed import TextEmbedding

from app.core.config import get_settings
from app.core.logger import logger
from app.memory.models import MemoryRecord


class AsyncVectorMemory:
    """Manages persistent user memories and similarity searches in SQLite."""

    def __init__(self, db_path: str | None = None) -> None:
        """Initializes the memory store and fast embedding model.

        Args:
            db_path: Optional override for the SQLite file path.
        """
        settings = get_settings()
        self.db_path = db_path or settings.database_path
        self._embedder = TextEmbedding(model_name=settings.embedding_model)

    async def initialize(self) -> None:
        """Creates the relational memory and trip history table schemas if not already present."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS user_memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    fact TEXT NOT NULL,
                    embedding BLOB NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            await db.execute("CREATE INDEX IF NOT EXISTS idx_mem_user ON user_memories(user_id);")

            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS user_trips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    destination TEXT NOT NULL,
                    title TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    is_confirmed INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            await db.execute("CREATE INDEX IF NOT EXISTS idx_trip_user ON user_trips(user_id);")
            await db.commit()
        logger.info(f"Initialized async SQLite memory & trip store at: {self.db_path}")

    def _embed_text(self, text: str) -> np.ndarray:
        """Embeds text into a float32 numpy vector using FastEmbed.

        Args:
            text: Input string to vectorize.

        Returns:
            Normalized 1D numpy array representing the embedding.
        """
        vecs = list(self._embedder.embed([text]))
        return np.asarray(vecs[0], dtype=np.float32)

    async def add_memory(self, record: MemoryRecord) -> int:
        """Encodes and persists a new memory record into SQLite.

        Args:
            record: MemoryRecord to store.

        Returns:
            The newly inserted record integer ID.
        """
        vec = self._embed_text(record.fact)
        blob = vec.tobytes()

        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO user_memories (user_id, category, fact, embedding)
                VALUES (?, ?, ?, ?);
                """,
                (record.user_id, record.category, record.fact, blob),
            )
            await db.commit()
            inserted_id = cursor.lastrowid or 0

        logger.debug(f"Saved memory [{inserted_id}] for user '{record.user_id}': {record.fact}")
        return inserted_id

    async def save_trip(self, user_id: str, trip_payload: dict[str, Any]) -> int:
        """Persists a full trip itinerary payload into SQLite.

        Args:
            user_id: User identifier.
            trip_payload: Complete dictionary containing itinerary, budget, lodging, dining, etc.

        Returns:
            The inserted database record ID.
        """
        destination = trip_payload.get("itinerary", {}).get("destination", "Unknown Destination")
        title = trip_payload.get("itinerary", {}).get("title", f"Trip to {destination}")
        is_confirmed = 1 if trip_payload.get("is_confirmed", False) else 0
        payload_json = json.dumps(trip_payload)

        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO user_trips (user_id, destination, title, payload_json, is_confirmed)
                VALUES (?, ?, ?, ?, ?);
                """,
                (user_id, destination, title, payload_json, is_confirmed),
            )
            await db.commit()
            inserted_id = cursor.lastrowid or 0

        logger.info(f"Persisted trip [{inserted_id}] '{title}' for user '{user_id}'")
        return inserted_id

    async def get_trip_history(self, user_id: str) -> list[dict[str, Any]]:
        """Retrieves all logged trip itineraries for a user ordered by recency.

        Args:
            user_id: Unique user identifier.

        Returns:
            List of parsed trip payload dictionaries with database metadata.
        """
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT id, destination, title, payload_json, is_confirmed, created_at
                FROM user_trips
                WHERE user_id = ?
                ORDER BY id DESC;
                """,
                (user_id,),
            ) as cursor:
                rows = await cursor.fetchall()
                history: list[dict[str, Any]] = []
                for row in rows:
                    try:
                        trip_data = json.loads(row[3])
                        trip_data["_db_id"] = row[0]
                        trip_data["_created_at"] = row[5]
                        trip_data["is_confirmed"] = bool(row[4])
                        history.append(trip_data)
                    except Exception as exc:
                        logger.warning(f"Failed deserializing trip #{row[0]}: {exc}")
                return history

    async def retrieve_relevant(self, user_id: str, query: str, top_k: int = 3) -> list[tuple[float, str]]:
        """Finds top-k most relevant user memories via cosine similarity.

        Args:
            user_id: Unique user identifier to scope search.
            query: Current user request or message text.
            top_k: Maximum number of memories to return.

        Returns:
            List of tuples of (similarity_score, fact_text).
        """
        query_vec = self._embed_text(query)
        records = await self._fetch_user_records(user_id)
        if not records:
            return []

        scored = self._rank_records(query_vec, records)
        return scored[:top_k]

    async def _fetch_user_records(self, user_id: str) -> list[tuple[str, bytes]]:
        """Helper to fetch raw memory rows for a given user.

        Args:
            user_id: User identifier.

        Returns:
            List of (fact, embedding_bytes) tuples.
        """
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT fact, embedding FROM user_memories WHERE user_id = ?",
                (user_id,),
            ) as cursor:
                rows = await cursor.fetchall()
                return [(str(row[0]), bytes(row[1])) for row in rows]

    def _rank_records(self, query_vec: np.ndarray, rows: list[tuple[str, bytes]]) -> list[tuple[float, str]]:
        """Ranks memory rows by cosine similarity against the query vector.

        Args:
            query_vec: 1D query vector.
            rows: List of (fact, embedding_bytes) tuples.

        Returns:
            Sorted list of (similarity_score, fact) tuples in descending order.
        """
        q_norm = np.linalg.norm(query_vec)
        if q_norm == 0.0:
            return []

        results: list[tuple[float, str]] = []
        for fact, blob in rows:
            stored_vec = np.frombuffer(blob, dtype=np.float32)
            s_norm = np.linalg.norm(stored_vec)
            if s_norm == 0.0:
                continue
            sim = float(np.dot(query_vec, stored_vec) / (q_norm * s_norm))
            results.append((sim, fact))

        results.sort(key=lambda item: item[0], reverse=True)
        return results
