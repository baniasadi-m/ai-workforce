import os
import json
import re
import sqlite3

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator


class RunStoreError(Exception):
    pass


class RunStore:


    def __init__(self, database_path: Path):

        self.database_path = Path(
            database_path
        ).expanduser().resolve()

        # 1. Create parent directory
        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # 2. Initialize SQLite database
        self._initialize()

        # 3. Restrict database file permissions
        os.chmod(
            self.database_path,
            0o600,
        )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:

        connection = sqlite3.connect(
            self.database_path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        try:
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
    @staticmethod
    def _sanitize_error(message: str) -> str:

        api_key = os.getenv("OPENAI_API_KEY")

        if api_key:
            message = message.replace(
                api_key,
                "[REDACTED]",
            )

        message = re.sub(
            r"(?i)\bBearer\s+\S+",
            "Bearer [REDACTED]",
            message,
        )

        return message[:1000]
    @staticmethod
    def _now() -> str:

        return datetime.now(
            timezone.utc
        ).isoformat()

    def _initialize(self) -> None:

        with self._connect() as connection:

            connection.execute(
                "PRAGMA journal_mode = WAL"
            )

            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS runs (

                    run_id TEXT PRIMARY KEY,

                    project_id TEXT NOT NULL,

                    task TEXT NOT NULL,

                    provider TEXT NOT NULL,

                    service TEXT,

                    profile TEXT NOT NULL,

                    model TEXT NOT NULL,

                    status TEXT NOT NULL CHECK (
                        status IN (
                            'RUNNING',
                            'SUCCEEDED',
                            'FAILED'
                        )
                    ),

                    started_at TEXT NOT NULL,

                    finished_at TEXT,

                    duration_ms INTEGER,

                    llm_requests INTEGER NOT NULL DEFAULT 0,

                    input_tokens INTEGER NOT NULL DEFAULT 0,

                    output_tokens INTEGER NOT NULL DEFAULT 0,

                    total_tokens INTEGER NOT NULL DEFAULT 0,

                    usage_reported INTEGER NOT NULL DEFAULT 0,

                    result_json TEXT,

                    error_type TEXT,

                    error_message TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_runs_project
                ON runs(project_id);

                CREATE INDEX IF NOT EXISTS idx_runs_started
                ON runs(started_at DESC);

                CREATE INDEX IF NOT EXISTS idx_runs_status
                ON runs(status);
                """
            )

    def create_run(
        self,
        *,
        run_id: str,
        project_id: str,
        task: str,
        provider: str,
        service: str | None,
        profile: str,
        model: str,
    ) -> None:

        with self._connect() as connection:

            connection.execute(
                """
                INSERT INTO runs (
                    run_id,
                    project_id,
                    task,
                    provider,
                    service,
                    profile,
                    model,
                    status,
                    started_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    project_id,
                    task,
                    provider,
                    service,
                    profile,
                    model,
                    "RUNNING",
                    self._now(),
                ),
            )

    def complete_run(
        self,
        *,
        run_id: str,
        duration_ms: int,
        result: dict,
        llm_requests: int = 0,
        input_tokens: int = 0,
        output_tokens: int = 0,
        usage_reported: bool = False,
    ) -> None:

        with self._connect() as connection:

            cursor = connection.execute(
                """
                UPDATE runs
                SET
                    status = 'SUCCEEDED',
                    finished_at = ?,
                    duration_ms = ?,
                    llm_requests = ?,
                    input_tokens = ?,
                    output_tokens = ?,
                    total_tokens = ?,
                    usage_reported = ?,
                    result_json = ?
                WHERE run_id = ?
                  AND status = 'RUNNING'
                """,
                (
                    self._now(),
                    duration_ms,
                    llm_requests,
                    input_tokens,
                    output_tokens,
                    input_tokens + output_tokens,
                    int(usage_reported),
                    json.dumps(result, ensure_ascii=False),
                    run_id,
                ),
            )

            if cursor.rowcount != 1:
                raise RunStoreError(
                    f"Cannot complete run: {run_id}"
                )

    def fail_run(
        self,
        *,
        run_id: str,
        duration_ms: int,
        error_type: str,
        error_message: str,
    ) -> None:

        # Avoid accidentally persisting API credentials.
        error_message = self._sanitize_error(error_message)

        with self._connect() as connection:

            cursor = connection.execute(
                """
                UPDATE runs
                SET
                    status = 'FAILED',
                    finished_at = ?,
                    duration_ms = ?,
                    error_type = ?,
                    error_message = ?
                WHERE run_id = ?
                  AND status = 'RUNNING'
                """,
                (
                    self._now(),
                    duration_ms,
                    error_type[:100],
                    error_message,
                    run_id,
                ),
            )

            if cursor.rowcount != 1:
                raise RunStoreError(
                    f"Cannot fail run: {run_id}"
                )

    def get_run(self, run_id: str) -> dict | None:

        with self._connect() as connection:

            row = connection.execute(
                "SELECT * FROM runs WHERE run_id = ?",
                (run_id,),
            ).fetchone()

        if row is None:
            return None

        record = dict(row)

        if record["result_json"]:
            record["result"] = json.loads(
                record["result_json"]
            )

        return record

    def list_runs(
        self,
        limit: int = 20,
        project_id: str | None = None,
    ) -> list[dict]:

        limit = max(1, min(limit, 100))

        query = "SELECT * FROM runs"
        parameters: list = []

        if project_id:
            query += " WHERE project_id = ?"
            parameters.append(project_id)

        query += " ORDER BY started_at DESC LIMIT ?"
        parameters.append(limit)

        with self._connect() as connection:

            rows = connection.execute(
                query,
                parameters,
            ).fetchall()

        return [dict(row) for row in rows]