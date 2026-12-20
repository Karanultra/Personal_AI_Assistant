"""
Memory & Skill Library Layer (SQLite) for Personal AI Assistant.
Manages persistent reusable action sequences (skills), full audit logging,
and execution history per personal-ai-assistant-final-plan.md.
"""

import datetime
import json
import os
import re
import sqlite3
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class AssistantMemory:
    """
    Thread-safe SQLite database manager for skills and audit logs.
    """

    _USER_DATA_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "PersonalAIAssistant"
    if _USER_DATA_DIR.parent.exists():
        _USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
        DB_PATH = _USER_DATA_DIR / "assistant.db"
    else:
        DB_PATH = Path(__file__).parent / "assistant.db"

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = str(db_path or self.DB_PATH)
        self._local = threading.local()
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get thread-local SQLite connection with foreign keys and WAL mode."""
        if not hasattr(self._local, "conn") or self._local.conn is None:
            conn = sqlite3.connect(self.db_path, timeout=10.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            self._local.conn = conn
        return self._local.conn

    def _init_db(self) -> None:
        """Initialize database tables if they do not exist."""
        conn = self._get_connection()
        with conn:
            # 1. Skills Table (Reusable Action Sequences)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS skills (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_name TEXT NOT NULL,
                    intent_pattern TEXT NOT NULL,
                    description TEXT,
                    action_sequence_json TEXT NOT NULL,
                    success_count INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL,
                    last_used_at TEXT NOT NULL
                );
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_skills_app ON skills(app_name);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_skills_intent ON skills(intent_pattern);")

            # 2. Audit Log Table (Full Action Tracking & Guardrail Records)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    tool_name TEXT NOT NULL,
                    parameters_json TEXT,
                    confirmation_tier TEXT NOT NULL,
                    user_approved INTEGER DEFAULT 1,
                    success INTEGER NOT NULL,
                    output_summary TEXT,
                    error_message TEXT
                );
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_log(timestamp);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_tool ON audit_log(tool_name);")

            # 3. User Settings & Preferences Key-Value Store
            conn.execute("""
                CREATE TABLE IF NOT EXISTS user_settings (
                    key TEXT PRIMARY KEY,
                    value_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
            """)

    # =========================================================================
    # AUDIT LOGGING METHODS
    # =========================================================================

    def record_audit(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        confirmation_tier: str,
        user_approved: bool,
        success: bool,
        output_summary: str,
        error_message: str = ""
    ) -> int:
        """Record an executed tool action into the persistent audit log."""
        conn = self._get_connection()
        timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
        params_str = json.dumps(parameters, default=str)
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO audit_log (
                    timestamp, tool_name, parameters_json, confirmation_tier,
                    user_approved, success, output_summary, error_message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    timestamp,
                    tool_name,
                    params_str,
                    confirmation_tier,
                    1 if user_approved else 0,
                    1 if success else 0,
                    output_summary[:2000] if output_summary else "",
                    error_message[:1000] if error_message else ""
                )
            )
            return cursor.lastrowid

    def get_recent_audit_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieve recent audit logs formatted as dictionaries."""
        conn = self._get_connection()
        cursor = conn.execute(
            """
            SELECT id, timestamp, tool_name, parameters_json, confirmation_tier,
                   user_approved, success, output_summary, error_message
            FROM audit_log
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        )
        logs = []
        for row in cursor.fetchall():
            logs.append({
                "id": row["id"],
                "timestamp": row["timestamp"],
                "tool_name": row["tool_name"],
                "parameters": json.loads(row["parameters_json"] or "{}"),
                "confirmation_tier": row["confirmation_tier"],
                "user_approved": bool(row["user_approved"]),
                "success": bool(row["success"]),
                "output_summary": row["output_summary"],
                "error_message": row["error_message"]
            })
        return logs

    # =========================================================================
    # SKILL LIBRARY METHODS (REUSABLE ACTION SEQUENCES)
    # =========================================================================

    def save_skill(
        self,
        app_name: str,
        intent_pattern: str,
        action_sequence: List[Dict[str, Any]],
        description: str = ""
    ) -> int:
        """Save a new successful action sequence to the skill library or update count."""
        conn = self._get_connection()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        clean_intent = intent_pattern.strip().lower()
        clean_app = app_name.strip().lower()
        seq_json = json.dumps(action_sequence)

        with conn:
            # Check if skill already exists for this app and exact intent pattern
            cursor = conn.execute(
                "SELECT id, success_count FROM skills WHERE app_name = ? AND intent_pattern = ?",
                (clean_app, clean_intent)
            )
            existing = cursor.fetchone()
            if existing:
                skill_id = existing["id"]
                new_count = existing["success_count"] + 1
                conn.execute(
                    """
                    UPDATE skills
                    SET action_sequence_json = ?, success_count = ?, last_used_at = ?, description = ?
                    WHERE id = ?
                    """,
                    (seq_json, new_count, now, description, skill_id)
                )
                return skill_id
            else:
                cursor = conn.execute(
                    """
                    INSERT INTO skills (
                        app_name, intent_pattern, description, action_sequence_json,
                        success_count, created_at, last_used_at
                    ) VALUES (?, ?, ?, ?, 1, ?, ?)
                    """,
                    (clean_app, clean_intent, description, seq_json, now, now)
                )
                return cursor.lastrowid

    def find_matching_skill(self, user_intent: str, app_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Lookup a cached reusable action sequence from the skill library.
        Matches by exact normalized intent, regex pattern, or word token overlap.
        """
        conn = self._get_connection()
        clean_input = user_intent.strip().lower()

        query = "SELECT id, app_name, intent_pattern, description, action_sequence_json, success_count FROM skills"
        params = []
        if app_name:
            query += " WHERE app_name = ?"
            params.append(app_name.strip().lower())

        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        if not rows:
            return None

        # 1. Exact pattern match
        for r in rows:
            if r["intent_pattern"] == clean_input:
                self._bump_skill_usage(r["id"])
                return {
                    "id": r["id"],
                    "app_name": r["app_name"],
                    "intent_pattern": r["intent_pattern"],
                    "description": r["description"],
                    "action_sequence": json.loads(r["action_sequence_json"]),
                    "success_count": r["success_count"]
                }

        # 2. Regex pattern match
        for r in rows:
            try:
                if re.search(r["intent_pattern"], clean_input, re.IGNORECASE):
                    self._bump_skill_usage(r["id"])
                    return {
                        "id": r["id"],
                        "app_name": r["app_name"],
                        "intent_pattern": r["intent_pattern"],
                        "description": r["description"],
                        "action_sequence": json.loads(r["action_sequence_json"]),
                        "success_count": r["success_count"]
                    }
            except Exception:
                pass

        # 3. High keyword overlap match
        input_words = set(re.findall(r"\w+", clean_input))
        best_match = None
        best_overlap = 0.0

        for r in rows:
            skill_words = set(re.findall(r"\w+", r["intent_pattern"]))
            if skill_words:
                overlap = len(input_words & skill_words) / len(skill_words)
                if overlap > 0.85 and overlap > best_overlap:
                    best_overlap = overlap
                    best_match = r

        if best_match:
            self._bump_skill_usage(best_match["id"])
            return {
                "id": best_match["id"],
                "app_name": best_match["app_name"],
                "intent_pattern": best_match["intent_pattern"],
                "description": best_match["description"],
                "action_sequence": json.loads(best_match["action_sequence_json"]),
                "success_count": best_match["success_count"]
            }

        return None

    def clear_all_skills(self) -> int:
        """Clear all cached skills from SQLite skills table."""
        conn = self._get_connection()
        with conn:
            cursor = conn.execute("DELETE FROM skills;")
            deleted = cursor.rowcount
            print(f"[AssistantMemory] Cleared {deleted} skills from skill library.")
            return deleted

    def _bump_skill_usage(self, skill_id: int) -> None:
        """Update last_used_at and increment success count for a used skill."""
        conn = self._get_connection()
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            with conn:
                conn.execute(
                    "UPDATE skills SET success_count = success_count + 1, last_used_at = ? WHERE id = ?",
                    (now, skill_id)
                )
        except Exception:
            pass

    def list_skills(self, app_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all stored skills."""
        conn = self._get_connection()
        query = "SELECT id, app_name, intent_pattern, description, success_count, created_at, last_used_at FROM skills"
        params = []
        if app_name:
            query += " WHERE app_name = ?"
            params.append(app_name.strip().lower())
        query += " ORDER BY success_count DESC"

        cursor = conn.execute(query, params)
        skills = []
        for r in cursor.fetchall():
            skills.append({
                "id": r["id"],
                "app_name": r["app_name"],
                "intent_pattern": r["intent_pattern"],
                "description": r["description"],
                "success_count": r["success_count"],
                "created_at": r["created_at"],
                "last_used_at": r["last_used_at"]
            })
        return skills

    def delete_skill(self, skill_id: int) -> bool:
        """Delete a skill by ID."""
        conn = self._get_connection()
        with conn:
            cursor = conn.execute("DELETE FROM skills WHERE id = ?", (skill_id,))
            return cursor.rowcount > 0


# Global singleton database memory instance
assistant_memory = AssistantMemory()
